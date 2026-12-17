"""Metadata-only proof that a user-data read cannot leave the current database."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable, Mapping


EXTERNAL_PRIMITIVES = ("OPENQUERY", "OPENROWSET", "OPENDATASOURCE")
PROGRAMMABLE_TYPES = frozenset({"VIEW", "V", "SQL_SCALAR_FUNCTION", "SQL_TABLE_VALUED_FUNCTION", "SQL_INLINE_TABLE_VALUED_FUNCTION", "FN", "IF", "TF"})
CLR_TYPES = frozenset({"CLR_SCALAR_FUNCTION", "CLR_TABLE_VALUED_FUNCTION", "FS", "FT"})
TABLE_TYPES = frozenset({"TABLE", "USER_TABLE", "U"})
VIEW_TYPES = frozenset({"VIEW", "V"})


def _truthy(value: object) -> bool:
    if isinstance(value, str):
        return value.strip().casefold() in {"1", "true", "yes", "on"}
    return bool(value)


def _integer(value: object) -> int | None:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _kind(row: Mapping[str, object]) -> str:
    return str(row.get("object_type") or row.get("type_desc") or row.get("type") or "").upper()


def _definition(row: Mapping[str, object]) -> str:
    return str(row.get("definition_sanitized") or row.get("definition") or "")


def _label(row: Mapping[str, object]) -> str:
    return f"{row.get('schema_name') or '?'}.{row.get('object_name') or '?'}"


def _split_multipart(value: str) -> tuple[str, ...] | None:
    """Split SQL multipart identifiers without treating dots inside quotes as separators."""
    parts: list[str] = []
    current: list[str] = []
    closing = ""
    index = 0
    while index < len(value):
        char = value[index]
        if closing:
            if char == closing:
                if index + 1 < len(value) and value[index + 1] == closing:
                    current.append(char)
                    index += 2
                    continue
                closing = ""
            else:
                current.append(char)
        elif char == "[":
            closing = "]"
        elif char == '"':
            closing = '"'
        elif char == ".":
            part = "".join(current).strip()
            if not part:
                return None
            parts.append(part)
            current = []
        else:
            current.append(char)
        index += 1
    if closing:
        return None
    part = "".join(current).strip()
    if not part:
        return None
    parts.append(part)
    return tuple(parts)


@dataclass(frozen=True, slots=True)
class DataReadSafetyDecision:
    allowed: bool
    status: str
    reasons: tuple[str, ...]
    dependency_path: tuple[str, ...]
    evidence_sources: tuple[str, ...]

    @property
    def reason_text(self) -> str:
        reason = ";".join(self.reasons)
        path = " -> ".join(self.dependency_path)
        return f"{reason}; path={path}" if path else reason


@dataclass(frozen=True, slots=True)
class DataReadProofContext:
    """Exact columns and read surface that generated SQL may evaluate."""

    read_kind: str
    projected_columns: tuple[str, ...] = ()
    predicate_columns: tuple[str, ...] = ()
    order_columns: tuple[str, ...] = ()
    join_columns: tuple[str, ...] = ()
    column_ids: tuple[int, ...] = ()
    count_only: bool = False

    @property
    def referenced_columns(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(
            self.projected_columns
            + self.predicate_columns
            + self.order_columns
            + self.join_columns
        ))


def _type_matches(requested: str, actual: str) -> bool:
    requested_kind = requested.strip().upper()
    actual_kind = actual.strip().upper()
    if requested_kind in TABLE_TYPES:
        return actual_kind in TABLE_TYPES
    if requested_kind in VIEW_TYPES:
        return actual_kind in VIEW_TYPES
    return requested_kind == actual_kind


def evaluate_data_read_safety(
    *,
    current_database: str,
    schema_name: str,
    object_name: str,
    object_id: object = None,
    object_type: str = "USER_TABLE",
    tables: Iterable[Mapping[str, object]] = (),
    views: Iterable[Mapping[str, object]] = (),
    functions: Iterable[Mapping[str, object]] = (),
    synonyms: Iterable[Mapping[str, object]] = (),
    dependencies: Iterable[Mapping[str, object]] = (),
    static_references: Iterable[Mapping[str, object]] = (),
    external_tables: Iterable[Mapping[str, object]] = (),
    security_predicates: Iterable[Mapping[str, object]] = (),
    columns: Iterable[Mapping[str, object]] = (),
    proof_context: DataReadProofContext | None = None,
    catalog_completeness: Mapping[str, bool] | None = None,
    max_nodes: int = 256,
) -> DataReadSafetyDecision:
    """Return allow only after the reachable object graph is conclusively local."""
    evidence = (
        "OBJECT_CATALOGUE", "COLUMN_CATALOGUE", "READ_PROOF_CONTEXT",
        "DEPENDENCY_CATALOGUE", "SYNONYM_CATALOGUE",
        "EXTERNAL_TABLE_CATALOGUE", "SECURITY_PREDICATE_CATALOGUE",
    )
    complete = catalog_completeness or {}
    required_catalogues = [
        "objects", "dependencies", "synonyms", "external_tables",
        "security_predicates",
    ]
    if proof_context is not None and (
        proof_context.referenced_columns or proof_context.column_ids
    ):
        required_catalogues.append("columns")
    missing = tuple(
        name for name in required_catalogues if not complete.get(name, False)
    )

    all_rows = [dict(row) for rows in (tables, views, functions, synonyms, external_tables) for row in rows]
    column_rows = [dict(row) for row in columns]
    root_id = _integer(object_id)

    by_id: dict[int, list[dict[str, object]]] = {}
    by_name: dict[tuple[str, str], list[dict[str, object]]] = {}
    for row in all_rows:
        row_id = _integer(row.get("object_id"))
        if row_id is not None:
            by_id.setdefault(row_id, []).append(row)
        by_name.setdefault((str(row.get("schema_name") or ""), str(row.get("object_name") or "")), []).append(row)

    external_ids = {_integer(row.get("object_id")) for row in external_tables}
    rls_ids = {
        _integer(row.get("target_object_id") or row.get("object_id"))
        for row in security_predicates
        if row.get("is_enabled") is None or _truthy(row.get("is_enabled"))
    }
    dependency_rows = tuple(dependencies) + tuple(static_references)

    def deny(reason: str, path: tuple[str, ...]) -> DataReadSafetyDecision:
        status = "SKIPPED_EXTERNAL_OR_OPAQUE_VIEW_DEPENDENCY" if object_type.strip().upper() in {"VIEW", "V"} else "SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY"
        return DataReadSafetyDecision(False, status, (reason,), path, evidence)

    root_candidates = (
        by_id.get(root_id, []) if root_id is not None
        else by_name.get((schema_name, object_name), [])
    )
    root_candidates = [
        row for row in root_candidates
        if str(row.get("schema_name") or "") == schema_name
        and str(row.get("object_name") or "") == object_name
        and _type_matches(object_type, _kind(row))
    ]
    if len(root_candidates) != 1:
        return deny("ROOT_OBJECT_MISSING_OR_AMBIGUOUS", (f"{schema_name}.{object_name}",))
    root = root_candidates[0]
    if missing:
        return deny("INCOMPLETE_SAFETY_CATALOGUE_" + "_".join(name.upper() for name in missing), (_label(root),))
    if max_nodes < 1:
        return deny("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", (_label(root),))

    visited: set[tuple[tuple[str, object], tuple[int, ...] | None]] = set()
    active: set[tuple[tuple[str, object], tuple[int, ...] | None]] = set()
    nodes_seen = 0

    def identity(row: Mapping[str, object]) -> tuple[str, object]:
        row_id = _integer(row.get("object_id"))
        return ("id", row_id) if row_id is not None else ("name", (str(row.get("schema_name") or ""), str(row.get("object_name") or "")))

    def object_columns(row: Mapping[str, object]) -> list[dict[str, object]]:
        row_id = _integer(row.get("object_id"))
        result = []
        for column in column_rows:
            column_object_id = _integer(column.get("object_id"))
            if row_id is not None and column_object_id is not None:
                if row_id != column_object_id:
                    continue
            elif (
                str(column.get("schema_name") or "") != str(row.get("schema_name") or "")
                or str(column.get("object_name") or "") != str(row.get("object_name") or "")
            ):
                continue
            result.append(column)
        return result

    def resolve_columns(
        row: Mapping[str, object], *, names: tuple[str, ...] = (),
        ids: tuple[int, ...] = (), path: tuple[str, ...],
    ) -> frozenset[int] | DataReadSafetyDecision:
        available = object_columns(row)
        resolved_ids: set[int] = set()
        resolved_names: set[int] = set()
        for requested_id in ids:
            candidates = [
                column for column in available
                if _integer(column.get("column_id")) == requested_id
            ]
            if len(candidates) != 1:
                return deny("PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS", path)
            resolved_ids.add(requested_id)
        for name in names:
            candidates = [
                column for column in available
                if str(column.get("column_name") or "") == name
            ]
            if len(candidates) != 1:
                return deny("PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS", path)
            column_id = _integer(candidates[0].get("column_id"))
            if column_id is None:
                return deny("PROJECTED_COLUMN_ID_UNAVAILABLE", path)
            resolved_names.add(column_id)
        if resolved_ids and resolved_names and resolved_ids != resolved_names:
            return deny("PROJECTED_COLUMN_IDENTITY_MISMATCH", path)
        return frozenset(resolved_ids or resolved_names)

    def computed_column_ids(
        row: Mapping[str, object], *, path: tuple[str, ...],
    ) -> frozenset[int] | DataReadSafetyDecision:
        result: set[int] = set()
        for column in object_columns(row):
            value = column.get("is_computed")
            if value in (None, ""):
                return deny("COLUMN_COMPUTED_STATUS_UNPROVEN", path)
            if _truthy(value):
                column_id = _integer(column.get("column_id"))
                if column_id is None:
                    return deny("COMPUTED_COLUMN_ID_UNAVAILABLE", path)
                result.add(column_id)
        return frozenset(result)

    def resolve_target(
        dep: Mapping[str, object], path: tuple[str, ...],
    ) -> tuple[dict[str, object], frozenset[int] | None] | DataReadSafetyDecision:
        server = str(dep.get("target_server") or "").strip()
        database = str(dep.get("target_database") or "").strip().strip("[]")
        if server:
            return deny("LINKED_SERVER_DEPENDENCY", path + ("[EXTERNAL_SERVER]",))
        if database and database != current_database.strip("[]"):
            return deny("CROSS_DATABASE_DEPENDENCY", path + ("[OTHER_DATABASE]",))
        if any(_truthy(dep.get(field)) for field in ("is_ambiguous", "is_caller_dependent", "dynamic_sql_opaque", "dependency_resolution_opaque")):
            return deny("AMBIGUOUS_CALLER_DEPENDENT_OR_OPAQUE_DEPENDENCY", path)
        reference_kind = str(dep.get("reference_kind") or "").upper()
        if reference_kind in {"FOUR_PART", "SYNONYM_EXTERNAL", *EXTERNAL_PRIMITIVES}:
            return deny("EXTERNAL_OR_PASS_THROUGH_DEPENDENCY", path)
        target_id = _integer(dep.get("referenced_id"))
        target_schema = str(dep.get("target_schema") or "")
        target_object = str(dep.get("target_object") or "")
        candidates = (
            by_id.get(target_id, []) if target_id is not None
            else by_name.get((target_schema, target_object), [])
        )
        if target_schema:
            candidates = [
                row for row in candidates
                if str(row.get("schema_name") or "") == target_schema
            ]
        if target_object:
            candidates = [
                row for row in candidates
                if str(row.get("object_name") or "") == target_object
            ]
        if len(candidates) != 1:
            return deny("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", path + ("[UNRESOLVED_TARGET]",))
        target = candidates[0]
        if _kind(target) in TABLE_TYPES:
            target_column_id = _integer(
                dep.get("target_column_id")
                if "target_column_id" in dep
                else dep.get("referenced_minor_id")
            )
            target_column_name = str(dep.get("target_column") or "")
            if target_column_id is not None and target_column_id > 0:
                resolved = resolve_columns(
                    target,
                    names=(target_column_name,) if target_column_name else (),
                    ids=(target_column_id,), path=path + (_label(target),),
                )
                if isinstance(resolved, DataReadSafetyDecision):
                    return resolved
                return target, resolved
            if target_column_name:
                resolved = resolve_columns(
                    target, names=(target_column_name,), path=path + (_label(target),),
                )
                if isinstance(resolved, DataReadSafetyDecision):
                    return resolved
                return target, resolved
            # Without minor-ID attribution, traverse every computed expression
            # that the reference could evaluate rather than assuming it is safe.
            computed = computed_column_ids(target, path=path + (_label(target),))
            if isinstance(computed, DataReadSafetyDecision):
                return computed
            return target, computed
        return target, None

    def walk(
        row: dict[str, object], path: tuple[str, ...],
        relevant_columns: frozenset[int] | None,
    ) -> DataReadSafetyDecision | None:
        nonlocal nodes_seen
        column_key = None if relevant_columns is None else tuple(sorted(relevant_columns))
        node_key = (identity(row), column_key)
        label = _label(row)
        node_path = path + (label,)
        if node_key in active:
            return deny("DEPENDENCY_CYCLE", node_path)
        if node_key in visited:
            return None
        nodes_seen += 1
        if nodes_seen > max_nodes:
            return deny("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", node_path)
        row_id = _integer(row.get("object_id"))
        kind = _kind(row)
        if row_id in external_ids or kind in {"EXTERNAL_TABLE", "ET"}:
            return deny("EXTERNAL_TABLE_READ", node_path)
        if row_id in rls_ids:
            return deny("ROW_LEVEL_SECURITY_PREDICATE", node_path)
        if kind in CLR_TYPES:
            return deny("UNSAFE_CLR_FUNCTION", node_path)
        if kind in PROGRAMMABLE_TYPES:
            definition = _definition(row)
            available = _truthy(row.get("definition_available")) if "definition_available" in row else bool(definition)
            if not available or not definition:
                return deny("MODULE_DEFINITION_UNAVAILABLE_OR_ENCRYPTED", node_path)
            if any(_truthy(row.get(field)) for field in ("is_encrypted", "definition_opaque", "dynamic_sql_present", "dynamic_sql_opaque", "dependency_resolution_opaque")):
                return deny("MODULE_DEFINITION_DYNAMIC_OR_OPAQUE", node_path)
            for primitive in EXTERNAL_PRIMITIVES:
                if re.search(rf"\b{primitive}\s*\(", definition, re.IGNORECASE):
                    return deny(f"EXTERNAL_QUERY_PRIMITIVE_{primitive}", node_path)
        if kind in {"SYNONYM", "SN"} or "base_object_name" in row:
            parts = _split_multipart(str(row.get("base_object_name") or ""))
            if parts is None or len(parts) not in {2, 3}:
                return deny("SYNONYM_TARGET_UNRESOLVED_OR_EXTERNAL", node_path)
            if len(parts) == 3:
                if parts[0] != current_database.strip("[]"):
                    return deny("CROSS_DATABASE_SYNONYM", node_path + ("[OTHER_DATABASE]",))
                parts = parts[1:]
            candidates = by_name.get((parts[0], parts[1]), [])
            if len(candidates) != 1:
                return deny("SYNONYM_TARGET_MISSING_OR_AMBIGUOUS", node_path + (".".join(parts),))
            active.add(node_key)
            result = walk(candidates[0], node_path, relevant_columns)
            active.remove(node_key)
            if result:
                return result

        source_id = _integer(row.get("object_id"))
        matching: list[Mapping[str, object]] = []
        for dep in dependency_rows:
            dep_source_id = _integer(
                dep.get("source_object_id") or dep.get("referencing_id")
            )
            same_source = (
                source_id is not None and dep_source_id is not None
                and source_id == dep_source_id
            ) or (
                (source_id is None or dep_source_id is None)
                and str(dep.get("source_schema") or "") == str(row.get("schema_name") or "")
                and str(dep.get("source_object") or "") == str(row.get("object_name") or "")
            )
            if not same_source:
                continue
            source_column_id = _integer(
                dep.get("source_column_id")
                if "source_column_id" in dep
                else dep.get("referencing_minor_id")
            )
            if relevant_columns is None:
                matching.append(dep)
            elif not relevant_columns:
                # COUNT_BIG(*) over a proven physical local table does not
                # evaluate computed expressions. RLS is checked separately.
                continue
            elif kind in TABLE_TYPES:
                if source_column_id is None or source_column_id == 0:
                    return deny(
                        "TABLE_EXPRESSION_COLUMN_ATTRIBUTION_INCOMPLETE", node_path,
                    )
                if source_column_id in relevant_columns:
                    matching.append(dep)
            elif source_column_id in (None, 0) or source_column_id in relevant_columns:
                matching.append(dep)

        if kind in TABLE_TYPES and relevant_columns:
            computed = computed_column_ids(row, path=node_path)
            if isinstance(computed, DataReadSafetyDecision):
                return computed
            selected_computed = computed & relevant_columns
            proven_computed = {
                _integer(
                    dep.get("source_column_id")
                    if "source_column_id" in dep
                    else dep.get("referencing_minor_id")
                )
                for dep in matching
            }
            if any(column_id not in proven_computed for column_id in selected_computed):
                return deny("COMPUTED_COLUMN_DEPENDENCY_UNPROVEN", node_path)
        active.add(node_key)
        for dep in matching:
            resolved = resolve_target(dep, node_path)
            if isinstance(resolved, DataReadSafetyDecision):
                active.remove(node_key)
                return resolved
            target, target_columns = resolved
            result = walk(target, node_path, target_columns)
            if result:
                active.remove(node_key)
                return result
        active.remove(node_key)
        visited.add(node_key)
        return None

    if proof_context is None:
        root_columns: frozenset[int] | None = None
    elif proof_context.count_only and not (
        proof_context.referenced_columns or proof_context.column_ids
    ):
        root_columns = frozenset()
    else:
        resolved_root_columns = resolve_columns(
            root,
            names=proof_context.referenced_columns,
            ids=proof_context.column_ids,
            path=(_label(root),),
        )
        if isinstance(resolved_root_columns, DataReadSafetyDecision):
            return resolved_root_columns
        if not resolved_root_columns:
            return deny("READ_PROOF_CONTEXT_HAS_NO_COLUMNS", (_label(root),))
        for column in object_columns(root):
            column_id = _integer(column.get("column_id"))
            if column_id not in resolved_root_columns:
                continue
            if _truthy(column.get("is_hidden")):
                return deny("HIDDEN_PROJECTED_COLUMN", (_label(root),))
        root_columns = resolved_root_columns

    denied = walk(root, (), root_columns)
    return denied or DataReadSafetyDecision(True, "ELIGIBLE_LOCAL_ONLY_DATA_READ", (), (_label(root),), evidence)


def evaluate_run_data_read_safety(
    run: object, *, schema_name: str, object_name: str, object_type: str,
    proof_context: DataReadProofContext,
) -> DataReadSafetyDecision:
    """Adapt a sequential run's discovered metadata to the reusable proof contract."""
    data = getattr(run, "data")
    errors = getattr(run, "errors", ())

    def rows(name: str, default_type: str = "") -> tuple[dict[str, object], ...]:
        result = []
        for original in data.get(name, ()):
            row = dict(original)
            if default_type and not _kind(row):
                row["object_type"] = default_type
            result.append(row)
        return tuple(result)

    tables = rows("tables", "USER_TABLE")
    views = rows("views", "VIEW")
    functions = rows("functions")
    synonyms = rows("synonyms", "SYNONYM")
    external_tables = rows("external_tables", "EXTERNAL_TABLE")
    candidates = [
        row for group in (tables, views, functions, synonyms, external_tables)
        for row in group
        if str(row.get("schema_name") or "") == schema_name
        and str(row.get("object_name") or "") == object_name
    ]
    object_id = candidates[0].get("object_id") if len(candidates) == 1 else None

    def complete(name: str) -> bool:
        return name in data and not any(
            str(error.get("query_name") or "") == name for error in errors
        )

    return evaluate_data_read_safety(
        current_database=str(getattr(run, "database")),
        schema_name=schema_name,
        object_name=object_name,
        object_id=object_id,
        object_type=object_type,
        tables=tables,
        views=views,
        functions=functions,
        synonyms=synonyms,
        dependencies=data.get("dependencies", ()),
        static_references=data.get("static_references", ()),
        external_tables=external_tables,
        security_predicates=data.get("security_predicates", ()),
        columns=data.get("columns", ()),
        proof_context=proof_context,
        catalog_completeness={
            "objects": all(
                complete(name)
                for name in ("tables", "views", "functions", "synonyms", "external_tables")
            ),
            "columns": complete("columns"),
            **{
                name: complete(name)
                for name in ("dependencies", "synonyms", "external_tables", "security_predicates")
            },
        },
    )


__all__ = (
    "DataReadProofContext", "DataReadSafetyDecision", "EXTERNAL_PRIMITIVES",
    "evaluate_data_read_safety", "evaluate_run_data_read_safety",
)
