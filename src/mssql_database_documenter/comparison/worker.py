"""Private comparison worker. Only the fixed private transfer is read or written."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re

from ..artifact_access import ArtifactTree, reject_json_constant, relative_parts, unique_json_object
from .budgets import ComparisonBudget, ComparisonLimits, ComparisonProcessError, LimitedWriter, apply_budget
from .engine import _compare_snapshots
from .isolated import (
    _REQUEST_LIMIT, _REQUEST_NAME, _RESULT_NAME, _TRANSFER_SCHEMA, _WORKER_ERROR_MESSAGES,
)
from .loaders import load_run
from .process_limits import apply_worker_self_limits


def _request(workspace: Path) -> dict:
    if not re.fullmatch(r"mssql-comparison-[0-9a-f]{24}", workspace.name):
        raise ValueError("Private workspace is required")
    with ArtifactTree(workspace).open(_REQUEST_NAME) as (handle, info):
        if info.st_size > _REQUEST_LIMIT:
            raise ValueError("Comparison request is too large")
        payload = handle.read(_REQUEST_LIMIT + 1)
    if len(payload) != info.st_size:
        raise ValueError("Comparison request changed")
    request = json.loads(payload, object_pairs_hook=unique_json_object, parse_constant=reject_json_constant)
    if (
        not isinstance(request, dict) or set(request) != {"schema_version", "runs", "limits", "remaining_seconds"}
        or request["schema_version"] != _TRANSFER_SCHEMA
        or not isinstance(request["runs"], list) or len(request["runs"]) not in {2, 3}
        or type(request["remaining_seconds"]) not in {int, float}
        or not math.isfinite(request["remaining_seconds"]) or request["remaining_seconds"] <= 0
    ):
        raise ValueError("Comparison request is malformed")
    return request


def _write_envelope(workspace: Path, budget: ComparisonBudget, **envelope) -> None:
    destination = workspace / _RESULT_NAME
    temporary = destination.with_suffix(".tmp")
    try:
        with temporary.open("x", encoding="utf-8", newline="") as handle:
            sink = LimitedWriter(handle, budget, budget.limits.result_bytes, "RESULT_BYTES_LIMIT")
            json.dump(
                {"schema_version": _TRANSFER_SCHEMA, **envelope}, sink,
                ensure_ascii=False, separators=(",", ":"), default=str, allow_nan=False,
            )
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    workspace = Path.cwd()
    request = _request(workspace)
    limits = ComparisonLimits(**request["limits"])
    budget = ComparisonBudget(limits, timeout_seconds=request["remaining_seconds"])
    try:
        try:
            apply_worker_self_limits(limits)
        except (OSError, ValueError, ImportError, AttributeError):
            raise ComparisonProcessError("COMPARISON_LIMITS_UNAVAILABLE", "Worker limits are unavailable") from None
        with apply_budget(budget):
            snapshots = []
            for label, item in zip("ABC", request["runs"]):
                budget.check()
                if not isinstance(item, dict) or set(item) != {"root", "label", "origin", "integrity"}:
                    raise ValueError("Comparison input is malformed")
                if not all(isinstance(value, str) for value in item.values()):
                    raise ValueError("Comparison input is malformed")
                parts = relative_parts(item["root"])
                if len(parts) != 3 or parts[0] != f"source-{label}":
                    raise ValueError("Comparison input does not belong to the admitted workspace")
                if item["integrity"] not in {"VERIFIED", "LEGACY_UNVERIFIED"}:
                    raise ValueError("Comparison input has no admission state")
                snapshot = load_run(workspace.joinpath(*parts), label=item["label"], origin=item["origin"])
                snapshot.summary["artifact_integrity"] = item["integrity"]
                snapshots.append(snapshot)
            _write_envelope(workspace, budget, result=_compare_snapshots(snapshots))
    except (ComparisonProcessError, MemoryError) as exc:
        code = "WORKER_MEMORY_LIMIT" if isinstance(exc, MemoryError) else exc.code
        if code not in _WORKER_ERROR_MESSAGES:
            return 2
        # A failed result may have exhausted the write allowance. Only a fresh,
        # small error envelope is eligible for transfer, never the partial file.
        error_budget = ComparisonBudget(limits, timeout_seconds=budget.remaining())
        _write_envelope(workspace, error_budget, error=code)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
