"""Explicit 2/3-run comparison API with in-memory pagination and optional export."""

from __future__ import annotations

import secrets

from flask import Blueprint, current_app, g, jsonify, request

from ..comparison import (
    ComparisonProcessError, compare_run_paths_isolated,
    export_comparison, row_matches_status, summarize_rows,
)
from ..comparison.budgets import ComparisonBudget, wire_size
from ..comparison.process_limits import comparison_slot
from ..run_admission import PrivateWorkspaceCleanupError
from .comparison_cache import comparison_footprint


compare_blueprint = Blueprint("compare_api", __name__, url_prefix="/api/compare")


def _browser(): return current_app.extensions["documenter_browser"]
def _settings(): return current_app.extensions["documenter_settings"]


def _failure(error: ComparisonProcessError):
    codes = {
        "COMPARISON_BUSY": 429,
        "COMPARISON_CANCELLED": 409,
        "COMPARISON_TIMEOUT": 504,
        "COMPARISON_LIMITS_UNAVAILABLE": 503,
        "WORKER_MEMORY_LIMIT": 413,
    }
    status = codes.get(error.code, 413 if error.code.endswith("_LIMIT") else 500)
    payload = {"error": str(error), "code": error.code}
    if PrivateWorkspaceCleanupError.code in getattr(error, "__notes__", ()):
        payload["cleanup_code"] = PrivateWorkspaceCleanupError.code
        if error.code != PrivateWorkspaceCleanupError.code:
            payload["error"] = f"{str(error).rstrip('.')}. {PrivateWorkspaceCleanupError.message}"
    return jsonify(payload), status


def _response_data(result, comparison_id):
    categories = result["categories"]
    return {
        "id": comparison_id, "schema_version": result["schema_version"],
        "numeric_delta_representation": result.get("numeric_delta_representation"),
        "source_identity_schema": result.get("source_identity_schema"),
        "definition_fingerprint_schema": result.get("definition_fingerprint_schema"),
        "pair_contexts": result.get("pair_contexts", {}), "runs": result["runs"],
        "warnings": result["warnings"], "semantic_note": result["semantic_note"], "summary": result["summary"],
        "categories": {name: category["count"] for name, category in categories.items()},
        "category_metadata": {
            name: {key: category[key] for key in ("path", "status", "availability", "availability_evidence", "summary")}
            for name, category in categories.items()
        },
        "exports": None,
    }


@compare_blueprint.post("")
def compare():
    payload = request.get_json(silent=True)
    references = payload.get("runs") if isinstance(payload, dict) else None
    if (
        not isinstance(references, list) or len(references) not in {2, 3}
        or any(not isinstance(reference, str) or not 1 <= len(reference) <= 4096 for reference in references)
    ):
        return jsonify({"error": "Select exactly two or three runs"}), 400
    if len(references) == 3 and not _settings().enable_three_run_comparison:
        return jsonify({"error": "Three-run comparison is disabled"}), 400
    if len(set(references)) != len(references):
        return jsonify({"error": "Each selected run must be different"}), 400
    if "export" in payload and type(payload["export"]) is not bool:
        return jsonify({"error": "Invalid comparison export selection"}), 400

    authority = current_app.extensions["documenter_operator"]
    operator = g.operator_session
    limits = authority.comparison_limits

    def cancelled():
        return authority.active_session(operator.identifier) is not operator

    budget = ComparisonBudget(limits, cancelled=cancelled)
    comparison_id = secrets.token_urlsafe(12)
    try:
        with comparison_slot():
            budget.check()
            snapshots = [_browser().resolve_run_ref(reference) for reference in references]
            result, _ = compare_run_paths_isolated(
                snapshots, limits=limits, timeout_seconds=budget.remaining(), cancelled=cancelled,
            )
            cost = comparison_footprint(result, limits.cache_bytes)
            response = _response_data(result, comparison_id)
            wire_size(response, limits.result_bytes)
            if payload.get("export"):
                paths = export_comparison(result, _settings().output_root, limits=limits, check=budget.check)
                response["exports"] = {key: str(path) for key, path in paths.items()}
            else:
                budget.check()
            operator.comparisons.put(comparison_id, result, cost)
            return jsonify(response)
    except ComparisonProcessError as exc:
        return _failure(exc)
    except (ValueError, OSError):
        return jsonify({"error": "The selected run evidence is unavailable or invalid"}), 400


@compare_blueprint.get("/<comparison_id>")
def comparison_rows(comparison_id: str):
    try:
        with comparison_slot():
            result = g.operator_session.comparisons.get(comparison_id)
            if result is None:
                return jsonify({"error": "Comparison not found or expired"}), 404
            return _page(result)
    except ComparisonProcessError as exc:
        return _failure(exc)


def _page(result):
    category = request.args.get("category", "tables")
    if category not in result["categories"]: return jsonify({"error": "Unknown comparison category"}), 400
    rows = result["categories"][category]["rows"]; status = request.args.get("status", ""); search = request.args.get("search", "").casefold()
    if status: rows = [row for row in rows if row_matches_status(row, status)]
    if search: rows = [row for row in rows if search in str(row["identity"]).casefold()]
    schema = request.args.get("schema", "").casefold()
    if schema: rows = [row for row in rows if any("schema" in key.casefold() and schema in str(value).casefold() for key, value in row["identity"].items())]
    severity = request.args.get("severity", "").casefold()
    if severity: rows = [row for row in rows if severity in str(row.get("runs", {})).casefold() or severity in str(row["identity"]).casefold()]
    database = request.args.get("database", "").casefold()
    if database: rows = [row for row in rows if any(database == str(value).casefold() for value in row.get("databases", []))]
    if request.args.get("issues", "").casefold() in {"1", "true", "yes"}:
        rows = [row for row in rows if category in {"errors", "risks"} or row["status"] in {"NOT_AVAILABLE", "NOT_COMPARABLE", "PAIR_SPECIFIC", "IDENTITY_MAPPING_AMBIGUOUS", "PRESENT_ONLY_ON_A_OBSERVED", "PRESENT_ONLY_ON_B_OBSERVED"} or str(row["status"]).endswith("_PARTIAL") or any(value in str(row).casefold() for value in ("warning", "error", "high", "medium", "critical"))]
    page = max(1, request.args.get("page", 1, type=int)); per_page = min(100, max(1, request.args.get("per_page", 25, type=int))); start = (page - 1) * per_page
    filtered_summary = summarize_rows(rows, scope="CATEGORY_FILTERED_ROWS", category=category)
    page_data = {
        "category": category, "page": page, "per_page": per_page, "total": len(rows),
        "rows": rows[start:start + per_page], "summary": filtered_summary,
        "category_summary": result["categories"][category]["summary"], "global_summary": result["summary"],
    }
    wire_size(page_data, current_app.extensions["documenter_operator"].comparison_limits.result_bytes)
    return jsonify(page_data)
