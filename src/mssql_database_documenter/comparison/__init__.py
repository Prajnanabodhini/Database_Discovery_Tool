"""Two/three-run comparison services plus v2 compatibility exports."""

from pathlib import Path

from .engine import compare_run_paths, summarize_rows
from .exporters import export_comparison
from .loaders import RunSnapshot, load_run
from .isolated import ComparisonProcessError, compare_run_paths_isolated
from .normalizers import read_csv_rows as _read_rows
from .diff import compare_rows, row_matches_status, row_status_tokens


def write_database_comparison(output_root, runs):
    """Compatibility wrapper for the earlier two-database comparison API."""
    snapshots = [RunSnapshot(database, Path(path), "output", {}, {}) for database, path in runs.items()]
    result = compare_run_paths(snapshots)
    export_comparison(result, output_root, fixed_names=True)
    return result


__all__ = [
    "RunSnapshot", "ComparisonProcessError", "compare_rows", "compare_run_paths",
    "compare_run_paths_isolated", "export_comparison",
    "load_run", "write_database_comparison", "_read_rows",
    "row_matches_status", "row_status_tokens", "summarize_rows",
]
