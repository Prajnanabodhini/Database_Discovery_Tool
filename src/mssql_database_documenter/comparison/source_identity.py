"""Sanitized source identity and pair-intent contracts for offline comparison."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Any


SOURCE_IDENTITY_VERSION = "comparison-source-identity-v1"
PAIR_CONTEXT_VERSION = "comparison-pair-context-v1"
_SHA256_HEX = re.compile(r"^[0-9A-Fa-f]{64}$")


def _digest(value: Any) -> str:
    text = str(value or "").strip()
    return text.lower() if _SHA256_HEX.fullmatch(text) else ""


def _permission(value: Any) -> str:
    text = str(value if value is not None else "").strip().upper()
    if text in {"1", "TRUE", "GRANTED"}:
        return "GRANTED"
    if text in {"0", "FALSE", "DENIED"}:
        return "DENIED"
    return "UNKNOWN"


def _case_mode(collation: str) -> str:
    upper = collation.upper()
    if "_CS_" in upper or upper.endswith("_CS"):
        return "CASE_SENSITIVE"
    if "_CI_" in upper or upper.endswith("_CI"):
        return "CASE_INSENSITIVE"
    return "UNKNOWN"


def build_source_identity(
    connection_identity: dict[str, Any], database_capability: dict[str, Any],
    *, database_name: str,
) -> dict[str, Any]:
    """Build a share-safe identity without retaining raw server/login material."""
    instance_key = _digest(connection_identity.get("server_instance_identity_sha256"))
    source_key = _digest(connection_identity.get("database_source_identity_sha256"))
    principal_key = _digest(
        connection_identity.get("principal_identity_sha256")
        or connection_identity.get("visibility_scope_sha256")
    )
    permissions = {
        "view_definition": _permission(connection_identity.get("has_view_definition")),
        "database_select": _permission(connection_identity.get("has_database_select")),
    }
    coverage_state = (
        "LIMITED" if "DENIED" in permissions.values()
        else "CAPABILITY_OBSERVED" if all(value == "GRANTED" for value in permissions.values())
        else "UNKNOWN"
    )
    coverage_material = {
        "principal_identity_sha256": principal_key or "UNKNOWN",
        "permissions": permissions,
    }
    coverage_fingerprint = hashlib.sha256(
        json.dumps(coverage_material, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest() if principal_key and coverage_state != "UNKNOWN" else ""
    collation = str(database_capability.get("collation_name") or "")
    return {
        "schema_version": SOURCE_IDENTITY_VERSION,
        "state": "KNOWN" if source_key and instance_key else "UNKNOWN",
        "source_identity_sha256": source_key,
        "instance_identity_sha256": instance_key,
        "database_name": str(connection_identity.get("database_name") or database_name),
        "database_collation": collation,
        "identifier_case_mode": _case_mode(collation),
        "provenance": "registered-connection-identity-query",
        "principal_evidence": {
            "principal_identity_sha256": principal_key,
            "interpretation": "Opaque principal identity only; equality is not permission or coverage proof.",
        },
        "coverage_evidence": {
            "state": coverage_state,
            "permissions": permissions,
            "database_owner_context": _permission(connection_identity.get("is_database_owner_context")),
            "fingerprint_sha256": coverage_fingerprint,
            "interpretation": "Capability observations plus category evidence are required; this is not global completeness proof.",
        },
    }


def coerce_source_identity(value: Any, *, database_name: str = "UNKNOWN") -> dict[str, Any]:
    if isinstance(value, dict) and value.get("schema_version") == SOURCE_IDENTITY_VERSION:
        source_key = _digest(value.get("source_identity_sha256"))
        instance_key = _digest(value.get("instance_identity_sha256"))
        principal = value.get("principal_evidence") if isinstance(value.get("principal_evidence"), dict) else {}
        coverage = value.get("coverage_evidence") if isinstance(value.get("coverage_evidence"), dict) else {}
        permissions = coverage.get("permissions") if isinstance(coverage.get("permissions"), dict) else {}
        coverage_state = str(coverage.get("state") or "UNKNOWN").upper()
        normalized_permissions = {
            "view_definition": _permission(permissions.get("view_definition")),
            "database_select": _permission(permissions.get("database_select")),
        }
        if "DENIED" in normalized_permissions.values():
            coverage_state = "LIMITED"
        elif coverage_state != "CAPABILITY_OBSERVED" or set(normalized_permissions.values()) != {"GRANTED"}:
            coverage_state = "UNKNOWN"
        collation = str(value.get("database_collation") or "")
        return {
            "schema_version": SOURCE_IDENTITY_VERSION,
            "state": "KNOWN" if source_key and instance_key else "UNKNOWN",
            "source_identity_sha256": source_key,
            "instance_identity_sha256": instance_key,
            "database_name": str(value.get("database_name") or database_name),
            "database_collation": collation,
            "identifier_case_mode": _case_mode(collation),
            "provenance": (
                str(value.get("provenance"))
                if value.get("provenance") in {"registered-connection-identity-query", "synthetic-test"}
                else "persisted-source-identity-v1"
            ),
            "principal_evidence": {
                "principal_identity_sha256": _digest(principal.get("principal_identity_sha256")),
                "interpretation": "Opaque principal identity only; equality is not permission or coverage proof.",
            },
            "coverage_evidence": {
                "state": coverage_state,
                "permissions": normalized_permissions,
                "database_owner_context": _permission(coverage.get("database_owner_context")),
                "fingerprint_sha256": _digest(coverage.get("fingerprint_sha256")),
                "interpretation": "Capability observations plus category evidence are required; this is not global completeness proof.",
            },
        }
    return {
        "schema_version": SOURCE_IDENTITY_VERSION,
        "state": "UNKNOWN",
        "source_identity_sha256": "",
        "instance_identity_sha256": "",
        "database_name": database_name,
        "database_collation": "",
        "identifier_case_mode": "UNKNOWN",
        "provenance": "legacy-or-missing-source-identity",
        "principal_evidence": {
            "principal_identity_sha256": "",
            "interpretation": "Legacy evidence cannot establish principal or permission equivalence.",
        },
        "coverage_evidence": {
            "state": "UNKNOWN", "permissions": {}, "fingerprint_sha256": "",
            "database_owner_context": "UNKNOWN",
            "interpretation": "Legacy evidence cannot establish comparable completeness.",
        },
    }


def _timestamp(value: Any) -> datetime | None:
    text = str(value or "").strip().replace("Z", "+00:00")
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text)
        return parsed if parsed.utcoffset() is not None else None
    except (ValueError, OverflowError):
        return None


def _window(value: Any) -> tuple[datetime | None, datetime | None]:
    if not isinstance(value, dict):
        instant = _timestamp(value)
        return instant, instant
    start, end = _timestamp(value.get("started_utc")), _timestamp(value.get("finished_utc"))
    return (start, end) if start and end and start <= end else (None, None)


def pair_context(
    left_label: str, right_label: str, left: Any, right: Any,
    *, left_timestamp: Any = None, right_timestamp: Any = None,
) -> dict[str, Any]:
    left_identity = coerce_source_identity(left)
    right_identity = coerce_source_identity(right)
    left_key = str(left_identity.get("source_identity_sha256") or "")
    right_key = str(right_identity.get("source_identity_sha256") or "")
    both_known = left_identity.get("state") == right_identity.get("state") == "KNOWN"
    same_location = (
        left_identity["instance_identity_sha256"], left_identity["database_name"],
    ) == (
        right_identity["instance_identity_sha256"], right_identity["database_name"],
    )
    same_source = both_known and left_key == right_key and same_location
    distinct_sources = both_known and left_key != right_key and not same_location
    _, left_end = _window(left_timestamp)
    right_start, _ = _window(right_timestamp)
    time_ordered = bool(same_source and left_end and right_start and left_end < right_start)
    left_coverage = left_identity.get("coverage_evidence") or {}
    right_coverage = right_identity.get("coverage_evidence") or {}
    coverage_compatible = bool(
        same_source
        and isinstance(left, dict) and left.get("verified_catalogue_scope") is True
        and isinstance(right, dict) and right.get("verified_catalogue_scope") is True
        and left_coverage.get("state") == right_coverage.get("state") == "CAPABILITY_OBSERVED"
        and left_coverage.get("database_owner_context") == right_coverage.get("database_owner_context") == "GRANTED"
        and left_coverage.get("fingerprint_sha256")
        and left_coverage.get("fingerprint_sha256") == right_coverage.get("fingerprint_sha256")
    )
    temporal = time_ordered and coverage_compatible
    intent = (
        "SAME_SOURCE_HISTORY" if temporal
        else "SAME_SOURCE_STRUCTURAL_UNORDERED" if same_source
        else "CROSS_SOURCE_STRUCTURAL" if distinct_sources
        else "UNCERTAIN_SOURCE"
    )
    return {
        "schema_version": PAIR_CONTEXT_VERSION,
        "left": left_label,
        "right": right_label,
        "intent": intent,
        "same_source": same_source,
        "distinct_sources": distinct_sources,
        "temporal": temporal,
        "time_ordered": time_ordered,
        "coverage_compatible": coverage_compatible,
        "identity_mapping": "EXACT_LOGICAL_IDENTIFIERS",
        "reason": (
            "Known source, ordered capture windows and compatible catalogue scope support category-qualified history."
            if temporal else
            "Known source identity matches. Capture order or compatible verified catalogue scope is unproved."
            if same_source else
            "Known durable source identities differ; comparison is structural and non-causal."
            if distinct_sources else
            "Source identity is missing or legacy; observed fields remain usable but chronology and absence are unproved."
        ),
    }


def build_pair_contexts(
    labels: list[str], identities: dict[str, Any], timestamps: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    indexes = ((0, 1, "A_TO_B"), (1, 2, "B_TO_C"), (0, 2, "A_TO_C"))
    return {
        name: pair_context(
            labels[left], labels[right], identities.get(labels[left]), identities.get(labels[right]),
            left_timestamp=(timestamps or {}).get(labels[left]),
            right_timestamp=(timestamps or {}).get(labels[right]),
        )
        for left, right, name in indexes if right < len(labels)
    }
