"""Memory-bounded comparison execution in a disposable subprocess."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any, Iterable

from .loaders import RunSnapshot, load_run


class ComparisonProcessError(RuntimeError):
    """Raised when an isolated comparison worker cannot complete safely."""


def _request_run(value: RunSnapshot | str | Path) -> dict[str, str]:
    snapshot = value if isinstance(value, RunSnapshot) else load_run(value)
    return {
        "root": str(snapshot.root),
        "label": snapshot.label,
        "origin": snapshot.origin,
    }


def compare_run_paths_isolated(
    runs: Iterable[RunSnapshot | str | Path],
    *,
    export_root: Path | None = None,
    timeout_seconds: int = 900,
) -> tuple[dict[str, Any], dict[str, Path] | None]:
    """Compare immutable runs in a child process and release worker memory.

    The request travels over stdin so private source paths are not exposed in
    the process command line.  The full result is transferred through a
    private temporary file and removed before this function returns.
    """
    requested = [_request_run(value) for value in runs]
    if len(requested) not in {2, 3}:
        raise ValueError("Select exactly two or three runs")
    request: dict[str, Any] = {"runs": requested}
    if export_root is not None:
        request["export_root"] = str(Path(export_root).resolve())

    source_root = Path(__file__).resolve().parents[2]
    environment = dict(os.environ)
    existing_pythonpath = environment.get("PYTHONPATH", "")
    environment["PYTHONPATH"] = os.pathsep.join(
        value for value in (str(source_root), existing_pythonpath) if value
    )

    with tempfile.TemporaryDirectory(prefix="mssql-comparison-") as directory:
        result_path = Path(directory) / "result.json"
        try:
            completed = subprocess.run(
                [sys.executable, "-m", "mssql_database_documenter.comparison.worker", str(result_path)],
                input=json.dumps(request),
                text=True,
                capture_output=True,
                check=False,
                timeout=timeout_seconds,
                env=environment,
            )
        except subprocess.TimeoutExpired as exc:
            raise ComparisonProcessError("The isolated comparison exceeded its bounded time limit") from exc
        except OSError as exc:
            raise ComparisonProcessError("The isolated comparison worker could not be started") from exc
        if completed.returncode != 0 or not result_path.is_file():
            raise ComparisonProcessError("The isolated comparison worker did not complete")
        try:
            with result_path.open(encoding="utf-8") as handle:
                envelope = json.load(handle)
        except (OSError, UnicodeError, json.JSONDecodeError, TypeError) as exc:
            raise ComparisonProcessError("The isolated comparison result is unreadable") from exc

    result = envelope.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("categories"), dict):
        raise ComparisonProcessError("The isolated comparison result is malformed")
    raw_exports = envelope.get("exports")
    exports = (
        {str(name): Path(path) for name, path in raw_exports.items()}
        if isinstance(raw_exports, dict) else None
    )
    return result, exports
