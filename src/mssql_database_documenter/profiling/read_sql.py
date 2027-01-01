"""Owned SQL templates and final validation of run-local data-read proofs."""

from ..runtime import quote_identifier
from ..safety import UnsafeSqlError
from .extrema import ExtremaPlan, distribution_select_sql, extrema_plan, extrema_select_sql
from .policy import NUMERIC_TYPES, STRING_TYPES
from .read_safety import DataReadSafetyDecision


LINKED_SERVER_SQL = (
    "SELECT name, product, provider, is_linked, is_data_access_enabled, is_rpc_out_enabled "
    "FROM sys.servers WHERE server_id > 0 ORDER BY name"
)
_READ_ROLES = {
    "samples": ("BOUNDED_SAMPLE",),
    "exact_row_count": ("EXACT_ROW_COUNT",),
    "column_profile": ("COLUMN_PROFILE",),
    "low_cardinality": ("COLUMN_PROFILE",),
    "relationship_validation": ("RELATIONSHIP_SOURCE", "RELATIONSHIP_TARGET"),
}


def column_profile_sql(schema: str, table: str, column: str, plan: ExtremaPlan, *, distinct: bool) -> str:
    qcol = quote_identifier(column)
    base_dtype = plan.base_type
    extras = []
    if base_dtype in STRING_TYPES:
        extras.extend((
            f"SUM(CASE WHEN {qcol} = '' THEN 1 ELSE 0 END) AS empty_string_count",
            f"SUM(CASE WHEN {qcol} IS NOT NULL AND LTRIM(RTRIM({qcol})) = '' THEN 1 ELSE 0 END) AS whitespace_string_count",
            f"MIN(LEN({qcol})) AS minimum_length", f"MAX(LEN({qcol})) AS maximum_length",
        ))
    if base_dtype in NUMERIC_TYPES or base_dtype == "bit":
        extras.append(f"SUM(CASE WHEN {qcol} = 0 THEN 1 ELSE 0 END) AS zero_count")
    if base_dtype in NUMERIC_TYPES:
        extras.extend((
            f"SUM(CASE WHEN {qcol} < 0 THEN 1 ELSE 0 END) AS negative_count",
            f"AVG(CONVERT(float, {qcol})) AS average_numeric",
            f"STDEV(CONVERT(float, {qcol})) AS standard_deviation_numeric",
        ))
    if base_dtype == "bit":
        extras.extend((
            f"SUM(CASE WHEN {qcol} = 1 THEN 1 ELSE 0 END) AS true_count",
            f"SUM(CASE WHEN {qcol} = 0 THEN 1 ELSE 0 END) AS false_count",
        ))
    extra_sql = (", " + ", ".join(extras)) if extras else ""
    distinct_sql = f"COUNT_BIG(DISTINCT {qcol})" if distinct else "CAST(NULL AS bigint)"
    return (
        f"SELECT COUNT_BIG(*) AS total_rows, COUNT_BIG({qcol}) AS non_null_count, "
        f"{distinct_sql} AS distinct_count, "
        f"{extrema_select_sql(plan)}{extra_sql} "
        f"FROM {quote_identifier(schema)}.{quote_identifier(table)}"
    )


def low_cardinality_sql(schema: str, table: str, column: str, plan: ExtremaPlan, limit: int) -> str:
    qcol = quote_identifier(column)
    return (
        f"SELECT TOP ({limit}) {distribution_select_sql(plan, qcol)}, COUNT_BIG(*) AS value_count "
        f"FROM {quote_identifier(schema)}.{quote_identifier(table)} GROUP BY {qcol} ORDER BY value_count DESC"
    )


def relationship_validation_sql(
    source_schema: str, source_object: str, source_column: str,
    target_schema: str, target_object: str, target_column: str,
) -> str:
    scol, tcol = map(quote_identifier, (source_column, target_column))
    return (
        f"SELECT COUNT_BIG(*) AS source_rows, SUM(CASE WHEN s.{scol} IS NULL THEN 1 ELSE 0 END) AS null_source_values, "
        f"COUNT_BIG(DISTINCT s.{scol}) AS source_distinct_values, "
        f"SUM(CASE WHEN s.{scol} IS NOT NULL AND t.{tcol} IS NULL THEN 1 ELSE 0 END) AS orphan_rows "
        f"FROM {quote_identifier(source_schema)}.{quote_identifier(source_object)} AS s "
        f"LEFT JOIN {quote_identifier(target_schema)}.{quote_identifier(target_object)} AS t ON t.{tcol} = s.{scol}"
    )


def validate_proved_read_sql(
    sql: str, *, stage: str, database: str, schema: str, obj: str,
    decisions: tuple[DataReadSafetyDecision, ...], run_token: object, sample_limit: int, distribution_limit: int,
) -> None:
    """Admit only the owning template built from the exact proved identities."""
    if stage == "linked_server_metadata" and sql == LINKED_SERVER_SQL and not decisions:
        return
    roles = _READ_ROLES.get(stage)
    proofs = tuple(decision.proof for decision in decisions if decision.allowed and decision.proof)
    if (
        roles is None or len(proofs) != len(decisions) or len(proofs) != len(roles)
        or tuple(proof.context.read_kind for proof in proofs) != roles
        or any(proof.database != database or proof.run_token is not run_token for proof in proofs)
        or (proofs[0].schema_name, proofs[0].object_name) != (schema, obj)
    ):
        raise UnsafeSqlError("DATA_READ_PROOF_MISSING_OR_MISMATCHED")

    root = proofs[0]
    context = root.context
    qualified = f"{quote_identifier(schema)}.{quote_identifier(obj)}"
    if stage == "exact_row_count" and context.count_only:
        expected = f"SELECT COUNT_BIG(*) AS exact_rows FROM {qualified}"
    elif stage == "samples" and sample_limit > 0:
        projection = ", ".join(map(quote_identifier, context.projected_columns))
        ordering = ", ".join(map(quote_identifier, context.order_columns))
        suffix = f" ORDER BY {ordering}" if ordering else ""
        expected = f"SELECT TOP ({sample_limit}) {projection} FROM {qualified}{suffix}"
    elif stage == "relationship_validation":
        source, target = proofs
        for proof in proofs:
            item = proof.context
            if len(item.join_columns) != 1 or item.join_columns != item.referenced_columns:
                raise UnsafeSqlError("DATA_READ_PROOF_MISSING_OR_MISMATCHED")
        expected = relationship_validation_sql(
            schema, obj, source.context.join_columns[0],
            target.schema_name, target.object_name, target.context.join_columns[0],
        )
    elif stage in {"column_profile", "low_cardinality"} and len(context.referenced_columns) == 1:
        column, = context.referenced_columns
        plan = extrema_plan(quote_identifier(column), root.data_type, root.system_data_type)
        if stage == "column_profile":
            expected = column_profile_sql(schema, obj, column, plan, distinct=distribution_limit > 1)
        elif distribution_limit > 1 and plan.supported:
            expected = low_cardinality_sql(schema, obj, column, plan, distribution_limit)
        else:
            raise UnsafeSqlError("DATA_READ_PROOF_MISSING_OR_MISMATCHED")
    else:
        raise UnsafeSqlError("DATA_READ_PROOF_MISSING_OR_MISMATCHED")
    if sql != expected:
        raise UnsafeSqlError("DATA_READ_SQL_DOES_NOT_MATCH_PROOF")
