"""Production-safety helpers shared by profiling and sampling stages."""

from __future__ import annotations

from typing import Any, Hashable, Iterable, TypeVar

from .sensitivity import (
    SENSITIVE_CATEGORIES,
    SensitivityResult,
    SensitivityRule,
    classify_sensitivity,
    load_sensitivity_overrides,
    mask_value,
)
from .sampler import (
    EXTERNAL_VIEW_PRIMITIVES,
    SamplePlan,
    SanitizedSample,
    VIEW_SAMPLE_ALLOWED_STATUS,
    VIEW_SAMPLE_DENIED_STATUS,
    ViewSampleEligibility,
    build_sample_plan,
    evaluate_view_sample_eligibility,
    sample_failure_status,
    sample_order_columns,
    sanitize_sample_rows,
)
from .read_safety import (
    DataReadProofContext, DataReadSafetyDecision, evaluate_data_read_safety,
    evaluate_run_data_read_safety,
)


_SizeKey = TypeVar("_SizeKey", bound=Hashable)


def read_size_estimates(rows: Iterable[dict[str, Any]]) -> dict[tuple[str, str], dict[str, Any]]:
    """Index estimates by exact names and withhold ambiguous identities."""
    result = {}
    for row in rows:
        key = (str(row.get("schema_name") or ""), str(row.get("object_name") or ""))
        result[key] = {} if key in result else row
    return result


def known_row_estimate(table_sizes: dict[_SizeKey, dict[str, Any]], key: _SizeKey) -> int | None:
    """Return a trustworthy non-negative catalog estimate, or fail closed."""
    row = table_sizes.get(key)
    if not row:
        return None
    raw_value = row.get("row_count")
    if raw_value is None or raw_value == "":
        return None
    try:
        value = int(raw_value)
    except (TypeError, ValueError):
        return None
    return value if value >= 0 else None


def within_safety_threshold(
    table_sizes: dict[_SizeKey, dict[str, Any]], key: _SizeKey, threshold: int,
) -> bool:
    estimate = known_row_estimate(table_sizes, key)
    return estimate is not None and estimate <= threshold


__all__ = (
    "EXTERNAL_VIEW_PRIMITIVES", "SENSITIVE_CATEGORIES", "SensitivityResult",
    "SensitivityRule", "VIEW_SAMPLE_ALLOWED_STATUS", "VIEW_SAMPLE_DENIED_STATUS",
    "ViewSampleEligibility", "classify_sensitivity",
    "DataReadProofContext", "DataReadSafetyDecision", "evaluate_data_read_safety",
    "evaluate_run_data_read_safety",
    "SamplePlan", "SanitizedSample", "build_sample_plan",
    "evaluate_view_sample_eligibility", "known_row_estimate",
    "load_sensitivity_overrides", "mask_value", "sample_failure_status",
    "sample_order_columns",
    "sanitize_sample_rows",
    "within_safety_threshold",
)
