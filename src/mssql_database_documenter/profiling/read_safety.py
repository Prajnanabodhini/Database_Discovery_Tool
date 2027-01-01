"""Metadata-only proof that a user-data read cannot leave the current database."""

from __future__ import annotations

from dataclasses import dataclass, replace
import re
from typing import Iterable, Mapping

from ..redaction import redact_text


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
    if type(value) is int:
        return value
    if isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,12}", value):
        return int(value)
    return None


def _positive_id(value: object) -> int | None:
    number = _integer(value)
    return number if number is not None and number > 0 else None


def _bit(value: object) -> bool | None:
    if type(value) in (int, bool) and value in (0, 1):
        return bool(value)
    if isinstance(value, str) and value.casefold() in {"0", "1", "false", "true", "yes", "no", "on", "off"}:
        return value.casefold() in {"1", "true", "yes", "on"}
    return None


def _kind(row: Mapping[str, object]) -> str:
    return str(row.get("object_type") or row.get("type_desc") or row.get("type") or "").upper()


def _definition(row: Mapping[str, object]) -> str:
    return str(row.get("definition_sanitized") or row.get("definition") or "")


def _label(row: Mapping[str, object]) -> str:
    return f"{row.get('schema_name') or '?'}.{row.get('object_name') or '?'}"


_IDENTIFIER = r'(?:\[(?:[^\]]|\]\])+\]|"(?:[^"]|"")+"|[A-Za-z_#][\w@$#]*)'


def _split_multipart(value: str) -> tuple[str, ...] | None:
    value = value.strip()
    if not re.fullmatch(rf"{_IDENTIFIER}(?:\s*\.\s*{_IDENTIFIER}){{1,2}}", value):
        return None
    return tuple(
        part[1:-1].replace("]]", "]") if part.startswith("[")
        else part[1:-1].replace('""', '"') if part.startswith('"')
        else part
        for part in re.findall(_IDENTIFIER, value)
    )


@dataclass(frozen=True, slots=True)
class DataReadSafetyDecision:
    allowed: bool
    status: str
    reasons: tuple[str, ...]
    dependency_path: tuple[str, ...]
    evidence_sources: tuple[str, ...]
    proof: DataReadProof | None = None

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


@dataclass(frozen=True, slots=True)
class DataReadProof:
    database: str
    schema_name: str
    object_name: str
    object_id: int
    context: DataReadProofContext
    data_type: str = ''
    system_data_type: str = ''
    run_token: object | None = None


