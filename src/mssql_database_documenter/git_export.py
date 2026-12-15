"""Explicit, policy-controlled Git-export creation for an existing real run."""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import shutil
import tempfile
from typing import Iterable

from .evidence_safety import audit_run_evidence
from .inventory import safe_path_component
from .path_safety import (
    UnsafeDestinationError,
    ensure_contained_directory,
    is_reparse_point,
    new_contained_path,
)
from .profiling.sensitivity import SENSITIVE_CATEGORIES, classify_sensitivity, mask_value
from .publication_contract import (
    PUBLICATION_CONTRACT_VERSION, PUBLICATION_CSV_COLUMNS, is_sample_payload,
    normalized_path, project_csv, render_publication_readme,
    render_structure_summary, safe_csv_cell,
)
from .redaction import redact_text


class GitExportError(ValueError):
    pass


SOURCE_TEXT_SUFFIXES = frozenset({".csv", ".html", ".json", ".md", ".mmd", ".sha256", ".sql", ".txt"})
FORBIDDEN_TRANSIENT_PARTS = frozenset({"__pycache__", ".pytest_cache", "cache", "logs", "temp", "tmp"})
VALID_SAMPLE_POLICIES = frozenset({"exclude", "masked_only"})
VALID_PROFILE_VALUE_POLICIES = frozenset({"mask_unknown_text", "aggregate_only"})
PROFILE_VALUE_FILES = {
    "column_profile.csv": ("minimum_value", "maximum_value"),
    "low_cardinality_values.csv": ("value",),
}
NUMERIC_PROFILE_TYPES = frozenset({
    "bigint", "bit", "decimal", "float", "int", "money", "numeric",
    "real", "smallint", "smallmoney", "tinyint",
})
DATE_PROFILE_TYPES = frozenset({
    "date", "datetime", "datetime2", "datetimeoffset", "smalldatetime", "time",
})
BINARY_PROFILE_TYPES = frozenset({"binary", "image", "rowversion", "timestamp", "varbinary"})
VALID_SAMPLE_CATEGORIES = frozenset({*SENSITIVE_CATEGORIES, "Unknown", "Non-sensitive"})
MASK_TOKEN_LIKE = re.compile(r"^\[(?:MASKED|PUBMASK):[0-9a-f]{16}\]$|^\[(?:REDACTED|BINARY_REDACTED)\]$")
EMPTY_MODE_PLACEHOLDER_FIELDS = ("status", "explanation")


