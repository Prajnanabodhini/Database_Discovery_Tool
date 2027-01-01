"""Command-line entry point for staged, read-only discovery."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys

from . import __version__
from .config import ConfigurationError, Settings
from .mode_policy import resolve_mode_policy
from .programmable_queries import PROGRAMMABLE_QUERIES, SQL_AGENT_QUERIES
from .queries import METADATA_QUERIES, QUERIES, SECURITY_METADATA_QUERIES, get_query
from .redaction import redact_text
from .safety import validate_registered_sql


_STAGED_DISCOVERY = {
    "programmable-objects": ("05", "metadata+logic"),
    "profile": ("09", "safe-profile"),
    "relationships": ("10", "safe-profile"),
    "pipelines": ("11", "metadata+logic"),
    "lineage": ("12", "metadata+logic"),
}


def _operation_result(stage: str, roots: list[Path]) -> dict[str, object]:
    """Expose requested-operation success separately from discovery coverage."""
    from .comparison import load_run

    runs: list[dict[str, object]] = []
    for root in roots:
        try:
            summary = load_run(root).summary
            runs.append({
                "run_directory": str(root),
                "run_status": summary.get("terminal_state", "UNKNOWN_LEGACY"),
                "run_kind": summary.get("run_kind"),
                "intended_operation": summary.get("intended_operation"),
                "operation_status": summary.get("operation_status", "UNKNOWN"),
                "discovery_completeness": summary.get("discovery_completeness", "UNKNOWN"),
                "completion_coverage": summary.get("completion_coverage", "UNKNOWN"),
                "stop_reason": summary.get("stop_reason", ""),
                "sql_agent_evidence": summary.get("sql_agent_evidence"),
            })
        except (OSError, ValueError, json.JSONDecodeError):
            runs.append({
                "run_directory": str(root), "run_status": "UNKNOWN_LEGACY",
                "run_kind": None, "intended_operation": None,
                "operation_status": "UNKNOWN", "discovery_completeness": "UNKNOWN",
                "completion_coverage": "UNKNOWN", "stop_reason": "RUN_SUMMARY_UNAVAILABLE",
            })
    operation_statuses = {str(run["operation_status"]) for run in runs}
    discovery_states = {str(run["discovery_completeness"]) for run in runs}
    operation_status = (
        "SUCCESS_WITH_WARNINGS" if "SUCCESS_WITH_WARNINGS" in operation_statuses
        else "SUCCESS" if operation_statuses == {"SUCCESS"}
        else "UNKNOWN"
    )
    discovery_completeness = (
        "COMPLETE" if discovery_states == {"COMPLETE"}
        else "PARTIAL" if "PARTIAL" in discovery_states
        else "UNKNOWN"
    )
    return {
        "status": "PASS_WITH_WARNINGS" if operation_status == "SUCCESS_WITH_WARNINGS" else "PASS",
        "stage": stage,
        "operation_status": operation_status,
        "discovery_completeness": discovery_completeness,
        "run_directories": [str(path) for path in roots],
        "runs": runs,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mssql-documenter")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--include-sql-agent", action="store_true", help="Request the owner-approved SQL Agent scope for one explicitly selected database")
    parser.add_argument("--database", help="Process one exact database identity from the configured allowlist")
    parser.add_argument("--mode", choices=("metadata", "metadata+logic", "safe-profile", "full-readonly"), help="Override DISCOVERY_MODE for this run")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("dry-run", help="Validate all registered SQL without connecting")
    subparsers.add_parser("test-connection", help="Connect and run read-only capability queries")
    subparsers.add_parser("inventory", help="Create a metadata-only catalogue for configured databases")
    subparsers.add_parser("all", help="Connect to MSSQL for a new live read-only discovery and generate its reports")
    subparsers.add_parser("discover-and-report", help="Explicit alias for a new live read-only discovery with normal reports")
    regenerate = subparsers.add_parser(
        "regenerate-reports",
        help="Regenerate presentation reports offline from one existing manifested output run",
    )
    regenerate.add_argument(
        "--run", required=True,
        help="Manifested output run path or output:<database/run_id> reference",
    )
    subparsers.add_parser("programmable-objects", help="Run prerequisites through static programmable-object discovery")
    subparsers.add_parser("profile", help="Run prerequisites through safe profiling and sensitivity reporting")
    subparsers.add_parser("relationships", help="Run prerequisites through relationship analysis")
    subparsers.add_parser("lineage", help="Run prerequisites through lineage and external-reference analysis")
    subparsers.add_parser("pipelines", help="Run prerequisites through pipeline analysis")
    return parser


def _load_output_run(reference: str, output_root: Path):
    """Resolve one contained manifested output run without touching MSSQL."""
    from .artifact_access import ArtifactAccessError, ArtifactTree, contained_parts, local_path, relative_parts
    from .comparison import load_run

    root = local_path(output_root)
    if reference.startswith("output:"):
        candidate = root.joinpath(*relative_parts(reference.removeprefix("output:")))
    else:
        candidate = local_path(reference)
        if not Path(reference).is_absolute():
            try:
                relative = contained_parts(root, candidate)
                ArtifactTree(root).metadata(Path(*relative))
            except (FileNotFoundError, ArtifactAccessError):
                candidate = root.joinpath(*relative_parts(reference))
    try:
        relative = contained_parts(root, candidate)
        if not relative:
            raise ArtifactAccessError("Select one contained run")
    except ArtifactAccessError as exc:
        raise ConfigurationError("Selected report source is outside OUTPUT_ROOT") from exc
    return load_run(candidate, label=reference, origin="output")


def _regenerate_reports_command(settings: Settings, reference: str) -> int:
    from .report_regeneration import regenerate_reports

    sensitive_values = (settings.server, settings.username, settings.password)
    snapshot = _load_output_run(reference, settings.output_root)
    result = regenerate_reports(
        snapshot,
        settings.output_root,
        sensitive_values=sensitive_values,
    )
    safe = {
        name: redact_text(path, sensitive_values=sensitive_values)
        for name, path in result.items()
    }
    print(json.dumps({
        "status": "PASS",
        "operation": "offline-report-regeneration",
        "database_connection_attempted": False,
        "canonical_source_mutated": False,
        "source_run": redact_text(snapshot.root, sensitive_values=sensitive_values),
        "outputs": safe,
    }, indent=2))
    return 0


def _dry_run(settings: Settings) -> int:
    validated = []
    for query in QUERIES + METADATA_QUERIES + SECURITY_METADATA_QUERIES + PROGRAMMABLE_QUERIES + SQL_AGENT_QUERIES:
        validate_registered_sql(query.sql)
        validated.append({"name": query.name, "stage": query.stage, "status": "SAFE"})
    policy = resolve_mode_policy(settings)
    configuration = {**settings.sanitized(), "resolved_mode_policy": policy.as_dict()}
    print(json.dumps({
        "status": "PASS", "connection_attempted": False, "transport_verification": "NOT_TESTED",
        "queries": validated, "configuration": configuration,
    }, indent=2))
    return 0


def _test_connection(settings: Settings) -> int:
    from .connection import connect, connection_probe, read_connection_identity

    settings.validate_for_connection()
    results: list[dict[str, object]] = []
    for database in settings.selected_databases(required=True):
        with connect(settings, database) as connection, connection_probe(connection) as cursor:
            for query_name in ("connection_identity", "server_capabilities", "database_capabilities"):
                if query_name == "connection_identity":
                    rows = read_connection_identity(cursor, database)
                else:
                    cursor.execute(get_query(query_name).sql)
                    columns = [description[0] for description in cursor.description]
                    rows = [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
                for row in rows:
                    if "server_name" in row:
                        row["server_name"] = "[SANITIZED]"
                    if "login_name" in row:
                        row["login_name"] = "[REDACTED]"
                results.append({"database": database, "query": query_name, "rows": rows})
    print(json.dumps({
        "status": "PASS", "transport_verification": "ODBC_CONNECTION_ESTABLISHED",
        "configuration": settings.sanitized(), "results": results,
    }, indent=2, default=str))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    settings: Settings | None = None
    try:
        settings = Settings.from_environment(dotenv_path=args.env_file).with_database_override(args.database).with_mode_override(args.mode)
        stage = _STAGED_DISCOVERY.get(args.command)
        if stage is not None and args.mode is None:
            settings = settings.with_mode_override(stage[1])
        if args.include_sql_agent:
            eligible = stage is not None or args.command in {"all", "discover-and-report"}
            if not eligible or args.database is None or not resolve_mode_policy(settings).pipeline_metadata:
                raise ConfigurationError("SQL Agent intent requires an eligible discovery action and one explicit database")
            settings = replace(settings, sql_agent_requested=True)
        if args.command == "dry-run":
            return _dry_run(settings)
        if args.command == "test-connection":
            return _test_connection(settings)
        if args.command == "regenerate-reports":
            return _regenerate_reports_command(settings, args.run)
        if args.command == "inventory":
            from .inventory import run_inventory

            settings.validate_for_connection()
            results = [run_inventory(settings, database) for database in settings.selected_databases(required=True)]
            payload = _operation_result("metadata", [result.run_directory for result in results])
            payload.update({
                "status": "PASS" if all(result.error_count == 0 for result in results) else "PASS_WITH_WARNINGS",
                "results": [
                    {
                        "database": result.database,
                        "run_directory": str(result.run_directory),
                        "query_count": result.query_count,
                        "error_count": result.error_count,
                        "row_counts": result.row_counts,
                    }
                    for result in results
                ],
            })
            print(json.dumps(payload, indent=2))
            return 0
        if args.command in {"all", "discover-and-report"}:
            from .fullrun import run_all

            roots = run_all(settings)
            print(json.dumps(_operation_result(args.command, roots), indent=2))
            return 0
        if stage is not None:
            from .fullrun import run_until

            roots = run_until(settings, stage[0])
            print(json.dumps(_operation_result(args.command, roots), indent=2))
            return 0
        raise ConfigurationError(f"Unsupported command: {args.command}")
    except Exception as exc:
        sensitive_values = ()
        if settings is not None:
            sensitive_values = (settings.password, settings.username, settings.server)
        print(f"ERROR: {redact_text(exc, sensitive_values=sensitive_values)}", file=sys.stderr)
        return 2
