"""Comparison orchestration across two or three actual run snapshots."""

from __future__ import annotations

from dataclasses import dataclass, replace
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from typing import Any

from .diff import compare_rows, index_rows
from contextlib import ExitStack

from .loaders import RunSnapshot, admit_run
from ..agent_evidence import AGENT_EVIDENCE_SCHEMA
from ..csv_contract import CsvContractError
from .availability import EvidenceAvailability, rejected_evidence
from .source_identity import build_pair_contexts
from .budgets import DEFAULT_LIMITS, ComparisonBudget, ComparisonLimits, apply_budget, wire_size
from .process_limits import comparison_slot


@dataclass(frozen=True, slots=True)
class CatalogueSpec:
    path: str
    keys: tuple[str, ...]
    fields: tuple[str, ...]
    numeric: tuple[str, ...] = ()
    definition: str | None = None
    diagnostics: tuple[str, ...] = ()
    nullable_keys: tuple[str, ...] = ()


CATALOGUES: dict[str, CatalogueSpec] = {
    "schemas": CatalogueSpec("03_Schemas/SCHEMA_CATALOGUE.csv", ("schema_name",), ("owner_name",)),
    "tables": CatalogueSpec("04_Tables/TABLE_CATALOGUE.csv", ("schema_name", "object_name"), ("temporal_type_desc", "is_memory_optimized", "inferred_category")),
    "columns": CatalogueSpec("05_Columns/COLUMN_CATALOGUE.csv", ("schema_name", "object_name", "column_name"), ("data_type", "max_length", "precision", "scale", "is_nullable", "is_identity", "is_computed"), ("max_length", "precision", "scale")),
    "primary_keys": CatalogueSpec("06_Keys_Relationships/PRIMARY_KEYS.csv", ("schema_name", "object_name", "constraint_name", "key_ordinal"), ("column_name", "is_descending_key")),
    "foreign_keys": CatalogueSpec("06_Keys_Relationships/FOREIGN_KEYS.csv", ("source_schema", "source_object", "constraint_name", "constraint_column_id"), ("source_column", "target_schema", "target_object", "target_column", "delete_action", "update_action", "is_disabled", "is_not_trusted")),
    "inferred_relationships": CatalogueSpec("06_Keys_Relationships/INFERRED_RELATIONSHIPS.csv", ("source_schema", "source_object", "source_column", "target_schema", "target_object", "target_column"), ("classification", "confidence", "evidence")),
    "indexes": CatalogueSpec("07_Indexes_Constraints/INDEX_CATALOGUE.csv", ("schema_name", "object_name", "index_name", "column_ordinal"), ("column_name", "key_ordinal", "is_included_column", "is_unique", "filter_definition", "is_disabled")),
    "constraints": CatalogueSpec("07_Indexes_Constraints/CONSTRAINT_CATALOGUE.csv", ("schema_name", "object_name", "constraint_name", "column_name"), ("constraint_type", "definition", "is_disabled", "is_not_trusted"), nullable_keys=("column_name",)),
    "views": CatalogueSpec("08_Views/VIEW_CATALOGUE.csv", ("schema_name", "object_name"), ("definition_sha256",), (), "definition_sanitized"),
    "procedures": CatalogueSpec("09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", ("schema_name", "object_name"), ("definition_sha256",), (), "definition_sanitized"),
    "functions": CatalogueSpec("10_Functions/FUNCTION_CATALOGUE.csv", ("schema_name", "object_name"), ("definition_sha256",), (), "definition_sanitized"),
    "triggers": CatalogueSpec("11_Triggers/TRIGGER_CATALOGUE.csv", ("parent_schema_name", "object_name"), ("definition_sha256", "is_disabled"), (), "definition_sanitized"),
    "synonyms": CatalogueSpec("12_Synonyms_Sequences/SYNONYM_CATALOGUE.csv", ("schema_name", "object_name"), ("base_object_name",)),
    "sequences": CatalogueSpec("12_Synonyms_Sequences/SEQUENCE_CATALOGUE.csv", ("schema_name", "object_name"), ("data_type", "start_value", "increment_value", "minimum_value", "maximum_value", "is_cycling")),
    "row_counts": CatalogueSpec(
        "04_Tables/TABLE_SIZE_PROFILE.csv", ("schema_name", "object_name"),
        ("row_count",), ("row_count",), None, ("row_count_type",),
    ),
    "table_sizes": CatalogueSpec("04_Tables/TABLE_SIZE_PROFILE.csv", ("schema_name", "object_name"), ("reserved_kb", "used_kb", "data_kb", "index_kb"), ("reserved_kb", "used_kb", "data_kb", "index_kb")),
    "table_shapes": CatalogueSpec(
        "04_Tables/TABLE_SHAPE_PROFILE.csv", ("schema_name", "object_name"),
        ("row_count", "column_count", "nullable_columns", "identity_columns", "computed_columns"),
        ("row_count", "column_count", "nullable_columns", "identity_columns", "computed_columns"),
        None, ("row_count_type",),
    ),
    "column_profiles": CatalogueSpec(
        "13_Data_Profiling/COLUMN_PROFILE.csv",
        ("schema_name", "object_name", "column_name"),
        ("null_percent", "distinct_count", "minimum_value", "maximum_value"),
        ("null_percent", "distinct_count"), None, ("profile_status", "extrema_status"),
    ),
    "dependencies": CatalogueSpec("15_Lineage/OBJECT_DEPENDENCIES.csv", ("source_schema", "source_object", "target_database", "target_schema", "target_object", "target_column"), ("source_type", "operation", "evidence"), nullable_keys=("target_database", "target_schema", "target_column")),
    "lineage": CatalogueSpec("15_Lineage/LINEAGE_EDGES.csv", ("source_schema", "source_object", "source_column", "target_schema", "target_object", "target_column"), ("relationship", "lineage_type", "confidence"), nullable_keys=("source_column", "target_schema", "target_column")),
    "pipelines": CatalogueSpec("16_Pipelines/PIPELINE_CATALOGUE.csv", ("origin", "source", "destination"), ("transformation", "schedule", "classification", "confidence")),
    "risks": CatalogueSpec("18_Risks_Uncertainties/RISK_AND_UNCERTAINTY_REGISTER.csv", ("category", "object_context", "observation"), ("severity", "evidence_type", "uncertainty"), nullable_keys=("object_context",)),
    "errors": CatalogueSpec("00_Run_Metadata/DISCOVERY_ERRORS.csv", ("prompt", "stage", "schema_name", "object_name", "query_name"), ("error_type", "impact", "continuation"), nullable_keys=("schema_name", "object_name", "query_name")),
    "sql_agent_jobs": CatalogueSpec("16_Pipelines/SQL_AGENT_JOB_CATALOGUE.csv", ("job_name", "step_id"), ("step_name", "subsystem", "database_name", "command_sha256", "job_enabled", "command_classification")),
    "database_files": CatalogueSpec("02_Server_Database/DATABASE_FILES.csv", ("file_name",), ("file_type", "filegroup_name", "state_desc", "size_kb", "max_size_kb", "growth", "is_percent_growth", "is_read_only"), ("size_kb", "max_size_kb", "growth")),
    "filegroups": CatalogueSpec("02_Server_Database/FILEGROUP_CATALOGUE.csv", ("filegroup_name",), ("type_desc", "is_default", "is_read_only", "file_count", "total_size_kb"), ("file_count", "total_size_kb")),
    "partition_functions": CatalogueSpec("07_Indexes_Constraints/PARTITION_FUNCTIONS.csv", ("function_name", "parameter_id"), ("type_desc", "boundary_value_on_right", "fanout", "type_schema_name", "data_type", "max_length", "precision", "scale"), ("fanout",)),
    "partition_schemes": CatalogueSpec("07_Indexes_Constraints/PARTITION_SCHEMES.csv", ("scheme_name", "destination_id"), ("function_name", "destination_data_space_id", "filegroup_name")),
    "partition_compression": CatalogueSpec("04_Tables/PARTITION_COMPRESSION.csv", ("schema_name", "object_name", "index_name", "partition_number"), ("row_count", "data_compression", "data_space_name"), ("row_count",)),
    "user_defined_types": CatalogueSpec("05_Columns/USER_DEFINED_TYPES.csv", ("type_schema_name", "type_name"), ("system_type_name", "max_length", "precision", "scale", "collation_name", "is_nullable", "is_table_type", "is_assembly_type"), ("max_length", "precision", "scale")),
    "statistics": CatalogueSpec("07_Indexes_Constraints/STATISTICS_CATALOGUE.csv", ("schema_name", "object_name", "statistics_name", "stats_column_id"), ("auto_created", "user_created", "no_recompute", "has_filter", "filter_definition", "column_id", "column_name")),
    "fulltext_catalogs": CatalogueSpec("07_Indexes_Constraints/FULLTEXT_CATALOGUES.csv", ("catalog_name",), ("is_default", "is_accent_sensitivity_on", "is_importing")),
    "fulltext_indexes": CatalogueSpec("07_Indexes_Constraints/FULLTEXT_INDEXES.csv", ("schema_name", "object_name"), ("unique_index_name", "catalog_name", "is_enabled", "change_tracking_state", "has_crawl_completed", "crawl_type")),
    "cdc_status": CatalogueSpec("02_Server_Database/CDC_STATUS.csv", ("scope", "schema_name", "object_name"), ("is_cdc_enabled", "is_tracked_by_cdc"), nullable_keys=("schema_name", "object_name")),
    "change_tracking_status": CatalogueSpec("02_Server_Database/CHANGE_TRACKING_STATUS.csv", ("scope", "schema_name", "object_name"), ("is_auto_cleanup_on", "retention_period", "retention_period_units", "is_track_columns_updated_on", "begin_version", "cleanup_version", "min_valid_version"), ("retention_period", "begin_version", "cleanup_version", "min_valid_version"), nullable_keys=("schema_name", "object_name")),
    "database_scoped_configurations": CatalogueSpec("02_Server_Database/DATABASE_SCOPED_CONFIGURATIONS.csv", ("configuration_name",), ("configured_value", "value_for_secondary")),
    "xml_schema_collections": CatalogueSpec("05_Columns/XML_SCHEMA_COLLECTIONS.csv", ("schema_name", "collection_name"), ("modify_date",)),
    "security_principals": CatalogueSpec("02_Server_Database/SECURITY_PRINCIPALS.csv", ("principal_name_sha256",), ("principal_type", "authentication_type", "default_schema_name", "modify_date", "is_fixed_role")),
    "external_read_safety": CatalogueSpec("04_Tables/EXTERNAL_TABLES.csv", ("schema_name", "object_name"), ()),
    "row_level_security_read_safety": CatalogueSpec("04_Tables/SECURITY_PREDICATES.csv", ("target_schema", "target_object", "policy_schema", "policy_name", "predicate_type", "operation_desc"), ("is_enabled",)),
    "mssql_feature_support": CatalogueSpec("02_Server_Database/MSSQL_FEATURE_SUPPORT_OVERVIEW.csv", ("query_name",), ("feature_family", "status", "row_count", "evidence"), ("row_count",)),
}


