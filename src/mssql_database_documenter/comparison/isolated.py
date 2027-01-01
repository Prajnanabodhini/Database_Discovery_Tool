"""Execute comparison in a bounded, disposable child process."""

from __future__ import annotations

from contextlib import ExitStack
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Callable, Iterable

from ..artifact_access import ArtifactTree, reject_json_constant, unique_json_object
from ..run_admission import PrivateWorkspaceCleanupError, private_workspace
from .budgets import (
    DEFAULT_LIMITS, ComparisonBudget, ComparisonLimits, ComparisonProcessError, apply_budget,
    parse_bounded_json, read_bounded,
)
from .engine import CATALOGUES, RESULT_SCHEMA_VERSION
from .exporters import export_comparison
from .loaders import RunSnapshot, admit_run
from .process_limits import comparison_slot, terminate_worker, worker_limits


_TRANSFER_SCHEMA = "documenter-comparison-transfer-v1"
_REQUEST_LIMIT = 16 * 1024
_REQUEST_NAME = "request.json"
_RESULT_NAME = "result.json"
_EXPECTED_CATEGORIES = frozenset(CATALOGUES) | {
    "database_summary", "data_types", "definition_hashes", "data_quality", "coverage",
}
_WORKER_ERROR_MESSAGES = {
    "INPUT_FIELD_LIMIT": "An artifact field exceeds the comparison field limit",
    "INPUT_JSON_LIMIT": "A comparison JSON artifact exceeds the structure limit",
    "CATEGORY_ROW_LIMIT": "A category exceeds the comparison row limit",
    "RESULT_ROW_LIMIT": "The result exceeds the comparison row limit",
    "RESULT_BYTES_LIMIT": "The comparison result exceeds the size limit",
    "DIFF_WORK_LIMIT": "A text difference exceeds the comparison complexity limit",
    "COMPARISON_TIMEOUT": "Comparison time limit reached",
    "WORKER_MEMORY_LIMIT": "The comparison worker exhausted its memory allowance",
    "COMPARISON_LIMITS_UNAVAILABLE": "The operating system could not enforce comparison limits",
}
_BOOTSTRAP = (
    "import sys; "
    "assert sys.stdin.buffer.read(1) == b'1'; "
    "sys.path.insert(0, sys.argv.pop(1)); "
    "import runpy; runpy.run_module('mssql_database_documenter.comparison.worker', run_name='__main__')"
)


def compare_run_paths_isolated(
    runs: Iterable[RunSnapshot | str | Path],
    *,
    export_root: Path | None = None,
    timeout_seconds: float | None = None,
    limits: ComparisonLimits = DEFAULT_LIMITS,
    cancelled: Callable[[], bool] | None = None,
) -> tuple[dict[str, Any], dict[str, Path] | None]:
    """Freeze permitted sources, check a private transfer, then optionally export."""
    from itertools import islice
    sources = list(islice(runs, 4))
    if len(sources) not in {2, 3}:
        raise ValueError("Select exactly two or three runs")
    budget = ComparisonBudget(limits, timeout_seconds=timeout_seconds, cancelled=cancelled)
    with comparison_slot(), apply_budget(budget):
        try:
            with private_workspace("mssql-comparison-", retry_sharing_violations=True) as workspace, ExitStack() as stack:
                admitted = []
                for label, source in zip("ABC", sources):
                    staging = workspace / ("source-" + label)
                    staging.mkdir()
                    admitted.append(stack.enter_context(admit_run(source, workspace=staging)))
                snapshots = [snapshot for snapshot, _ in admitted]
                result = _invoke_worker(snapshots, workspace, budget)
        except PrivateWorkspaceCleanupError as error:
            raise ComparisonProcessError(error.code, str(error)) from None
        for run, (snapshot, frozen) in zip(result["runs"].values(), admitted, strict=True):
            frozen.verify_unchanged(check=budget.check)
            run["path"] = str(snapshot.root)
        budget.check()
        exports = export_comparison(result, export_root, limits=limits, check=budget.check) if export_root is not None else None
        return result, exports


def _invalid_result() -> ComparisonProcessError:
    return ComparisonProcessError("WORKER_RESULT_INVALID", "The offline comparison result is invalid")


