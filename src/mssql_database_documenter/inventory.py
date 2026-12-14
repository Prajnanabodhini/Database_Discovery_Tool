"""Metadata-only inventory runner with isolated, reproducible output."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
from typing import Iterable

from . import __version__
from .config import Settings
from .metadata.support import FEATURE_SUPPORT_HEADERS, feature_support_markdown, is_unsupported_metadata_error, support_record
from .mode_policy import resolve_mode_policy
from .connection import connect
from .lifecycle import evaluate_lifecycle, inventory_stage_plan
from .path_safety import (
    UnsafeDestinationError,
    ensure_contained_directory,
    is_reparse_point,
    path_exists_no_follow,
)
from .queries import METADATA_QUERIES, SECURITY_METADATA_QUERIES, QuerySpec
from .redaction import redact_text
from .safety import ReadOnlyCursor, validate_read_only_sql


OUTPUT_FOLDERS = (
    "00_Run_Metadata", "01_Executive_Summary", "02_Server_Database", "03_Schemas",
    "04_Tables", "05_Columns", "06_Keys_Relationships", "07_Indexes_Constraints",
    "08_Views", "09_Stored_Procedures", "10_Functions", "11_Triggers",
    "12_Synonyms_Sequences", "13_Data_Profiling", "14_Samples", "15_Lineage",
    "16_Pipelines", "17_Data_Quality", "18_Risks_Uncertainties", "19_Diagrams",
    "20_Object_Documentation", "21_HTML_Report", "99_Git_Handoff",
)
ERROR_COLUMNS = (
    "stage", "database", "schema_name", "object_name", "query_name", "error_type",
    "sanitized_message", "impact", "continuation",
)


@dataclass(frozen=True, slots=True)
class InventoryResult:
    database: str
    run_directory: Path
    query_count: int
    error_count: int
    row_counts: dict[str, int]


def safe_path_component(value: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9._ -]+", "_", value).strip(" .")
    return (clean or "unnamed_database")[:100]


def _new_run_directory(output_root: Path, database: str) -> tuple[str, Path]:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    database_component = safe_path_component(database)
    base = ensure_contained_directory(output_root, (database_component,))
    suffix = 0
    while True:
        leaf = f"run_{timestamp}" if suffix == 0 else f"run_{timestamp}_{suffix:02d}"
        candidate = base / leaf
        if path_exists_no_follow(candidate):
            suffix += 1
            continue
        try:
            candidate.mkdir(exist_ok=False)
        except FileExistsError:
            # A concurrent creator won this name. Revalidate the parent and
            # reserve the next contained name without following the new entry.
            base = ensure_contained_directory(output_root, (database_component,))
            suffix += 1
            continue
        if is_reparse_point(candidate):
            raise UnsafeDestinationError("New run directory became a link or reparse point")
        resolved = ensure_contained_directory(
            output_root, (database_component, leaf), create=False,
        )
        # Reserve only the truthful run root. Evidence subfolders are created
        # by their writers when the corresponding stage produces them.
        return leaf.removeprefix("run_"), resolved


def _write_csv(path: Path, columns: Iterable[str], rows: list[dict[str, object]]) -> None:
    headers = list(columns)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _fetch(cursor: ReadOnlyCursor, query: QuerySpec) -> list[dict[str, object]]:
    validate_read_only_sql(query.sql)
    cursor.execute(query.sql)
    actual_columns = tuple(item[0] for item in cursor.description)
    if query.columns and tuple(name.casefold() for name in actual_columns) != tuple(name.casefold() for name in query.columns):
        raise RuntimeError(
            f"Query {query.name} returned an unexpected schema: {actual_columns!r}"
        )
    return [dict(zip(actual_columns, row, strict=True)) for row in cursor.fetchall()]


def _write_narratives(
    run_directory: Path,
    database: str,
    row_counts: dict[str, int],
    errors: list[dict[str, object]],
    attempted_query_count: int,
) -> None:
    (run_directory / "02_Server_Database").mkdir(parents=True, exist_ok=True)
    (run_directory / "00_Run_Metadata").mkdir(parents=True, exist_ok=True)
    metrics = {
        "database": database,
        "stage": "metadata",
        "catalogue_row_counts": row_counts,
        "query_count": attempted_query_count,
        "successful_query_count": attempted_query_count - len(errors),
        "error_count": len(errors),
    }
    (run_directory / "02_Server_Database" / "DATABASE_SUMMARY_METRICS.json").write_text(
        json.dumps(metrics, indent=2, default=str) + "\n", encoding="utf-8"
    )
    overview_lines = [
        f"# Database Overview — {database}", "", "Evidence classification: FACT from SQL Server catalog queries.", "",
        "This run contains the metadata-only stage. Programmable-object logic, profiling, samples, inferred relationships, lineage, and pipelines have not run yet.", "",
        "## Catalogue row counts", "",
    ]
    overview_lines.extend(f"- `{name}`: {count}" for name, count in sorted(row_counts.items()))
    (run_directory / "02_Server_Database" / "DATABASE_OVERVIEW.md").write_text(
        "\n".join(overview_lines) + "\n", encoding="utf-8"
    )
    coverage_lines = [
        "# Discovery Coverage", "", "## Completed", "",
        f"- Metadata queries attempted: {attempted_query_count}",
        f"- Metadata queries successful: {attempted_query_count - len(errors)}",
        f"- Metadata queries with errors: {len(errors)}", "", "## Not yet run", "",
        "- Static programmable-object analysis", "- Data profiling and samples",
        "- Inferred relationships, cardinality, and orphan validation", "- Lineage and pipeline analysis",
        "- Data-quality and final risk synthesis", "",
        "Absence from this staged run is not evidence that an object category is absent from the database.",
    ]
    (run_directory / "00_Run_Metadata" / "DISCOVERY_COVERAGE.md").write_text(
        "\n".join(coverage_lines) + "\n", encoding="utf-8"
    )


def _write_manifest_and_checksums(
    run_directory: Path,
    run_id: str,
    database: str,
    settings: Settings,
    errors: list[dict[str, object]],
    *,
    status: str | None = None,
    completed_stages: Iterable[str] | None = None,
    stage_status: list[dict[str, object]] | None = None,
) -> None:
    policy = resolve_mode_policy(settings, "metadata")
    configuration = {
        **settings.sanitized(),
        "requested_discovery_mode": settings.discovery_mode,
        "discovery_mode": "metadata",
        "resolved_mode_policy": policy.as_dict(),
    }
    (run_directory / "00_Run_Metadata").mkdir(parents=True, exist_ok=True)
    manifest_path = run_directory / "00_Run_Metadata" / "manifest.json"
    checksum_path = run_directory / "00_Run_Metadata" / "checksums.sha256"
    summary_path = run_directory / "00_Run_Metadata" / "run_summary.json"
    resolved_status = status or ("COMPLETED_WITH_WARNINGS" if errors else "COMPLETED")
    resolved_completed = list(completed_stages) if completed_stages is not None else ["connection", "metadata"]
    phase = (
        resolved_status if resolved_status in {"INITIALIZING", "RUNNING", "CANCELLED"}
        else "SUCCESS" if resolved_status in {"COMPLETED", "COMPLETED_WITH_WARNINGS"}
        else "FAILED"
    )
    lifecycle = evaluate_lifecycle(
        run_kind="direct-inventory",
        intended_operation="metadata-inventory",
        resolved_mode="metadata",
        expected_stage_plan=inventory_stage_plan(),
        stages=list(stage_status or []),
        phase=phase,
        warning_count=len(errors) if phase == "SUCCESS" else max(0, len(errors) - 1),
        stop_reason=(
            "INVENTORY_EXPECTED_STAGE_PLAN_ACCOUNTED" if phase == "SUCCESS"
            else "INVENTORY_STAGE_OR_CONNECTION_FAILURE" if phase == "FAILED"
            else ""
        ),
    )
    resolved_status = str(lifecycle["legacy_status"])
    error_count = len(lifecycle["failed_stage_ids"])
    warning_count = int(lifecycle["warning_count"])
    summary_path.write_text(json.dumps({
        "run_id": run_id, "database": database, "server_alias": settings.sanitized()["server"],
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "mode": "metadata",
        "status": resolved_status, "tool_version": __version__,
        "sql_server_version": "UNKNOWN",
        "sample_rows": policy.sample_row_limit, "exact_row_counts": policy.exact_counts,
        "mask_sensitive_data": settings.profile_mask_sensitive_data,
        "profile_settings": {"sample_rows": policy.sample_row_limit, "include_sample_data": policy.samples, "sample_tables": policy.sample_tables, "sample_views": policy.sample_views, "sample_large_tables": policy.sample_large_tables, "mask_sensitive_data": settings.profile_mask_sensitive_data, "exact_row_counts": policy.exact_counts, "exact_row_count_threshold": policy.exact_count_ceiling, "large_table_threshold": policy.profile_row_threshold},
        "resolved_mode_policy": policy.as_dict(),
        "lifecycle": lifecycle,
        "run_kind": lifecycle["run_kind"],
        "intended_operation": lifecycle["intended_operation"],
        "terminal_state": lifecycle["terminal_state"],
        "operation_status": lifecycle["operation_status"],
        "discovery_completeness": lifecycle["discovery_completeness"],
        "stop_reason": lifecycle["stop_reason"],
        "completed_stage_count": lifecycle["completed_stage_count"],
        "accounted_stage_count": lifecycle["accounted_stage_count"],
        "expected_stage_count": lifecycle["expected_stage_count"],
        "completion_coverage": lifecycle["completion_coverage"],
        "error_count": error_count, "warning_count": warning_count,
        "warning_error_count": error_count + warning_count,
    }, indent=2, default=str) + "\n", encoding="utf-8")
    lifecycle_path = run_directory / "00_Run_Metadata" / "RUN_LIFECYCLE.json"
    lifecycle_path.write_text(
        json.dumps(lifecycle, indent=2, default=str) + "\n", encoding="utf-8"
    )
    existing = sorted(
        path.relative_to(run_directory).as_posix()
        for path in run_directory.rglob("*")
        if path.is_file()
    )
    files = sorted(set(existing + [
        manifest_path.relative_to(run_directory).as_posix(),
        checksum_path.relative_to(run_directory).as_posix(),
        summary_path.relative_to(run_directory).as_posix(),
    ]))
    manifest = {
        "run_id": run_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "tool": "mssql-database-documenter",
        "tool_version": __version__,
        "python_version": platform.python_version(),
        "configuration": configuration,
        "resolved_mode_policy": policy.as_dict(),
        "database": database,
        "status": resolved_status,
        "lifecycle": lifecycle,
        "run_kind": lifecycle["run_kind"],
        "intended_operation": lifecycle["intended_operation"],
        "terminal_state": lifecycle["terminal_state"],
        "operation_status": lifecycle["operation_status"],
        "discovery_completeness": lifecycle["discovery_completeness"],
        "stop_reason": lifecycle["stop_reason"],
        "expected_stage_plan": lifecycle["expected_stage_plan"],
        "expected_stage_count": lifecycle["expected_stage_count"],
        "completed_stages": resolved_completed,
        "stages": list(stage_status or []),
        "errors": error_count,
        "warnings": [str(item["sanitized_message"]) for item in errors] if phase == "SUCCESS" else [],
        "failure_errors": [str(item["sanitized_message"]) for item in errors] if phase == "FAILED" else [],
        "files": files,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, default=str) + "\n", encoding="utf-8")
    lines = []
    for path in sorted(path for path in run_directory.rglob("*") if path.is_file() and path != checksum_path):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(run_directory).as_posix()}")
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_inventory_control_evidence(
    run_directory: Path,
    run_id: str,
    database: str,
    settings: Settings,
    errors: list[dict[str, object]],
    *,
    status: str,
    completed_stages: Iterable[str],
    stage_status: list[dict[str, object]],
) -> None:
    """Persist a truthful recoverable lifecycle state for every reserved run root."""
    metadata_root = run_directory / "00_Run_Metadata"
    metadata_root.mkdir(parents=True, exist_ok=True)
    _write_csv(metadata_root / "DISCOVERY_ERRORS.csv", ERROR_COLUMNS, errors)
    policy = resolve_mode_policy(settings, "metadata")
    configuration = {
        **settings.sanitized(),
        "requested_discovery_mode": settings.discovery_mode,
        "discovery_mode": "metadata",
        "resolved_mode_policy": policy.as_dict(),
    }
    (metadata_root / "RUN_CONFIGURATION.json").write_text(
        json.dumps(configuration, indent=2, default=str) + "\n", encoding="utf-8"
    )
    (metadata_root / "STAGE_STATUS.json").write_text(
        json.dumps(stage_status, indent=2, default=str) + "\n", encoding="utf-8"
    )
    _write_manifest_and_checksums(
        run_directory, run_id, database, settings, errors,
        status=status,
        completed_stages=completed_stages,
        stage_status=stage_status,
    )


def run_inventory(settings: Settings, database: str) -> InventoryResult:
    database = settings.require_configured_database(database)
    settings = settings.with_database_override(database)
    settings.validate_for_connection()
    run_id, run_directory = _new_run_directory(settings.output_root, database)
    row_counts: dict[str, int] = {}
    errors: list[dict[str, object]] = []
    support_rows: list[dict[str, object]] = []
    sensitive_values = (settings.password, settings.username, settings.server)
    attempted_queries = list(METADATA_QUERIES)
    if settings.discover_security_metadata:
        attempted_queries.extend(SECURITY_METADATA_QUERIES)
    started_utc = datetime.now(timezone.utc).isoformat()
    initial_stages = [
        {"prompt": "03", "stage": "connection", "status": "PENDING", "started_utc": started_utc, "finished_utc": ""},
        {"prompt": "04", "stage": "metadata", "status": "PENDING", "started_utc": "", "finished_utc": ""},
    ]
    _write_inventory_control_evidence(
        run_directory, run_id, database, settings, errors,
        status="INITIALIZING", completed_stages=(), stage_status=initial_stages,
    )

    connection_established = False
    metadata_started_utc = ""
    try:
        with connect(settings, database) as connection:
            connection_established = True
            metadata_started_utc = datetime.now(timezone.utc).isoformat()
            running_stages = [
                {"prompt": "03", "stage": "connection", "status": "PASS", "started_utc": started_utc, "finished_utc": metadata_started_utc},
                {"prompt": "04", "stage": "metadata", "status": "RUNNING", "started_utc": metadata_started_utc, "finished_utc": ""},
            ]
            _write_inventory_control_evidence(
                run_directory, run_id, database, settings, errors,
                status="RUNNING", completed_stages=("connection",), stage_status=running_stages,
            )
            if not settings.discover_security_metadata:
                for query in SECURITY_METADATA_QUERIES:
                    _write_csv(run_directory / query.output_folder / query.output_name, query.columns, [])
                    support_rows.append(support_record(query, row_count=0, state="DISABLED"))

            cursor = ReadOnlyCursor(connection.cursor())
            for query in attempted_queries:
                output_path = run_directory / query.output_folder / query.output_name
                try:
                    rows = _fetch(cursor, query)
                    row_counts[query.name] = len(rows)
                    _write_csv(output_path, query.columns, rows)
                    if query.feature_family:
                        support_rows.append(support_record(query, row_count=len(rows)))
                except Exception as exc:
                    row_counts[query.name] = 0
                    errors.append({
                        "stage": query.stage,
                        "database": database,
                        "schema_name": "",
                        "object_name": "",
                        "query_name": query.name,
                        "error_type": type(exc).__name__,
                        "sanitized_message": redact_text(exc, sensitive_values=sensitive_values),
                        "impact": f"{query.output_name} contains headers only",
                        "continuation": "Independent metadata queries continued",
                    })
                    _write_csv(output_path, query.columns, [])
                    if query.feature_family:
                        state = "UNSUPPORTED" if is_unsupported_metadata_error(exc) else "INACCESSIBLE"
                        support_rows.append(support_record(query, row_count=0, state=state))
    except Exception as exc:
        failure_stage = "metadata" if connection_established else "connection"
        sanitized_message = redact_text(exc, sensitive_values=sensitive_values)
        errors.append({
            "stage": failure_stage,
            "database": database,
            "schema_name": "",
            "object_name": "",
            "query_name": "inventory_runtime" if connection_established else "initial_connection",
            "error_type": type(exc).__name__,
            "sanitized_message": sanitized_message,
            "impact": "Metadata inventory did not complete",
            "continuation": "Run finalized with truthful failure evidence",
        })
        failed_utc = datetime.now(timezone.utc).isoformat()
        failed_stages = [
            {
                "prompt": "03", "stage": "connection",
                "status": "PASS" if connection_established else "FAILED",
                "started_utc": started_utc, "finished_utc": failed_utc,
            },
            {
                "prompt": "04", "stage": "metadata",
                "status": "FAILED" if connection_established else "NOT_STARTED",
                "started_utc": metadata_started_utc, "finished_utc": failed_utc if connection_established else "",
            },
        ]
        _write_inventory_control_evidence(
            run_directory, run_id, database, settings, errors,
            status="PARTIAL" if connection_established else "FAILED",
            completed_stages=("connection",) if connection_established else (),
            stage_status=failed_stages,
        )
        raise RuntimeError(f"Metadata inventory failed: {sanitized_message}") from None

    _write_csv(run_directory / "02_Server_Database" / "MSSQL_FEATURE_SUPPORT_OVERVIEW.csv", FEATURE_SUPPORT_HEADERS, support_rows)
    (run_directory / "02_Server_Database" / "MSSQL_FEATURE_SUPPORT_OVERVIEW.md").write_text(
        feature_support_markdown(support_rows), encoding="utf-8"
    )
    _write_narratives(run_directory, database, row_counts, errors, len(attempted_queries))
    finished_utc = datetime.now(timezone.utc).isoformat()
    final_stages = [
        {"prompt": "03", "stage": "connection", "status": "PASS", "started_utc": started_utc, "finished_utc": metadata_started_utc},
        {"prompt": "04", "stage": "metadata", "status": "PASS", "started_utc": metadata_started_utc, "finished_utc": finished_utc},
    ]
    _write_inventory_control_evidence(
        run_directory, run_id, database, settings, errors,
        status="COMPLETED_WITH_WARNINGS" if errors else "COMPLETED",
        completed_stages=("connection", "metadata"), stage_status=final_stages,
    )
    return InventoryResult(database, run_directory, len(attempted_queries), len(errors), row_counts)
