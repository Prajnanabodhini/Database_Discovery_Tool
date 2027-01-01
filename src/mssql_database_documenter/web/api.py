"""Strictly predefined control and read-only browsing APIs."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import stat
from typing import Any

from flask import Blueprint, current_app, jsonify, request

from ..config import VALID_MODES
from ..comparison import ComparisonProcessError, load_run
from ..connection import connect, connection_probe, read_connection_identity
from ..fullrun import run_all
from ..git_export import create_git_export
from ..mode_policy import resolve_mode_policy
from ..publication_contract import is_publication_derivative
from ..programmable_queries import PROGRAMMABLE_QUERIES, SQL_AGENT_QUERIES
from ..queries import METADATA_QUERIES, QUERIES, SECURITY_METADATA_QUERIES
from ..report_regeneration import regenerate_reports
from ..safety import validate_registered_sql
from .job_manager import JobConflictError
from .security import ALLOWED_ACTIONS


api_blueprint = Blueprint("api", __name__, url_prefix="/api")


def _settings(): return current_app.extensions["documenter_settings"]
def _browser(): return current_app.extensions["documenter_browser"]
def _jobs(): return current_app.extensions["documenter_jobs"]


def _selected_settings(database: object | None, mode: str):
    settings = _settings()
    if mode not in VALID_MODES: raise ValueError("Invalid discovery mode")
    selected = settings.with_database_override(database).with_mode_override(mode)
    resolve_mode_policy(selected)
    return selected


def _target(action: str, settings):
    def execute(job, update):
        if action == "dry-run":
            validated = []
            for query in QUERIES + METADATA_QUERIES + SECURITY_METADATA_QUERIES + PROGRAMMABLE_QUERIES + SQL_AGENT_QUERIES:
                validate_registered_sql(query.sql)
                validated.append(query.name)
            return {
                "connection_attempted": False, "transport_verification": "NOT_TESTED",
                "validated_query_count": len(validated), "warning_count": 0,
            }
        if action == "test-connection":
            settings.validate_for_connection(); results = []
            for db in settings.databases:
                with connect(settings, db) as connection, connection_probe(connection) as cursor:
                    read_connection_identity(cursor, db)
                    results.append({"database": db, "connected": True})
            return {
                "databases": results, "transport_verification": "ODBC_CONNECTION_ESTABLISHED",
                "warning_count": 0,
            }
        if action not in {"metadata", "metadata+logic", "safe-profile", "full-readonly"}:
            raise ValueError("Action is not a discovery action")
        roots = run_all(settings, progress_callback=update, cancel_requested=job.cancel_event.is_set)
        warning_count = 0
        run_lifecycle = []
        for root in roots:
            try:
                summary = load_run(root).summary
                count = int(summary.get("warning_error_count") or 0)
                warning_count += count
                run_lifecycle.append({
                    "run_directory": str(root),
                    "terminal_state": summary.get("terminal_state", "UNKNOWN_LEGACY"),
                    "run_kind": summary.get("run_kind"),
                    "intended_operation": summary.get("intended_operation"),
                    "operation_status": summary.get("operation_status", "UNKNOWN"),
                    "discovery_completeness": summary.get("discovery_completeness", "UNKNOWN"),
                    "completion_coverage": summary.get("completion_coverage", "UNKNOWN"),
                    "stop_reason": summary.get("stop_reason", ""),
                    "sql_agent_evidence": summary.get("sql_agent_evidence"),
                })
                if count:
                    job.warnings.append(f"{summary.get('database', root.parent.name)} recorded {count} warning/error item(s)")
            except (OSError, ValueError, ComparisonProcessError):
                run_lifecycle.append({
                    "run_directory": str(root), "terminal_state": "UNKNOWN_LEGACY",
                    "run_kind": None, "intended_operation": None,
                    "operation_status": "UNKNOWN", "discovery_completeness": "UNKNOWN",
                    "completion_coverage": "UNKNOWN", "stop_reason": "RUN_SUMMARY_UNAVAILABLE",
                })
        return {
            "run_directories": [str(path) for path in roots],
            "run_lifecycle": run_lifecycle,
            "warning_count": warning_count,
        }
    return execute


@api_blueprint.get("/config")
def config():
    settings = _settings(); current = _jobs().current()
    return jsonify({"configuration": settings.sanitized(), "read_only_guard": "PASS", "localhost_only": settings.web_host in {"127.0.0.1", "localhost", "::1"}, "active_job": current.public() if current else None})


@api_blueprint.post("/jobs/<action>")
def start_named_job(action: str):
    if action not in ALLOWED_ACTIONS: return jsonify({"error": "Action is not predefined"}), 400
    payload = request.get_json(silent=True)
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        return jsonify({"error": "Job request must be an object"}), 400
    if action == "regenerate-reports":
        reference = str(payload.get("run_ref") or "")
        if not reference:
            return jsonify({"error": "Select one manifested output run"}), 400
        try:
            snapshot = _browser().load_ref(reference)
            if snapshot.origin != "output" or is_publication_derivative(snapshot.manifest):
                raise ValueError("Only a canonical output run can be regenerated")
            settings = _settings()

            def target(job, update):
                update({"database": snapshot.database, "prompt": "11", "stage": "offline report regeneration", "status": "RUNNING"})
                if job.cancel_event.is_set():
                    return {"warning_count": 0}
                result = regenerate_reports(
                    snapshot,
                    settings.output_root,
                    sensitive_values=(settings.server, settings.username, settings.password),
                    cancel_requested=job.cancel_event.is_set,
                )
                return {**{key: str(value) for key, value in result.items()}, "warning_count": 0}

            job = _jobs().start(
                action,
                snapshot.database,
                str(snapshot.summary.get("mode") or "UNKNOWN"),
                target,
            )
        except ComparisonProcessError as exc:
            return jsonify({"error": str(exc), "code": exc.code}), 413
        except (ValueError, FileNotFoundError, JobConflictError) as exc:
            return jsonify({"error": str(exc)}), 409 if isinstance(exc, JobConflictError) else 400
        return jsonify(job.public()), 202

    database = payload.get("database") if "database" in payload else None
    action_modes = {"metadata": "metadata", "metadata+logic": "metadata+logic", "safe-profile": "safe-profile", "full-readonly": "full-readonly", "dry-run": "metadata", "test-connection": "metadata"}
    mode = action_modes[action]
    try:
        selected = _selected_settings(database, mode)
        agent_intent = payload.get("include_sql_agent", False)
        if type(agent_intent) is not bool:
            raise ValueError("SQL Agent intent must be a boolean")
        if agent_intent:
            if action not in {"metadata+logic", "safe-profile", "full-readonly"} or not database:
                raise ValueError("SQL Agent intent requires an eligible discovery action and one explicit database")
            selected = replace(selected, sql_agent_requested=True)
        if action != "dry-run":
            selected.validate_for_connection()
        label = ", ".join(selected.selected_databases()) or "OFFLINE"
        job = _jobs().start(action, label, mode, _target(action, selected))
    except (ValueError, JobConflictError) as exc: return jsonify({"error": str(exc)}), 409 if isinstance(exc, JobConflictError) else 400
    return jsonify(job.public()), 202


@api_blueprint.post("/jobs/start")
def start_job():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Job request must be an object"}), 400
    return start_named_job(str(payload.get("action") or ""))


@api_blueprint.get("/jobs/current")
def current_job():
    job = _jobs().current(); return jsonify(job.public() if job else {"status": "IDLE"})


@api_blueprint.get("/jobs/<job_id>")
def job_detail(job_id: str):
    job = _jobs().current()
    if job is None or job.id != job_id:
        return jsonify({"error": "Unknown job"}), 404
    return jsonify(job.public())


@api_blueprint.get("/jobs/<job_id>/events")
def job_events(job_id: str): return job_detail(job_id)


@api_blueprint.post("/jobs/cancel")
def cancel_current():
    job = _jobs().current()
    if not job: return jsonify({"error": "No active job"}), 404
    return jsonify(_jobs().cancel(job.id).public())


@api_blueprint.get("/runs")
def runs(): return jsonify({"runs": _browser().scan_runs()})


@api_blueprint.get("/files")
def files():
    return jsonify(_browser().list_directory(request.args.get("root", "output"), request.args.get("path", ""), search=request.args.get("search", ""), extension=request.args.get("extension", "")))


@api_blueprint.get("/file")
def file_metadata():
    relative = request.args.get("path", "")
    info = _browser().metadata(request.args.get("root", "output"), relative)
    return jsonify({"name": Path(relative.replace(chr(92), "/")).name, "size": info.st_size, "modified": info.st_mtime, "is_file": stat.S_ISREG(info.st_mode)})


@api_blueprint.post("/git-export")
def git_export():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Export request must be an object"}), 400
    reference = str(payload.get("run_ref") or "")
    try:
        snapshot = _browser().load_ref(reference)
        if snapshot.origin != "output" or is_publication_derivative(snapshot.manifest):
            raise ValueError("Only a canonical output run can be exported")
        settings = _settings()
        def target(job, update):
            destination = create_git_export(
                snapshot.root,
                output_root=settings.output_root,
                git_export_root=settings.git_export_root,
                sensitive_values=(settings.server, settings.username, settings.password),
                sample_policy=settings.git_export_sample_policy,
                profile_value_policy=settings.git_export_profile_value_policy,
                value_review_file=settings.git_export_value_review_file,
                cancel_requested=job.cancel_event.is_set,
            )
            return {"git_export": str(destination), "warning_count": 0}
        job = _jobs().start("git-export", snapshot.database, str(snapshot.summary.get("mode") or "UNKNOWN"), target)
        return jsonify(job.public()), 202
    except ComparisonProcessError as exc:
        return jsonify({"error": str(exc), "code": exc.code}), 413
    except (ValueError, FileNotFoundError, JobConflictError) as exc:
        return jsonify({"error": str(exc)}), 400