def summarize_rows(rows: list[dict[str, Any]], *, scope: str, category: str | None = None) -> dict[str, Any]:
    """Return explicit, arithmetically checkable row and event totals."""
    primary = Counter(str(row.get("status") or "UNKNOWN") for row in rows)
    intervals = Counter(
        str(status)
        for row in rows
        for status in (row.get("intervals") or {}).values()
    )
    events = Counter(
        str(event)
        for row in rows
        for event in (row.get("timeline_events") or ())
    )
    result: dict[str, Any] = {
        "scope": scope,
        "row_count": len(rows),
        "primary_status_counts": dict(sorted(primary.items())),
        "interval_status_occurrences": dict(sorted(intervals.items())),
        "timeline_event_occurrences": dict(sorted(events.items())),
        "counting_note": "Primary status counts sum to row_count. Interval and timeline counts are event occurrences and may exceed row_count.",
    }
    if category is not None:
        result["category"] = category
    return result


def _text_record(snapshot: RunSnapshot, path: str) -> list[dict[str, Any]]:
    text = snapshot.text(path)
    if text is None: return []
    return [{"document": path, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "text": text}]


def _flatten_metrics(value: Any, prefix: str = "") -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if isinstance(value, dict):
        for key, item in sorted(value.items()):
            name = f"{prefix}.{key}" if prefix else str(key)
            rows.extend(_flatten_metrics(item, name))
    elif isinstance(value, (str, int, Decimal, bool)) or value is None:
        kind = "BOOLEAN" if isinstance(value, bool) else (
            "NUMBER" if isinstance(value, (int, Decimal)) else "TEXT" if isinstance(value, str) else "UNAVAILABLE"
        )
        rows.append({"metric": prefix, "value": value, "value_kind": kind})
    else:
        raise ValueError("Summary metrics contain an unsupported value shape")
    return rows