def _admit_result(workspace: Path, labels: str, budget: ComparisonBudget) -> dict[str, Any]:
    budget.check()
    try:
        data = read_bounded(ArtifactTree(workspace), _RESULT_NAME, budget.limits.result_bytes, "RESULT_BYTES_LIMIT")
        envelope = parse_bounded_json(
            data.decode("utf-8"), budget.limits, code="RESULT_BYTES_LIMIT", field_limit=budget.limits.result_bytes,
            object_pairs_hook=unique_json_object, parse_constant=reject_json_constant,
        )
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError):
        raise _invalid_result() from None
    if not isinstance(envelope, dict) or envelope.get("schema_version") != _TRANSFER_SCHEMA:
        raise _invalid_result()
    if set(envelope) == {"schema_version", "error"}:
        code = envelope["error"]
        if isinstance(code, str) and code in _WORKER_ERROR_MESSAGES:
            raise ComparisonProcessError(code, _WORKER_ERROR_MESSAGES[code])
        raise _invalid_result()
    result = envelope.get("result")
    if set(envelope) != {"schema_version", "result"} or not isinstance(result, dict):
        raise _invalid_result()
    runs = result.get("runs")
    categories = result.get("categories")
    summary = result.get("summary")
    if (
        result.get("schema_version") != RESULT_SCHEMA_VERSION
        or not isinstance(runs, dict) or list(runs) != list(labels)
        or not all(isinstance(run, dict) for run in runs.values())
        or not isinstance(categories, dict) or categories.keys() != _EXPECTED_CATEGORIES
        or not isinstance(summary, dict)
        or not isinstance(result.get("warnings"), list) or not isinstance(result.get("semantic_note"), str)
        or not isinstance(result.get("pair_contexts"), dict)
    ):
        raise _invalid_result()
    counts = {}
    for name, item in categories.items():
        budget.check()
        if not isinstance(item, dict) or not isinstance(item.get("rows"), list):
            raise _invalid_result()
        rows = item["rows"]
        budget.account_result_rows(len(rows))
        if (
            type(item.get("count")) is not int or item["count"] != len(rows)
            or not all(isinstance(item.get(key), dict) for key in ("availability", "availability_evidence", "summary"))
            or not isinstance(item.get("path"), str) or not isinstance(item.get("status"), str)
            or not all(
                isinstance(row, dict) and isinstance(row.get("status"), str)
                and all(isinstance(row.get(key), dict) for key in ("identity", "intervals", "runs"))
                for row in rows
            )
        ):
            raise _invalid_result()
        counts[name] = len(rows)
    if summary.get("category_row_counts") != counts or summary.get("category_count") != len(counts):
        raise _invalid_result()
    return result


def _invoke_worker(snapshots: list[RunSnapshot], workspace: Path, budget: ComparisonBudget) -> dict[str, Any]:
    limits = budget.limits
    budget.check()
    request = {
        "schema_version": _TRANSFER_SCHEMA,
        "runs": [
            {
                "root": snapshot.artifact_root.relative_to(workspace).as_posix(),
                "label": snapshot.label, "origin": snapshot.origin,
                "integrity": snapshot.summary["artifact_integrity"],
            }
            for snapshot in snapshots
        ],
        "limits": asdict(limits),
        "remaining_seconds": budget.remaining(),
    }
    payload = json.dumps(request, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    if len(payload) > _REQUEST_LIMIT:
        raise ComparisonProcessError("WORKER_REQUEST_LIMIT", "The comparison request exceeds the transfer limit")
    with (workspace / _REQUEST_NAME).open("xb") as handle:
        handle.write(payload)

    source_root = Path(__file__).resolve().parents[2]
    environment = {key: value for key, value in os.environ.items() if key.upper() in {"SYSTEMROOT", "WINDIR"}}
    try:
        executable = Path(sys._base_executable).resolve(strict=True)
        command = [str(executable), "-I", "-S", "-B", "-c", _BOOTSTRAP, str(source_root)]
        process = subprocess.Popen(
            command, cwd=workspace, env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=os.name == "posix",
        )
    except OSError:
        raise ComparisonProcessError("WORKER_START_FAILED", "The offline comparison worker could not be started") from None
    try:
        with worker_limits(process, limits):
            budget.check()
            with process.stdin:
                process.stdin.write(b"1")
            # The writer limits the private staging file. Wait for it to close
            # before opening the completed transfer, including on Windows.
            while process.poll() is None:
                budget.check()
                try:
                    process.wait(timeout=min(0.10, budget.remaining()))
                except subprocess.TimeoutExpired:
                    pass
            budget.check()
    except OSError:
        raise ComparisonProcessError("WORKER_FAILED", "The offline comparison worker did not complete") from None
    finally:
        process.stdin.close()
        terminate_worker(process)

    if process.returncode != 0:
        raise ComparisonProcessError("WORKER_FAILED", "The offline comparison worker did not complete")
    return _admit_result(workspace, "ABC"[:len(snapshots)], budget)
