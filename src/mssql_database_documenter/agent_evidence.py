"""Public SQL Agent contract and conservative handling of legacy evidence."""

from collections.abc import Mapping

AGENT_EVIDENCE_SCHEMA = "sql-agent-metadata-v2"
AGENT_OBJECT_DOC_MARKER = f"<!-- {AGENT_EVIDENCE_SCHEMA} -->"
LEGACY_OBJECT_SECTIONS = ("\n## Lineage\n", "\n## Pipeline participation\n", "\n## Pipeline role\n")
JOB_HEADERS = (
    "agent_evidence_schema", "job_name", "job_enabled", "step_id", "step_name",
    "subsystem", "command_sha256", "database_name", "command_classification",
    "invocation_hint", "dynamic_sql_opaque",
)

SQL_AGENT_REFERENCE_HEADERS = (
    "agent_evidence_schema", "job_name", "step_id", "step_name", "subsystem", "source_database", "operation",
    "target_server", "target_database", "target_schema", "target_object", "reference_kind",
    "external_reference", "dynamic_sql_opaque", "evidence", "evidence_class", "confidence",
)

SQL_AGENT_PIPELINE_HEADERS = (
    "agent_evidence_schema", "job_name", "step_id", "step_name", "subsystem", "origin", "source", "transformation",
    "destination", "schedule", "operation", "read_write_evidence", "external_dependency",
    "classification", "confidence", "evidence_class", "reference_kind", "dynamic_sql_opaque",
)

AGENT_CSV_HEADERS = {
    "sql_agent_job_catalogue.csv": JOB_HEADERS,
    "sql_agent_step_references.csv": SQL_AGENT_REFERENCE_HEADERS,
    "sql_agent_pipeline_edges.csv": SQL_AGENT_PIPELINE_HEADERS,
}
AGENT_CSVS = frozenset(AGENT_CSV_HEADERS)
MIXED_CSVS = frozenset({
    "pipeline_catalogue.csv", "lineage_edges.csv", "discovery_errors.csv", "risk_and_uncertainty_register.csv",
})
AGENT_SKIP_REASONS = frozenset({
    "MODE_DISABLED", "DISABLED", "NOT_REQUESTED", "SCOPE_UNAPPROVED", "NOT_REACHED",
})


def public_agent_row(name: str, row: Mapping[str, object], *, current: bool) -> bool:
    """Exclude old Agent rows and diagnostics using stable producer fields."""
    marked = current and row.get("agent_evidence_schema") == AGENT_EVIDENCE_SCHEMA
    if name in AGENT_CSVS:
        return marked and tuple(row) == AGENT_CSV_HEADERS[name] and all(value is not None for value in row.values())
    if name == "pipeline_catalogue.csv":
        origin = str(row.get("origin") or "").casefold()
        return marked or not (row.get("job_name") or row.get("step_id") or origin.startswith("sql agent job:"))
    if name == "lineage_edges.csv":
        return marked or (row.get("source_type") != "SQL_AGENT_STEP" and row.get("source_schema") != "SQL_AGENT")
    if name == "discovery_errors.csv":
        return row.get("query_name") != "sql_agent_jobs"
    if name == "risk_and_uncertainty_register.csv":
        return marked or row.get("category") != "Access or Discovery Limitation"
    return True
