"""Type-aware native SQL extrema expressions and stable evidence serialization."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
import math
from typing import Any
from uuid import UUID


EXTREMA_SEMANTICS_VERSION = "native-sql-v1"

INTEGER_TYPES = frozenset({"tinyint", "smallint", "int", "bigint"})
EXACT_NUMERIC_TYPES = frozenset({"decimal", "numeric", "money", "smallmoney"})
APPROXIMATE_NUMERIC_TYPES = frozenset({"float", "real"})
TEMPORAL_TYPES = frozenset({"date", "datetime", "datetime2", "smalldatetime", "datetimeoffset", "time"})
TEXT_TYPES = frozenset({"char", "varchar", "nchar", "nvarchar"})


@dataclass(frozen=True, slots=True)
class ExtremaPlan:
    declared_type: str
    base_type: str
    supported: bool
    minimum_expression: str
    maximum_expression: str
    semantics: str
    serialization: str
    reason: str
    metadata_expressions: tuple[str, ...] = ()


def base_type_name(declared_type: str, system_data_type: str = "") -> str:
    """Resolve aliases to their catalog-reported system base type."""
    return (system_data_type or declared_type).strip().casefold()


def extrema_plan(column_sql: str, declared_type: str, system_data_type: str = "") -> ExtremaPlan:
    """Return expressions that order native values before Python serialization."""
    declared = declared_type.strip().casefold()
    base = base_type_name(declared, system_data_type)
    if base == "bit":
        return ExtremaPlan(
            declared, base, True,
            f"MIN(CONVERT(tinyint, {column_sql}))", f"MAX(CONVERT(tinyint, {column_sql}))",
            "BIT_AS_TINYINT_NATIVE_ORDER", "BOOLEAN_0_OR_1",
            "SQL Server does not aggregate bit directly; values are losslessly widened to tinyint.",
        )
    if base in TEXT_TYPES:
        return ExtremaPlan(
            declared, base, True,
            f"CONVERT(nvarchar(4000), MIN({column_sql}))",
            f"CONVERT(nvarchar(4000), MAX({column_sql}))",
            "SQL_COLLATION_NATIVE_ORDER", "BOUNDED_NVARCHAR_4000",
            "MIN/MAX use the column's SQL Server collation; serialization is bounded after aggregation and any truncation is recorded.",
            (
                f"DATALENGTH(CONVERT(nvarchar(max), MIN({column_sql}))) / 2 AS minimum_value_source_utf16_units",
                f"DATALENGTH(CONVERT(nvarchar(max), MAX({column_sql}))) / 2 AS maximum_value_source_utf16_units",
            ),
        )
    if base in INTEGER_TYPES:
        serialization = "EXACT_INTEGER_TEXT"
    elif base in EXACT_NUMERIC_TYPES:
        serialization = "EXACT_DECIMAL_TEXT"
    elif base in APPROXIMATE_NUMERIC_TYPES:
        serialization = "ROUND_TRIPPABLE_FLOAT_TEXT"
    elif base in TEMPORAL_TYPES:
        serialization = "ISO_8601"
    else:
        return ExtremaPlan(
            declared, base, False, "CAST(NULL AS nvarchar(1))", "CAST(NULL AS nvarchar(1))",
            "UNSUPPORTED", "OMITTED",
            f"Native extrema are not enabled for SQL type {base or declared or 'UNKNOWN'}.",
        )
    return ExtremaPlan(
        declared, base, True, f"MIN({column_sql})", f"MAX({column_sql})",
        "NATIVE_SQL_ORDER", serialization,
        "MIN/MAX operate on the native SQL value; serialization occurs after aggregation.",
    )


def serialize_extremum(value: Any, plan: ExtremaPlan) -> str:
    """Serialize a native aggregate without converting exact numerics through float."""
    if value is None:
        return ""
    if not plan.supported:
        return ""
    if isinstance(value, (bytes, bytearray, memoryview)):
        raise ValueError("Binary extrema are not permitted in profile evidence")
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite extrema are not valid SQL Server evidence")
        return repr(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    return str(value)


def extrema_select_sql(plan: ExtremaPlan) -> str:
    sql = (
        f"{plan.minimum_expression} AS minimum_value, "
        f"{plan.maximum_expression} AS maximum_value"
    )
    if plan.metadata_expressions:
        sql += ", " + ", ".join(plan.metadata_expressions)
    return sql


def distribution_select_sql(plan: ExtremaPlan, column_sql: str) -> str:
    if plan.base_type in TEXT_TYPES:
        return (
            f"CONVERT(nvarchar(4000), {column_sql}) AS value, "
            f"DATALENGTH(CONVERT(nvarchar(max), {column_sql})) / 2 AS value_source_utf16_units"
        )
    return f"{column_sql} AS value"
