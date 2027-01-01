"""Explicit, policy-controlled Git-export creation for an existing real run."""

from __future__ import annotations

import csv
from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import json
import math
from pathlib import Path
import re
import secrets
import shutil
import stat
from typing import Callable, Iterable, Mapping

from .artifact_access import ArtifactAccessError, ArtifactTree, contained_parts, reject_json_constant, unique_json_object
from .run_admission import FrozenTree, private_workspace, publish_directory, snapshot_tree, verify_run_inventory
from .evidence_safety import audit_run_evidence
from .inventory import safe_path_component
from .path_safety import (
    UnsafeDestinationError,
    is_reparse_point,
    new_contained_path,
)
from .profiling.extrema import TEXT_TYPES
from .profiling.sensitivity import SENSITIVE_CATEGORIES, classify_sensitivity, mask_value
from .csv_contract import CSV_REPRESENTATION, CsvContractError, needs_encoding, read_records, read_table, write_table
from .publication_review import (
    PROFILE_VALUE_FIELDS, REVIEW_VERSION, PublicationReview, PublicationReviewError,
    exact_identity, has_exact_text_proof, load_publication_review,
)
from .publication_contract import (
    is_publication_derivative,
    PUBLICATION_CONTRACT_VERSION, PUBLICATION_CSV_COLUMNS, is_sample_payload,
    normalized_path, project_csv, publication_classification_marker, render_publication_readme,
    render_structure_summary, TYPED_PROFILE_VALUE_CONTRACT_VERSION,
    TYPED_PROFILE_PROVENANCE_VERSION, TYPED_PROFILE_VALUE_SPECS,
)
from .redaction import redact_text


class GitExportError(ValueError):
    pass


SOURCE_TEXT_SUFFIXES = frozenset({".csv", ".html", ".json", ".md", ".mmd", ".sha256", ".sql", ".txt"})
FORBIDDEN_TRANSIENT_PARTS = frozenset({"__pycache__", ".pytest_cache", "cache", "logs", "temp", "tmp"})
VALID_SAMPLE_POLICIES = frozenset({"exclude", "masked_only"})
VALID_PROFILE_VALUE_POLICIES = frozenset({"mask_unknown_text", "aggregate_only"})
BINARY_PROFILE_TYPES = frozenset({"binary", "image", "rowversion", "timestamp", "varbinary"})
VALID_SAMPLE_CATEGORIES = frozenset({*SENSITIVE_CATEGORIES, "Unknown", "Non-sensitive"})
MASK_TOKEN_LIKE = re.compile(r"^\[(?:MASKED|PUBMASK):[0-9a-f]{16}\]$|^\[(?:REDACTED|BINARY_REDACTED)\]$")
EMPTY_MODE_PLACEHOLDER_FIELDS = ("status", "explanation")


def _reject_existing_destination_reparse(root: Path) -> None:
    tree = ArtifactTree(root)
    try:
        tree.metadata()
    except FileNotFoundError:
        return
    pending = [""]
    while pending:
        relative = pending.pop()
        for name in tree.names(relative):
            child = f"{relative}/{name}" if relative else name
            if stat.S_ISDIR(tree.metadata(child).st_mode):
                pending.append(child)