def _type_records(rows: list[dict[str, Any]], *, complete: bool) -> list[dict[str, Any]]:
    counts = Counter(row["data_type"] for row in rows)
    return [{"data_type": name, "column_count": count if complete else None} for name, count in sorted(counts.items())]


DEFINITION_CATEGORIES = {
    "views": ("VIEW", "schema_name"),
    "procedures": ("PROCEDURE", "schema_name"),
    "functions": ("FUNCTION", "schema_name"),
    "triggers": ("TRIGGER", "parent_schema_name"),
}


def _definition_records(
    labelled_rows: dict[str, dict[str, list[dict[str, Any]]]],
    categories: dict[str, Any], label: str,
) -> list[dict[str, Any]]:
    return [
        {**row, "object_type": object_type, "schema_name": row[schema_field]}
        for name, (object_type, schema_field) in DEFINITION_CATEGORIES.items()
        if categories[name]["availability_evidence"][label]["observed_supported"]
        and categories[name]["availability_evidence"][label]["state"] in {"AVAILABLE_COMPLETE", "AVAILABLE_PARTIAL"}
        for row in labelled_rows[name][label]
    ]


def _catalogue_rows(
    snapshot: RunSnapshot, category: str, spec: CatalogueSpec,
) -> tuple[list[dict[str, Any]], EvidenceAvailability]:
    decision = snapshot.evidence_availability(category)
    if decision.provenance == "legacy-agent-privacy" or decision.state == "SKIPPED_BY_MODE":
        return [], decision
    try:
        rows = snapshot.csv(spec.path)
    except (CsvContractError, csv.Error, UnicodeError):
        return [], rejected_evidence(decision, "The catalogue CSV is malformed or unreadable.")
    if snapshot.exists(spec.path):
        required = set(spec.keys) - set(spec.nullable_keys)
        if category == "columns":
            required.add("data_type")
        if not required.issubset(snapshot.csv_headers(spec.path)):
            return rows, rejected_evidence(decision, "The catalogue is missing required identity or type fields.")
    _, invalid = index_rows(rows, spec.keys, spec.nullable_keys)
    if category in {"row_counts", "table_shapes"} and any(row.get("row_count_type") == "EXACT" for row in rows):
        try:
            errors = snapshot.csv("00_Run_Metadata/DISCOVERY_ERRORS.csv")
        except (CsvContractError, csv.Error, UnicodeError):
            return rows, rejected_evidence(decision, "Exact-count error evidence is malformed.")
        failures = {
            (row.get("schema_name"), row.get("object_name")) for row in errors
            if row.get("stage") == "exact_row_count"
        }
        rows = [
            {**row, "exact_count_status": "ERROR_RECORDED"}
            if row.get("row_count_type") == "EXACT" and (row.get("schema_name"), row.get("object_name")) in failures
            else row
            for row in rows
        ]
    if category == "columns" and any(not str(row.get("data_type") or "").strip() for row in rows):
        invalid = "The column catalogue contains an unobserved SQL data type."
    if invalid:
        decision = rejected_evidence(decision, invalid)
    return rows, decision