def _contained(root: Path, candidate: Path) -> bool:
    try:
        candidate.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _is_empty_mode_placeholder(path: Path) -> bool:
    """Recognize only the exact header-only placeholder emitted for skipped stages."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            return tuple(reader.fieldnames or ()) == EMPTY_MODE_PLACEHOLDER_FIELDS and next(reader, None) is None
    except (OSError, csv.Error, UnicodeError):
        return False


def _sample_publication_rules(run_root: Path) -> dict[tuple[str, str], dict[str, str]]:
    rules: dict[tuple[str, str], dict[str, str]] = {}
    for catalogue in (
        run_root / "05_Columns" / "COLUMN_CATALOGUE.csv",
        run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
    ):
        if not catalogue.is_file():
            continue
        with catalogue.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                filename = f"{safe_path_component(str(row.get('schema_name') or ''))}__{safe_path_component(str(row.get('object_name') or ''))}.csv".casefold()
                key = (filename, str(row.get("column_name") or "").casefold())
                rules.setdefault(key, {})["data_type"] = str(row.get("data_type") or "").casefold()
    report = run_root / "14_Samples" / "MASKING_REPORT.csv"
    if not report.is_file():
        return rules
    with report.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        key = (
            f"{safe_path_component(str(row.get('schema_name') or ''))}__{safe_path_component(str(row.get('object_name') or ''))}.csv".casefold(),
            str(row.get("column_name") or "").casefold(),
        )
        rules.setdefault(key, {})["category"] = str(row.get("category") or "")
    return rules


def _profile_identity(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        str(row.get("schema_name") or "").casefold(),
        str(row.get("object_name") or "").casefold(),
        str(row.get("column_name") or "").casefold(),
    )


def _profile_classifications(run_root: Path) -> dict[tuple[str, str, str], tuple[str, str]]:
    path = run_root / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv"
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {
        _profile_identity(row): (
            str(row.get("sensitivity_category") or "Unknown"),
            str(row.get("evidence") or row.get("sensitivity_evidence") or ""),
        )
        for row in rows
    }


def _profile_data_types(run_root: Path) -> dict[tuple[str, str, str], str]:
    path = run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return {
            _profile_identity(row): str(row.get("data_type") or "").casefold()
            for row in csv.DictReader(handle)
        }


def _sanitize_profile_values(
    staged_root: Path,
    *,
    policy: str,
    salt: str,
    classifications: dict[tuple[str, str, str], tuple[str, str]],
    data_types: dict[tuple[str, str, str], str],
) -> tuple[int, int]:
    """Apply the stricter publication policy to staged profile CSVs only."""
    masked = 0
    omitted = 0
    profile_root = staged_root / "13_Data_Profiling"
    for filename, value_fields in PROFILE_VALUE_FILES.items():
        path = profile_root / filename.upper()
        if not path.is_file():
            path = next(
                (candidate for candidate in profile_root.glob("*.csv") if candidate.name.casefold() == filename),
                path,
            )
        if not path.is_file():
            continue
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = tuple(reader.fieldnames or ())
            rows = list(reader)
        for row in rows:
            identity = _profile_identity(row)
            catalog_category, catalog_evidence = classifications.get(identity, ("Unknown", ""))
            row_category = str(row.get("sensitivity_category") or catalog_category)
            category = catalog_category if identity in classifications else row_category
            evidence = catalog_evidence or str(row.get("sensitivity_evidence") or "")
            data_type = str(row.get("data_type") or data_types.get(identity, "")).casefold()
            for field in value_fields:
                value = row.get(field, "")
                if value in (None, ""):
                    continue
                if policy == "aggregate_only":
                    row[field] = ""
                    omitted += 1
                    continue
                reviewed_non_sensitive = (
                    category == "Non-sensitive" and evidence.upper().startswith("OVERRIDE:")
                )
                if not reviewed_non_sensitive:
                    detected = classify_sensitivity(
                        str(row.get("column_name") or ""),
                        schema=str(row.get("schema_name") or ""),
                        table=str(row.get("object_name") or ""),
                        values=(value,),
                    )
                    if category not in SENSITIVE_CATEGORIES and detected.category in SENSITIVE_CATEGORIES:
                        category = detected.category
                if category == "Credential":
                    row[field] = "[REDACTED]"
                    masked += 1
                elif category in SENSITIVE_CATEGORIES:
                    row[field] = str(mask_value(value, category=category, salt=salt))
                    masked += 1
                elif data_type in BINARY_PROFILE_TYPES:
                    row[field] = "[BINARY_REDACTED]"
                    masked += 1
                elif reviewed_non_sensitive:
                    continue
                elif data_type in NUMERIC_PROFILE_TYPES or data_type in DATE_PROFILE_TYPES:
                    continue
                else:
                    row[field] = str(mask_value(value, category="Potentially Sensitive", salt=salt))
                    masked += 1
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows({field: safe_csv_cell(row.get(field, "")) for field in fieldnames} for row in rows)
    return masked, omitted


def _publication_pseudonym(value: object, *, key: bytes) -> str:
    digest = hmac.new(key, str(value).encode("utf-8", errors="replace"), hashlib.sha256).hexdigest()[:16]
    return f"[PUBMASK:{digest}]"


def _sanitize_sample(
    path: Path, *, key: bytes,
    rules: dict[tuple[str, str], dict[str, str]],
) -> dict[str, int]:
    """Transform every nonempty sample cell under the publication-only contract."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            fieldnames = tuple(reader.fieldnames or ())
            if (
                not fieldnames or any(not field for field in fieldnames)
                or len({field.casefold() for field in fieldnames}) != len(fieldnames)
            ):
                raise GitExportError(f"Sample payload has invalid or duplicate headers: {path.name}")
            rows = list(reader)
    except (OSError, csv.Error, UnicodeError) as exc:
        raise GitExportError(f"Sample payload is malformed: {path.name}") from exc
    for row in rows:
        if None in row or any(row.get(field) is None for field in fieldnames):
            raise GitExportError(f"Sample payload row width does not match its header: {path.name}")
    stats = {
        "files": 1, "cells_seen": 0, "blank_cells_preserved": 0,
        "nonempty_cells_transformed": 0, "cells_pseudonymized": 0,
        "credential_cells_redacted": 0, "binary_cells_redacted": 0,
        "missing_or_invalid_classification_cells": 0,
        "unexpected_column_cells": 0, "already_masked_cells_rewrapped": 0,
    }
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            sanitized: dict[str, str] = {}
            for column in fieldnames:
                value = row.get(column, "")
                stats["cells_seen"] += 1
                if value in (None, ""):
                    sanitized[column] = ""
                    stats["blank_cells_preserved"] += 1
                    continue
                rule = rules.get((path.name.casefold(), column.casefold()))
                if rule is None:
                    rule = {}
                    stats["unexpected_column_cells"] += 1
                category = str(rule.get("category") or "")
                data_type = str(rule.get("data_type") or "").casefold()
                if category not in VALID_SAMPLE_CATEGORIES:
                    stats["missing_or_invalid_classification_cells"] += 1
                if MASK_TOKEN_LIKE.fullmatch(str(value)):
                    stats["already_masked_cells_rewrapped"] += 1
                if category == "Credential":
                    sanitized[column] = "[REDACTED]"
                    stats["credential_cells_redacted"] += 1
                elif data_type in BINARY_PROFILE_TYPES:
                    sanitized[column] = "[BINARY_REDACTED]"
                    stats["binary_cells_redacted"] += 1
                else:
                    sanitized[column] = _publication_pseudonym(value, key=key)
                    stats["cells_pseudonymized"] += 1
                stats["nonempty_cells_transformed"] += 1
            writer.writerow(sanitized)
    return stats


