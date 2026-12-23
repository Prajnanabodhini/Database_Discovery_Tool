"""Category evidence availability contracts and conservative legacy inference."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable

from .normalizers import exact_identity_key


SCHEMA_VERSION = "comparison-evidence-availability-v2"
LEGACY_SCHEMA_VERSIONS = frozenset({"comparison-evidence-availability-v1"})
COMPLETE_STATES = frozenset({"AVAILABLE_COMPLETE"})
OBSERVED_STATES = frozenset({"AVAILABLE_COMPLETE", "AVAILABLE_PARTIAL"})

COLUMN_PROFILE_KEYS = ("schema_name", "object_name", "column_name")
COLUMN_PROFILE_FIELDS = (
    "total_rows", "non_null_count", "null_count", "null_percent",
    "distinct_count", "distinct_percent", "minimum_value", "maximum_value",
    "empty_string_count", "whitespace_string_count", "zero_count", "negative_count",
    "minimum_length", "maximum_length", "average_numeric", "standard_deviation_numeric",
    "true_count", "false_count", "candidate_unique", "all_null", "constant_value",
    "distribution",
)
COLUMN_PROFILE_COMPARISON_FIELDS = ("null_percent", "distinct_count", "minimum_value", "maximum_value")
COLUMN_PROFILE_REQUIRED_HEADERS = (
    COLUMN_PROFILE_KEYS
    + tuple(name for name in COLUMN_PROFILE_FIELDS if name != "distribution")
    + (
        "data_type", "estimated_table_rows", "profile_status", "read_safety_reason",
        "extrema_status", "extrema_semantics", "extrema_semantics_version",
        "extrema_base_type", "extrema_serialization", "extrema_reason",
    )
)
MASKED_VALUE_PREFIXES = ("[MASKED:", "[PUBMASK:")
EXTREMA_FIELDS = frozenset({"minimum_value", "maximum_value"})
PROFILE_CORE_FIELDS = frozenset({"total_rows", "non_null_count", "null_count", "null_percent"})
PROFILE_DISTINCT_FIELDS = frozenset({"distinct_count", "distinct_percent", "candidate_unique", "constant_value"})
PROFILE_PERCENT_FIELDS = frozenset({"null_percent", "distinct_percent"})
PROFILE_INTEGER_FIELDS = frozenset({
    "total_rows", "non_null_count", "null_count", "distinct_count",
    "empty_string_count", "whitespace_string_count", "zero_count", "negative_count",
    "minimum_length", "maximum_length", "true_count", "false_count",
})
PROFILE_DECIMAL_FIELDS = frozenset({
    "null_percent", "distinct_percent", "average_numeric", "standard_deviation_numeric",
})
PROFILE_BOOLEAN_FIELDS = frozenset({"candidate_unique", "all_null", "constant_value"})
EXTREMA_STATUSES = frozenset({
    "NOT_ATTEMPTED", "AVAILABLE", "AVAILABLE_BOUNDED_TRUNCATED", "NO_NON_NULL_VALUES",
    "UNSUPPORTED_TYPE", "SERIALIZATION_ERROR", "ERROR_RECORDED",
})

# Exact producer/query scopes.  Object-level profiling errors carry the column
# name in query_name, so column_profile/low_cardinality are matched by their
# canonical stage plus structured schema/object/column identity, never by a
# plural category substring.
CATEGORY_QUERY_SCOPES: dict[str, dict[str, frozenset[str]]] = {
    "column_profiles": {
        "stages": frozenset({"column_profile", "low_cardinality"}),
        "queries": frozenset(),
    },
    "external_read_safety": {
        "stages": frozenset({"metadata"}), "queries": frozenset({"external_tables"}),
    },
    "row_level_security_read_safety": {
        "stages": frozenset({"metadata"}), "queries": frozenset({"security_predicates"}),
    },
    "row_counts": {
        "stages": frozenset({"table_size_shape"}), "queries": frozenset({"table_sizes"}),
    },
    "table_shapes": {
        "stages": frozenset({"table_size_shape"}), "queries": frozenset({"table_sizes"}),
    },
}


@dataclass(frozen=True, slots=True)
class EvidenceAvailability:
    state: str
    reason: str
    provenance: str
    artifact_present: bool
    absence_supported: bool = False
    observed_supported: bool = False
    visibility_scope: str = "UNKNOWN"
    identity_coverage: dict[str, Any] = field(default_factory=dict)
    row_evidence: tuple[dict[str, Any], ...] = ()
    query_context: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def as_summary_dict(self) -> dict[str, Any]:
        """Return category availability without duplicating row evidence.

        ``row_evidence`` can contain one nested field contract per profiled
        column.  It belongs to the category-level evidence contract and is
        consumed directly while comparing rows; copying it into every result
        row creates quadratic memory and export growth.  Per-row field
        decisions remain available in ``field_comparisons``.
        """
        return {
            "state": self.state,
            "reason": self.reason,
            "provenance": self.provenance,
            "artifact_present": self.artifact_present,
            "absence_supported": self.absence_supported,
            "observed_supported": self.observed_supported,
            "visibility_scope": self.visibility_scope,
            "identity_coverage": dict(self.identity_coverage),
            "query_context": dict(self.query_context),
        }


# The stage is the smallest execution unit that can prove a category was queried.
CATEGORY_CONTRACTS: dict[str, tuple[tuple[str, ...], str]] = {
    "schemas": (("03_Schemas/SCHEMA_CATALOGUE.csv",), "metadata"),
    "tables": (("04_Tables/TABLE_CATALOGUE.csv",), "metadata"),
    "columns": (("05_Columns/COLUMN_CATALOGUE.csv",), "metadata"),
    "primary_keys": (("06_Keys_Relationships/PRIMARY_KEYS.csv",), "metadata"),
    "foreign_keys": (("06_Keys_Relationships/FOREIGN_KEYS.csv",), "metadata"),
    "inferred_relationships": (("06_Keys_Relationships/INFERRED_RELATIONSHIPS.csv",), "relationships"),
    "indexes": (("07_Indexes_Constraints/INDEX_CATALOGUE.csv",), "metadata"),
    "constraints": (("07_Indexes_Constraints/CONSTRAINT_CATALOGUE.csv",), "metadata"),
    "views": (("08_Views/VIEW_CATALOGUE.csv",), "programmable_objects"),
    "procedures": (("09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv",), "programmable_objects"),
    "functions": (("10_Functions/FUNCTION_CATALOGUE.csv",), "programmable_objects"),
    "triggers": (("11_Triggers/TRIGGER_CATALOGUE.csv",), "programmable_objects"),
    "synonyms": (("12_Synonyms_Sequences/SYNONYM_CATALOGUE.csv",), "programmable_objects"),
    "sequences": (("12_Synonyms_Sequences/SEQUENCE_CATALOGUE.csv",), "programmable_objects"),
    "row_counts": (("04_Tables/TABLE_SIZE_PROFILE.csv",), "table_size_shape"),
    "table_sizes": (("04_Tables/TABLE_SIZE_PROFILE.csv",), "table_size_shape"),
    "table_shapes": (("04_Tables/TABLE_SHAPE_PROFILE.csv",), "table_size_shape"),
    "column_profiles": (("13_Data_Profiling/COLUMN_PROFILE.csv",), "column_profile"),
    "dependencies": (("15_Lineage/OBJECT_DEPENDENCIES.csv",), "programmable_objects"),
    "lineage": (("15_Lineage/LINEAGE_EDGES.csv",), "lineage_pipelines"),
    "pipelines": (("16_Pipelines/PIPELINE_CATALOGUE.csv",), "lineage_pipelines"),
    "risks": (("18_Risks_Uncertainties/RISK_AND_UNCERTAINTY_REGISTER.csv",), "quality_risk"),
    "errors": (("00_Run_Metadata/DISCOVERY_ERRORS.csv",), "output_contract"),
    "sql_agent_jobs": (("16_Pipelines/SQL_AGENT_JOB_CATALOGUE.csv",), "programmable_objects"),
    "database_files": (("02_Server_Database/DATABASE_FILES.csv",), "metadata"),
    "filegroups": (("02_Server_Database/FILEGROUP_CATALOGUE.csv",), "metadata"),
    "partition_functions": (("07_Indexes_Constraints/PARTITION_FUNCTIONS.csv",), "metadata"),
    "partition_schemes": (("07_Indexes_Constraints/PARTITION_SCHEMES.csv",), "metadata"),
    "partition_compression": (("04_Tables/PARTITION_COMPRESSION.csv",), "metadata"),
    "user_defined_types": (("05_Columns/USER_DEFINED_TYPES.csv",), "metadata"),
    "statistics": (("07_Indexes_Constraints/STATISTICS_CATALOGUE.csv",), "metadata"),
    "fulltext_catalogs": (("07_Indexes_Constraints/FULLTEXT_CATALOGUES.csv",), "metadata"),
    "fulltext_indexes": (("07_Indexes_Constraints/FULLTEXT_INDEXES.csv",), "metadata"),
    "cdc_status": (("02_Server_Database/CDC_STATUS.csv",), "metadata"),
    "change_tracking_status": (("02_Server_Database/CHANGE_TRACKING_STATUS.csv",), "metadata"),
    "database_scoped_configurations": (("02_Server_Database/DATABASE_SCOPED_CONFIGURATIONS.csv",), "metadata"),
    "xml_schema_collections": (("05_Columns/XML_SCHEMA_COLLECTIONS.csv",), "metadata"),
    "security_principals": (("02_Server_Database/SECURITY_PRINCIPALS.csv",), "metadata"),
    "external_read_safety": (("04_Tables/EXTERNAL_TABLES.csv",), "metadata"),
    "row_level_security_read_safety": (("04_Tables/SECURITY_PREDICATES.csv",), "metadata"),
    "mssql_feature_support": (("02_Server_Database/MSSQL_FEATURE_SUPPORT_OVERVIEW.csv",), "metadata"),
    "database_summary": (("02_Server_Database/DATABASE_SUMMARY_METRICS.json",), "output_contract"),
    "data_types": (("05_Columns/COLUMN_CATALOGUE.csv",), "metadata"),
    "definition_hashes": (("08_Views/VIEW_CATALOGUE.csv", "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", "10_Functions/FUNCTION_CATALOGUE.csv", "11_Triggers/TRIGGER_CATALOGUE.csv"), "programmable_objects"),
    "data_quality": (("17_Data_Quality/DATA_QUALITY_SUMMARY.md",), "quality_risk"),
    "coverage": (("00_Run_Metadata/DISCOVERY_COVERAGE.md",), "output_contract"),
}


def _strict_csv(
    path: Path, *, required_headers: tuple[str, ...] = (),
) -> tuple[tuple[str, ...], list[dict[str, str]], str]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            headers = tuple(reader.fieldnames or ())
            if (
                not headers or any(not header for header in headers)
                or len({header.casefold() for header in headers}) != len(headers)
            ):
                return headers, [], "Artifact has missing, duplicate, or case-colliding headers."
            rows = [dict(row) for row in reader]
    except (OSError, csv.Error, UnicodeError):
        return (), [], "Artifact is unreadable or malformed."
    if any(None in row or any(row.get(header) is None for header in headers) for row in rows):
        return headers, [], "Artifact contains a row-width mismatch."
    missing = tuple(header for header in required_headers if header not in headers)
    if missing:
        return headers, rows, f"Artifact schema is missing required fields: {', '.join(missing)}."
    return headers, rows, ""


def _normalized_identity(row: dict[str, Any], keys: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(exact_identity_key(row.get(key)) for key in keys)


def _profile_value_validation_error(rows: Iterable[dict[str, str]]) -> str:
    for row_number, row in enumerate(rows, start=2):
        if not str(row.get("data_type") or "").strip():
            return f"Column-profile row {row_number} has a missing data_type."
        profile_status = str(row.get("profile_status") or "").strip().upper()
        if profile_status not in {"PROFILED", "ERROR_RECORDED"} and not profile_status.startswith("SKIPPED_"):
            return f"Column-profile row {row_number} has an unsupported profile_status."
        extrema_status = str(row.get("extrema_status") or "").strip().upper()
        if extrema_status not in EXTREMA_STATUSES:
            return f"Column-profile row {row_number} has an unsupported extrema_status."
        estimated = str(row.get("estimated_table_rows") or "").strip()
        if estimated:
            try:
                if int(estimated) < 0:
                    raise ValueError
            except ValueError:
                return f"Column-profile row {row_number} has an invalid estimated_table_rows."
        for field_name in PROFILE_INTEGER_FIELDS:
            value = str(row.get(field_name) or "").strip()
            if not value:
                continue
            try:
                if int(value) < 0:
                    raise ValueError
            except ValueError:
                return f"Column-profile row {row_number} has an invalid {field_name}."
        for field_name in PROFILE_DECIMAL_FIELDS:
            value = str(row.get(field_name) or "").strip()
            if not value:
                continue
            try:
                parsed = Decimal(value)
            except InvalidOperation:
                return f"Column-profile row {row_number} has an invalid {field_name}."
            if not parsed.is_finite():
                return f"Column-profile row {row_number} has an invalid {field_name}."
            if field_name in PROFILE_PERCENT_FIELDS and not Decimal("0") <= parsed <= Decimal("100"):
                return f"Column-profile row {row_number} has an out-of-range {field_name}."
        for field_name in PROFILE_BOOLEAN_FIELDS:
            value = str(row.get(field_name) or "").strip().upper()
            if value and value not in {"TRUE", "FALSE", "0", "1", "NOT_EVALUATED"}:
                return f"Column-profile row {row_number} has an invalid {field_name}."
    return ""


def _profile_field_evidence(
    row: dict[str, str], field_name: str, *, mode_context: dict[str, Any],
) -> dict[str, Any]:
    profile_status = str(row.get("profile_status") or "UNKNOWN")
    extrema_status = str(row.get("extrema_status") or "UNKNOWN")
    value = row.get(field_name)
    common = {
        "definition": field_name.upper(),
        "population": "FULL_ELIGIBLE_COLUMN",
        "mode": str(mode_context.get("mode") or "UNKNOWN"),
        "profile_row_threshold": mode_context.get("profile_row_threshold", "UNKNOWN"),
        "low_cardinality_limit": mode_context.get("low_cardinality_limit", "UNKNOWN"),
    }
    if profile_status != "PROFILED":
        state = "FAILED" if profile_status == "ERROR_RECORDED" else (
            "SKIPPED" if profile_status.startswith("SKIPPED_") else "UNAVAILABLE"
        )
        return {**common, "state": state, "reason": f"Profile row status is {profile_status}."}
    if field_name not in EXTREMA_FIELDS:
        if str(value or "").upper() == "NOT_EVALUATED":
            return {**common, "state": "NOT_REQUESTED", "reason": "The metric was explicitly not evaluated by the resolved mode policy."}
        if value not in (None, ""):
            return {
                **common, "state": "AVAILABLE", "reason": "Metric was observed.",
                "unit": "PERCENT" if field_name in PROFILE_PERCENT_FIELDS else (
                    "BOOLEAN" if field_name in {"candidate_unique", "all_null", "constant_value"}
                    else "NUMBER_OR_COUNT"
                ),
                "count_semantics": "EXACT_WITHIN_PROFILED_POPULATION",
            }
        if field_name in PROFILE_CORE_FIELDS:
            return {**common, "state": "UNAVAILABLE", "reason": "Required profile metric was not recorded."}
        if field_name in PROFILE_DISTINCT_FIELDS:
            return {**common, "state": "NOT_REQUESTED", "reason": "Distinct-value metrics were not requested or not produced."}
        return {**common, "state": "NOT_APPLICABLE", "reason": "The type/population does not produce this optional metric."}
    text = str(value or "")
    if text.startswith(MASKED_VALUE_PREFIXES) or text in {"[REDACTED]", "[BINARY_REDACTED]"}:
        return {**common, "state": "MASKED", "reason": "Value representation is masked or redacted."}
    extrema_common = {
        **common,
        "unit": "NATIVE_SQL_VALUE",
        "extrema_status": extrema_status,
        "extrema_semantics": str(row.get("extrema_semantics") or "UNKNOWN"),
        "extrema_semantics_version": str(row.get("extrema_semantics_version") or "UNKNOWN"),
        "extrema_base_type": str(row.get("extrema_base_type") or row.get("data_type") or "UNKNOWN").casefold(),
        "extrema_serialization": str(row.get("extrema_serialization") or "UNKNOWN"),
    }
    if extrema_status == "AVAILABLE" and text:
        return {**extrema_common, "state": "AVAILABLE", "reason": "Native extrema evidence was observed."}
    if extrema_status == "AVAILABLE_BOUNDED_TRUNCATED" and text:
        return {
            **extrema_common, "state": "BOUNDED_REPRESENTATION",
            "reason": "The bounded representation does not prove the complete native extremum for exact field comparison.",
        }
    if extrema_status == "NO_NON_NULL_VALUES":
        return {**extrema_common, "state": "NOT_APPLICABLE", "reason": "No non-null value exists in the profiled population."}
    if extrema_status == "UNSUPPORTED_TYPE":
        return {**extrema_common, "state": "UNSUPPORTED", "reason": "The SQL type does not support published extrema."}
    if extrema_status in {"ERROR_RECORDED", "SERIALIZATION_ERROR"}:
        return {**extrema_common, "state": "FAILED", "reason": f"Extrema status is {extrema_status}."}
    return {**extrema_common, "state": "UNAVAILABLE", "reason": "Extrema evidence was not recorded."}


def _column_profile_availability(
    root: Path, *, stage_status: str, stage_reason: str, errors: Iterable[dict[str, Any]],
    visibility_scope: str, producer_context: bool, mode_context: dict[str, Any],
) -> EvidenceAvailability:
    path = root / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
    if stage_status == "SKIPPED_BY_MODE":
        return EvidenceAvailability(
            "SKIPPED_BY_MODE", stage_reason or "Column profiling was excluded by the resolved mode.",
            "manifest-stage", path.is_file(), visibility_scope=visibility_scope,
            query_context=dict(mode_context),
        )
    if stage_status == "FAILED":
        return EvidenceAvailability(
            "FAILED", "The column-profile stage failed; row or metric completeness is not established.",
            "manifest-stage", path.is_file(), visibility_scope=visibility_scope,
            query_context=dict(mode_context),
        )
    if not path.is_file():
        return EvidenceAvailability(
            "AVAILABLE_PARTIAL" if stage_status == "PASS" else "UNKNOWN_LEGACY",
            "The contracted column-profile artifact is missing.", "artifact-integrity",
            False, visibility_scope=visibility_scope, query_context=dict(mode_context),
        )
    _headers, rows, invalid = _strict_csv(path, required_headers=COLUMN_PROFILE_REQUIRED_HEADERS)
    if invalid:
        return EvidenceAvailability(
            "FAILED", invalid, "artifact-schema-validation", True,
            visibility_scope=visibility_scope, query_context=dict(mode_context),
        )
    identities = [_normalized_identity(row, COLUMN_PROFILE_KEYS) for row in rows]
    if any(not all(identity) for identity in identities) or len(set(identities)) != len(identities):
        return EvidenceAvailability(
            "FAILED", "Column-profile rows contain missing or duplicate normalized identities.",
            "artifact-identity-validation", True, visibility_scope=visibility_scope,
            query_context=dict(mode_context),
        )
    invalid_values = _profile_value_validation_error(rows)
    if invalid_values:
        return EvidenceAvailability(
            "FAILED", invalid_values, "artifact-value-validation", True,
            visibility_scope=visibility_scope, query_context=dict(mode_context),
        )

    catalogue_path = root / "05_Columns" / "COLUMN_CATALOGUE.csv"
    _catalogue_headers, catalogue_rows, catalogue_invalid = _strict_csv(
        catalogue_path, required_headers=COLUMN_PROFILE_KEYS + ("object_type",),
    ) if catalogue_path.is_file() else ((), [], "Column catalogue is missing.")
    expected_identities = [
        _normalized_identity(row, COLUMN_PROFILE_KEYS)
        for row in catalogue_rows if str(row.get("object_type") or "").upper() == "USER_TABLE"
    ]
    if (
        not catalogue_invalid
        and (
            any(not all(identity) for identity in expected_identities)
            or len(expected_identities) != len(set(expected_identities))
        )
    ):
        catalogue_invalid = "Column catalogue has missing or duplicate normalized user-table column identities."
    expected = set(expected_identities)
    identity_complete = not catalogue_invalid and set(identities) == expected
    identity_state = (
        "COMPLETE_EMPTY" if identity_complete and not identities else
        "COMPLETE" if identity_complete else "PARTIAL_OR_UNPROVED"
    )

    structured_errors = {
        (
            exact_identity_key(item.get("schema_name")),
            exact_identity_key(item.get("object_name")),
            exact_identity_key(item.get("query_name")),
        )
        for item in errors
        if str(item.get("stage") or "").strip().casefold() == "column_profile"
    }
    distribution_errors = {
        (
            exact_identity_key(item.get("schema_name")),
            exact_identity_key(item.get("object_name")),
            exact_identity_key(item.get("query_name")),
        )
        for item in errors
        if str(item.get("stage") or "").strip().casefold() == "low_cardinality"
    }
    distribution_path = root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv"
    _distribution_headers, distribution_rows, distribution_invalid = _strict_csv(
        distribution_path,
        required_headers=COLUMN_PROFILE_KEYS + ("value", "value_count", "total_rows"),
    ) if distribution_path.is_file() else ((), [], "Distribution artifact is missing.")
    distribution_identities = {
        _normalized_identity(row, COLUMN_PROFILE_KEYS) for row in distribution_rows
    }
    row_evidence: list[dict[str, Any]] = []
    fully_observed = True
    for identity, row in zip(identities, rows, strict=True):
        profile_status = str(row.get("profile_status") or "UNKNOWN")
        error_recorded = identity in structured_errors
        fields = {
            name: _profile_field_evidence(row, name, mode_context=mode_context)
            for name in COLUMN_PROFILE_FIELDS if name != "distribution"
        }
        distinct_text = str(row.get("distinct_count") or "")
        try:
            distribution_applicable = (
                profile_status == "PROFILED"
                and int(mode_context.get("low_cardinality_limit") or 0) > 0
                and distinct_text != ""
                and int(distinct_text) <= int(mode_context.get("low_cardinality_limit") or 0)
            )
        except (TypeError, ValueError):
            distribution_applicable = False
        if identity in distribution_errors:
            fields["distribution"] = {
                "state": "INACCESSIBLE", "reason": "A structured low_cardinality object-level access limitation is authoritative.",
                "definition": "LOW_CARDINALITY_DISTRIBUTION", "mode": str(mode_context.get("mode") or "UNKNOWN"),
            }
        elif not distribution_applicable:
            fields["distribution"] = {
                "state": "NOT_APPLICABLE", "reason": "Distribution criteria were not met or not requested.",
                "definition": "LOW_CARDINALITY_DISTRIBUTION", "mode": str(mode_context.get("mode") or "UNKNOWN"),
            }
        elif distribution_invalid:
            fields["distribution"] = {
                "state": "UNAVAILABLE", "reason": distribution_invalid,
                "definition": "LOW_CARDINALITY_DISTRIBUTION", "mode": str(mode_context.get("mode") or "UNKNOWN"),
            }
        else:
            fields["distribution"] = {
                "state": "AVAILABLE" if identity in distribution_identities else "AVAILABLE_EMPTY",
                "reason": "Distribution query completed with observed rows." if identity in distribution_identities else "Distribution query completed with no emitted value rows.",
                "definition": "LOW_CARDINALITY_DISTRIBUTION", "mode": str(mode_context.get("mode") or "UNKNOWN"),
            }
        if error_recorded:
            for evidence in fields.values():
                evidence.update({
                    "state": "INACCESSIBLE",
                    "reason": "A structured object-level column_profile access limitation is authoritative.",
                })
            profile_status = "ERROR_RECORDED"
        field_states = {str(item["state"]) for item in fields.values()}
        row_state = (
            "INACCESSIBLE" if error_recorded else
            "FAILED" if profile_status == "ERROR_RECORDED" else
            "SKIPPED" if profile_status.startswith("SKIPPED_") else
            "OBSERVED_COMPLETE" if field_states <= {"AVAILABLE", "AVAILABLE_EMPTY", "NOT_APPLICABLE", "NOT_REQUESTED", "UNSUPPORTED"} else
            "OBSERVED_PARTIAL" if profile_status == "PROFILED" else "UNKNOWN"
        )
        if row_state != "OBSERVED_COMPLETE":
            fully_observed = False
        row_evidence.append({
            "identity": dict(zip(COLUMN_PROFILE_KEYS, identity, strict=True)),
            "identity_state": "OBSERVED",
            "row_state": row_state,
            "profile_status": profile_status,
            "reason": (
                "A structured object-level access limitation was recorded." if error_recorded else
                f"Producer profile status is {profile_status}."
            ),
            "fields": fields,
        })

    if stage_status != "PASS":
        state = "AVAILABLE_PARTIAL" if rows else "UNKNOWN_LEGACY"
        reason = "Rows exist without a successful producing-stage proof."
    elif not producer_context:
        state = "AVAILABLE_PARTIAL" if rows else "UNKNOWN_LEGACY"
        reason = "Legacy evidence lacks the versioned producer availability contract."
    elif identity_complete and fully_observed:
        state = "AVAILABLE_COMPLETE"
        reason = "Column identities and all applicable profile fields have producer evidence."
    else:
        state = "AVAILABLE_PARTIAL"
        reason = "Column identity or per-field metric coverage is partial."
    return EvidenceAvailability(
        state, reason, "producer-row-field-contract" if producer_context else "legacy-row-inference",
        True, producer_context and identity_complete, bool(rows), visibility_scope,
        {
            "state": identity_state,
            "expected_identity_count": len(expected) if not catalogue_invalid else None,
            "observed_identity_count": len(identities),
            "catalogue_reason": catalogue_invalid or "Trusted user-table column catalogue reconciled.",
        },
        tuple(row_evidence),
        {**mode_context, "stage_status": stage_status, "error_scope": "structured-column-identity"},
    )


def _has_csv_data(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            next(reader, None)
            return next(reader, None) is not None
    except (OSError, csv.Error, UnicodeError):
        return False


def _read_dict_rows(path: Path) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return [dict(row) for row in csv.DictReader(handle)]
    except (OSError, csv.Error, UnicodeError):
        return []


def _recorded_limit(root: Path, category: str, errors: Iterable[dict[str, Any]] | None) -> tuple[str, str] | None:
    scope = CATEGORY_QUERY_SCOPES.get(category, {})
    query_names = set(scope.get("queries") or ()) or {category}
    support_rows = _read_dict_rows(root / "02_Server_Database" / "MSSQL_FEATURE_SUPPORT_OVERVIEW.csv")
    for row in support_rows:
        actual_names = {
            str(row.get("query_name") or "").strip().casefold(),
            str(row.get("feature_family") or "").strip().casefold(),
        }
        if not ({name.casefold() for name in query_names} & actual_names):
            continue
        status = str(row.get("status") or "").upper()
        if status in {"UNSUPPORTED", "INACCESSIBLE", "DISABLED"}:
            state = "SKIPPED_BY_MODE" if status == "DISABLED" else status
            return state, str(row.get("evidence") or f"Feature support recorded {status}.")
    if category == "column_profiles":
        return None
    error_rows = list(errors or _read_dict_rows(root / "00_Run_Metadata" / "DISCOVERY_ERRORS.csv"))
    for row in error_rows:
        query_name = str(row.get("query_name") or "").strip().casefold()
        impact = str(row.get("impact") or "").strip().casefold()
        if query_name in {name.casefold() for name in query_names} and (
            "unavailable" in impact or "access" in impact
        ):
            return "INACCESSIBLE", f"Discovery error recorded category access failure for {category}."
    return None


def infer_availability(
    root: Path, category: str, manifest: dict[str, Any], summary: dict[str, Any],
    errors: Iterable[dict[str, Any]] | None = None, visibility_scope: str = "UNKNOWN",
    *, producer_context: bool = False, mode_context: dict[str, Any] | None = None,
) -> EvidenceAvailability:
    paths, stage = CATEGORY_CONTRACTS[category]
    present = [root / path for path in paths if (root / path).is_file()]
    stage_rows = [row for row in manifest.get("stages", []) if isinstance(row, dict)]
    stage_row = next((row for row in stage_rows if str(row.get("stage")) == stage), None)
    stage_status = str((stage_row or {}).get("status") or "").upper()
    run_status = str(summary.get("status") or "").upper()
    has_observed = any(path.suffix.lower() != ".csv" or _has_csv_data(path) for path in present)

    if category == "column_profiles":
        return _column_profile_availability(
            root,
            stage_status=stage_status,
            stage_reason=str((stage_row or {}).get("reason") or ""),
            errors=list(errors or _read_dict_rows(root / "00_Run_Metadata" / "DISCOVERY_ERRORS.csv")),
            visibility_scope=visibility_scope,
            producer_context=producer_context,
            mode_context=dict(mode_context or {}),
        )

    recorded_limit = _recorded_limit(root, category, errors)
    if recorded_limit:
        state, reason = recorded_limit
        return EvidenceAvailability(
            state, reason, "feature-support-or-discovery-error", bool(present),
            False, has_observed, visibility_scope,
        )

    if stage_status == "SKIPPED_BY_MODE":
        return EvidenceAvailability("SKIPPED_BY_MODE", str(stage_row.get("reason") or "Category excluded by the resolved discovery mode."), "manifest-stage", bool(present))
    if stage_status == "FAILED":
        return EvidenceAvailability("FAILED", "The producing stage failed; artifact contents cannot prove complete absence.", "manifest-stage", bool(present), observed_supported=has_observed)
    for artifact in present:
        if artifact.suffix.casefold() != ".csv":
            continue
        _headers, _rows, invalid = _strict_csv(artifact)
        if invalid:
            return EvidenceAvailability(
                "FAILED", invalid, "artifact-schema-validation", True,
                visibility_scope=visibility_scope,
            )
    if stage_status == "PASS" and len(present) == len(paths):
        if visibility_scope == "UNKNOWN":
            return EvidenceAvailability("AVAILABLE_PARTIAL", "The producing stage passed and every contracted artifact is present, but legacy evidence does not prove a comparable visibility scope.", "legacy-manifest-stage+artifact", True, False, True)
        return EvidenceAvailability("AVAILABLE_COMPLETE", "The producing stage passed, every contracted artifact is present, and the visibility scope is recorded; an empty catalogue is a supported empty result.", "manifest-stage+artifact", True, True, True, visibility_scope)
    if stage_status == "PASS":
        return EvidenceAvailability("AVAILABLE_PARTIAL", "The producing stage passed but one or more contracted artifacts are missing.", "manifest-stage+artifact", bool(present), False, has_observed)
    if has_observed:
        return EvidenceAvailability("AVAILABLE_PARTIAL", "Rows are observable, but this legacy/partial run has no completed-stage proof for category-wide absence.", "legacy-artifact-inference", True, False, True)
    if present:
        return EvidenceAvailability("UNKNOWN_LEGACY", "Artifact exists but is empty/header-only and no completed-stage evidence proves it is a queried empty result rather than a placeholder.", "legacy-artifact-inference", True)
    if run_status in {"FAILED", "CANCELLED", "PARTIAL", "RUNNING", "INITIALIZING"}:
        return EvidenceAvailability("NOT_STARTED", f"No artifact or completed-stage evidence is present in a {run_status or 'partial'} run.", "run-status-inference", False)
    return EvidenceAvailability("UNKNOWN_LEGACY", "No artifact or category-level execution evidence is available.", "legacy-artifact-inference", False)


def build_availability_document(
    root: Path, stages: Iterable[dict[str, Any]], *, run_status: str,
    errors: Iterable[dict[str, Any]] = (), visibility_scope: str = "UNKNOWN",
    disabled_categories: Iterable[str] = (), mode_context: dict[str, Any] | None = None,
    source_identity: dict[str, Any] | None = None,
) -> dict[str, Any]:
    manifest = {"stages": list(stages)}
    summary = {"status": run_status}
    categories: dict[str, dict[str, Any]] = {}
    disabled = set(disabled_categories)
    for category in CATEGORY_CONTRACTS:
        if category in disabled:
            paths, _stage = CATEGORY_CONTRACTS[category]
            decision = EvidenceAvailability("SKIPPED_BY_MODE", "Category disabled by resolved run configuration.", "resolved-configuration", any((root / path).is_file() for path in paths), False, False, visibility_scope)
        else:
            decision = infer_availability(
                root, category, manifest, summary, errors, visibility_scope,
                producer_context=True, mode_context=mode_context,
            )
        categories[category] = {
            **decision.as_dict(),
            "visibility_scope": visibility_scope,
        }
    return {
        "schema_version": SCHEMA_VERSION,
        "compatibility": {
            "reader_policy": "v2 row/field evidence required for metric comparisons",
            "legacy_policy": "v1/missing contracts are read-only and conservative; no in-place upgrade",
        },
        "source_identity": dict(source_identity or {}),
        "categories": categories,
    }


def coerce_availability(value: Any) -> EvidenceAvailability:
    if isinstance(value, EvidenceAvailability):
        return value
    if isinstance(value, bool):
        return EvidenceAvailability("AVAILABLE_COMPLETE" if value else "NOT_AVAILABLE", "Legacy boolean availability supplied by caller.", "legacy-api", value, value, value)
    if isinstance(value, dict):
        state = str(value.get("state") or "UNKNOWN_LEGACY")
        identity_coverage = value.get("identity_coverage")
        row_evidence = value.get("row_evidence")
        query_context = value.get("query_context")
        return EvidenceAvailability(
            state, str(value.get("reason") or "No reason recorded."), str(value.get("provenance") or "unknown"),
            bool(value.get("artifact_present")), bool(value.get("absence_supported", state in COMPLETE_STATES)),
            bool(value.get("observed_supported", state in OBSERVED_STATES)), str(value.get("visibility_scope") or "UNKNOWN"),
            dict(identity_coverage) if isinstance(identity_coverage, dict) else {},
            tuple(dict(item) for item in row_evidence) if isinstance(row_evidence, list) and all(isinstance(item, dict) for item in row_evidence) else (),
            dict(query_context) if isinstance(query_context, dict) else {},
        )
    return EvidenceAvailability("UNKNOWN_LEGACY", "Availability was not supplied.", "default", False)
