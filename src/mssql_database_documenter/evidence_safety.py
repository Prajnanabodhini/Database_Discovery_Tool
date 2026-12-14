"""Fail-closed safety audit for value-bearing run evidence."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from typing import Iterable

from .inventory import safe_path_component
from .path_safety import is_reparse_point
from .profiling.sensitivity import SENSITIVE_CATEGORIES, classify_sensitivity
from .publication_contract import (
    PUBLICATION_CONTRACT_VERSION, PUBLICATION_CSV_COLUMNS, expected_export_paths,
    is_sample_payload, normalized_path, render_publication_readme,
    render_structure_summary,
)
from .redaction import redact_text


TEXT_EVIDENCE_SUFFIXES = frozenset({".csv", ".html", ".json", ".md", ".mmd", ".sha256", ".sql", ".txt"})
FORBIDDEN_NAMES = frozenset({".env", ".env.local", "credentials.json"})
FORBIDDEN_TRANSIENT_PARTS = frozenset({"__pycache__", ".pytest_cache", "cache", "logs", "temp", "tmp"})
MASKED_TOKEN = re.compile(r"^\[MASKED:[0-9a-f]{16}\]$")
PUBLICATION_MASKED_TOKEN = re.compile(r"^\[PUBMASK:[0-9a-f]{16}\]$")
VALID_GIT_PROFILE_POLICIES = frozenset({"mask_unknown_text", "aggregate_only"})
VALID_GIT_SAMPLE_POLICIES = frozenset({"exclude", "masked_only"})
VALID_SAMPLE_CATEGORIES = frozenset({*SENSITIVE_CATEGORIES, "Unknown", "Non-sensitive"})
NUMERIC_PROFILE_TYPES = frozenset({
    "bigint", "bit", "decimal", "float", "int", "money", "numeric",
    "real", "smallint", "smallmoney", "tinyint",
})
DATE_PROFILE_TYPES = frozenset({
    "date", "datetime", "datetime2", "datetimeoffset", "smalldatetime", "time",
})
BINARY_PROFILE_TYPES = frozenset({"binary", "image", "rowversion", "timestamp", "varbinary"})


@dataclass(frozen=True, slots=True)
class EvidenceSafetyAudit:
    files_scanned: int
    classified_columns: int
    sensitive_columns: int
    sensitive_values_checked: int
    checks: dict[str, bool]
    violations: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.violations and all(self.checks.values())

    def as_dict(self) -> dict[str, object]:
        return {
            "status": "PASS" if self.passed else "FAIL",
            "files_scanned": self.files_scanned,
            "classified_columns": self.classified_columns,
            "sensitive_columns": self.sensitive_columns,
            "sensitive_values_checked": self.sensitive_values_checked,
            "checks": self.checks,
            "violations": list(self.violations),
        }


def is_safely_masked(value: object, category: str) -> bool:
    """Return whether a persisted sensitive value uses the required safe token."""
    text = "" if value is None else str(value).strip()
    if not text:
        return True
    if category == "Credential":
        return text == "[REDACTED]"
    return text == "[REDACTED]" or bool(MASKED_TOKEN.fullmatch(text)) or bool(PUBLICATION_MASKED_TOKEN.fullmatch(text))


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _identity(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        str(row.get("schema_name") or "").casefold(),
        str(row.get("object_name") or "").casefold(),
        str(row.get("column_name") or "").casefold(),
    )


def audit_run_evidence(
    run_root: Path,
    *,
    sensitive_values: Iterable[str] = (),
    require_git_export_policy: bool = False,
) -> EvidenceSafetyAudit:
    """Inspect a run without trusting its generated checklist or manifest claims."""
    run_root = run_root.resolve()
    violations: list[str] = []
    files_scanned = 0
    needles = tuple(str(value) for value in sensitive_values if value and len(str(value)) >= 3)
    git_policy: dict[str, object] = {}
    actual_paths: set[str] = set()
    git_policy_path = run_root / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json"
    if git_policy_path.is_file():
        try:
            loaded_policy = json.loads(git_policy_path.read_text(encoding="utf-8-sig"))
            if isinstance(loaded_policy, dict):
                git_policy = loaded_policy
            else:
                violations.append("Git export policy record is not a JSON object")
        except (OSError, ValueError, TypeError):
            violations.append("Git export policy record is unreadable")
    elif require_git_export_policy:
        violations.append("Git export profile-value policy record is required")
    profile_policy = str(git_policy.get("profile_value_policy") or "")
    if git_policy and profile_policy not in VALID_GIT_PROFILE_POLICIES:
        violations.append("Git export profile-value policy is missing or invalid")
    sample_policy = str(git_policy.get("sample_policy") or "")
    if git_policy and sample_policy not in VALID_GIT_SAMPLE_POLICIES:
        violations.append("Git export sample policy is missing or invalid")
    if git_policy and git_policy.get("source_evidence_mutated") is not False:
        violations.append("Git export policy does not affirm source evidence mutated = false")
    if git_policy and str(git_policy.get("publication_contract_version") or "") != PUBLICATION_CONTRACT_VERSION:
        violations.append("Git export publication contract version is missing or unsupported")
    if git_policy and git_policy.get("human_review_required_before_public_sharing") is not True:
        violations.append("Git export does not require human review before public sharing")

    for path in run_root.rglob("*"):
        relative = path.relative_to(run_root)
        if is_reparse_point(path):
            violations.append(f"symbolic link is not allowed: {relative.as_posix()}")
            continue
        if any(part.casefold() in FORBIDDEN_TRANSIENT_PARTS for part in relative.parts):
            violations.append(f"transient/internal path is not allowed: {relative.as_posix()}")
        if not path.is_file():
            continue
        files_scanned += 1
        actual_paths.add(normalized_path(relative))
        if path.name.casefold() in FORBIDDEN_NAMES:
            violations.append(f"forbidden credential file: {relative.as_posix()}")
        if path.suffix.casefold() not in TEXT_EVIDENCE_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        if any(value.casefold() in text.casefold() for value in needles):
            violations.append(f"configured sensitive value found: {relative.as_posix()}")
        if redact_text(text, sensitive_values=needles) != text:
            violations.append(f"potential unredacted secret assignment found: {relative.as_posix()}")
        if git_policy and path.suffix.casefold() == ".csv":
            try:
                for row_number, row in enumerate(_read_csv(path), 2):
                    for column, value in row.items():
                        if str(value or "").startswith(("=", "+", "-", "@")):
                            violations.append(
                                f"spreadsheet formula-like value in {relative.as_posix()} row {row_number}, column {column}"
                            )
            except (OSError, csv.Error):
                violations.append(f"publication CSV is unreadable: {relative.as_posix()}")

    sensitivity_path = run_root / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv"
    sensitivity_rows = _read_csv(sensitivity_path)
    classifications = {
        _identity(row): str(row.get("sensitivity_category") or "Unknown")
        for row in sensitivity_rows
    }
    classification_evidence = {
        _identity(row): str(row.get("evidence") or row.get("sensitivity_evidence") or "")
        for row in sensitivity_rows
    }
    sensitive = {key: category for key, category in classifications.items() if category in SENSITIVE_CATEGORIES}
    checked = 0
    staged_profile_masks = 0
    profile_data_types = {
        _identity(row): str(row.get("data_type") or "").casefold()
        for row in _read_csv(run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
    }

    def effective_category(row: dict[str, str], values: Iterable[object] = ()) -> str:
        identity = _identity(row)
        catalogued = classifications.get(identity, "Unknown")
        evidence = classification_evidence.get(identity, "")
        if catalogued in SENSITIVE_CATEGORIES:
            return catalogued
        if catalogued == "Non-sensitive" and evidence.upper().startswith("OVERRIDE:"):
            return catalogued
        stored = str(row.get("sensitivity_category") or catalogued)
        if stored in SENSITIVE_CATEGORIES:
            return stored
        detected = classify_sensitivity(
            str(row.get("column_name") or ""), schema=str(row.get("schema_name") or ""),
            table=str(row.get("object_name") or ""), values=values,
        )
        return detected.category if detected.category in SENSITIVE_CATEGORIES else stored

    def check_rows(path: Path, fields: tuple[str, ...], label: str) -> None:
        nonlocal checked, staged_profile_masks
        rows = _read_csv(path)
        if rows and not classifications:
            violations.append(f"{label} exists without sensitivity classification")
            return
        for row_number, row in enumerate(rows, 2):
            category = effective_category(row, (row.get(field, "") for field in fields))
            identity = _identity(row)
            evidence = classification_evidence.get(identity) or str(row.get("sensitivity_evidence") or "")
            data_type = str(row.get("data_type") or profile_data_types.get(identity, "")).casefold()
            for field in fields:
                value = row.get(field, "")
                if value in (None, ""):
                    continue
                if profile_policy == "aggregate_only":
                    violations.append(f"profile value retained under aggregate_only in {label} row {row_number}, field {field}")
                    continue
                if category in SENSITIVE_CATEGORIES:
                    checked += 1
                    if not is_safely_masked(value, category):
                        violations.append(f"unmasked {category} value in {label} row {row_number}, field {field}")
                    elif profile_policy:
                        staged_profile_masks += 1
                    continue
                if profile_policy != "mask_unknown_text":
                    continue
                text = str(value).strip()
                if text == "[REDACTED]" or text == "[BINARY_REDACTED]" or MASKED_TOKEN.fullmatch(text):
                    staged_profile_masks += 1
                elif data_type in BINARY_PROFILE_TYPES:
                    violations.append(f"unredacted binary profile value in {label} row {row_number}, field {field}")
                elif category == "Non-sensitive" and evidence.upper().startswith("OVERRIDE:"):
                    continue
                elif data_type in NUMERIC_PROFILE_TYPES or data_type in DATE_PROFILE_TYPES:
                    continue
                else:
                    violations.append(f"unmasked unknown text profile value in {label} row {row_number}, field {field}")

    def verify_git_policy_record() -> None:
        if not git_policy:
            return
        manifest_path = run_root / "00_Run_Metadata" / "manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, TypeError):
            violations.append("Git export manifest is unreadable during policy verification")
            return
        if manifest.get("git_export") != git_policy:
            violations.append("Git export manifest policy does not match the independent policy record")
        try:
            recorded_masked = int(git_policy.get("profile_values_masked", -1))
            recorded_omitted = int(git_policy.get("profile_values_omitted", -1))
        except (TypeError, ValueError):
            violations.append("Git export profile-value counters are invalid")
            return
        if recorded_masked < 0 or recorded_omitted < 0:
            violations.append("Git export profile-value counters are invalid")
        if profile_policy == "mask_unknown_text" and recorded_masked != staged_profile_masks:
            violations.append("Git export masked profile-value count does not match staged evidence")
        if profile_policy == "aggregate_only" and (
            recorded_masked != 0 or git_policy.get("profile_value_fields_withheld") is not True
            or not git_policy.get("withheld_profile_fields")
        ):
            violations.append("Git export aggregate-only policy marker or masked counter is inaccurate")

        sample_counts = git_policy.get("sample_transformation_counts")
        required_sample_counts = {
            "files", "cells_seen", "blank_cells_preserved", "nonempty_cells_transformed",
            "cells_pseudonymized", "credential_cells_redacted", "binary_cells_redacted",
            "missing_or_invalid_classification_cells", "unexpected_column_cells",
            "already_masked_cells_rewrapped",
        }
        if not isinstance(sample_counts, dict) or set(sample_counts) != required_sample_counts or any(
            not isinstance(sample_counts.get(name), int) or int(sample_counts[name]) < 0
            for name in required_sample_counts
        ):
            violations.append("Git export sample transformation counters are invalid")
        elif (
            int(sample_counts["cells_seen"])
            != int(sample_counts["blank_cells_preserved"]) + int(sample_counts["nonempty_cells_transformed"])
            or int(sample_counts["nonempty_cells_transformed"])
            != int(sample_counts["cells_pseudonymized"]) + int(sample_counts["credential_cells_redacted"]) + int(sample_counts["binary_cells_redacted"])
        ):
            violations.append("Git export sample transformation counters do not reconcile")
        if sample_policy == "exclude" and isinstance(sample_counts, dict) and any(sample_counts.values()):
            violations.append("Exclude sample policy reports transformed sample cells")
        if sample_policy == "masked_only" and (
            git_policy.get("sample_publication_strategy") != "EPHEMERAL_EXPORT_SCOPED_HMAC_SHA256"
            or git_policy.get("sample_pseudonymization_secret_persisted") is not False
            or git_policy.get("sample_cross_run_linkage_promised") is not False
            or git_policy.get("sample_existing_mask_tokens_trusted_as_provenance") is not False
        ):
            violations.append("Masked-only sample publication strategy markers are invalid")

        expected_paths = expected_export_paths(git_policy)
        unexpected = sorted(actual_paths - expected_paths)
        missing = sorted(expected_paths - actual_paths)
        for path in unexpected:
            violations.append(f"unexpected publication artifact: {path}")
        for path in missing:
            violations.append(f"required publication artifact is missing: {path}")

        published = git_policy.get("published_source_artifacts")
        omissions = git_policy.get("omitted_artifacts")
        field_omissions = git_policy.get("omitted_fields")
        if not isinstance(published, list) or not all(isinstance(item, str) for item in published):
            violations.append("Published source-artifact inventory is invalid")
            published = []
        if not isinstance(omissions, list) or not all(
            isinstance(item, dict) and isinstance(item.get("path"), str)
            and isinstance(item.get("reason"), str) for item in omissions
        ):
            violations.append("Omitted source-artifact inventory is invalid")
            omissions = []
        if not isinstance(field_omissions, list) or not all(
            isinstance(item, dict) and isinstance(item.get("path"), str)
            and isinstance(item.get("field"), str) and isinstance(item.get("reason"), str)
            for item in field_omissions
        ):
            violations.append("Omitted field inventory is invalid")
        try:
            source_count = int(git_policy.get("source_file_count", -1))
            published_count = int(git_policy.get("source_artifacts_published", -1))
            omitted_count = int(git_policy.get("source_artifacts_omitted", -1))
        except (TypeError, ValueError):
            source_count = published_count = omitted_count = -1
        if (
            published_count != len(published) or omitted_count != len(omissions)
            or source_count != published_count + omitted_count
        ):
            violations.append("Publication source inventory counts do not reconcile")
        try:
            published_file_count = int(git_policy.get("published_file_count", -1))
            regenerated_count = int(git_policy.get("regenerated_artifact_count", -1))
        except (TypeError, ValueError):
            published_file_count = regenerated_count = -1
        regenerated = git_policy.get("regenerated_artifacts")
        if (
            published_file_count != len(actual_paths)
            or not isinstance(regenerated, list)
            or regenerated_count != len(regenerated)
        ):
            violations.append("Publication generated/file counts do not reconcile")
        before_hash = str(git_policy.get("source_tree_sha256_before") or "")
        after_hash = str(git_policy.get("source_tree_sha256_after") or "")
        if not re.fullmatch(r"[0-9a-f]{64}", before_hash) or before_hash != after_hash:
            violations.append("Source-tree hash preservation evidence is invalid")

        for relative in published:
            key = normalized_path(relative)
            relative_path = Path(relative)
            if is_sample_payload(relative_path):
                if str(git_policy.get("sample_policy") or "") != "masked_only":
                    violations.append(f"sample payload published outside masked_only policy: {relative}")
                continue
            allowed_columns = PUBLICATION_CSV_COLUMNS.get(key)
            if allowed_columns is None:
                violations.append(f"published source artifact has no positive representation contract: {relative}")
                continue
            path = run_root / relative
            if path.is_file():
                with path.open("r", encoding="utf-8-sig", newline="") as handle:
                    fields = tuple(csv.DictReader(handle).fieldnames or ())
                if not fields or any(field not in allowed_columns for field in fields):
                    violations.append(f"publication CSV schema is outside contract: {relative}")

        manifest_files = manifest.get("files")
        if not isinstance(manifest_files, list) or {
            str(item).casefold() for item in manifest_files if isinstance(item, str)
        } != actual_paths:
            violations.append("Git export manifest file inventory does not match staged files")
        checksum_path = run_root / "00_Run_Metadata" / "checksums.sha256"
        checksum_records: dict[str, tuple[str, str]] = {}
        try:
            for line in checksum_path.read_text(encoding="utf-8").splitlines():
                digest, relative = line.split("  ", 1)
                checksum_records[relative.casefold()] = (digest, relative)
        except (OSError, ValueError):
            violations.append("Git export checksum inventory is unreadable")
        expected_checksum_paths = actual_paths - {"00_run_metadata/checksums.sha256"}
        if set(checksum_records) != expected_checksum_paths:
            violations.append("Git export checksum inventory does not match staged files")
        for relative_key, (digest, relative) in checksum_records.items():
            path = run_root / Path(relative)
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                violations.append(f"Git export checksum mismatch: {relative_key}")

        readme_path = run_root / "99_Git_Handoff" / "PUBLICATION_README.md"
        summary_path = run_root / "99_Git_Handoff" / "STRUCTURE_SUMMARY.md"
        if not readme_path.is_file() or readme_path.read_text(encoding="utf-8") != render_publication_readme(git_policy):
            violations.append("Publication README provenance/content is invalid")
        if not summary_path.is_file() or summary_path.read_text(encoding="utf-8") != render_structure_summary(run_root):
            violations.append("Publication structural summary provenance/content is invalid")

        payloads = [path for path in run_root.rglob("*.csv") if is_sample_payload(path.relative_to(run_root))]
        if sample_policy == "exclude" and payloads:
            violations.append("Sample payload retained under exclude policy")

    check_rows(run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv", ("minimum_value", "maximum_value"), "COLUMN_PROFILE.csv")
    check_rows(run_root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv", ("value",), "LOW_CARDINALITY_VALUES.csv")
    verify_git_policy_record()

    masking_rows = _read_csv(run_root / "14_Samples" / "MASKING_REPORT.csv")
    sample_groups: dict[tuple[str, str], dict[str, str]] = {}
    publication_sample_rules: dict[tuple[str, str], dict[str, str]] = {}
    for catalogue_path in (
        run_root / "05_Columns" / "COLUMN_CATALOGUE.csv",
        run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
    ):
        for row in _read_csv(catalogue_path):
            filename = f"{safe_path_component(str(row.get('schema_name') or ''))}__{safe_path_component(str(row.get('object_name') or ''))}.csv".casefold()
            key = (filename, str(row.get("column_name") or "").casefold())
            publication_sample_rules.setdefault(key, {})["data_type"] = str(row.get("data_type") or "").casefold()
    for row in masking_rows:
        category = str(row.get("category") or "Unknown")
        filename = f"{safe_path_component(str(row.get('schema_name') or ''))}__{safe_path_component(str(row.get('object_name') or ''))}.csv".casefold()
        publication_sample_rules.setdefault(
            (filename, str(row.get("column_name") or "").casefold()), {},
        )["category"] = category
        if category not in SENSITIVE_CATEGORIES:
            continue
        group = (str(row.get("schema_name") or ""), str(row.get("object_name") or ""))
        sample_groups.setdefault(group, {})[str(row.get("column_name") or "")] = category

    if git_policy and sample_policy == "masked_only":
        payloads = [
            path for path in run_root.rglob("*.csv")
            if is_sample_payload(path.relative_to(run_root))
        ]
        observed = {
            "files": len(payloads), "cells_seen": 0, "blank_cells_preserved": 0,
            "nonempty_cells_transformed": 0, "cells_pseudonymized": 0,
            "credential_cells_redacted": 0, "binary_cells_redacted": 0,
            "missing_or_invalid_classification_cells": 0,
            "unexpected_column_cells": 0,
        }
        sanitized_paths = git_policy.get("sample_payloads_sanitized")
        if not isinstance(sanitized_paths, list) or {
            str(path).casefold() for path in sanitized_paths if isinstance(path, str)
        } != {path.relative_to(run_root).as_posix().casefold() for path in payloads}:
            violations.append("Masked-only sample payload inventory does not match staged files")
        for sample_path in payloads:
            try:
                with sample_path.open("r", encoding="utf-8-sig", newline="") as handle:
                    reader = csv.DictReader(handle, strict=True)
                    fieldnames = tuple(reader.fieldnames or ())
                    if (
                        not fieldnames or any(not field for field in fieldnames)
                        or len({field.casefold() for field in fieldnames}) != len(fieldnames)
                    ):
                        violations.append(f"masked-only sample has invalid or duplicate headers: {sample_path.name}")
                        continue
                    rows = list(reader)
            except (OSError, csv.Error, UnicodeError):
                violations.append(f"masked-only sample is malformed: {sample_path.name}")
                continue
            for row_number, row in enumerate(rows, 2):
                if None in row or any(row.get(field) is None for field in fieldnames):
                    violations.append(f"masked-only sample row width mismatch: {sample_path.name} row {row_number}")
                    continue
                for column in fieldnames:
                    value = row.get(column, "")
                    observed["cells_seen"] += 1
                    if value in (None, ""):
                        observed["blank_cells_preserved"] += 1
                        continue
                    observed["nonempty_cells_transformed"] += 1
                    rule = publication_sample_rules.get((sample_path.name.casefold(), column.casefold()))
                    if rule is None:
                        rule = {}
                        observed["unexpected_column_cells"] += 1
                    category = str(rule.get("category") or "")
                    data_type = str(rule.get("data_type") or "").casefold()
                    if category not in VALID_SAMPLE_CATEGORIES:
                        observed["missing_or_invalid_classification_cells"] += 1
                    if category == "Credential":
                        observed["credential_cells_redacted"] += 1
                        if value != "[REDACTED]":
                            violations.append(f"credential sample is not redacted: {sample_path.name} row {row_number}, column {column}")
                    elif data_type in BINARY_PROFILE_TYPES:
                        observed["binary_cells_redacted"] += 1
                        if value != "[BINARY_REDACTED]":
                            violations.append(f"binary sample is not redacted: {sample_path.name} row {row_number}, column {column}")
                    else:
                        observed["cells_pseudonymized"] += 1
                        if not PUBLICATION_MASKED_TOKEN.fullmatch(str(value)):
                            violations.append(f"sample cell lacks export-scoped pseudonym: {sample_path.name} row {row_number}, column {column}")
        recorded = git_policy.get("sample_transformation_counts")
        if not isinstance(recorded, dict) or any(
            not isinstance(recorded.get(name), int) or recorded.get(name) != count
            for name, count in observed.items()
        ):
            violations.append("Masked-only sample transformation counts do not match staged evidence")
        elif (
            int(recorded.get("already_masked_cells_rewrapped", -1)) < 0
            or int(recorded.get("already_masked_cells_rewrapped", 0)) > observed["cells_pseudonymized"]
        ):
            violations.append("Masked-only already-masked provenance counter is invalid")
        if git_policy.get("masked_only_contract_approved") is not True:
            violations.append("Masked-only publication contract is not marked approved")
    for (schema, obj), columns in sample_groups.items():
        sample_path = run_root / "14_Samples" / f"{safe_path_component(schema)}__{safe_path_component(obj)}.csv"
        for row_number, row in enumerate(_read_csv(sample_path), 2):
            for column, category in columns.items():
                value = row.get(column, "")
                if value in (None, ""):
                    continue
                checked += 1
                if not is_safely_masked(value, category):
                    violations.append(f"unmasked {category} sample in {sample_path.name} row {row_number}, column {column}")

    samples_root = run_root / "14_Samples"
    control_names = {"masking_report.csv", "sample_index.csv"}
    for sample_path in samples_root.glob("*.csv") if samples_root.is_dir() else ():
        if sample_path.name.casefold() in control_names:
            continue
        for row_number, row in enumerate(_read_csv(sample_path), 2):
            for column, value in row.items():
                if value in (None, ""):
                    continue
                category = next((
                    stored for (schema, obj), mapping in sample_groups.items()
                    for name, stored in mapping.items()
                    if sample_path.name.casefold() == f"{safe_path_component(schema)}__{safe_path_component(obj)}.csv".casefold()
                    and name.casefold() == column.casefold()
                ), "Unknown")
                detected = classify_sensitivity(column, values=(value,))
                if category not in SENSITIVE_CATEGORIES and detected.category in SENSITIVE_CATEGORIES:
                    category = detected.category
                if category in SENSITIVE_CATEGORIES:
                    checked += 1
                    if not is_safely_masked(value, category):
                        violations.append(f"unmasked {category} sample in {sample_path.name} row {row_number}, column {column}")

    unique_violations = tuple(dict.fromkeys(violations))
    checks = {
        "forbidden_files_absent": not any("forbidden credential file" in item for item in unique_violations),
        "transient_paths_absent": not any("transient/internal" in item or "symbolic link" in item for item in unique_violations),
        "configured_secrets_absent": not any("configured sensitive value" in item for item in unique_violations),
        "secret_assignments_redacted": not any("secret assignment" in item for item in unique_violations),
        "profile_values_masked": not any(
            "COLUMN_PROFILE" in item or "LOW_CARDINALITY" in item or "profile value" in item
            for item in unique_violations
        ),
        "git_profile_policy_valid": not any("profile-value policy" in item for item in unique_violations),
        "git_profile_policy_record_accurate": not any(
            "manifest policy" in item or "profile-value count" in item
            or "aggregate-only policy marker" in item or "source evidence mutated" in item
            for item in unique_violations
        ),
        "sample_values_masked": not any(
            marker in item for item in unique_violations for marker in (
                " sample in ", "sample cell", "credential sample", "binary sample",
                "masked-only sample", "Masked-only sample",
            )
        ),
        "git_sample_policy_valid": not any(
            "sample policy" in item or "sample transformation" in item
            or "sample publication strategy" in item
            or "Masked-only publication contract" in item
            for item in unique_violations
        ),
        "publication_representation_contract_valid": not any(
            marker in item for item in unique_violations for marker in (
                "publication artifact", "positive representation contract",
                "publication CSV schema", "Publication README", "structural summary",
            )
        ),
        "publication_inventory_and_checksums_valid": not any(
            marker in item for item in unique_violations for marker in (
                "inventory", "checksum", "source inventory counts",
            )
        ),
        "publication_source_preservation_valid": not any(
            "Source-tree hash" in item for item in unique_violations
        ),
    }
    return EvidenceSafetyAudit(
        files_scanned=files_scanned,
        classified_columns=len(classifications),
        sensitive_columns=len(sensitive),
        sensitive_values_checked=checked,
        checks=checks,
        violations=unique_violations,
    )