def _availability_status(availability: dict[str, EvidenceAvailability]) -> str:
    if all(item.absence_supported for item in availability.values()): return "AVAILABLE"
    if any(item.can_observe or item.artifact_present or item.state == "FAILED" for item in availability.values()): return "NOT_COMPARABLE"
    return "NOT_AVAILABLE"


def _category_payload(path: str, compared: list[dict[str, Any]], availability: dict[str, EvidenceAvailability]) -> dict[str, Any]:
    return {
        "path": path, "rows": compared, "count": len(compared),
        "availability": {label: item.artifact_present for label, item in availability.items()},
        "availability_evidence": {label: item.as_dict() for label, item in availability.items()},
        "availability_legacy_semantics": "artifact_present_only; use availability_evidence for comparison decisions",
        "status": _availability_status(availability),
    }


RESULT_SCHEMA_VERSION = 7


def compare_run_paths(
    runs: list[RunSnapshot | str], *, limits: ComparisonLimits = DEFAULT_LIMITS,
) -> dict[str, Any]:
    if len(runs) not in {2, 3}:
        raise ValueError("Select exactly two or three runs")
    budget = ComparisonBudget(limits)
    with comparison_slot(), apply_budget(budget), ExitStack() as stack:
        admitted = [stack.enter_context(admit_run(item)) for item in runs]
        result = _compare_snapshots([snapshot for snapshot, _ in admitted])
        wire_size(result, limits.result_bytes)
        for _, frozen in admitted:
            frozen.verify_unchanged(check=budget.check)
        budget.check()
        return result