# Exact result fields required from the owned catalogues. The observation
# belongs only to the cursor and run that executed the registered QuerySpec.
READ_CATALOGUE_FIELDS = {
    "connection_identity": ("database_name", "has_view_definition"),
    "tables": ("database_name", "schema_name", "object_name", "object_id", "read_proof_column_count"),
    "columns": (
        "database_name", "schema_name", "object_name", "object_type", "object_id",
        "column_id", "column_name", "data_type", "system_data_type", "is_computed", "computed_definition", "is_hidden", "is_assembly_type",
    ),
    "views": ("database_name", "schema_name", "object_name", "object_id", "definition", "read_proof_column_count"),
    "functions": ("database_name", "schema_name", "object_name", "object_id", "type_desc", "definition"),
    "synonyms": ("database_name", "schema_name", "object_name", "object_id", "base_object_name"),
    "dependencies": (
        "source_database", "source_schema", "source_object", "source_object_id", "source_type", "source_column_id",
        "target_server", "target_database", "target_schema", "target_object", "target_column_id",
        "target_column", "is_caller_dependent", "is_ambiguous", "referenced_id", "read_proof_target_class",
    ),
    "external_tables": ("database_name", "schema_name", "object_name", "object_id"),
    "security_predicates": ("database_name", "target_object_id", "target_schema", "target_object", "is_enabled"),
}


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
    """Prove an explicit read through the observed local dependency graph."""
    evidence = (
        "OBJECT_CATALOGUE", "COLUMN_CATALOGUE", "READ_PROOF_CONTEXT",
        "DEPENDENCY_CATALOGUE", "SYNONYM_CATALOGUE",
        "EXTERNAL_TABLE_CATALOGUE", "SECURITY_PREDICATE_CATALOGUE",
    )

    def deny(reason: str, path: tuple[str, ...]) -> DataReadSafetyDecision:
        status = (
            "SKIPPED_EXTERNAL_OR_OPAQUE_VIEW_DEPENDENCY" if object_type.strip().upper() in VIEW_TYPES
            else "SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY"
        )
        return DataReadSafetyDecision(False, status, (reason,), path, evidence)

    root_path = (f"{schema_name}.{object_name}",)
    root_id = _positive_id(object_id)
    count_only = bool(
        proof_context and proof_context.count_only and proof_context.read_kind == "EXACT_ROW_COUNT"
        and not proof_context.referenced_columns and not proof_context.column_ids
        and object_type.strip().upper() in TABLE_TYPES
    )
    complete = catalog_completeness or {}
    required = ["objects", "dependencies", "synonyms", "external_tables", "security_predicates"]
    if not count_only:
        required.append("columns")
    missing = [name.upper() for name in required if complete.get(name) is not True]
    if missing:
        return deny("INCOMPLETE_SAFETY_CATALOGUE_" + "_".join(missing), root_path)

    def name(row: Mapping[str, object]) -> tuple[object, object]:
        return row.get("schema_name"), row.get("object_name")

    def named(row: Mapping[str, object]) -> bool:
        return all(isinstance(part, str) and part and "\x00" not in part for part in name(row))

    def local(row: Mapping[str, object], key: str = "database_name") -> bool:
        return key not in row or row[key] == current_database

    external_rows = tuple(external_tables)
    by_id: dict[int, list[Mapping[str, object]]] = {}
    by_name: dict[tuple[object, object], list[Mapping[str, object]]] = {}
    for group in (tables, views, functions, synonyms, external_rows):
        for row in group:
            identity = _positive_id(row.get("object_id"))
            if identity is None or not named(row) or not local(row):
                return deny("OBJECT_CATALOGUE_IDENTITY_UNPROVEN", root_path)
            by_id.setdefault(identity, []).append(row)
            by_name.setdefault(name(row), []).append(row)

    external_ids = {_positive_id(row.get("object_id")) for row in external_rows}
    if root_id is not None and root_id in external_ids:
        return deny("EXTERNAL_TABLE_READ", root_path)
    candidates = by_name.get((schema_name, object_name), [])
    by_root_id = by_id.get(root_id, []) if root_id is not None else []
    if (
        len(candidates) != 1 or len(by_root_id) != 1 or candidates[0] is not by_root_id[0]
        or not _type_matches(object_type, _kind(candidates[0]))
    ):
        return deny("ROOT_OBJECT_MISSING_OR_AMBIGUOUS", root_path)
    root = candidates[0]

    rls_ids: set[int] = set()
    for row in security_predicates:
        target = _positive_id(row.get("target_object_id", row.get("object_id")))
        if target is None or not local(row):
            return deny("SECURITY_PREDICATE_CATALOGUE_IDENTITY_UNPROVEN", root_path)
        policy_name = (row.get("target_schema"), row.get("target_object"))
        if all(policy_name) and any(
            _positive_id(item.get("object_id")) != target for item in by_name.get(policy_name, ())
        ):
            return deny("SECURITY_PREDICATE_CATALOGUE_IDENTITY_UNPROVEN", root_path)
        if _bit(row.get("is_enabled")) is not False:
            rls_ids.add(target)

    columns_by_id: dict[int, list[Mapping[str, object]]] = {}
    columns_by_name: dict[tuple[object, object], list[Mapping[str, object]]] = {}
    for column in columns:
        identity = _positive_id(column.get("object_id"))
        if identity is not None:
            columns_by_id.setdefault(identity, []).append(column)
        if named(column):
            columns_by_name.setdefault(name(column), []).append(column)

    edges_by_id: dict[int, list[tuple[Mapping[str, object], bool]]] = {}
    edges_by_name: dict[tuple[object, object], list[tuple[Mapping[str, object], bool]]] = {}
    for edges, native in ((dependencies, True), (static_references, False)):
        for edge in edges:
            source = _positive_id(edge.get("source_object_id", edge.get("referencing_id")))
            source_name = (edge.get("source_schema"), edge.get("source_object"))
            if native and (source is None or not local(edge, "source_database")):
                return deny("DEPENDENCY_SOURCE_IDENTITY_UNPROVEN", root_path)
            item = (edge, native)
            if source is not None:
                edges_by_id.setdefault(source, []).append(item)
            if all(source_name):
                edges_by_name.setdefault(source_name, []).append(item)

    def object_columns(row, path):
        available = columns_by_id.get(_positive_id(row.get("object_id")), [])
        named_columns = columns_by_name.get(name(row), [])
        named_ids = {id(item) for item in named_columns}
        if (
            not available or len(available) != len(named_columns)
            or _positive_id(row.get("read_proof_column_count")) != len(available)
            or any(id(column) not in named_ids for column in available)
        ):
            return deny("OBJECT_COLUMN_CATALOGUE_INCOMPLETE_OR_INCONSISTENT", path)
        by_column_id = {}
        by_column_name = {}
        for column in available:
            column_id = _positive_id(column.get("column_id"))
            column_name = column.get("column_name")
            if (
                column_id is None or column_id in by_column_id or not isinstance(column_name, str)
                or not column_name or "\x00" in column_name or column_name in by_column_name
                or not local(column)
                or ("object_type" in column and not _type_matches(_kind(row), _kind(column)))
            ):
                return deny("COLUMN_CATALOGUE_IDENTITY_UNPROVEN", path)
            if _bit(column.get("is_computed")) is None or _bit(column.get("is_hidden")) is None:
                return deny("COLUMN_COMPUTED_OR_HIDDEN_STATUS_UNPROVEN", path)
            by_column_id[column_id] = column
            by_column_name[column_name] = column_id
        return by_column_id, by_column_name

    def resolve_columns(available, path, *, names=(), ids=()):
        by_column_id, by_column_name = available
        if any(name not in by_column_name for name in names) or any(
            _positive_id(number) is None or number not in by_column_id for number in ids
        ):
            return deny("PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS", path)
        named_ids = {by_column_name[name] for name in names}
        if names and ids and named_ids != set(ids):
            return deny("PROJECTED_COLUMN_IDENTITY_MISMATCH", path)
        return frozenset(named_ids or ids)

    def resolve_target(dep, path):
        if dep.get("target_server"):
            return deny("LINKED_SERVER_DEPENDENCY", path + ("[EXTERNAL_SERVER]",))
        if dep.get("target_database") and dep["target_database"] != current_database:
            return deny("CROSS_DATABASE_DEPENDENCY", path + ("[OTHER_DATABASE]",))
        if any(_truthy(dep.get(field)) for field in (
            "is_ambiguous", "is_caller_dependent", "dynamic_sql_opaque", "dependency_resolution_opaque",
        )):
            return deny("AMBIGUOUS_CALLER_DEPENDENT_OR_OPAQUE_DEPENDENCY", path)
        kind = str(dep.get("reference_kind") or "").upper()
        if kind in {"FOUR_PART", "SYNONYM_EXTERNAL", *EXTERNAL_PRIMITIVES}:
            return deny("EXTERNAL_OR_PASS_THROUGH_DEPENDENCY", path)
        if "read_proof_target_class" in dep and dep["read_proof_target_class"] != "OBJECT_OR_COLUMN":
            return deny("DEPENDENCY_TARGET_CLASS_UNPROVEN", path)
        target_id = _positive_id(dep.get("referenced_id"))
        target_name = (dep.get("target_schema"), dep.get("target_object"))
        if dep.get("referenced_id") is not None and target_id is None:
            return deny("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", path)
        targets = by_id.get(target_id, []) if target_id else by_name.get(target_name, [])
        if len(targets) != 1:
            return deny("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", path + ("[UNRESOLVED_TARGET]",))
        target = targets[0]
        actual_name = name(target)
        if len(by_name[actual_name]) != 1 or any(
            part and part != expected for part, expected in zip(target_name, actual_name)
        ):
            return deny("TARGET_OBJECT_MISSING_OR_AMBIGUOUS", path)
        if _kind(target) in TABLE_TYPES | VIEW_TYPES:
            raw_minor = dep.get("target_column_id", dep.get("referenced_minor_id"))
            minor = _integer(raw_minor)
            column = dep.get("target_column")
            if raw_minor is not None and (minor is None or minor < 0):
                return deny("TARGET_COLUMN_ID_UNPROVEN", path)
            if minor or column:
                target_path = path + (_label(target),)
                available = object_columns(target, target_path)
                if isinstance(available, DataReadSafetyDecision):
                    return available
                resolved = resolve_columns(
                    available, target_path, names=(column,) if column else (), ids=(minor,) if minor else (),
                )
                if isinstance(resolved, DataReadSafetyDecision):
                    return resolved
                # A name without a minor ID cannot narrow a dependency's scope.
                if minor:
                    return target, resolved
        return target, None

    if proof_context is None or (not count_only and not proof_context.referenced_columns):
        return deny("READ_PROOF_CONTEXT_HAS_NO_COLUMNS", root_path)
    if proof_context.count_only and not count_only:
        return deny("INVALID_PHYSICAL_COUNT_PROOF", root_path)
    if any(not isinstance(value, str) or not value or "\x00" in value for value in proof_context.referenced_columns):
        return deny("PROJECTED_COLUMN_MISSING_OR_AMBIGUOUS", root_path)

    root_columns = None
    selected_column = {}
    if not count_only:
        available = object_columns(root, root_path)
        if isinstance(available, DataReadSafetyDecision):
            return available
        root_columns = resolve_columns(available, root_path, names=proof_context.referenced_columns, ids=proof_context.column_ids)
        if isinstance(root_columns, DataReadSafetyDecision):
            return root_columns
        if any(_bit(available[0][minor].get("is_hidden")) for minor in root_columns):
            return deny("HIDDEN_PROJECTED_COLUMN", root_path)
        if len(root_columns) == 1:
            selected_column = available[0][next(iter(root_columns))]

    cap = min(max_nodes, 256)
    visited = set()
    active = set()
    nodes = 0
    edges_seen = 0

    def walk(row, path, projection, *, physical_count=False):
        nonlocal nodes
        row_id = _positive_id(row.get("object_id"))
        key = (row_id, projection)
        node_path = path + (_label(row),)
        if key in active:
            return deny("DEPENDENCY_CYCLE", node_path)
        if key in visited:
            return None
        nodes += 1
        if nodes > cap or len(node_path) > 64:
            return deny("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", node_path)
        kind = _kind(row)
        if row_id in external_ids or kind in {"EXTERNAL_TABLE", "ET"}:
            return deny("EXTERNAL_TABLE_READ", node_path)
        if row_id in rls_ids:
            return deny("ROW_LEVEL_SECURITY_PREDICATE", node_path)
        if kind in CLR_TYPES:
            return deny("UNSAFE_CLR_FUNCTION", node_path)
        active.add(key)
        try:
            return inspect_node(row, row_id, kind, projection, node_path, physical_count)
        finally:
            active.remove(key)

    def inspect_node(row, row_id, kind, projection, path, physical_count):
        nonlocal edges_seen
        if kind in {"SYNONYM", "SN"}:
            parts = _split_multipart(str(row.get("base_object_name") or ""))
            if parts is None:
                return deny("SYNONYM_TARGET_UNRESOLVED_OR_EXTERNAL", path)
            if len(parts) == 3 and parts[0] != current_database:
                return deny("CROSS_DATABASE_SYNONYM", path + ("[OTHER_DATABASE]",))
            targets = by_name.get(parts[-2:], [])
            if len(targets) != 1 or len(by_id[_positive_id(targets[0].get("object_id"))]) != 1:
                return deny("SYNONYM_TARGET_MISSING_OR_AMBIGUOUS", path)
            # Minor IDs are specific to an object and do not travel through a synonym.
            return walk(targets[0], path, None)
        if kind not in TABLE_TYPES | PROGRAMMABLE_TYPES:
            return deny("UNRECOGNIZED_DEPENDENCY_OBJECT_KIND", path)
        if physical_count:
            return None

        if kind in PROGRAMMABLE_TYPES:
            definition = _definition(row)
            if not definition or ("definition_available" in row and not _truthy(row["definition_available"])):
                return deny("MODULE_DEFINITION_UNAVAILABLE_OR_ENCRYPTED", path)
            if any(_truthy(row.get(field)) for field in (
                "is_encrypted", "definition_opaque", "dynamic_sql_present", "dynamic_sql_opaque", "dependency_resolution_opaque",
            )):
                return deny("MODULE_DEFINITION_DYNAMIC_OR_OPAQUE", path)
            for primitive in EXTERNAL_PRIMITIVES:
                if re.search(rf"\b{primitive}\s*\(", definition, re.IGNORECASE):
                    return deny(f"EXTERNAL_QUERY_PRIMITIVE_{primitive}", path)

        selected_computed = set()
        if kind in TABLE_TYPES | VIEW_TYPES:
            available = object_columns(row, path)
            if isinstance(available, DataReadSafetyDecision):
                return available
            by_column_id = available[0]
            relevant = by_column_id.keys() if projection is None else projection
            for column_id in relevant:
                column = by_column_id[column_id]
                assembly = _bit(column.get("is_assembly_type"))
                if "is_assembly_type" in column and assembly is None:
                    return deny("COLUMN_TYPE_UNPROVEN", path)
                if assembly is True:
                    return deny("UNSAFE_CLR_COLUMN", path)
                if kind in TABLE_TYPES and _bit(column["is_computed"]):
                    expression = column.get("computed_definition")
                    if not isinstance(expression, str) or not expression.strip():
                        return deny("COMPUTED_COLUMN_DEFINITION_UNAVAILABLE", path)
                    if any(re.search(rf"\b{primitive}\s*\(", expression, re.IGNORECASE) for primitive in EXTERNAL_PRIMITIVES):
                        return deny("OPAQUE_COMPUTED_EXPRESSION", path)
                    selected_computed.add(column_id)

        items = edges_by_id.get(row_id, [])
        named_items = edges_by_name.get(name(row), [])
        direct_items = {id(edge) for edge, _ in items}
        matching = list(items) + [(edge, native) for edge, native in named_items if id(edge) not in direct_items]
        if kind in PROGRAMMABLE_TYPES and re.search(r"\b(?:FROM|JOIN)\b", definition, re.IGNORECASE) and not any(native for _, native in matching):
            return deny("MODULE_DEPENDENCY_CATALOGUE_UNPROVEN", path)

        attributed = set()
        for dep, native in matching:
            source_id = _positive_id(dep.get("source_object_id", dep.get("referencing_id")))
            source_name = (dep.get("source_schema"), dep.get("source_object"))
            source_kind = dep.get("source_type")
            if source_kind and not _type_matches(kind, str(source_kind)):
                return deny("DEPENDENCY_SOURCE_IDENTITY_MISMATCH", path)
            if (source_id is not None and source_id != row_id) or any(
                part and part != expected for part, expected in zip(source_name, name(row))
            ):
                return deny("DEPENDENCY_SOURCE_IDENTITY_MISMATCH", path)
            if kind in TABLE_TYPES:
                minor = _positive_id(dep.get("source_column_id", dep.get("referencing_minor_id")))
                if minor is None or minor not in by_column_id:
                    return deny("TABLE_EXPRESSION_COLUMN_ATTRIBUTION_INCOMPLETE", path)
                if minor not in selected_computed:
                    continue
                if native:
                    attributed.add(minor)
            # Module rows are walked even when the output column is known. The
            # module scheduler can evaluate expressions beyond that projection.
            edges_seen += 1
            if edges_seen > cap * 16:
                return deny("DEPENDENCY_TRAVERSAL_BUDGET_EXCEEDED", path)
            resolved = resolve_target(dep, path)
            if isinstance(resolved, DataReadSafetyDecision):
                return resolved
            target, target_columns = resolved
            result = walk(target, path, target_columns)
            if result is not None:
                return result
        if not selected_computed <= attributed:
            return deny("COMPUTED_COLUMN_DEPENDENCY_UNPROVEN", path)
        visited.add((row_id, projection))
        return None

    denied = walk(root, (), root_columns, physical_count=count_only)
    if denied is not None:
        return denied
    proof = DataReadProof(
        current_database, schema_name, object_name, root_id, proof_context,
        str(selected_column.get("data_type") or ""), str(selected_column.get("system_data_type") or ""),
    )
    return DataReadSafetyDecision(True, "ELIGIBLE_LOCAL_ONLY_DATA_READ", (), root_path, evidence, proof)


