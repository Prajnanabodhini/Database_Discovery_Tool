"""Fail-closed safety audit for value-bearing run evidence."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from itertools import chain
from pathlib import Path
import re
from typing import Iterable, Mapping

from .csv_contract import CSV_REPRESENTATION, CsvContractError, needs_encoding, read_table
from .publication_review import (
    PROFILE_VALUE_FIELDS, REVIEW_VERSION, PublicationReview, exact_identity, has_exact_text_proof,
)
from .inventory import safe_path_component
from .artifact_access import ArtifactAccessError
from .run_admission import FrozenTree, snapshot_tree, verify_run_inventory
from .path_safety import is_reparse_point
from .profiling.extrema import TEXT_TYPES
from .profiling.sensitivity import SENSITIVE_CATEGORIES, classify_sensitivity
from .publication_contract import (
    PUBLICATION_CONTRACT_VERSION, PUBLICATION_CSV_COLUMNS, expected_export_paths,
    is_sample_payload, normalized_path, publication_classification_marker, render_publication_readme,
    render_structure_summary, TYPED_PROFILE_VALUE_CONTRACT_VERSION,
    TYPED_PROFILE_PROVENANCE_VERSION, TYPED_PROFILE_VALUE_SPECS,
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


def _identity(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        str(row.get("schema_name") or "").casefold(),
        str(row.get("object_name") or "").casefold(),
        str(row.get("column_name") or "").casefold(),
    )


_VERIFIER_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_VERIFIER_DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?")


def _verifier_fraction_digits(text: str) -> int:
    return len(text.rsplit(".", 1)[1]) if "." in text else 0


def _verifier_typed_value_is_admissible(
    value: str, proof: Mapping[str, object], row: Mapping[str, str], field: str,
) -> bool:
    """Independently validate the staged lexical value against staged proof bytes."""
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
            return bool(_VERIFIER_INTEGER.fullmatch(text)) and int(spec["minimum"]) <= int(text) <= int(spec["maximum"])
        if family in {"decimal", "money"}:
            if not _VERIFIER_DECIMAL.fullmatch(text):
                return False
            number = Decimal(text)
            scale = int(spec.get("scale", proof.get("scale", -1)))
            precision = int(proof.get("precision", 0))
            integer_text = text.lstrip("-").split(".", 1)[0]
            integer_digits = 0 if integer_text == "0" else len(integer_text)
            if not number.is_finite() or scale < 0 or _verifier_fraction_digits(text) > scale:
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
            return bool(re.fullmatch(r"[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?", text)) and time.fromisoformat(text).tzinfo is None and _verifier_fraction_digits(text) <= min(6, int(proof.get("scale", 0)))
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
                    and _verifier_fraction_digits(temporal)
                    <= min(6, int(proof.get("scale", 0)))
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
            if family == "datetime2" and _verifier_fraction_digits(text) > min(6, int(proof.get("scale", 0))):
                return False
            return parsed.isoformat() == text
    except (ValueError, OverflowError, InvalidOperation):
        return False
    return False


def audit_run_evidence(
    run_root: Path,
    *,
    sensitive_values: Iterable[str] = (),
    require_git_export_policy: bool = False,
    publication_source: FrozenTree | None = None,
    publication_review: PublicationReview | None = None,
    expected_publication_policies: tuple[str, str] | None = None,
) -> EvidenceSafetyAudit:
    """Inspect the same guarded bytes throughout the independent evidence audit."""
    try:
        if publication_source is not None:
            verify_run_inventory(publication_source, require_proof=True)
        with snapshot_tree(run_root) as source:
            result = _audit_snapshot(
                source.root, sensitive_values=sensitive_values,
                require_git_export_policy=require_git_export_policy,
                source_root=publication_source.root if publication_source is not None else None,
                review=publication_review, expected_policies=expected_publication_policies,
            )
            source.verify_unchanged()
            return result
    except ArtifactAccessError as exc:
        return EvidenceSafetyAudit(0, 0, 0, 0, {"guarded_source": False}, (str(exc),))


def _audit_snapshot(
    run_root: Path, *, sensitive_values: Iterable[str], require_git_export_policy: bool,
    source_root: Path | None, review: PublicationReview | None,
    expected_policies: tuple[str, str] | None,
) -> EvidenceSafetyAudit:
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
    if expected_policies is not None and (sample_policy, profile_policy) != expected_policies:
        violations.append("Staged publication policy differs from the selected policy")
    if git_policy and git_policy.get("publication_review_version") != REVIEW_VERSION:
        violations.append("Git export review contract version is missing or unsupported")
    if review is not None and (source_root is None or not review.matches_source(source_root)):
        violations.append("Publication review does not match the independently verified source")
        review = None
    if git_policy and git_policy.get("source_evidence_mutated") is not False:
        violations.append("Git export policy does not affirm source evidence mutated = false")
    if git_policy and str(git_policy.get("publication_contract_version") or "") != PUBLICATION_CONTRACT_VERSION:
        violations.append("Git export publication contract version is missing or unsupported")
    if git_policy and str(git_policy.get("typed_profile_value_contract_version") or "") != TYPED_PROFILE_VALUE_CONTRACT_VERSION:
        violations.append("Git export typed profile-value contract version is missing or unsupported")
    if git_policy and str(git_policy.get("typed_profile_provenance_version") or "") != TYPED_PROFILE_PROVENANCE_VERSION:
        violations.append("Git export typed profile provenance version is missing or unsupported")
    if git_policy and git_policy.get("human_review_required_before_public_sharing") is not True:
        violations.append("Git export does not require human review before public sharing")

    sheet_csv = git_policy.get("csv_representation") == CSV_REPRESENTATION
    if (git_policy or require_git_export_policy) and not sheet_csv:
        violations.append("Publication CSV representation is missing or unsupported")
    invalid_csv: set[Path] = set()

    def _read_csv(path: Path) -> list[dict[str, str]]:
        if path in invalid_csv or not path.is_file():
            return []
        try:
            return read_table(path, spreadsheet=sheet_csv)[1]
        except (CsvContractError, csv.Error, OSError, UnicodeError):
            violations.append(f"Invalid CSV contract: {path.relative_to(run_root).as_posix()}")
            invalid_csv.add(path)
            return []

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
        if path.suffix.casefold() == ".csv" and (git_policy or require_git_export_policy):
            try:
                fields, rows = read_table(path, spreadsheet=True)
                if not fields:
                    raise CsvContractError("CSV_INVALID_HEADER")
                for value in chain(fields, (value for row in rows for value in row.values())):
                    if any(needle.casefold() in value.casefold() for needle in needles) or redact_text(value, sensitive_values=needles) != value:
                        violations.append(f"Unredacted sensitive CSV text: {relative.as_posix()}")
                        break
            except (CsvContractError, OSError, csv.Error, UnicodeError) as exc:
                code = str(exc).partition(":")[0] if isinstance(exc, CsvContractError) else "CSV_MALFORMED"
                violations.append(f"Publication CSV contract rejected {relative.as_posix()} ({code})")
                invalid_csv.add(path)

    sensitivity_path = run_root / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv"
    sensitivity_rows = _read_csv(sensitivity_path)
    profile_rows = _read_csv(run_root / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
    column_rows = _read_csv(run_root / "05_Columns" / "COLUMN_CATALOGUE.csv")

    def unique_rows(
        rows: list[dict[str, str]], label: str,
    ) -> dict[tuple[str, str, str], dict[str, str]]:
        result: dict[tuple[str, str, str], dict[str, str]] = {}
        for row in rows:
            identity = _identity(row)
            if not all(identity) or identity in result:
                violations.append(f"{label} contains a missing or duplicate normalized identity")
                continue
            result[identity] = row
        return result

    sensitivity_by_identity = unique_rows(sensitivity_rows, "SENSITIVITY_CLASSIFICATION.csv")
    profile_by_identity = unique_rows(profile_rows, "COLUMN_PROFILE.csv")
    columns_by_identity = unique_rows(column_rows, "COLUMN_CATALOGUE.csv")
    classifications = {
        _identity(row): str(row.get("sensitivity_category") or "Unknown")
        for row in sensitivity_rows
    }
    sensitive = {key: category for key, category in classifications.items() if category in SENSITIVE_CATEGORIES}
    checked = 0
    staged_profile_masks = 0
    staged_typed_proofs: dict[tuple[str, str, str], dict[str, object]] = {}
    source_profile_values = 0
    staged_profile_retained = 0
    source_rows_by_path: dict[Path, list[dict[str, str]]] = {}
    if git_policy and source_root is not None:
        for relative in (
            "05_Columns/COLUMN_CATALOGUE.csv",
            "13_Data_Profiling/SENSITIVITY_CLASSIFICATION.csv",
            "13_Data_Profiling/COLUMN_PROFILE.csv",
            "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv",
        ):
            staged_path = run_root / relative
            original_path = source_root / relative
            try:
                original_rows = read_table(original_path)[1] if original_path.is_file() else []
            except (CsvContractError, OSError, UnicodeError, csv.Error):
                violations.append("Independent publication source CSV could not be read")
                continue
            original_rows_count = len(original_rows)
            staged_rows = _read_csv(staged_path)
            value_fields = PROFILE_VALUE_FIELDS.get(staged_path.name.casefold(), ())
            if original_rows_count != len(staged_rows) or any(
                value != (
                    publication_classification_marker(original.get(key, ""))
                    if key in {"evidence", "sensitivity_evidence"} else original.get(key)
                )
                for original, staged in zip(original_rows, staged_rows)
                for key, value in staged.items() if key not in value_fields
            ):
                violations.append(f"Staged proof rows differ from the verified source in {staged_path.name}")
            source_rows_by_path[staged_path] = original_rows
            source_profile_values += sum(
                bool(row.get(field))
                for row in original_rows for field in PROFILE_VALUE_FIELDS.get(staged_path.name.casefold(), ())
            )
    if git_policy:
        for identity, profile in profile_by_identity.items():
            column = columns_by_identity.get(identity)
            classification = sensitivity_by_identity.get(identity)
            if column is None or classification is None:
                violations.append("Staged profile identity lacks authoritative column or classification evidence")
                continue
            declared = str(column.get("data_type") or "").strip().casefold()
            base_type = str(column.get("system_data_type") or declared).strip().casefold()
            category = str(classification.get("sensitivity_category") or "")
            spec = TYPED_PROFILE_VALUE_SPECS.get(base_type)
            coherent = bool(declared) and (
                exact_identity(column) == exact_identity(classification) == exact_identity(profile)
                and str(profile.get("data_type") or "").strip().casefold() == declared
                and str(classification.get("data_type") or declared).strip().casefold() == declared
                and str(profile.get("sensitivity_category") or category) == category
            )
            if not coherent:
                violations.append("Staged profile type or classification evidence is conflicting")
            try:
                precision = int(column.get("precision") or 0)
                scale = int(column.get("scale") or 0)
            except (TypeError, ValueError):
                precision = scale = -1
            staged_typed_proofs[identity] = {
                "base_type": base_type,
                "precision": precision,
                "scale": scale,
                "category": category,
                "reviewed_override_valid": (
                    category == "Non-sensitive"
                    and str(classification.get("evidence") or "")
                    == "OVERRIDE:REVIEWED_NON_SENSITIVE"
                    and str(classification.get("masking_action") or "") == "PRESERVE"
                    and str(classification.get("confidence") or "") == "HIGH"
                ),
                "extrema_status": str(profile.get("extrema_status") or ""),
                "typed_provenance_valid": coherent and bool(spec) and (
                    str(profile.get("profile_status") or "") == "PROFILED"
                    and str(column.get("system_data_type") or "").strip().casefold() == base_type
                    and str(classification.get("data_type") or "").strip().casefold() == declared
                    and str(profile.get("extrema_semantics") or "")
                    == str(spec.get("semantics", "NATIVE_SQL_ORDER"))
                    and str(profile.get("extrema_semantics_version") or "")
                    == TYPED_PROFILE_PROVENANCE_VERSION
                    and str(profile.get("extrema_base_type") or "").strip().casefold() == base_type
                    and str(profile.get("extrema_serialization") or "") == str(spec["serialization"])
                    and str(profile.get("extrema_status") or "")
                    in {"AVAILABLE", "NO_NON_NULL_VALUES"}
                ),
            }

    def effective_category(row: dict[str, str], values: Iterable[object] = ()) -> str:
        identity = _identity(row)
        catalogued = classifications.get(identity, "Unknown")
        if catalogued in SENSITIVE_CATEGORIES:
            return catalogued
        if (
            catalogued == "Non-sensitive"
            and staged_typed_proofs.get(identity, {}).get("reviewed_override_valid") is True
        ):
            proof = staged_typed_proofs[identity]
            values = values if str(proof.get("base_type")) in TEXT_TYPES else ()
            detected = classify_sensitivity(str(row.get("column_name") or ""), values=values)
            return detected.category if detected.category in SENSITIVE_CATEGORIES else catalogued
        stored = str(row.get("sensitivity_category") or catalogued)
        if stored in SENSITIVE_CATEGORIES:
            return stored
        detected = classify_sensitivity(
            str(row.get("column_name") or ""), schema=str(row.get("schema_name") or ""),
            table=str(row.get("object_name") or ""), values=values,
        )
        return detected.category if detected.category in SENSITIVE_CATEGORIES else stored

    def check_rows(path: Path, fields: tuple[str, ...], label: str) -> None:
        nonlocal checked, staged_profile_masks, staged_profile_retained
        rows = _read_csv(path)
        if rows and not classifications:
            violations.append(f"{label} exists without sensitivity classification")
            return
        for row_number, row in enumerate(rows, 2):
            category = effective_category(row, (row.get(field, "") for field in fields))
            identity = _identity(row)
            proof = staged_typed_proofs.get(identity, {})
            data_type = str(proof.get("base_type") or "").casefold()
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
                else:
                    original_rows = source_rows_by_path.get(path, [])
                    index = row_number - 2
                    authorized = (
                        review is not None and review.allows(row, field)
                        and index < len(original_rows)
                        and exact_identity(original_rows[index]) == exact_identity(row)
                        and original_rows[index].get(field) == value
                        and proof.get("reviewed_override_valid") is True
                        and not needs_encoding(value)
                        and _verifier_typed_value_is_admissible(value, proof, row, field)
                    )
                    if authorized:
                        staged_profile_retained += 1
                    else:
                        violations.append(f"unmasked or unauthorized typed profile value in {label} row {row_number}, field {field}")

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
        if manifest.get("publication_contract_version") != PUBLICATION_CONTRACT_VERSION:
            violations.append("Publication manifest contract version is invalid")
        configuration = manifest.get("configuration")
        if not isinstance(configuration, dict) or (
            configuration.get("git_export_sample_policy") != sample_policy
            or configuration.get("git_export_profile_value_policy") != profile_policy
        ):
            violations.append("Publication manifest policy configuration is inconsistent")
        if source_root is not None:
            actual_source_digest = hashlib.sha256((source_root / "00_Run_Metadata" / "manifest.json").read_bytes()).hexdigest()
            if manifest.get("source_manifest_sha256") != actual_source_digest:
                violations.append("Publication manifest does not identify the verified source")
        if (
            str(manifest.get("typed_profile_provenance_version") or "")
            != TYPED_PROFILE_PROVENANCE_VERSION
        ):
            violations.append("Git export manifest typed profile provenance is invalid")
        if git_policy.get("source_scope") != {
            "database": manifest.get("database"), "run_id": manifest.get("run_id"),
        }:
            violations.append("Git export source scope does not match the staged manifest")
        if (
            git_policy.get("staged_actual_bytes_independently_verified") is not True
            or git_policy.get("staged_inventory_checksums_and_derivatives_verified") is not True
        ):
            violations.append("Git export staged verification evidence is missing or invalid")
        try:
            recorded_masked = int(git_policy.get("profile_values_masked", -1))
            recorded_omitted = int(git_policy.get("profile_values_omitted", -1))
            recorded_retained = int(git_policy.get("profile_values_retained", -1))
        except (TypeError, ValueError):
            violations.append("Git export profile-value counters are invalid")
            return
        if min(recorded_masked, recorded_omitted, recorded_retained) < 0:
            violations.append("Git export profile-value counters are invalid")
        if recorded_retained != staged_profile_retained:
            violations.append("Git export retained value count does not match authorized staged bytes")
        if source_root is not None and recorded_retained + recorded_masked + recorded_omitted != source_profile_values:
            violations.append("Git export value counts do not reconcile with the verified source")
        if profile_policy == "mask_unknown_text" and recorded_masked != staged_profile_masks:
            violations.append("Git export masked profile-value count does not match staged evidence")
        if profile_policy == "aggregate_only" and (
            recorded_masked != 0 or recorded_retained != 0 or git_policy.get("profile_value_fields_withheld") is not True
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
        elif (
            len({normalized_path(item) for item in published}) != len(published)
            or any("\\" in item or Path(item).is_absolute() or ".." in Path(item).parts for item in published)
        ):
            violations.append("Published source-artifact inventory has duplicate or invalid paths")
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
        transformations = git_policy.get("artifact_transformations")
        if not isinstance(transformations, list) or not all(
            isinstance(item, dict) and isinstance(item.get("path"), str)
            and isinstance(item.get("operation"), str) for item in transformations
        ):
            violations.append("Publication artifact transformation inventory is invalid")
            transformations = []
        transformation_paths = [normalized_path(str(item["path"])) for item in transformations]
        numeric_transform_values_valid = all(
            isinstance(value, int) and value >= 0
            for item in transformations for name, value in item.items()
            if name not in {"path", "operation"}
        )
        if (
            len(set(transformation_paths)) != len(transformation_paths)
            or set(transformation_paths) != {normalized_path(item) for item in published}
            or git_policy.get("artifact_transformation_count") != len(transformations)
            or not numeric_transform_values_valid
        ):
            violations.append("Publication artifact transformation counts do not reconcile")

        def transformation_total(name: str) -> int:
            return sum(
                value for item in transformations
                for value in (item.get(name, 0),) if isinstance(value, int)
            )

        if transformation_total("profile_values_masked") != recorded_masked:
            violations.append("Publication per-artifact masked profile-value counts do not reconcile")
        if transformation_total("profile_values_retained") != recorded_retained:
            violations.append("Publication per-artifact retained profile-value counts do not reconcile")
        if transformation_total("profile_values_omitted") != recorded_omitted:
            violations.append("Publication per-artifact omitted profile-value counts do not reconcile")
        sample_transforms = [
            item for item in transformations if item.get("operation") == "MASKED_SAMPLE_TRANSFORM"
        ]
        if (
            isinstance(sample_counts, dict)
            and set(sample_counts) == required_sample_counts
            and all(isinstance(sample_counts.get(name), int) for name in required_sample_counts)
            and any(
                sum(
                    value for item in sample_transforms
                    for value in (item.get(name, 0),) if isinstance(value, int)
                ) != int(sample_counts[name])
                for name in required_sample_counts
            )
        ):
            violations.append("Publication per-artifact sample transformation counts do not reconcile")
        transformations_by_path = {
            normalized_path(str(item["path"])): item for item in transformations
        }
        try:
            source_checksum_count = int(git_policy.get("source_checksum_record_count", -1))
        except (TypeError, ValueError):
            source_checksum_count = -1
        if (
            git_policy.get("source_manifest_inventory_verified") is not True
            or git_policy.get("source_checksum_inventory_verified") is not True
            or source_count < 2 or source_checksum_count != source_count - 1
            or not re.fullmatch(r"[0-9a-f]{64}", str(git_policy.get("source_manifest_sha256") or ""))
        ):
            violations.append("Source admission manifest/checksum evidence is invalid")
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
            transformation = transformations_by_path.get(key, {})
            if is_sample_payload(relative_path):
                if str(git_policy.get("sample_policy") or "") != "masked_only":
                    violations.append(f"sample payload published outside masked_only policy: {relative}")
                if transformation.get("operation") != "MASKED_SAMPLE_TRANSFORM":
                    violations.append(f"sample transformation record is invalid: {relative}")
                continue
            if transformation.get("operation") != "POSITIVE_FIELD_PROJECTION":
                violations.append(f"projection transformation record is invalid: {relative}")
            allowed_columns = PUBLICATION_CSV_COLUMNS.get(key)
            if allowed_columns is None:
                violations.append(f"published source artifact has no positive representation contract: {relative}")
                continue
            path = run_root / relative
            if path.is_file():
                try:
                    fields, rows = read_table(path, spreadsheet=True)
                except (CsvContractError, OSError, UnicodeError, csv.Error):
                    fields, rows = (), []
                if (
                    not fields or any(not field or field not in allowed_columns for field in fields)
                    or len({field.casefold() for field in fields}) != len(fields)
                    or any(None in row or any(row.get(field) is None for field in fields) for row in rows)
                ):
                    violations.append(f"publication CSV schema is outside contract: {relative}")
                expected_omitted_fields = sum(
                    1 for item in field_omissions
                    if normalized_path(str(item.get("path") or "")) == key
                )
                if (
                    transformation.get("row_count") != len(rows)
                    or transformation.get("published_field_count") != len(fields)
                    or transformation.get("omitted_field_count") != expected_omitted_fields
                ):
                    violations.append(f"publication transformation record does not match staged bytes: {relative}")

        if manifest.get("publication_review_version") != REVIEW_VERSION:
            violations.append("Publication manifest review contract version is invalid")
        if manifest.get("csv_representation") != CSV_REPRESENTATION:
            violations.append("Publication manifest CSV representation is missing or inconsistent")
        manifest_files = manifest.get("files")
        manifest_names = [str(item) for item in manifest_files] if isinstance(manifest_files, list) and all(isinstance(item, str) for item in manifest_files) else []
        manifest_keys = [item.casefold() for item in manifest_names]
        if (
            not manifest_names or len(set(manifest_keys)) != len(manifest_keys)
            or set(manifest_keys) != actual_paths
            or any("\\" in item or Path(item).is_absolute() or ".." in Path(item).parts for item in manifest_names)
        ):
            violations.append("Git export manifest file inventory does not match staged files")
        if (
            str(manifest.get("typed_profile_value_contract_version") or "")
            != TYPED_PROFILE_VALUE_CONTRACT_VERSION
        ):
            violations.append("Git export manifest typed profile-value contract is invalid")
        checksum_path = run_root / "00_Run_Metadata" / "checksums.sha256"
        checksum_records: dict[str, tuple[str, str]] = {}
        try:
            for line in checksum_path.read_text(encoding="utf-8").splitlines():
                match = re.fullmatch(r"([0-9a-f]{64})  ([^\r\n]+)", line)
                if match is None:
                    raise ValueError("malformed")
                digest, relative = match.groups()
                key = relative.casefold()
                if (
                    key in checksum_records or key == "00_run_metadata/checksums.sha256"
                    or "\\" in relative or Path(relative).is_absolute()
                    or ".." in Path(relative).parts
                ):
                    raise ValueError("duplicate or invalid")
                checksum_records[key] = (digest, relative)
        except (OSError, UnicodeError, ValueError):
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
        try:
            readme_matches = readme_path.is_file() and readme_path.read_text(encoding="utf-8") == render_publication_readme(git_policy)
        except (OSError, UnicodeError, TypeError, ValueError):
            readme_matches = False
        if not readme_matches:
            violations.append("Publication README provenance/content is invalid")
        try:
            summary_matches = summary_path.is_file() and summary_path.read_text(encoding="utf-8") == render_structure_summary(run_root, git_policy)
        except (csv.Error, OSError, UnicodeError, TypeError, ValueError):
            summary_matches = False
        if not summary_matches:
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
                fieldnames, rows = read_table(sample_path, spreadsheet=True)
                if not fieldnames:
                    raise CsvContractError("CSV_INVALID_HEADER")
            except (CsvContractError, OSError, csv.Error, UnicodeError):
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
            or "typed profile-value contract" in item
            or "typed profile provenance" in item or "source scope" in item
            or "staged verification evidence" in item
            or "per-artifact masked profile" in item
            or "per-artifact omitted profile" in item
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
            or "per-artifact sample transformation" in item
            for item in unique_violations
        ),
        "publication_representation_contract_valid": not any(
            marker in item for item in unique_violations for marker in (
                "publication artifact", "positive representation contract",
                "publication CSV schema", "Publication README", "structural summary",
                "Staged profile identity", "Staged profile type",
                "unproved typed profile value",
                "transformation record", "artifact transformation",
            )
        ),
        "publication_inventory_and_checksums_valid": not any(
            marker in item for item in unique_violations for marker in (
                "inventory", "checksum", "source inventory counts",
                "Source admission manifest/checksum",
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
