"""Metadata-only proof that a user-data read cannot leave the current database."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable, Mapping


EXTERNAL_PRIMITIVES = ("OPENQUERY", "OPENROWSET", "OPENDATASOURCE")
PROGRAMMABLE_TYPES = frozenset({"VIEW", "V", "SQL_SCALAR_FUNCTION", "SQL_TABLE_VALUED_FUNCTION", "SQL_INLINE_TABLE_VALUED_FUNCTION", "FN", "IF", "TF"})
CLR_TYPES = frozenset({"CLR_SCALAR_FUNCTION", "CLR_TABLE_VALUED_FUNCTION", "FS", "FT"})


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
    catalog_completeness: Mapping[str, bool] | None = None,
    max_nodes: int = 256,
) -> DataReadSafetyDecision:
    """Return allow only after the reachable object graph is conclusively local."""
    evidence = ("OBJECT_CATALOGUE", "DEPENDENCY_CATALOGUE", "SYNONYM_CATALOGUE", "EXTERNAL_TABLE_CATALOGUE", "SECURITY_PREDICATE_CATALOGUE")
    complete = catalog_completeness or {}
    missing = tuple(name for name in ("dependencies", "synonyms", "external_tables", "security_predicates") if not complete.get(name, False))

    all_rows = [dict(row) for rows in (tables, views, functions, synonyms, external_tables) for row in rows]
    root_id = _integer(object_id)
    root_present = (
        any(_integer(row.get("object_id")) == root_id for row in all_rows)
        if root_id is not None
        else any(
            str(row.get("schema_name") or "") == schema_name
            and str(row.get("object_name") or "") == object_name
            for row in all_rows
        )
    )
    if not root_present:
        all_rows.append({"object_id": root_id, "schema_name": schema_name, "object_name": object_name, "object_type": object_type})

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

    root_candidates = by_id.get(root_id, []) if root_id is not None else by_name.get((schema_name, object_name), [])
    if len(root_candidates) != 1:
        return deny("ROOT_OBJECT_MISSING_OR_AMBIGUOUS", (f"{schema_name}.{object_name}",))
    root = root_candidates[0]
    if missing:
        return deny("INCOMPLETE_SAFETY_CATALOGUE_" + "_".join(name.upper() for name in missing), (_label(root),))
    if max_nodes < 1:
        return deny("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", (_label(root),))

    visited: set[tuple[str, object]] = set()
    active: set[tuple[str, object]] = set()
    nodes_seen = 0

    def identity(row: Mapping[str, object]) -> tuple[str, object]:
        row_id = _integer(row.get("object_id"))
        return ("id", row_id) if row_id is not None else ("name", (str(row.get("schema_name") or ""), str(row.get("object_name") or "")))

    def resolve_target(dep: Mapping[str, object], path: tuple[str, ...]) -> dict[str, object] | DataReadSafetyDecision:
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
        candidates = by_id.get(target_id, []) if target_id is not None else by_name.get((str(dep.get("target_schema") or ""), str(dep.get("target_object") or "")), [])
        if len(candidates) != 1:
            return deny("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", path + (f"{dep.get('target_schema') or '?'}.{dep.get('target_object') or '?'}",))
        return candidates[0]

    def walk(row: dict[str, object], path: tuple[str, ...]) -> DataReadSafetyDecision | None:
        nonlocal nodes_seen
        node_key = identity(row)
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
            result = walk(candidates[0], node_path)
            active.remove(node_key)
            if result:
                return result

        source_id = _integer(row.get("object_id"))
        matching = []
        # Ordinary-table expression dependencies belong to computed columns.
        # Data-read callers either omit those columns or skip them explicitly,
        # so traversing them here would incorrectly reject the safe projection.
        if kind in PROGRAMMABLE_TYPES:
            for dep in dependency_rows:
                dep_source_id = _integer(dep.get("source_object_id") or dep.get("referencing_id"))
                if source_id is not None and dep_source_id is not None:
                    if source_id == dep_source_id:
                        matching.append(dep)
                elif str(dep.get("source_schema") or "") == str(row.get("schema_name") or "") and str(dep.get("source_object") or "") == str(row.get("object_name") or ""):
                    matching.append(dep)
        active.add(node_key)
        for dep in matching:
            target = resolve_target(dep, node_path)
            if isinstance(target, DataReadSafetyDecision):
                active.remove(node_key)
                return target
            result = walk(target, node_path)
            if result:
                active.remove(node_key)
                return result
        active.remove(node_key)
        visited.add(node_key)
        return None

    denied = walk(root, ())
    return denied or DataReadSafetyDecision(True, "ELIGIBLE_LOCAL_ONLY_DATA_READ", (), (_label(root),), evidence)


def evaluate_run_data_read_safety(
    run: object, *, schema_name: str, object_name: str, object_type: str,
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
        catalog_completeness={
            name: complete(name)
            for name in ("dependencies", "synonyms", "external_tables", "security_predicates")
        },
    )


__all__ = (
    "DataReadSafetyDecision", "EXTERNAL_PRIMITIVES", "evaluate_data_read_safety",
    "evaluate_run_data_read_safety",
)