def _compare_snapshots(snapshots: list[RunSnapshot]) -> dict[str, Any]:
    labels = ["A", "B", "C"][:len(snapshots)]
    source_identities = {
        label: snapshot.source_identity()
        for label, snapshot in zip(labels, snapshots, strict=True)
    }
    pair_contexts = build_pair_contexts(
        labels, source_identities,
        {label: snapshot.manifest.get("lifecycle", {}) for label, snapshot in zip(labels, snapshots, strict=True)},
    )
    run_meta = {
        label: {
            **snapshot.summary, "label": snapshot.label,
            "path": str(snapshot.root), "origin": snapshot.origin,
            "source_identity": source_identities[label],
        }
        for label, snapshot in zip(labels, snapshots, strict=True)
    }
    warnings = []
    if any(item.get("intent") == "CROSS_SOURCE_STRUCTURAL" for item in pair_contexts.values()):
        warnings.append("Mixed databases / Cross-source structural comparison: matching logical names do not prove business equivalence, migration, or causality.")
    if any(item.get("intent") == "UNCERTAIN_SOURCE" for item in pair_contexts.values()):
        warnings.append("One or more source identities are legacy or unknown; observed fields remain usable, but chronology and absence are conservative.")
    if any(
        identity.get("verified_catalogue_scope") is not True
        or identity["coverage_evidence"].get("state") != "CAPABILITY_OBSERVED"
        or identity["coverage_evidence"].get("database_owner_context") != "GRANTED"
        for identity in source_identities.values()
    ):
        warnings.append("One or more runs lack verified unrestricted catalogue visibility. Matching observed fields remain comparable, and absence requires source-local query proof.")
    if len({str(snapshot.summary.get('mode')) for snapshot in snapshots}) > 1: warnings.append("Discovery modes differ; unavailable evidence may not be comparable.")
    categories: dict[str, Any] = {}
    catalogue_rows: dict[str, dict[str, list[dict[str, Any]]]] = {}
    catalogue_availability: dict[str, dict[str, EvidenceAvailability]] = {}
    for name, spec in CATALOGUES.items():
        inputs = [_catalogue_rows(snapshot, name, spec) for snapshot in snapshots]
        rows = dict(zip(labels, (item[0] for item in inputs), strict=True))
        availability = dict(zip(labels, (item[1] for item in inputs), strict=True))
        catalogue_rows[name], catalogue_availability[name] = rows, availability
        if name == "column_profiles" and any(
            row.get("extrema_semantics_version") != "native-sql-v1"
            for records in rows.values() for row in records
        ):
            warnings.append("Column-profile extrema with legacy lexical/unknown provenance do not support exact comparison.")
        compared = compare_rows(
            rows, spec.keys, spec.fields, spec.numeric,
            definition_field=spec.definition, availability=availability,
            diagnostic_fields=spec.diagnostics, nullable_keys=spec.nullable_keys,
            require_field_evidence=name == "column_profiles",
            compatibility_companions={"row_count": ("row_count_type",)} if name in {"row_counts", "table_shapes"} else None,
            pair_contexts=pair_contexts,
            definition_fingerprint_contract=name in DEFINITION_CATEGORIES,
        )
        categories[name] = _category_payload(spec.path, compared, availability)
    summary_path = "02_Server_Database/DATABASE_SUMMARY_METRICS.json"
    summary_availability = {}
    summary_rows = {}
    for label, snapshot in zip(labels, snapshots, strict=True):
        decision = snapshot.evidence_availability("database_summary")
        try:
            document = snapshot.json(summary_path, exact_numbers=True)
            if document is not None and not isinstance(document, dict):
                raise ValueError("Summary metrics must be a JSON object")
            summary_rows[label] = _flatten_metrics(document or {})
            _, invalid = index_rows(summary_rows[label], ("metric",))
            if invalid:
                decision = rejected_evidence(decision, invalid)
        except (ValueError, UnicodeError, RecursionError):
            summary_rows[label] = []
            decision = rejected_evidence(decision, "The summary metric artifact is malformed or ambiguous.")
        summary_availability[label] = decision
    summary_compared = compare_rows(
        summary_rows, ("metric",), ("value",), ("value",),
        availability=summary_availability, pair_contexts=pair_contexts,
        compatibility_companions={"value": ("value_kind",)}, mixed_numeric_fields=("value",),
        unavailable_blank_fields=("value",),
    )
    categories["database_summary"] = _category_payload(summary_path, summary_compared, summary_availability)

    types_availability = {}
    type_rows = {}
    for label, snapshot in zip(labels, snapshots, strict=True):
        decision = snapshot.evidence_availability("data_types")
        columns = catalogue_availability["columns"][label]
        if columns.state == "FAILED":
            decision = rejected_evidence(decision, "The source column catalogue is rejected.")
        elif not columns.can_observe and not (columns.absence_supported and columns.state == "AVAILABLE_COMPLETE"):
            decision = columns
        types_availability[label] = decision
        type_rows[label] = _type_records(
            catalogue_rows["columns"][label], complete=columns.absence_supported and decision.absence_supported,
        ) if columns.can_observe and decision.can_observe else []
    types_compared = compare_rows(type_rows, ("data_type",), ("column_count",), ("column_count",), availability=types_availability, pair_contexts=pair_contexts)
    categories["data_types"] = _category_payload(CATALOGUES["columns"].path, types_compared, types_availability)

    definition_availability = {}
    for label, snapshot in zip(labels, snapshots, strict=True):
        decision = snapshot.evidence_availability("definition_hashes")
        inputs = [catalogue_availability[name][label] for name in DEFINITION_CATEGORIES]
        if any(item.state == "FAILED" and item.artifact_present for item in inputs):
            decision = rejected_evidence(decision, "A source programmable-object catalogue is rejected.")
        elif decision.absence_supported and not all(item.absence_supported for item in inputs):
            decision = replace(decision, state="AVAILABLE_PARTIAL", absence_supported=False)
        definition_availability[label] = decision
    definition_rows = {label: _definition_records(catalogue_rows, categories, label) for label in labels}
    definition_compared = compare_rows(
        definition_rows, ("object_type", "schema_name", "object_name"), ("definition_sha256",),
        definition_field="definition_sanitized", availability=definition_availability,
        pair_contexts=pair_contexts, definition_fingerprint_contract=True,
    )
    categories["definition_hashes"] = _category_payload("programmable object catalogues", definition_compared, definition_availability)

    for name, path in {"data_quality": "17_Data_Quality/DATA_QUALITY_SUMMARY.md", "coverage": "00_Run_Metadata/DISCOVERY_COVERAGE.md"}.items():
        rows = {}
        availability = {}
        for label, snapshot in zip(labels, snapshots, strict=True):
            decision = snapshot.evidence_availability(name)
            try:
                rows[label] = _text_record(snapshot, path)
            except UnicodeError:
                rows[label] = []
                decision = rejected_evidence(decision, "The report artifact is not valid UTF-8.")
            availability[label] = decision
        compared = compare_rows(rows, ("document",), ("sha256",), definition_field="text", availability=availability, pair_contexts=pair_contexts)
        categories[name] = _category_payload(path, compared, availability)
    for payload in categories.values():
        for row in payload["rows"]:
            row["databases"] = [
                snapshot.database
                for label, snapshot in zip(labels, snapshots, strict=True)
                if row.get("runs", {}).get(label) is not None
            ]
    all_rows: list[dict[str, Any]] = []
    for name, payload in categories.items():
        payload["summary"] = summarize_rows(payload["rows"], scope="CATEGORY_ALL_ROWS", category=name)
        all_rows.extend(payload["rows"])
    summary = summarize_rows(all_rows, scope="GLOBAL_ALL_CATEGORY_ROWS")
    summary["category_count"] = len(categories)
    summary["category_row_counts"] = {name: payload["count"] for name, payload in categories.items()}
    summary["scope_note"] = "Every displayed/exported category row is counted once. Analytical categories may intentionally describe overlapping source evidence."
    return {
        "sql_agent_evidence_schema": AGENT_EVIDENCE_SCHEMA,
        "schema_version": RESULT_SCHEMA_VERSION,
        "numeric_delta_representation": "exact-decimal-and-json-safe-number-v1",
        "source_identity_schema": "comparison-source-identity-v1",
        "definition_fingerprint_schema": "sql-definition-exact-v1",
        "pair_contexts": pair_contexts,
        "runs": run_meta,
        "warnings": warnings,
        "semantic_note": "Structural evidence only. Same-source ADDED/REMOVED and cross-source ONLY_IN_A/B require positive complete absence proof. PRESENT_ONLY_ON_A/B_OBSERVED means presence is known but absence is not. Versioned definition fingerprints compare exact captured text, not SQL semantics or behavior. The comparison does not infer cause, migration, business equivalence, or cross-source chronology.",
        "summary": summary,
        "categories": categories,
    }
