"""Versioned source-local catalogue coverage used to support missing-side claims."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from collections.abc import Iterable, Mapping
from typing import Any

from ..programmable_queries import PROGRAMMABLE_QUERIES
from ..queries import METADATA_QUERIES, QUERIES, QuerySpec
from .normalizers import exact_identity_key


COVERAGE_VERSION = "registered-catalogue-coverage-v1"
CONNECTION_CAPABILITIES = "02_Server_Database/CONNECTION_CAPABILITIES.json"
IDENTITY_QUERY = QUERIES[0]
IDENTITY_COLUMNS = frozenset({
    "database_name", "server_instance_identity_sha256", "database_source_identity_sha256",
    "principal_identity_sha256", "has_view_definition", "has_database_select",
    "is_database_owner_context",
})


def observes_identity(headers: list[str], rows: list[dict[str, Any]], database: str) -> bool:
    return (
        len(rows) == 1 and rows[0].get("database_name") == database
        and len(headers) == len(set(headers)) and IDENTITY_COLUMNS.issubset(headers)
    )


@dataclass(frozen=True, slots=True)
class CoveredCatalogue:
    query: QuerySpec
    stage: str
    path: str
    keys: tuple[str, ...]
    required_values: tuple[str, ...] = ()


# Only database-local structural identity populations are covered here.
# Inferred, optional, server-level and data scan categories need separate proof.
_METADATA_KEYS = {
    "schemas": ("schema_name",),
    "tables": ("schema_name", "object_name"),
    "columns": ("schema_name", "object_name", "column_name"),
    "primary_keys": ("schema_name", "object_name", "constraint_name", "key_ordinal"),
    "foreign_keys": ("source_schema", "source_object", "constraint_name", "constraint_column_id"),
}
_PROGRAMMABLE_PATHS = {
    "views": "08_Views/VIEW_CATALOGUE.csv",
    "procedures": "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv",
    "functions": "10_Functions/FUNCTION_CATALOGUE.csv",
    "synonyms": "12_Synonyms_Sequences/SYNONYM_CATALOGUE.csv",
    "sequences": "12_Synonyms_Sequences/SEQUENCE_CATALOGUE.csv",
}
COVERED_CATALOGUES = {
    **{
        query.name: CoveredCatalogue(
            query, "metadata", f"{query.output_folder}/{query.output_name}",
            _METADATA_KEYS[query.name], ("data_type",) if query.name == "columns" else (),
        )
        for query in METADATA_QUERIES if query.name in _METADATA_KEYS
    },
    **{
        query.name: CoveredCatalogue(
            query, "programmable_objects", _PROGRAMMABLE_PATHS[query.name], ("schema_name", "object_name"),
        )
        for query in PROGRAMMABLE_QUERIES if query.name in _PROGRAMMABLE_PATHS
    },
}


@dataclass(frozen=True, slots=True)
class QueryObservation:
    query_sha256: str
    identity_sha256: str
    row_count: int


def observe_query(
    spec: CoveredCatalogue, headers: Iterable[str], rows: Iterable[Mapping[str, Any]], database: str,
) -> QueryObservation | None:
    fields = tuple(headers)
    if len(fields) != len(set(fields)) or not {"database_name", *spec.keys, *spec.required_values}.issubset(fields):
        return None
    identities: set[tuple[str, ...]] = set()
    for row in rows:
        key = tuple(exact_identity_key(row.get(field)) for field in spec.keys)
        if (
            row.get("database_name") != database or not all(key) or key in identities
            or any(not str(row.get(field) or "").strip() for field in spec.required_values)
        ):
            return None
        identities.add(key)
    payload = json.dumps(sorted(identities), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return QueryObservation(
        hashlib.sha256(spec.query.sql.encode("utf-8")).hexdigest(),
        hashlib.sha256(payload).hexdigest(), len(identities),
    )


def coverage_document(identity: dict[str, Any], observed: Mapping[str, QueryObservation]) -> dict[str, Any]:
    return {
        "schema_version": COVERAGE_VERSION,
        "source_identity_sha256": identity["source_identity_sha256"],
        "identity_query_sha256": hashlib.sha256(IDENTITY_QUERY.sql.encode("utf-8")).hexdigest(),
        "scope_sha256": identity["coverage_evidence"]["fingerprint_sha256"],
        "queries": {name: asdict(value) for name, value in sorted(observed.items())},
    }


def absence_decision(code: str, *, query: str | None = None, count: int | None = None) -> dict[str, Any]:
    return {
        "schema_version": COVERAGE_VERSION,
        "state": "PROVEN" if code == "CATALOGUE_QUERY_COMPLETE" else "NOT_PROVEN",
        "code": code,
        "query": query,
        "row_count": count,
    }


def category_subject(category: str) -> str:
    return {"data_types": "columns"}.get(category, category)


def matching_scope(document: Any, identity: dict[str, Any]) -> bool:
    return (
        isinstance(document, dict) and document.get("schema_version") == COVERAGE_VERSION
        and document.get("identity_query_sha256") == hashlib.sha256(IDENTITY_QUERY.sql.encode("utf-8")).hexdigest()
        and bool(identity.get("source_identity_sha256"))
        and document.get("source_identity_sha256") == identity["source_identity_sha256"]
        and document.get("scope_sha256") == identity["coverage_evidence"]["fingerprint_sha256"]
        and isinstance(document.get("queries"), dict)
    )


def assess_absence(
    category: str, *, identity: dict[str, Any], document: Any, manifest: dict[str, Any],
    verified: bool, headers: Iterable[str], rows: list[dict[str, str]],
    errors: Iterable[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    subject = category_subject(category)
    spec = COVERED_CATALOGUES.get(subject)
    if spec is None:
        return absence_decision("CATEGORY_SCOPE_UNPROVED")
    if not verified or not isinstance(document, dict) or document.get("schema_version") != COVERAGE_VERSION:
        return absence_decision("VERIFIED_CURRENT_QUERY_EVIDENCE_REQUIRED", query=subject)
    if not matching_scope(document, identity):
        return absence_decision("SOURCE_SCOPE_CONFLICT", query=subject)
    capability = identity["coverage_evidence"]
    if (
        identity.get("state") != "KNOWN" or capability["state"] != "CAPABILITY_OBSERVED"
        or capability.get("database_owner_context") != "GRANTED"
        or not identity["principal_evidence"]["principal_identity_sha256"]
    ):
        return absence_decision("DATABASE_CATALOGUE_VISIBILITY_UNPROVED", query=subject)
    stages = manifest.get("stages") or []
    lifecycle = manifest.get("lifecycle") or {}
    if not isinstance(lifecycle, dict) or (
        lifecycle.get("schema_version") != "run-lifecycle-v1"
        or lifecycle.get("terminal_state") not in {"COMPLETE", "COMPLETE_WITH_WARNINGS"}
        or lifecycle.get("operation_status") not in {"SUCCESS", "SUCCESS_WITH_WARNINGS"}
        or lifecycle.get("discovery_completeness") != "COMPLETE"
    ):
        return absence_decision("COMPLETED_RUN_REQUIRED", query=subject)
    if [
        row.get("status") for row in stages
        if isinstance(row, dict) and row.get("stage") == spec.stage
    ] != ["PASS"]:
        return absence_decision("PRODUCING_STAGE_UNPROVED", query=subject)
    if any(
        str(item.get("query_name") or "").casefold() in {subject, "connection_identity", "database_capabilities"}
        for item in errors
    ):
        return absence_decision("RECORDED_QUERY_LIMITATION", query=subject)
    entry = document["queries"].get(subject)
    if not isinstance(entry, dict) or type(entry.get("row_count")) is not int:
        return absence_decision("REGISTERED_QUERY_NOT_OBSERVED", query=subject)
    actual = observe_query(spec, headers, rows, identity["database_name"])
    if actual is None or entry != asdict(actual):
        return absence_decision("QUERY_ARTIFACT_MISMATCH", query=subject)
    return absence_decision("CATALOGUE_QUERY_COMPLETE", query=subject, count=actual.row_count)