def _is_empty_mode_placeholder(path: Path) -> bool:
    """Recognize only the exact header-only placeholder emitted for skipped stages."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            fields, rows = read_records(handle)
            return fields == EMPTY_MODE_PLACEHOLDER_FIELDS and next(rows, None) is None
    except (CsvContractError, OSError, csv.Error, UnicodeError):
        return False


def _sample_publication_rules(run_root: Path) -> dict[tuple[str, str], dict[str, str]]:
    rules: dict[tuple[str, str], dict[str, str]] = {}
    identities: dict[tuple[str, str], tuple[str, str, str]] = {}
    for catalogue, field in (
        (run_root / "05_Columns" / "COLUMN_CATALOGUE.csv", "data_type"),
        (run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv", "data_type"),
        (run_root / "14_Samples" / "MASKING_REPORT.csv", "category"),
    ):
        if not catalogue.is_file():
            continue
        _, rows = _strict_csv_rows(catalogue)
        for row in rows:
            schema, obj, column = (row.get(name, "") for name in ("schema_name", "object_name", "column_name"))
            if not all((schema, obj, column)):
                raise GitExportError("Sample publication identity is incomplete")
            filename = f"{safe_path_component(schema)}__{safe_path_component(obj)}.csv"
            key = (filename.casefold(), column.casefold())
            identity = (schema, obj, column)
            if identities.setdefault(key, identity) != identity:
                raise GitExportError("Sample publication identity is ambiguous")
            record = rules.setdefault(key, {})
            value = row.get(field, "")
            value = value.casefold() if field == "data_type" else value
            if record.setdefault(field, value) != value:
                raise GitExportError("Sample publication rules conflict")
    return rules


def _profile_identity(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        str(row.get("schema_name") or "").casefold(),
        str(row.get("object_name") or "").casefold(),
        str(row.get("column_name") or "").casefold(),
    )


def _strict_csv_rows(path: Path) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    try:
        fields, rows = read_table(path)
        if not fields:
            raise ValueError("Source CSV is missing its header")
        return fields, rows
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        raise GitExportError(f"Source CSV is unreadable or malformed: {path.name}") from exc


def _unique_identity_rows(path: Path) -> dict[tuple[str, str, str], dict[str, str]]:
    if not path.is_file():
        return {}
    fields, rows = _strict_csv_rows(path)
    if not rows:
        return {}
    if not {"schema_name", "object_name", "column_name"}.issubset(fields):
        raise GitExportError(f"Contracted publication CSV is invalid: {path.name}")
    result: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in rows:
        identity = _profile_identity(row)
        if not all(identity) or identity in result:
            raise GitExportError(f"Source profile identity is missing or ambiguous: {path.name}")
        result[identity] = row
    return result


def _distribution_rows(path: Path) -> list[tuple[tuple[str, str, str], dict[str, str]]]:
    """Load distribution rows without treating repeated column identities as ambiguous.

    LOW_CARDINALITY_VALUES intentionally contains one row per observed value, so a
    column identity can occur many times.  The identity still has to be complete and
    every row is validated against the unique profile evidence by the caller.
    """
    if not path.is_file():
        return []
    fields, rows = _strict_csv_rows(path)
    if not rows:
        return []
    if not {"schema_name", "object_name", "column_name"}.issubset(fields):
        raise GitExportError(f"Contracted publication CSV is invalid: {path.name}")
    result: list[tuple[tuple[str, str, str], dict[str, str]]] = []
    for row in rows:
        identity = _profile_identity(row)
        if not all(identity):
            raise GitExportError(f"Source profile identity is missing or ambiguous: {path.name}")
        result.append((identity, row))
    return result


def _profile_publication_evidence(run_root: Path) -> dict[tuple[str, str, str], dict[str, object]]:
    profile_path = run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
    profiles = _unique_identity_rows(profile_path)
    if not profiles:
        return {}
    columns = _unique_identity_rows(run_root / "05_Columns" / "COLUMN_CATALOGUE.csv")
    classifications = _unique_identity_rows(
        run_root / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv"
    )
    if not columns or not classifications:
        raise GitExportError("Profile publication requires authoritative column and classification catalogues")
    evidence: dict[tuple[str, str, str], dict[str, object]] = {}
    for identity, profile in profiles.items():
        column = columns.get(identity)
        classification = classifications.get(identity)
        if column is None or classification is None:
            raise GitExportError("Profile identity is absent from an authoritative source catalogue")
        if exact_identity(column) != exact_identity(profile) or exact_identity(classification) != exact_identity(profile):
            raise GitExportError("Profile identity spelling conflicts with authoritative evidence")
        declared = str(column.get("data_type") or "").strip().casefold()
        profile_declared = str(profile.get("data_type") or "").strip().casefold()
        base_type = str(column.get("system_data_type") or declared).strip().casefold()
        profile_base = str(profile.get("extrema_base_type") or "").strip().casefold()
        category = str(classification.get("sensitivity_category") or "")
        if (
            not declared or profile_declared != declared
            or str(classification.get("data_type") or declared).strip().casefold() != declared
            or str(profile.get("sensitivity_category") or category) != category
        ):
            raise GitExportError("Profile type or classification identity conflicts with authoritative evidence")
        spec = TYPED_PROFILE_VALUE_SPECS.get(base_type)
        typed_provenance_valid = bool(spec) and (
            str(profile.get("profile_status") or "") == "PROFILED"
            and str(column.get("system_data_type") or "").strip().casefold() == base_type
            and str(classification.get("data_type") or "").strip().casefold() == declared
            and str(profile.get("extrema_semantics") or "")
            == str(spec.get("semantics", "NATIVE_SQL_ORDER"))
            and str(profile.get("extrema_semantics_version") or "")
            == TYPED_PROFILE_PROVENANCE_VERSION
            and profile_base == base_type
            and str(profile.get("extrema_serialization") or "") == str(spec["serialization"])
            and str(profile.get("extrema_status") or "")
            in {"AVAILABLE", "NO_NON_NULL_VALUES"}
        )
        try:
            precision = int(column.get("precision") or 0)
            scale = int(column.get("scale") or 0)
        except (TypeError, ValueError):
            precision = scale = -1
        evidence[identity] = {
            "declared_type": declared,
            "identity": exact_identity(profile),
            "base_type": base_type,
            "precision": precision,
            "scale": scale,
            "category": category,
            "reviewed_override_valid": (
                category == "Non-sensitive"
                and str(classification.get("evidence") or "").upper().startswith("OVERRIDE:")
                and str(classification.get("masking_action") or "") == "PRESERVE"
                and str(classification.get("confidence") or "") == "HIGH"
            ),
            "extrema_status": str(profile.get("extrema_status") or ""),
            "typed_provenance_valid": typed_provenance_valid,
        }
    low_rows = _distribution_rows(
        run_root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv"
    )
    for identity, row in low_rows:
        proof = evidence.get(identity)
        if (
            proof is None or exact_identity(row) != proof["identity"]
            or str(row.get("sensitivity_category") or proof["category"]) != proof["category"]
        ):
            raise GitExportError("Distribution identity or classification conflicts with profile evidence")
    return evidence


_CANONICAL_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_CANONICAL_DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?")


def _fraction_digits(text: str) -> int:
    return len(text.rsplit(".", 1)[1]) if "." in text else 0


def _typed_value_is_admissible(
    value: str, proof: Mapping[str, object], row: Mapping[str, str], field: str,
) -> bool:
    if not proof.get("typed_provenance_valid"):
        return False
    if proof.get("extrema_status") != "AVAILABLE":
        return False
    marker = "value_truncated" if field == "value" else "extrema_truncated"
    if row.get(marker, "").casefold() != "false":
        return False
    text = value
    base_type = str(proof.get("base_type") or "")
    spec = TYPED_PROFILE_VALUE_SPECS.get(base_type)
    if spec is None or not text:
        return False
    family = str(spec["family"])
    if family != "text" and len(text) > 128:
        return False
    try:
        if family == "bit":
            return text in {"0", "1"}
        if family == "integer":
            return bool(_CANONICAL_INTEGER.fullmatch(text)) and int(spec["minimum"]) <= int(text) <= int(spec["maximum"])
        if family in {"decimal", "money"}:
            if not _CANONICAL_DECIMAL.fullmatch(text):
                return False
            number = Decimal(text)
            if not number.is_finite():
                return False
            scale = int(spec.get("scale", proof.get("scale", -1)))
            precision = int(proof.get("precision", 0))
            integer_text = text.lstrip("-").split(".", 1)[0]
            integer_digits = 0 if integer_text == "0" else len(integer_text)
            if scale < 0 or _fraction_digits(text) > scale:
                return False
            if family == "decimal" and (precision < 1 or precision > 38 or integer_digits > precision - scale):
                return False
            if family == "money" and not (Decimal(str(spec["minimum"])) <= number <= Decimal(str(spec["maximum"]))):
                return False
            return True
        if family in {"float", "real"}:
            number = float(text)
            if not math.isfinite(number) or repr(number) != text:
                return False
            return abs(number) <= (3.4028235e38 if family == "real" else 1.7976931348623157e308)
        if family == "text":
            return has_exact_text_proof(text, row, field)
        if family == "date":
            return date.fromisoformat(text).isoformat() == text
        if family == "time":
            if not re.fullmatch(r"[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?", text):
                return False
            return time.fromisoformat(text).tzinfo is None and _fraction_digits(text) <= min(6, int(proof.get("scale", 0)))
        if family in {"datetime", "datetime2", "smalldatetime", "datetimeoffset"}:
            if "T" not in text:
                return False
            parsed = datetime.fromisoformat(text)
            if family == "datetimeoffset":
                offset = parsed.utcoffset()
                temporal = text.rsplit("+", 1)[0]
                if temporal == text:
                    temporal = text.rsplit("-", 1)[0]
                return (
                    offset is not None
                    and abs(offset) <= timedelta(hours=14)
                    and _fraction_digits(temporal) <= min(6, int(proof.get("scale", 0)))
                    and parsed.isoformat() == text
                )
            if parsed.tzinfo is not None:
                return False
            if family == "datetime" and parsed.date() < date(1753, 1, 1):
                return False
            if family == "smalldatetime" and not (date(1900, 1, 1) <= parsed.date() <= date(2079, 6, 6)):
                return False
            if family == "smalldatetime" and (parsed.second or parsed.microsecond):
                return False
            if family in {"datetime2"} and _fraction_digits(text) > min(6, int(proof.get("scale", 0))):
                return False
            return parsed.isoformat() == text
    except (ValueError, OverflowError, InvalidOperation):
        return False
    return False


def _sanitize_profile_values(
    staged_root: Path,
    *,
    policy: str,
    salt: str,
    evidence: dict[tuple[str, str, str], dict[str, object]],
    review: PublicationReview | None = None,
) -> tuple[int, int, dict[str, dict[str, int]]]:
    """Apply the stricter publication policy to staged profile CSVs only."""
    masked = 0
    omitted = 0
    per_artifact: dict[str, dict[str, int]] = {}
    profile_root = staged_root / "13_Data_Profiling"
    for filename, value_fields in PROFILE_VALUE_FIELDS.items():
        path = profile_root / filename.upper()
        if not path.is_file():
            path = next(
                (candidate for candidate in profile_root.glob("*.csv") if candidate.name.casefold() == filename),
                path,
            )
        if not path.is_file():
            continue
        file_masked = 0
        file_omitted = 0
        file_retained = 0
        fieldnames, rows = _strict_csv_rows(path)
        for row in rows:
            identity = _profile_identity(row)
            proof = evidence.get(identity, {})
            category = str(proof.get("category") or "Unknown")
            data_type = str(proof.get("base_type") or "").casefold()
            for field in value_fields:
                value = row.get(field, "")
                if value in (None, ""):
                    continue
                if policy == "aggregate_only":
                    row[field] = ""
                    omitted += 1
                    file_omitted += 1
                    continue
                reviewed_non_sensitive = bool(proof.get("reviewed_override_valid"))
                detected = classify_sensitivity(
                    str(row.get("column_name") or ""),
                    schema=str(row.get("schema_name") or ""),
                    table=str(row.get("object_name") or ""),
                    values=(value,) if not reviewed_non_sensitive or data_type in TEXT_TYPES else (),
                )
                if category not in SENSITIVE_CATEGORIES and detected.category in SENSITIVE_CATEGORIES:
                    category = detected.category
                if category == "Credential":
                    row[field] = "[REDACTED]"
                    masked += 1
                    file_masked += 1
                elif category in SENSITIVE_CATEGORIES:
                    row[field] = str(mask_value(value, category=category, salt=salt))
                    masked += 1
                    file_masked += 1
                elif data_type in BINARY_PROFILE_TYPES:
                    row[field] = "[BINARY_REDACTED]"
                    masked += 1
                    file_masked += 1
                elif (
                    reviewed_non_sensitive and review is not None and review.allows(row, field)
                    and not MASK_TOKEN_LIKE.fullmatch(value)
                    and not needs_encoding(value)
                    and _typed_value_is_admissible(value, proof, row, field)
                ):
                    file_retained += 1
                else:
                    row[field] = str(mask_value(value, category="Potentially Sensitive", salt=salt))
                    masked += 1
                    file_masked += 1
        write_table(path, fieldnames, rows)
        per_artifact[path.relative_to(staged_root).as_posix()] = {
            "profile_values_masked": file_masked,
            "profile_values_omitted": file_omitted,
            "profile_values_retained": file_retained,
        }
    return masked, omitted, per_artifact


def _publication_pseudonym(value: object, *, key: bytes) -> str:
    digest = hmac.new(key, str(value).encode("utf-8", errors="replace"), hashlib.sha256).hexdigest()[:16]
    return f"[PUBMASK:{digest}]"


def _sanitize_sample(
    path: Path, *, key: bytes,
    rules: dict[tuple[str, str], dict[str, str]],
) -> dict[str, int]:
    """Transform every nonempty sample cell under the publication-only contract."""
    fieldnames, rows = _strict_csv_rows(path)
    stats = {
        "files": 1, "cells_seen": 0, "blank_cells_preserved": 0,
        "nonempty_cells_transformed": 0, "cells_pseudonymized": 0,
        "credential_cells_redacted": 0, "binary_cells_redacted": 0,
        "missing_or_invalid_classification_cells": 0,
        "unexpected_column_cells": 0, "already_masked_cells_rewrapped": 0,
    }
    transformed = []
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
        transformed.append(sanitized)
    write_table(path, fieldnames, transformed)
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
        fieldnames, rows = _strict_csv_rows(path)
        if field not in fieldnames:
            continue
        for row in rows:
            evidence = str(row.get(field) or "")
            row[field] = publication_classification_marker(evidence)
        write_table(path, fieldnames, rows)


def _tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(path for path in root.rglob("*") if path.is_file()):
        relative = path.relative_to(root).as_posix().encode("utf-8")
        digest.update(len(relative).to_bytes(8, "big"))
        digest.update(relative)
        payload_hash = hashlib.sha256(path.read_bytes()).digest()
        digest.update(payload_hash)
    return digest.hexdigest()


def _validated_source_inventory(
    run_root: Path, manifest: Mapping[str, object],
    source_files: list[tuple[Path, Path]],
) -> tuple[str, int, int]:
    """Verify source manifest and checksum coverage before any staging write."""
    manifest_files = manifest.get("files")
    if not isinstance(manifest_files, list) or not all(isinstance(item, str) for item in manifest_files):
        raise GitExportError("Source manifest file inventory is missing or invalid")

    def validate_name(value: str) -> str:
        if not value or "\\" in value:
            raise GitExportError("Source manifest contains an invalid path")
        path = Path(value)
        if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
            raise GitExportError("Source manifest contains an escaping or invalid path")
        return path.as_posix()

    declared = [validate_name(item) for item in manifest_files]
    declared_keys = [item.casefold() for item in declared]
    if len(set(declared_keys)) != len(declared_keys):
        raise GitExportError("Source manifest contains duplicate normalized paths")
    actual = [relative.as_posix() for _, relative in source_files]
    actual_keys = [item.casefold() for item in actual]
    if len(set(actual_keys)) != len(actual_keys):
        raise GitExportError("Source run contains duplicate normalized paths")
    if set(declared_keys) != set(actual_keys):
        raise GitExportError("Source manifest inventory does not match actual files")

    checksum_path = run_root / "00_Run_Metadata" / "checksums.sha256"
    if not checksum_path.is_file():
        raise GitExportError("Source checksum inventory is missing")
    records: dict[str, tuple[str, str]] = {}
    try:
        lines = checksum_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise GitExportError("Source checksum inventory is unreadable") from exc
    for line in lines:
        match = re.fullmatch(r"([0-9a-fA-F]{64})  ([^\r\n]+)", line)
        if match is None:
            raise GitExportError("Source checksum inventory contains a malformed record")
        digest, raw_name = match.groups()
        name = validate_name(raw_name)
        key = name.casefold()
        if key in records or key == "00_run_metadata/checksums.sha256":
            raise GitExportError("Source checksum inventory contains a duplicate or circular record")
        records[key] = (digest.casefold(), name)
    expected = set(actual_keys) - {"00_run_metadata/checksums.sha256"}
    if set(records) != expected:
        raise GitExportError("Source checksum inventory does not match actual files")
    for key, (expected_digest, name) in records.items():
        path = run_root / Path(name)
        if (
            not path.is_file()
            or hashlib.sha256(path.read_bytes()).hexdigest() != expected_digest
        ):
            raise GitExportError("Source checksum validation failed")
    manifest_path = run_root / "00_Run_Metadata" / "manifest.json"
    return hashlib.sha256(manifest_path.read_bytes()).hexdigest(), len(actual), len(records)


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
    artifact_transformations: list[dict[str, object]],
    profile_value_policy: str,
    profile_values_masked: int,
    profile_values_omitted: int,
    profile_values_retained: int,
    source_file_count: int,
    source_checksum_record_count: int,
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
        "csv_representation": CSV_REPRESENTATION,
        "typed_profile_value_contract_version": TYPED_PROFILE_VALUE_CONTRACT_VERSION,
        "typed_profile_provenance_version": TYPED_PROFILE_PROVENANCE_VERSION,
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
        "profile_values_retained": profile_values_retained,
        "publication_review_version": REVIEW_VERSION,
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
        "source_manifest_inventory_verified": True,
        "source_checksum_inventory_verified": True,
        "source_checksum_record_count": source_checksum_record_count,
        "source_artifacts_published": len(published),
        "source_artifacts_omitted": len(artifact_omissions),
        "published_file_count": len(published) + 6,
        "published_source_artifacts": sorted(published),
        "omitted_artifacts": sorted(artifact_omissions, key=lambda row: row["path"].casefold()),
        "omitted_fields": sorted(
            field_omissions, key=lambda row: (row["path"].casefold(), row["field"].casefold()),
        ),
        "artifact_transformations": sorted(
            artifact_transformations, key=lambda row: str(row["path"]).casefold(),
        ),
        "artifact_transformation_count": len(artifact_transformations),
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
        "source_scope": {"database": database, "run_id": run_id},
        "source_run_kind": source_lifecycle.get("run_kind", "UNKNOWN"),
        "source_terminal_state": source_lifecycle.get("terminal_state", "UNKNOWN_LEGACY"),
        "source_operation_status": source_lifecycle.get("operation_status", "UNKNOWN"),
        "source_discovery_completeness": source_lifecycle.get("discovery_completeness", "UNKNOWN"),
        "source_completion_coverage": source_lifecycle.get("completion_coverage", "UNKNOWN"),
        "human_review_required_before_public_sharing": True,
        "absolute_deidentification_claimed": False,
        "local_reports_comparison_and_regeneration_are_not_publication_safe": True,
        "masked_only_contract_approved": policy == "masked_only",
        "staged_actual_bytes_independently_verified": True,
        "staged_inventory_checksums_and_derivatives_verified": True,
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
        render_structure_summary(staged_root, policy_record), encoding="utf-8",
    )

    manifest_path = metadata_root / "manifest.json"
    manifest = {
        "database": database,
        "run_id": run_id,
        "publication_contract_version": PUBLICATION_CONTRACT_VERSION,
        "csv_representation": CSV_REPRESENTATION,
        "typed_profile_value_contract_version": TYPED_PROFILE_VALUE_CONTRACT_VERSION,
        "typed_profile_provenance_version": TYPED_PROFILE_PROVENANCE_VERSION,
        "source_manifest_sha256": source_manifest_sha256,
        "configuration": {
            "git_export_sample_policy": policy,
            "git_export_profile_value_policy": profile_value_policy,
        },
        "lifecycle": source_lifecycle,
        "source_lifecycle": source_lifecycle,
        "publication_status": "COMPLETED",
        "publication_review_version": REVIEW_VERSION,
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
    profile_value_policy: str = "aggregate_only",
    value_review_file: Path | None = None,
    cancel_requested: Callable[[], bool] | None = None,
) -> Path:
    """Build and audit a derivative using an independently captured source."""
    try:
        if not contained_parts(output_root, run_root):
            raise ArtifactAccessError("Select a manifested run below the output root")
        with snapshot_tree(run_root) as source:
            return _create_git_export(
                source, git_export_root=git_export_root, sensitive_values=sensitive_values,
                sample_policy=sample_policy, profile_value_policy=profile_value_policy,
                value_review_file=value_review_file, output_root=output_root,
                cancel_requested=cancel_requested,
            )
    except (ArtifactAccessError, PublicationReviewError) as exc:
        raise GitExportError(str(exc)) from None


def _create_git_export(
    frozen: FrozenTree, *, git_export_root: Path, sensitive_values: Iterable[str],
    sample_policy: str, profile_value_policy: str, cancel_requested: Callable[[], bool] | None,
    output_root: Path, value_review_file: Path | None,
) -> Path:
    run_root = frozen.root
    if cancel_requested is not None and cancel_requested():
        raise GitExportError("Artifact operation was cancelled")
    sample_policy = sample_policy.strip().casefold()
    if sample_policy not in VALID_SAMPLE_POLICIES:
        raise GitExportError("Git export sample policy must be exclude or masked_only; raw is never allowed")
    profile_value_policy = profile_value_policy.strip().casefold()
    if profile_value_policy not in VALID_PROFILE_VALUE_POLICIES:
        raise GitExportError(
            "Git export profile-value policy must be mask_unknown_text or aggregate_only; raw is never allowed"
        )
    _reject_existing_destination_reparse(git_export_root)
    manifest_path = run_root / "00_Run_Metadata" / "manifest.json"
    if not manifest_path.is_file():
        raise GitExportError("Selected directory is not a real manifested run")
    try:
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8-sig"),
            object_pairs_hook=unique_json_object, parse_constant=reject_json_constant,
        )
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
        raise GitExportError("Selected run manifest is unreadable or invalid") from exc
    if not isinstance(manifest, dict):
        raise GitExportError("Selected run manifest is not a JSON object")
    if is_publication_derivative(manifest):
        raise GitExportError("A publication derivative is not a canonical source run")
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
    if (
        str(source_lifecycle.get("schema_version") or "") != "run-lifecycle-v1"
        or str(source_lifecycle.get("operation_status") or "")
        not in {"SUCCESS", "SUCCESS_WITH_WARNINGS"}
        or str(source_lifecycle.get("discovery_completeness") or "") != "COMPLETE"
    ):
        raise GitExportError("Selected run lifecycle is unsupported or internally incomplete")
    for field in ("terminal_state", "operation_status", "discovery_completeness"):
        if field in manifest and str(manifest[field]) != str(source_lifecycle.get(field)):
            raise GitExportError("Selected run manifest and lifecycle evidence conflict")
    verify_run_inventory(frozen, require_proof=True)
    review = (
        load_publication_review(value_review_file, run_root, output_root=output_root, git_export_root=git_export_root)
        if value_review_file is not None and profile_value_policy == "mask_unknown_text" else None
    )
    database = safe_path_component(str(manifest.get("database") or run_root.parent.name))
    run_id = safe_path_component(str(manifest.get("run_id") or run_root.name.removeprefix("run_")))
    forbidden = {".env", ".env.local", "credentials.json"}
    needles = tuple(str(value) for value in sensitive_values if value and len(str(value)) >= 3)
    source_tree_sha256_before = _tree_hash(run_root)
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

    (
        source_manifest_sha256,
        source_file_count,
        source_checksum_record_count,
    ) = _validated_source_inventory(run_root, manifest, source_files)

    sample_rules = _sample_publication_rules(run_root) if sample_policy == "masked_only" else {}
    publication_key = secrets.token_bytes(32)
    profile_evidence = _profile_publication_evidence(run_root)
    sample_omitted: list[str] = []
    sanitized: list[str] = []
    published: list[str] = []
    artifact_omissions: list[dict[str, str]] = []
    field_omissions: list[dict[str, str]] = []
    artifact_transformations: list[dict[str, object]] = []
    sample_stats = {
        "files": 0, "cells_seen": 0, "blank_cells_preserved": 0,
        "nonempty_cells_transformed": 0, "cells_pseudonymized": 0,
        "credential_cells_redacted": 0, "binary_cells_redacted": 0,
        "missing_or_invalid_classification_cells": 0,
        "unexpected_column_cells": 0, "already_masked_cells_rewrapped": 0,
    }
    with private_workspace("mssql-git-export-") as directory:
        staged_root = directory / "run"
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
                artifact_transformations.append({
                    "path": relative_text,
                    "operation": "MASKED_SAMPLE_TRANSFORM",
                    **file_stats,
                })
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
                row_count, selected_fields, dropped_fields = project_csv(source, destination, columns, spreadsheet=False)
            except (OSError, ValueError, csv.Error) as exc:
                raise GitExportError(f"Contracted publication CSV is invalid: {relative_text}") from exc
            field_omissions.extend({
                "path": relative_text,
                "field": field,
                "reason": "FIELD_NOT_IN_POSITIVE_PUBLICATION_CONTRACT",
            } for field in dropped_fields)
            published.append(relative_text)
            artifact_transformations.append({
                "path": relative_text,
                "operation": "POSITIVE_FIELD_PROJECTION",
                "row_count": row_count,
                "published_field_count": len(selected_fields),
                "omitted_field_count": len(dropped_fields),
            })

        _sanitize_classification_evidence(staged_root)
        profile_values_masked, profile_values_omitted, profile_transformations = _sanitize_profile_values(
            staged_root,
            policy=profile_value_policy,
            salt=f"git-export-profile:{database}:{run_id}",
            evidence=profile_evidence, review=review,
        )
        for relative in published:
            path = staged_root / relative
            fields, rows = _strict_csv_rows(path)
            write_table(path, fields, rows, spreadsheet=True, strict_rows=True)
        transformations_by_path = {
            str(item["path"]).casefold(): item for item in artifact_transformations
        }
        for relative, counts in profile_transformations.items():
            transformations_by_path[relative.casefold()].update(counts)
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
            artifact_transformations=artifact_transformations,
            profile_value_policy=profile_value_policy,
            profile_values_masked=profile_values_masked,
            profile_values_omitted=profile_values_omitted,
            profile_values_retained=sum(
                counts["profile_values_retained"] for counts in profile_transformations.values()
            ),
            source_file_count=source_file_count,
            source_checksum_record_count=source_checksum_record_count,
            source_manifest_sha256=source_manifest_sha256,
            source_tree_sha256_before=source_tree_sha256_before,
            source_tree_sha256_after=source_tree_sha256_after,
            source_lifecycle=source_lifecycle,
        )
        audit = audit_run_evidence(
            staged_root,
            sensitive_values=needles,
            require_git_export_policy=True,
            publication_source=frozen, publication_review=review,
            expected_publication_policies=(sample_policy, profile_value_policy),
        )
        if not audit.passed:
            raise GitExportError(f"Staged export failed the independent evidence safety audit ({len(audit.violations)} violation(s))")
        def verify_before_publish() -> None:
            try:
                frozen.verify_unchanged()
            except ArtifactAccessError as exc:
                raise GitExportError("Source run changed while the publication staging copy was built") from exc
            if review is not None:
                review.verify_unchanged()
            if cancel_requested is not None and cancel_requested():
                raise GitExportError("Artifact operation was cancelled")

        try:
            target = new_contained_path(git_export_root, ("MSSQL", database, f"run_{run_id}"))
            publish_directory(staged_root, target, before_publish=verify_before_publish)
        except UnsafeDestinationError as exc:
            raise GitExportError(str(exc)) from exc
    return target