def _sanitize_classification_evidence(staged_root: Path) -> None:
    """Retain proof markers without publishing arbitrary override/free-text evidence."""
    targets = (
        (staged_root / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv", "evidence"),
        (staged_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv", "sensitivity_evidence"),
        (staged_root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv", "sensitivity_evidence"),
        (staged_root / "14_Samples" / "MASKING_REPORT.csv", "evidence"),
    )
    for path, field in targets:
        if not path.is_file():
            continue
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = tuple(reader.fieldnames or ())
            rows = list(reader)
        if field not in fieldnames:
            continue
        for row in rows:
            evidence = str(row.get(field) or "")
            row[field] = "OVERRIDE:REVIEWED_NON_SENSITIVE" if evidence.upper().startswith("OVERRIDE:") else (
                "CLASSIFICATION_SIGNAL_PRESENT" if evidence else ""
            )
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)


def _tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(path for path in root.rglob("*") if path.is_file()):
        relative = path.relative_to(root).as_posix().encode("utf-8")
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        payload_hash = hashlib.sha256(path.read_bytes()).digest()
        digest.update(payload_hash)
    return digest.hexdigest()


def _refresh_manifest_and_checksums(
    staged_root: Path,
    *,
    database: str,
    run_id: str,
    policy: str,
    sample_omitted: list[str],
    sanitized: list[str],
    sample_stats: dict[str, int],
    published: list[str],
    artifact_omissions: list[dict[str, str]],
    field_omissions: list[dict[str, str]],
    profile_value_policy: str,
    profile_values_masked: int,
    profile_values_omitted: int,
    source_file_count: int,
    source_manifest_sha256: str,
    source_tree_sha256_before: str,
    source_tree_sha256_after: str,
    source_lifecycle: dict[str, object],
) -> None:
    metadata_root = staged_root / "00_Run_Metadata"
    handoff_root = staged_root / "99_Git_Handoff"
    metadata_root.mkdir(parents=True, exist_ok=True)
    handoff_root.mkdir(parents=True, exist_ok=True)

    policy_record = {
        "publication_contract_version": PUBLICATION_CONTRACT_VERSION,
        "sample_policy": policy,
        "raw_sample_payloads_included": False,
        "sample_payloads_omitted": sample_omitted,
        "sample_payloads_sanitized": sanitized,
        "sample_publication_strategy": "EPHEMERAL_EXPORT_SCOPED_HMAC_SHA256",
        "sample_publication_token_format": "[PUBMASK:<16 lowercase hex>]",
        "sample_blank_and_null_semantics_preserved": True,
        "sample_classification_authorizes_raw_values": False,
        "sample_existing_mask_tokens_trusted_as_provenance": False,
        "sample_cross_run_linkage_promised": False,
        "sample_pseudonymization_secret_persisted": False,
        "sample_transformation_counts": sample_stats,
        "profile_value_policy": profile_value_policy,
        "profile_values_masked": profile_values_masked,
        "profile_values_omitted": profile_values_omitted,
        "profile_value_fields_withheld": profile_value_policy == "aggregate_only",
        "withheld_profile_fields": (
            [
                "13_Data_Profiling/COLUMN_PROFILE.csv:minimum_value",
                "13_Data_Profiling/COLUMN_PROFILE.csv:maximum_value",
                "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv:value",
            ]
            if profile_value_policy == "aggregate_only" else []
        ),
        "source_file_count": source_file_count,
        "source_artifacts_published": len(published),
        "source_artifacts_omitted": len(artifact_omissions),
        "published_file_count": len(published) + 6,
        "published_source_artifacts": sorted(published),
        "omitted_artifacts": sorted(artifact_omissions, key=lambda row: row["path"].casefold()),
        "omitted_fields": sorted(
            field_omissions, key=lambda row: (row["path"].casefold(), row["field"].casefold()),
        ),
        "regenerated_artifacts": [
            "99_Git_Handoff/PUBLICATION_README.md",
            "99_Git_Handoff/STRUCTURE_SUMMARY.md",
            "99_Git_Handoff/SAFE_TO_COMMIT_CHECKLIST.md",
        ],
        "regenerated_artifact_count": 3,
        "source_manifest_sha256": source_manifest_sha256,
        "source_tree_sha256_before": source_tree_sha256_before,
        "source_tree_sha256_after": source_tree_sha256_after,
        "source_evidence_mutated": False,
        "source_run_kind": source_lifecycle.get("run_kind", "UNKNOWN"),
        "source_terminal_state": source_lifecycle.get("terminal_state", "UNKNOWN_LEGACY"),
        "source_operation_status": source_lifecycle.get("operation_status", "UNKNOWN"),
        "source_discovery_completeness": source_lifecycle.get("discovery_completeness", "UNKNOWN"),
        "source_completion_coverage": source_lifecycle.get("completion_coverage", "UNKNOWN"),
        "human_review_required_before_public_sharing": True,
        "absolute_deidentification_claimed": False,
        "local_reports_comparison_and_regeneration_are_not_publication_safe": True,
        "masked_only_contract_approved": policy == "masked_only",
    }
    (handoff_root / "GIT_EXPORT_POLICY.json").write_text(
        json.dumps(policy_record, indent=2) + "\n", encoding="utf-8"
    )

    checklist_path = handoff_root / "SAFE_TO_COMMIT_CHECKLIST.md"
    export_section = (
        "\n## Git export policy\n\n"
        f"- [x] Sample policy: `{policy}`\n"
        "- [x] Raw sample payloads are not included\n"
        f"- [x] Sample payloads omitted: {len(sample_omitted)}\n"
        f"- [x] Sample payloads sanitized in the staged copy: {len(sanitized)}\n"
        f"- [x] Profile-value policy: `{profile_value_policy}`\n"
        f"- [x] Profile values masked in the staged copy: {profile_values_masked}\n"
        f"- [x] Profile values omitted from the staged copy: {profile_values_omitted}\n"
        f"- [x] Profile extrema and distribution labels withheld: {profile_value_policy == 'aggregate_only'}\n"
        "- [x] Source run evidence was not mutated\n"
        "- [x] Independent fail-closed audit passed before publication\n"
        "- [ ] Human review completed before any public sharing\n"
        "- [x] Local reports, comparison output, and regenerated reports are not treated as publication safe\n"
    )
    checklist_path.write_text("# Safe to Commit Checklist\n" + export_section, encoding="utf-8")
    (handoff_root / "PUBLICATION_README.md").write_text(
        render_publication_readme(policy_record), encoding="utf-8",
    )
    (handoff_root / "STRUCTURE_SUMMARY.md").write_text(
        render_structure_summary(staged_root), encoding="utf-8",
    )

    manifest_path = metadata_root / "manifest.json"
    manifest = {
        "database": database,
        "run_id": run_id,
        "publication_contract_version": PUBLICATION_CONTRACT_VERSION,
        "source_manifest_sha256": source_manifest_sha256,
        "configuration": {
            "git_export_sample_policy": policy,
            "git_export_profile_value_policy": profile_value_policy,
        },
        "lifecycle": source_lifecycle,
        "source_lifecycle": source_lifecycle,
        "publication_status": "COMPLETED",
        "git_export": policy_record,
    }
    checksum_path = metadata_root / "checksums.sha256"
    files = sorted(
        set(
            path.relative_to(staged_root).as_posix()
            for path in staged_root.rglob("*")
            if path.is_file()
        )
        | {manifest_path.relative_to(staged_root).as_posix(), checksum_path.relative_to(staged_root).as_posix()}
    )
    manifest["files"] = files
    manifest_path.write_text(json.dumps(manifest, indent=2, default=str) + "\n", encoding="utf-8")

    checksum_lines = []
    for path in sorted(path for path in staged_root.rglob("*") if path.is_file() and path != checksum_path):
        checksum_lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(staged_root).as_posix()}")
    checksum_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")


def create_git_export(
    run_root: Path,
    *,
    output_root: Path,
    git_export_root: Path,
    sensitive_values: Iterable[str] = (),
    sample_policy: str = "exclude",
    profile_value_policy: str = "mask_unknown_text",
) -> Path:
    """Build and audit an isolated export; publish it only after every gate passes."""
    run_root = run_root.resolve()
    sample_policy = sample_policy.strip().casefold()
    if sample_policy not in VALID_SAMPLE_POLICIES:
        raise GitExportError("Git export sample policy must be exclude or masked_only; raw is never allowed")
    profile_value_policy = profile_value_policy.strip().casefold()
    if profile_value_policy not in VALID_PROFILE_VALUE_POLICIES:
        raise GitExportError(
            "Git export profile-value policy must be mask_unknown_text or aggregate_only; raw is never allowed"
        )
    if not _contained(output_root, run_root) or not run_root.is_dir():
        raise GitExportError("Selected run is outside the configured output root")
    manifest_path = run_root / "00_Run_Metadata" / "manifest.json"
    if not manifest_path.is_file():
        raise GitExportError("Selected directory is not a real manifested run")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    source_lifecycle = manifest.get("lifecycle")
    if not isinstance(source_lifecycle, dict):
        raise GitExportError(
            "Selected run has no lifecycle-v1 evidence; legacy or incomplete runs cannot be exported"
        )
    terminal_state = str(source_lifecycle.get("terminal_state") or "UNKNOWN_LEGACY")
    if terminal_state not in {"COMPLETE", "COMPLETE_WITH_WARNINGS"}:
        raise GitExportError(
            "Selected run is not complete; partial, failed, cancelled, and unknown runs require a new complete discovery before export"
        )
    database = safe_path_component(str(manifest.get("database") or run_root.parent.name))
    run_id = safe_path_component(str(manifest.get("run_id") or run_root.name.removeprefix("run_")))
    forbidden = {".env", ".env.local", "credentials.json"}
    needles = tuple(str(value) for value in sensitive_values if value and len(str(value)) >= 3)
    source_tree_sha256_before = _tree_hash(run_root)
    source_manifest_sha256 = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    source_files: list[tuple[Path, Path]] = []
    for path in run_root.rglob("*"):
        relative = path.relative_to(run_root)
        if is_reparse_point(path):
            raise GitExportError(f"Run contains a symbolic link or reparse point: {relative.as_posix()}")
        if any(part.casefold() in FORBIDDEN_TRANSIENT_PARTS for part in relative.parts):
            raise GitExportError(f"Run contains a transient/internal path: {relative.as_posix()}")
        if not path.is_file():
            continue
        if path.name.casefold() in forbidden:
            raise GitExportError("Run contains a forbidden credential file")
        if path.suffix.casefold() not in SOURCE_TEXT_SUFFIXES:
            raise GitExportError(f"Run contains an unsupported binary/unknown file type: {path.name}")
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        if any(value.casefold() in text.casefold() for value in needles):
            raise GitExportError(f"Configured sensitive value found in {path.name}")
        if redact_text(text, sensitive_values=needles) != text:
            raise GitExportError(f"Potential unredacted secret assignment found in {path.name}")
        source_files.append((path, relative))

    sample_rules = _sample_publication_rules(run_root)
    publication_key = secrets.token_bytes(32)
    profile_classifications = _profile_classifications(run_root)
    profile_data_types = _profile_data_types(run_root)
    sample_omitted: list[str] = []
    sanitized: list[str] = []
    published: list[str] = []
    artifact_omissions: list[dict[str, str]] = []
    field_omissions: list[dict[str, str]] = []
    sample_stats = {
        "files": 0, "cells_seen": 0, "blank_cells_preserved": 0,
        "nonempty_cells_transformed": 0, "cells_pseudonymized": 0,
        "credential_cells_redacted": 0, "binary_cells_redacted": 0,
        "missing_or_invalid_classification_cells": 0,
        "unexpected_column_cells": 0, "already_masked_cells_rewrapped": 0,
    }
    with tempfile.TemporaryDirectory(prefix="mssql_git_export_") as directory:
        staged_root = Path(directory) / "run"
        for source, relative in source_files:
            relative_text = relative.as_posix()
            contract_key = normalized_path(relative)
            if is_sample_payload(relative):
                if sample_policy == "exclude":
                    sample_omitted.append(relative_text)
                    artifact_omissions.append({
                        "path": relative_text,
                        "reason": "SAMPLE_PAYLOAD_EXCLUDED_BY_POLICY",
                    })
                    continue
                destination = staged_root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
                file_stats = _sanitize_sample(
                    destination, key=publication_key, rules=sample_rules,
                )
                for name, count in file_stats.items():
                    sample_stats[name] += count
                sanitized.append(relative_text)
                published.append(relative_text)
                continue
            columns = PUBLICATION_CSV_COLUMNS.get(contract_key)
            if columns is None:
                artifact_omissions.append({
                    "path": relative_text,
                    "reason": "NOT_IN_POSITIVE_PUBLICATION_CONTRACT",
                })
                continue
            if _is_empty_mode_placeholder(source):
                artifact_omissions.append({
                    "path": relative_text,
                    "reason": "EMPTY_MODE_PLACEHOLDER_OMITTED_BY_CONTRACT",
                })
                continue
            destination = staged_root / relative
            try:
                _, _, dropped_fields = project_csv(source, destination, columns)
            except (OSError, ValueError, csv.Error) as exc:
                raise GitExportError(f"Contracted publication CSV is invalid: {relative_text}") from exc
            field_omissions.extend({
                "path": relative_text,
                "field": field,
                "reason": "FIELD_NOT_IN_POSITIVE_PUBLICATION_CONTRACT",
            } for field in dropped_fields)
            published.append(relative_text)

        _sanitize_classification_evidence(staged_root)
        profile_values_masked, profile_values_omitted = _sanitize_profile_values(
            staged_root,
            policy=profile_value_policy,
            salt=f"git-export-profile:{database}:{run_id}",
            classifications=profile_classifications,
            data_types=profile_data_types,
        )
        source_tree_sha256_after = _tree_hash(run_root)
        if source_tree_sha256_after != source_tree_sha256_before:
            raise GitExportError("Source run changed while the publication staging copy was built")
        _refresh_manifest_and_checksums(
            staged_root,
            database=database,
            run_id=run_id,
            policy=sample_policy,
            sample_omitted=sample_omitted,
            sanitized=sanitized,
            sample_stats=sample_stats,
            published=published,
            artifact_omissions=artifact_omissions,
            field_omissions=field_omissions,
            profile_value_policy=profile_value_policy,
            profile_values_masked=profile_values_masked,
            profile_values_omitted=profile_values_omitted,
            source_file_count=len(source_files),
            source_manifest_sha256=source_manifest_sha256,
            source_tree_sha256_before=source_tree_sha256_before,
            source_tree_sha256_after=source_tree_sha256_after,
            source_lifecycle=source_lifecycle,
        )
        audit = audit_run_evidence(
            staged_root,
            sensitive_values=needles,
            require_git_export_policy=True,
        )
        if not audit.passed:
            raise GitExportError(f"Staged export failed the independent evidence safety audit ({len(audit.violations)} violation(s))")
        try:
            target = new_contained_path(
                git_export_root,
                ("MSSQL", database, f"run_{run_id}"),
            )
            # A directory created below tempfile.mkdtemp can retain its
            # restrictive Windows ACL after rename, making an otherwise valid
            # export unreadable to the next process.  Create the unique partial
            # as a normal sibling so it inherits the destination ACL, then keep
            # the same fail-closed copy-and-rename publication boundary.
            partial_leaf = f".{target.name}.partial-{secrets.token_hex(8)}"
            partial_target = new_contained_path(
                git_export_root,
                ("MSSQL", database, partial_leaf),
            )
            partial_target.mkdir(exist_ok=False)
            try:
                shutil.copytree(staged_root, partial_target, dirs_exist_ok=True)
                partial_target.replace(target)
            finally:
                shutil.rmtree(partial_target, ignore_errors=True)
            ensure_contained_directory(
                git_export_root,
                ("MSSQL", database, f"run_{run_id}"),
                create=False,
            )
        except UnsafeDestinationError as exc:
            raise GitExportError(str(exc)) from exc
    return target