def evaluate_run_data_read_safety(
    run: object, *, schema_name: str, object_name: str, object_id: object, object_type: str,
    proof_context: DataReadProofContext,
) -> DataReadSafetyDecision:
    """Use only completed, permission-backed observations from this run."""
    data = getattr(run, "data")
    errors = getattr(run, "errors", ())
    database = getattr(run, "database")
    observed = getattr(run, "read_safety_catalogues", ())
    identities = [
        row for item in data.get("connection_capabilities", ()) if item.get("query") == "connection_identity"
        for row in item.get("rows", ())
    ]
    visible = (
        "connection_identity" in observed and len(identities) == 1
        and identities[0].get("database_name") == database
        and _bit(identities[0].get("has_view_definition")) is True
    )

    def rows(name: str, default_type: str = "") -> tuple[dict[str, object], ...]:
        return tuple(
            {**original, "object_type": default_type} if default_type and not _kind(original) else original
            for original in data.get(name, ())
        )

    def complete(name: str) -> bool:
        return visible and name in observed and name in data and not any(
            str(error.get("query_name") or "") == name for error in errors
        )

    result = evaluate_data_read_safety(
        current_database=database, schema_name=schema_name, object_name=object_name,
        object_id=object_id, object_type=object_type,
        tables=rows("tables", "USER_TABLE"), views=rows("views", "VIEW"), functions=rows("functions"),
        synonyms=rows("synonyms", "SYNONYM"), dependencies=data.get("dependencies", ()),
        static_references=data.get("static_references", ()), external_tables=rows("external_tables", "EXTERNAL_TABLE"),
        security_predicates=data.get("security_predicates", ()), columns=data.get("columns", ()),
        proof_context=proof_context,
        catalog_completeness={
            "objects": all(complete(name) for name in ("tables", "views", "functions", "synonyms", "external_tables")),
            **{name: complete(name) for name in ("columns", "dependencies", "synonyms", "external_tables", "security_predicates")},
        },
    )
    if (
        result.allowed and object_type in TABLE_TYPES and not proof_context.count_only
        and any(
            column.get("object_id") == object_id and column.get("column_name") in proof_context.referenced_columns
            and _bit(column.get("is_computed")) is True for column in data.get("columns", ())
        )
    ):
        result = DataReadSafetyDecision(
            False, "SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY", ("DIRECT_COMPUTED_PROJECTION_OUTSIDE_POLICY",),
            result.dependency_path, result.evidence_sources,
        )
    sensitive = getattr(run, "sensitive_values", ())
    proof = replace(result.proof, run_token=getattr(run, "_read_safety_token", None)) if result.proof else None
    path = tuple(redact_text(value, sensitive_values=sensitive) for value in result.dependency_path)
    return replace(result, dependency_path=path, proof=proof)
