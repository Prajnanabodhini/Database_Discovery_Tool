"""Non-executing projection of explicitly scoped SQL Agent metadata."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
import hashlib
import re
from typing import Any
from uuid import UUID

from ..agent_evidence import AGENT_EVIDENCE_SCHEMA
from ..programmable_queries import SQL_AGENT_COMMAND_BYTE_LIMIT
from ..redaction import redact_text


RAW_COMMAND_FIELD = "command_text_internal"
_DIGEST = re.compile(r"[0-9A-Fa-f]{64}")
_LOCAL_IDENT = r"(?:\[[A-Za-z_][A-Za-z_0-9]{0,127}\]|[A-Za-z_][A-Za-z_0-9]{0,127})"
_LOCAL_NAME = rf"{_LOCAL_IDENT}\s*\.\s*{_LOCAL_IDENT}"
_SELECT = rf"SELECT\s+[^;]+?\s+FROM\s+(?P<read>{_LOCAL_NAME})"
_STATIC = (
    re.compile(_SELECT, re.IGNORECASE),
    re.compile(rf"INSERT\s+INTO\s+(?P<write>{_LOCAL_NAME})\s+{_SELECT}", re.IGNORECASE),
    re.compile(rf"EXEC(?:UTE)?\s+(?P<call>{_LOCAL_NAME})", re.IGNORECASE),
)
_DYNAMIC = re.compile(r"\bsp_executesql\b|\bEXEC(?:UTE)?\s*(?:\(|@)", re.IGNORECASE)
_SUBSYSTEMS = frozenset({"TSQL", "POWERSHELL", "CMDEXEC", "SSIS", "SNAPSHOT", "LOGREADER", "DISTRIBUTION", "MERGE", "QUEUEREADER", "ANALYSISCOMMAND", "ANALYSISQUERY"})
_PROVENANCE = "REGISTERED AGENT CATALOGUE; STATIC LOCAL CATALOGUE MATCH; NEVER EXECUTED"


def _string(value: Any) -> str:
    return value if isinstance(value, str) else ""


def _structural_references(
    command: str, catalog: Mapping[tuple[str, str], str] | None, sensitive: tuple[str, ...],
) -> list[tuple[str, str, str]]:
    # Only simple, whole-statement forms are supported. Quotes, comments,
    # variables, subqueries, arguments and batches are intentionally opaque.
    if any(token in command for token in ("'", '"', "--", "/*", "*/", "(", ")", "@")):
        return []
    statement = command.strip().removesuffix(";").rstrip()
    keywords = re.findall(r"\b(?:SELECT|FROM|JOIN|INTO|USE|UNION|EXCEPT|INTERSECT)\b", statement, re.IGNORECASE)
    if [token.upper() for token in keywords] not in ([], ["SELECT", "FROM"], ["INTO", "SELECT", "FROM"]):
        return []
    for pattern in _STATIC:
        match = pattern.fullmatch(statement)
        if not match:
            continue
        references = []
        for operation, name in match.groupdict().items():
            schema, obj = (part.strip().strip("[]") for part in name.split("."))
            if catalog is not None:
                kind = catalog.get((schema, obj))
                if (operation == "call" and kind != "procedures") or (
                    operation != "call" and kind not in {"tables", "views"}
                ):
                    return []
            if any(redact_text(value, sensitive_values=sensitive) != value for value in (schema, obj)):
                return []
            references.append((operation.upper(), schema, obj))
        return references
    return []


def _reference(
    public: Mapping[str, Any], *, operation: str, schema: str = "", obj: str = "",
) -> dict[str, Any]:
    dynamic = public["dynamic_sql_opaque"]
    observed = bool(obj)
    return {
        "agent_evidence_schema": AGENT_EVIDENCE_SCHEMA,
        "job_name": public["job_name"], "step_id": public["step_id"],
        "step_name": public["step_name"], "subsystem": public["subsystem"],
        "source_database": public["database_name"], "operation": operation,
        "target_server": "", "target_database": public["database_name"] if observed else "",
        "target_schema": schema, "target_object": obj,
        "reference_kind": "TWO_PART" if observed else "DYNAMIC_SQL" if dynamic else "OPAQUE",
        "external_reference": public["subsystem"] != "TSQL",
        "dynamic_sql_opaque": dynamic, "evidence": _PROVENANCE if observed else "TARGET UNKNOWN; NEVER EXECUTED",
        "evidence_class": "INFERENCE", "confidence": "MEDIUM" if observed else "LOW",
    }


def _target_label(reference: Mapping[str, Any]) -> str:
    parts = [
        _string(reference.get("target_server")),
        _string(reference.get("target_database")),
        _string(reference.get("target_schema")),
        _string(reference.get("target_object")),
    ]
    return ".".join(part for part in parts if part) or "UNKNOWN"


def _pipeline_edge(reference: Mapping[str, Any], public_row: Mapping[str, Any]) -> dict[str, Any]:
    operation = _string(reference.get("operation")).upper()
    target = _target_label(reference)
    source = target if operation == "READ" else "UNKNOWN"
    destination = target if operation == "WRITE" else "UNKNOWN"
    transformation = _string(public_row.get("step_name")) or "UNKNOWN"
    if operation == "CALL":
        transformation = f"CALL {target}"
    elif operation == "OPAQUE":
        transformation = _string(public_row.get("invocation_hint")) or "OPAQUE STEP"
    return {
        "agent_evidence_schema": AGENT_EVIDENCE_SCHEMA,
        "job_name": public_row.get("job_name", ""),
        "step_id": public_row.get("step_id", ""),
        "step_name": public_row.get("step_name", ""),
        "subsystem": public_row.get("subsystem", ""),
        "origin": f"SQL Agent job: {public_row.get('job_name', '')}",
        "source": source,
        "transformation": transformation,
        "destination": destination,
        "schedule": "UNKNOWN",
        "operation": operation,
        "read_write_evidence": reference.get("evidence", ""),
        "external_dependency": reference.get("external_reference", False),
        "classification": "OPAQUE_STEP" if operation == "OPAQUE" else "POSSIBLE_PIPELINE",
        "confidence": reference.get("confidence", "LOW"),
        "evidence_class": reference.get("evidence_class", "INFERENCE"),
        "reference_kind": reference.get("reference_kind", ""),
        "dynamic_sql_opaque": reference.get("dynamic_sql_opaque", False),
    }


def analyze_agent_steps(
    rows: Iterable[Mapping[str, Any]], *,
    database: str = "",
    catalog: Mapping[tuple[str, str], str] | None = None,
    static_lineage: bool = True,
    sensitive_values: Iterable[str] = (),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Project finite job facts and optional local static inferences."""
    sensitive = tuple(value for value in sensitive_values if value)
    jobs: list[dict[str, Any]] = []
    references: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    for row in rows:
        step = row.get("step_id")
        if type(step) is not int or not 1 <= step <= 2_147_483_647:
            continue
        job_id = _string(row.get("job_id"))
        try:
            job = f"Job {UUID(job_id)}"
        except ValueError:
            if catalog is not None:
                continue
            job = "Job identity unavailable"
        subsystem = _string(row.get("subsystem")).upper()
        if subsystem not in _SUBSYSTEMS:
            subsystem = "UNKNOWN"
        command = _string(row.get(RAW_COMMAND_FIELD)) if static_lineage and subsystem == "TSQL" else ""
        if command and len(command.encode("utf-16-le", errors="replace")) > SQL_AGENT_COMMAND_BYTE_LIMIT:
            command = ""
        digest = _string(row.get("command_sha256"))
        if not _DIGEST.fullmatch(digest):
            digest = hashlib.sha256(command.encode("utf-8", errors="replace")).hexdigest() if command and catalog is None else ""
        dynamic = bool(_DYNAMIC.search(command))
        approved = _structural_references(command, catalog, sensitive) if command and not dynamic else []
        if approved:
            classification = "STATIC_TSQL"
            hint = "Local object names matched using static syntax"
        elif dynamic:
            classification = "DYNAMIC_TSQL_OPAQUE"
            hint = "Dynamic TSQL target unknown"
        else:
            classification = f"{subsystem}_OPAQUE"
            hint = "Target unknown"
        enabled = row.get("job_enabled")
        public = {
            "agent_evidence_schema": AGENT_EVIDENCE_SCHEMA, "job_name": job,
            "job_enabled": enabled if type(enabled) in (bool, int) and enabled in (0, 1) else "",
            "step_id": step, "step_name": f"Step {step}", "subsystem": subsystem,
            "command_sha256": digest.upper(), "database_name": database,
            "command_classification": classification, "invocation_hint": hint, "dynamic_sql_opaque": dynamic,
        }
        step_refs = [
            _reference(public, operation=operation, schema=schema, obj=obj)
            for operation, schema, obj in approved
        ] or [_reference(public, operation="OPAQUE")]
        jobs.append(public)
        references.extend(step_refs)
        edges.extend(_pipeline_edge(reference, public) for reference in step_refs)
    return jobs, references, edges
