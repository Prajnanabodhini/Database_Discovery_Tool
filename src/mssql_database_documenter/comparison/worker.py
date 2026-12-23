"""Private worker entry point for isolated offline comparisons."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
from typing import Any

from .engine import compare_run_paths
from .exporters import export_comparison
from .loaders import load_run


def _load_request() -> dict[str, Any]:
    value = json.load(sys.stdin)
    if not isinstance(value, dict):
        raise ValueError("Comparison request must be an object")
    runs = value.get("runs")
    if not isinstance(runs, list) or len(runs) not in {2, 3}:
        raise ValueError("Comparison request must contain two or three runs")
    return value


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    destination = Path(sys.argv[1]).resolve()
    request = _load_request()
    snapshots = []
    for item in request["runs"]:
        if not isinstance(item, dict):
            raise ValueError("Comparison run request is malformed")
        snapshots.append(
            load_run(
                Path(str(item.get("root") or "")),
                label=str(item.get("label") or ""),
                origin=str(item.get("origin") or "output"),
            )
        )
    result = compare_run_paths(snapshots)
    exports = None
    if request.get("export_root"):
        exports = {
            name: str(path)
            for name, path in export_comparison(result, Path(str(request["export_root"]))).items()
        }
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump({"result": result, "exports": exports}, handle, ensure_ascii=False, default=str)
    os.replace(temporary, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
