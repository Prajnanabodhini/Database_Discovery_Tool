"""Category evidence availability contracts and conservative legacy inference."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import csv
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = "comparison-evidence-availability-v1"
COMPLETE_STATES = frozenset({"AVAILABLE_COMPLETE"})
OBSERVED_STATES = frozenset({"AVAILABLE_COMPLETE", "AVAILABLE_PARTIAL"})


@dataclass(frozen=True, slots=True)
class EvidenceAvailability:
    state: str
    reason: str
    provenance: str
    artifact_present: bool
    absence_supported: bool = False
    observed_supported: bool = False
    visibility_scope: str = "UNKNOWN"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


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
    aliases = {
        "external_read_safety": "external_tables",
        "row_level_security_read_safety": "security_predicates",
        "table_shapes": "table_sizes",
        "row_counts": "table_sizes",
    }
    query_name = aliases.get(category, category)
    support_rows = _read_dict_rows(root / "02_Server_Database" / "MSSQL_FEATURE_SUPPORT_OVERVIEW.csv")
    for row in support_rows:
        if query_name not in {str(row.get("query_name") or ""), str(row.get("feature_family") or "")}:
            continue
        status = str(row.get("status") or "").upper()
        if status in {"UNSUPPORTED", "INACCESSIBLE", "DISABLED"}:
            state = "SKIPPED_BY_MODE" if status == "DISABLED" else status
            return state, str(row.get("evidence") or f"Feature support recorded {status}.")
    error_rows = list(errors or _read_dict_rows(root / "00_Run_Metadata" / "DISCOVERY_ERRORS.csv"))
    for row in error_rows:
        haystack = " ".join(str(row.get(field) or "") for field in ("query_name", "stage", "impact")).casefold()
        if query_name.casefold() in haystack and ("unavailable" in haystack or "access" in haystack):
            return "INACCESSIBLE", f"Discovery error recorded category access failure for {query_name}."
    return None


def infer_availability(
    root: Path, category: str, manifest: dict[str, Any], summary: dict[str, Any],
    errors: Iterable[dict[str, Any]] | None = None, visibility_scope: str = "UNKNOWN",
) -> EvidenceAvailability:
    paths, stage = CATEGORY_CONTRACTS[category]
    present = [root / path for path in paths if (root / path).is_file()]
    stage_rows = [row for row in manifest.get("stages", []) if isinstance(row, dict)]
    stage_row = next((row for row in stage_rows if str(row.get("stage")) == stage), None)
    stage_status = str((stage_row or {}).get("status") or "").upper()
    run_status = str(summary.get("status") or "").upper()
    has_observed = any(path.suffix.lower() != ".csv" or _has_csv_data(path) for path in present)

    recorded_limit = _recorded_limit(root, category, errors)
    if recorded_limit:
        state, reason = recorded_limit
        return EvidenceAvailability(state, reason, "feature-support-or-discovery-error", bool(present), False, has_observed)

    if stage_status == "SKIPPED_BY_MODE":
        return EvidenceAvailability("SKIPPED_BY_MODE", str(stage_row.get("reason") or "Category excluded by the resolved discovery mode."), "manifest-stage", bool(present))
    if stage_status == "FAILED":
        return EvidenceAvailability("FAILED", "The producing stage failed; artifact contents cannot prove complete absence.", "manifest-stage", bool(present), observed_supported=has_observed)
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


def build_availability_document(root: Path, stages: Iterable[dict[str, Any]], *, run_status: str, errors: Iterable[dict[str, Any]] = (), visibility_scope: str = "UNKNOWN", disabled_categories: Iterable[str] = ()) -> dict[str, Any]:
    manifest = {"stages": list(stages)}
    summary = {"status": run_status}
    categories: dict[str, dict[str, Any]] = {}
    disabled = set(disabled_categories)
    for category in CATEGORY_CONTRACTS:
        if category in disabled:
            paths, _stage = CATEGORY_CONTRACTS[category]
            decision = EvidenceAvailability("SKIPPED_BY_MODE", "Category disabled by resolved run configuration.", "resolved-configuration", any((root / path).is_file() for path in paths), False, False, visibility_scope)
        else:
            decision = infer_availability(root, category, manifest, summary, errors, visibility_scope)
        categories[category] = {
            **decision.as_dict(),
            "visibility_scope": visibility_scope,
        }
    return {
        "schema_version": SCHEMA_VERSION,
        "categories": categories,
    }


def coerce_availability(value: Any) -> EvidenceAvailability:
    if isinstance(value, EvidenceAvailability):
        return value
    if isinstance(value, bool):
        return EvidenceAvailability("AVAILABLE_COMPLETE" if value else "NOT_AVAILABLE", "Legacy boolean availability supplied by caller.", "legacy-api", value, value, value)
    if isinstance(value, dict):
        state = str(value.get("state") or "UNKNOWN_LEGACY")
        return EvidenceAvailability(
            state, str(value.get("reason") or "No reason recorded."), str(value.get("provenance") or "unknown"),
            bool(value.get("artifact_present")), bool(value.get("absence_supported", state in COMPLETE_STATES)),
            bool(value.get("observed_supported", state in OBSERVED_STATES)), str(value.get("visibility_scope") or "UNKNOWN"),
        )
    return EvidenceAvailability("UNKNOWN_LEGACY", "Availability was not supplied.", "default", False)
