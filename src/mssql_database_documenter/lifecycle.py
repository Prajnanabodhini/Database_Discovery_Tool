"""Shared, additive lifecycle contract for discovery and inventory evidence."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Sequence


LIFECYCLE_SCHEMA_VERSION = "run-lifecycle-v1"

FULL_STAGE_NAMES: tuple[tuple[str, str], ...] = (
    ("02", "security"),
    ("03", "connection"),
    ("04", "metadata"),
    ("05", "programmable_objects"),
    ("06", "table_size_shape"),
    ("07", "column_profile"),
    ("08", "safe_samples"),
    ("09", "sensitivity"),
    ("10", "relationships"),
    ("11", "lineage_pipelines"),
    ("12", "external_references"),
    ("13", "classification_duplicates"),
    ("14", "quality_risk"),
    ("15", "output_contract"),
    ("16", "safety_review"),
    ("17", "acceptance_git_handoff"),
    ("18", "multi_database_comparison"),
    ("19", "required_outputs"),
    ("20", "environment_evidence"),
    ("21", "final_code_review"),
)

INVENTORY_STAGE_NAMES: tuple[tuple[str, str], ...] = (
    ("03", "connection"),
    ("04", "metadata"),
)


def stage_id(prompt: object, stage: object) -> str:
    return f"{str(prompt or '').strip()}:{str(stage or '').strip()}"


def full_stage_plan(policy: object) -> list[dict[str, object]]:
    """Return the exact 20-stage plan resolved for one discovery mode."""
    enabled = {
        "05": bool(getattr(policy, "programmable_logic", False)),
        "07": bool(getattr(policy, "data_profiles", False)),
        "08": bool(getattr(policy, "samples", False)),
        "10": bool(getattr(policy, "relationship_validation", False)),
        "11": bool(getattr(policy, "pipeline_metadata", False)),
        "12": bool(getattr(policy, "programmable_logic", False)),
    }
    plan: list[dict[str, object]] = []
    for sequence, (prompt, name) in enumerate(FULL_STAGE_NAMES, 1):
        expected_status = "PASS" if enabled.get(prompt, True) else "SKIPPED_BY_MODE"
        plan.append({
            "sequence": sequence,
            "prompt": prompt,
            "stage": name,
            "stage_id": stage_id(prompt, name),
            "expected_status": expected_status,
            "mode_skip_allowed": expected_status == "SKIPPED_BY_MODE",
        })
    return plan


def inventory_stage_plan() -> list[dict[str, object]]:
    return [
        {
            "sequence": sequence,
            "prompt": prompt,
            "stage": name,
            "stage_id": stage_id(prompt, name),
            "expected_status": "PASS",
            "mode_skip_allowed": False,
        }
        for sequence, (prompt, name) in enumerate(INVENTORY_STAGE_NAMES, 1)
    ]


def _timestamp_bounds(stages: Sequence[Mapping[str, object]]) -> tuple[str, str]:
    started = [str(row.get("started_utc") or "") for row in stages if row.get("started_utc")]
    finished = [str(row.get("finished_utc") or "") for row in stages if row.get("finished_utc")]
    return (min(started) if started else "", max(finished) if finished else "")


def evaluate_lifecycle(
    *,
    run_kind: str,
    intended_operation: str,
    resolved_mode: str,
    expected_stage_plan: Sequence[Mapping[str, object]],
    stages: Iterable[Mapping[str, object]],
    phase: str,
    warning_count: int = 0,
    stop_after: str | None = None,
    stop_reason: str = "",
    started_utc: str = "",
    finished_utc: str = "",
) -> dict[str, object]:
    """Calculate truthful operation and discovery state from unique stage evidence."""
    rows = [dict(row) for row in stages]
    plan = [dict(row) for row in expected_stage_plan]
    expected = {str(row["stage_id"]): row for row in plan}
    observed: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        identifier = stage_id(row.get("prompt"), row.get("stage"))
        observed.setdefault(identifier, []).append(row)

    duplicate_ids = sorted(identifier for identifier, matches in observed.items() if len(matches) != 1)
    unexpected_ids = sorted(identifier for identifier in observed if identifier not in expected)
    accounted_ids: list[str] = []
    invalid_ids: list[str] = []
    failed_ids: list[str] = sorted(
        identifier for identifier, matches in observed.items()
        if len(matches) == 1 and str(matches[0].get("status") or "").upper() == "FAILED"
    )
    for identifier, plan_row in expected.items():
        matches = observed.get(identifier, [])
        if len(matches) != 1:
            continue
        actual = str(matches[0].get("status") or "").upper()
        required = str(plan_row.get("expected_status") or "PASS").upper()
        if actual == required:
            accounted_ids.append(identifier)
        elif actual not in {"PENDING", "RUNNING", "NOT_STARTED", "CANCELLED", ""}:
            invalid_ids.append(identifier)

    missing_ids = [identifier for identifier in expected if identifier not in accounted_ids]
    integrity_valid = not duplicate_ids and not unexpected_ids and not invalid_ids
    full_complete = integrity_valid and not missing_ids

    requested_plan = plan
    if stop_after:
        requested_plan = [row for row in plan if str(row.get("prompt")) <= stop_after]
    requested_ids = [str(row["stage_id"]) for row in requested_plan]
    requested_complete = integrity_valid and all(identifier in accounted_ids for identifier in requested_ids)

    normalized_phase = phase.strip().upper()
    warnings = max(0, int(warning_count))
    if normalized_phase == "INITIALIZING":
        terminal_state = "INITIALIZING"
        operation_status = "RUNNING"
    elif normalized_phase == "RUNNING":
        terminal_state = "RUNNING"
        operation_status = "RUNNING"
    elif normalized_phase == "CANCELLED":
        terminal_state = "CANCELLED"
        operation_status = "CANCELLED"
    elif normalized_phase == "FAILED" or failed_ids:
        terminal_state = "PARTIAL_FAILURE" if accounted_ids else "FAILED"
        operation_status = "FAILED"
    elif normalized_phase == "SUCCESS" and requested_complete:
        operation_status = "SUCCESS_WITH_WARNINGS" if warnings else "SUCCESS"
        if full_complete:
            terminal_state = "COMPLETE_WITH_WARNINGS" if warnings else "COMPLETE"
        else:
            terminal_state = "INTENTIONAL_PARTIAL"
    elif normalized_phase == "SUCCESS":
        terminal_state = "PARTIAL_FAILURE" if accounted_ids else "FAILED"
        operation_status = "FAILED"
        stop_reason = stop_reason or "EXPECTED_STAGE_PLAN_NOT_ACCOUNTED"
    else:
        terminal_state = "UNKNOWN_LEGACY"
        operation_status = "UNKNOWN"

    legacy_status = {
        "COMPLETE": "COMPLETED",
        "COMPLETE_WITH_WARNINGS": "COMPLETED_WITH_WARNINGS",
        "INTENTIONAL_PARTIAL": "PARTIAL",
        "PARTIAL_FAILURE": "FAILED",
        "FAILED": "FAILED",
        "CANCELLED": "CANCELLED",
        "INITIALIZING": "INITIALIZING",
        "RUNNING": "RUNNING",
        "UNKNOWN_LEGACY": "UNKNOWN_LEGACY",
    }[terminal_state]
    discovery_completeness = (
        "COMPLETE" if full_complete else "PARTIAL" if accounted_ids else "NONE"
    )
    inferred_started, inferred_finished = _timestamp_bounds(rows)
    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": LIFECYCLE_SCHEMA_VERSION,
        "run_kind": run_kind,
        "intended_operation": intended_operation,
        "resolved_mode": resolved_mode,
        "terminal_state": terminal_state,
        "legacy_status": legacy_status,
        "operation_status": operation_status,
        "discovery_completeness": discovery_completeness,
        "stop_reason": stop_reason,
        "started_utc": started_utc or inferred_started,
        "finished_utc": finished_utc or inferred_finished or now,
        "expected_stage_plan": plan,
        "expected_stage_ids": list(expected),
        "requested_stage_ids": requested_ids,
        "observed_unique_stage_ids": sorted(observed),
        "accounted_stage_ids": accounted_ids,
        "missing_stage_ids": missing_ids,
        "duplicate_stage_ids": duplicate_ids,
        "unexpected_stage_ids": unexpected_ids,
        "invalid_stage_ids": invalid_ids,
        "failed_stage_ids": failed_ids,
        "expected_stage_count": len(expected),
        "requested_stage_count": len(requested_ids),
        "observed_unique_stage_count": len(observed),
        "accounted_stage_count": len(accounted_ids),
        "completed_stage_count": sum(
            1 for identifier in accounted_ids
            if str(observed[identifier][0].get("status") or "").upper() == "PASS"
        ),
        "warning_count": warnings,
        "completion_coverage": f"{len(accounted_ids)}/{len(expected)}",
        "requested_operation_coverage": f"{sum(identifier in accounted_ids for identifier in requested_ids)}/{len(requested_ids)}",
    }


def unknown_legacy_lifecycle(
    *,
    intended_operation: str = "legacy-run",
    resolved_mode: str = "UNKNOWN",
    observed_stage_ids: Iterable[str] = (),
) -> dict[str, object]:
    observed = sorted(set(observed_stage_ids))
    return {
        "schema_version": LIFECYCLE_SCHEMA_VERSION,
        "run_kind": "legacy-unknown",
        "intended_operation": intended_operation,
        "resolved_mode": resolved_mode,
        "terminal_state": "UNKNOWN_LEGACY",
        "legacy_status": "UNKNOWN_LEGACY",
        "operation_status": "UNKNOWN",
        "discovery_completeness": "UNKNOWN",
        "stop_reason": "LEGACY_EVIDENCE_HAS_NO_V1_LIFECYCLE_CONTRACT",
        "started_utc": "",
        "finished_utc": "",
        "expected_stage_plan": [],
        "expected_stage_ids": [],
        "requested_stage_ids": [],
        "observed_unique_stage_ids": observed,
        "accounted_stage_ids": [],
        "missing_stage_ids": [],
        "duplicate_stage_ids": [],
        "unexpected_stage_ids": [],
        "invalid_stage_ids": [],
        "failed_stage_ids": [],
        "expected_stage_count": 0,
        "requested_stage_count": 0,
        "observed_unique_stage_count": len(observed),
        "accounted_stage_count": 0,
        "completed_stage_count": 0,
        "warning_count": 0,
        "completion_coverage": "UNKNOWN",
        "requested_operation_coverage": "UNKNOWN",
    }
