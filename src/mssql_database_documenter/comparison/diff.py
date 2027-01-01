"""Stable record, timeline and numeric-delta comparison semantics."""

from __future__ import annotations

import difflib
import json
from typing import Any, Iterable

from ..lineage.static_sql import definition_fingerprint, definition_fingerprint_evidence
from .normalizers import exact_identity_key, json_number, number, numeric_change, stable_key, stable_text, valid_native_extremum
from .availability import EvidenceAvailability, coerce_availability, rejected_evidence
from .budgets import bounded_rows, current_budget, require_size


def row_status_tokens(row: dict[str, Any]) -> frozenset[str]:
    """Return every primary, interval, and timeline status carried by a row."""
    values = [row.get("status")]
    values.extend((row.get("intervals") or {}).values())
    values.extend(row.get("timeline_events") or ())
    return frozenset(str(value).upper() for value in values if value)


def row_matches_status(row: dict[str, Any], requested: str) -> bool:
    """Match a UI status filter against the complete three-run event history."""
    wanted = requested.strip().upper()
    if not wanted:
        return True
    tokens = row_status_tokens(row)
    if wanted == "CHANGED_ONLY":
        return any(
            token == "CHANGED"
            or token.startswith("CHANGED_")
            or token == "REVERTED_TO_A"
            for token in tokens
        )
    if wanted == "ADDED":
        return any(token == "ADDED" or token.startswith("ADDED_IN_") for token in tokens)
    if wanted == "REMOVED":
        return any(token == "REMOVED" or token.startswith("REMOVED_IN_") for token in tokens)
    return wanted in tokens


NONNEGATIVE_INTEGER_METRICS = frozenset({
    "column_count", "column_ordinal", "computed_columns", "distinct_count", "fanout",
    "file_count", "growth", "identity_columns", "nullable_columns", "partition_number",
    "precision", "reserved_kb", "data_kb", "row_count", "scale", "size_kb",
    "total_size_kb", "used_kb", "index_kb", "retention_period", "begin_version",
    "cleanup_version", "min_valid_version",
})


NONNEGATIVE_IDENTITY_FIELDS = frozenset({
    "key_ordinal", "constraint_column_id", "column_ordinal", "step_id",
    "parameter_id", "destination_id", "partition_number", "stats_column_id",
})


def index_rows(
    rows: Iterable[dict[str, Any]], key_fields: tuple[str, ...], nullable_keys: tuple[str, ...] = (),
) -> tuple[dict[tuple[str, ...], dict[str, Any]], str]:
    """Capture identities without letting an invalid or duplicate row supply a value."""
    indexed: dict[tuple[str, ...], dict[str, Any]] = {}
    invalid = ""
    budget = current_budget()
    for count, row in enumerate(rows, 1):
        if budget is not None:
            require_size(count, budget.limits.rows_per_category, "INPUT_ROW_LIMIT")
            budget.check()
        key = tuple(exact_identity_key(row.get(field)) for field in key_fields)
        if not all(
            (value or field in nullable_keys)
            and (field not in NONNEGATIVE_IDENTITY_FIELDS or value.isascii() and value.isdecimal() and len(value) <= 10)
            for field, value in zip(key_fields, key, strict=True)
        ):
            invalid = "Artifact contains a missing or malformed comparison identity."
            continue
        if key in indexed:
            invalid = "Artifact contains duplicate comparison identities."
        else:
            indexed[key] = row
    # Identity labels can explain a rejection but carry no rejected row payload.
    return ({key: {} for key in indexed} if invalid else indexed), invalid


def _presence_status(
    left: dict[str, Any] | None, right: dict[str, Any] | None,
    left_available: EvidenceAvailability, right_available: EvidenceAvailability,
    context: dict[str, Any],
) -> str:
    if left_available.state == "FAILED" or right_available.state == "FAILED":
        return "NOT_COMPARABLE"
    if left is None and right is None:
        return "NOT_AVAILABLE"
    present_left = left is not None
    absent = right_available if present_left else left_available
    if absent.absence_supported:
        if (
            context.get("intent") == "SAME_SOURCE_HISTORY" and context.get("coverage_compatible")
            and left_available.absence_supported and right_available.absence_supported
        ):
            return "REMOVED" if present_left else "ADDED"
        if context.get("intent") == "CROSS_SOURCE_STRUCTURAL" and context.get("identity_mapping") == "EXACT_LOGICAL_IDENTIFIERS":
            return "ONLY_IN_A" if present_left else "ONLY_IN_B"
    return "PRESENT_ONLY_ON_A_OBSERVED" if present_left else "PRESENT_ONLY_ON_B_OBSERVED"


def _row_evidence_index(
    availability: EvidenceAvailability, key_fields: tuple[str, ...],
) -> dict[tuple[str, ...], dict[str, Any]]:
    result: dict[tuple[str, ...], dict[str, Any]] = {}
    for item in availability.row_evidence:
        identity = item.get("identity")
        if not isinstance(identity, dict):
            continue
        key = tuple(exact_identity_key(identity.get(field)) for field in key_fields)
        if all(key) and key not in result:
            result[key] = item
    return result


def _field_pair_evidence(
    left_row: dict[str, Any] | None, right_row: dict[str, Any] | None,
    field_name: str, left_value: Any, right_value: Any,
) -> dict[str, Any]:
    left_fields = left_row.get("fields") if isinstance(left_row, dict) else None
    right_fields = right_row.get("fields") if isinstance(right_row, dict) else None
    left_evidence = left_fields.get(field_name) if isinstance(left_fields, dict) else None
    right_evidence = right_fields.get(field_name) if isinstance(right_fields, dict) else None
    left_state = str(left_evidence.get("state") or "UNAVAILABLE") if isinstance(left_evidence, dict) else "UNAVAILABLE"
    right_state = str(right_evidence.get("state") or "UNAVAILABLE") if isinstance(right_evidence, dict) else "UNAVAILABLE"
    if left_state != "AVAILABLE" or right_state != "AVAILABLE":
        return {"status": "NOT_COMPARABLE", "comparable": False, "reason": "The field is unavailable, skipped, masked, unsupported, failed, or not applicable in at least one run.", "left_state": left_state, "right_state": right_state}
    compatibility_keys = {
        "definition", "unit", "population", "mode", "profile_row_threshold",
    }
    if field_name in {"minimum_value", "maximum_value"}:
        compatibility_keys.update({
            "extrema_status", "extrema_semantics", "extrema_semantics_version",
            "extrema_base_type", "extrema_serialization",
        })
    else:
        compatibility_keys.add("count_semantics")
    incompatible = sorted(
        key for key in compatibility_keys
        if left_evidence.get(key, "UNKNOWN") != right_evidence.get(key, "UNKNOWN")
        or left_evidence.get(key, "UNKNOWN") == "UNKNOWN"
    )
    if incompatible:
        return {
            "status": "NOT_COMPARABLE", "comparable": False,
            "reason": f"Field evidence contracts differ or are unknown: {', '.join(incompatible)}.",
            "left_state": left_state, "right_state": right_state,
        }
    return _observed_field(left_value, right_value, "Compatible field evidence is available in both runs.")


def _observed_field(left: Any, right: Any, reason: str) -> dict[str, Any]:
    return {
        "status": "UNCHANGED" if left == right else "CHANGED",
        "comparable": True, "reason": reason, "left_state": "AVAILABLE", "right_state": "AVAILABLE",
    }


def _unavailable_field(left: str, right: str, reason: str) -> dict[str, Any]:
    return {
        "status": "NOT_COMPARABLE", "comparable": False, "reason": reason,
        "left_state": left, "right_state": right,
    }


def _combine_field_statuses(fields: dict[str, dict[str, Any]]) -> str:
    statuses = [str(item.get("status") or "NOT_COMPARABLE") for item in fields.values()]
    comparable = [status for status in statuses if status in {"CHANGED", "UNCHANGED"}]
    if not comparable:
        return "NOT_COMPARABLE"
    partial = len(comparable) != len(statuses)
    if "CHANGED" in comparable:
        return "CHANGED_PARTIAL" if partial else "CHANGED"
    return "UNCHANGED_PARTIAL" if partial else "UNCHANGED"


def _definition_pair_evidence(
    left: dict[str, Any], right: dict[str, Any], fingerprint_field: str,
    rendered_field: str,
) -> dict[str, Any]:
    left_evidence = definition_fingerprint_evidence(left)
    right_evidence = definition_fingerprint_evidence(right)
    base = {
        "left_state": left_evidence["state"],
        "right_state": right_evidence["state"],
        "left_contract": left_evidence,
        "right_contract": right_evidence,
    }
    if not left_evidence["comparable"] or not right_evidence["comparable"]:
        return {
            **base, "status": "NOT_COMPARABLE", "comparable": False,
            "difference_visibility": "NOT_COMPARABLE",
            "reason": f"Reliable equal-version definition fingerprints are unavailable: left={left_evidence['state']}, right={right_evidence['state']}.",
        }
    if left_evidence["scheme"] != right_evidence["scheme"]:
        return {
            **base, "status": "NOT_COMPARABLE", "comparable": False,
            "difference_visibility": "NOT_COMPARABLE",
            "reason": "Definition fingerprint schemes differ and cannot be compared.",
        }
    left_digest = stable_text(left.get(fingerprint_field))
    right_digest = stable_text(right.get(fingerprint_field))
    left_rendered = stable_text(left.get(rendered_field))
    right_rendered = stable_text(right.get(rendered_field))
    if left_digest == right_digest and left_rendered != right_rendered:
        return {
            **base, "status": "NOT_COMPARABLE", "comparable": False,
            "difference_visibility": "CONTRADICTORY_SANITIZED_RENDERING",
            "reason": "Equal exact fingerprints conflict with different sanitized renderings; UNCHANGED is withheld.",
        }
    if any(
        "[REDACTED]" not in rendered and definition_fingerprint(rendered) != digest
        for rendered, digest in ((left_rendered, left_digest), (right_rendered, right_digest))
    ):
        return {
            **base, "status": "NOT_COMPARABLE", "comparable": False,
            "difference_visibility": "MISMATCHED_VISIBLE_CAPTURE",
            "reason": "An unredacted rendering does not match its exact captured fingerprint.",
        }
    if left_digest != right_digest:
        visible = "SANITIZED_DIFF_AVAILABLE" if left_rendered != right_rendered else "WITHHELD_OR_REDACTED"
        return {
            **base, "status": "CHANGED", "comparable": True,
            "difference_visibility": visible,
            "reason": "Exact captured definition fingerprints differ; this is a textual change, not proof of semantic or behavioral change.",
        }
    return {
        **base, "status": "UNCHANGED", "comparable": True,
        "difference_visibility": "NO_TEXTUAL_DIFFERENCE",
        "reason": "Equal versioned fingerprints prove equality only of the exact captured definition representation.",
    }


def _timeline_events(ab: str, bc: str, ac: str) -> list[str]:
    events: list[str] = []
    if ab == "ADDED": events.append("ADDED_IN_B")
    if bc == "ADDED": events.append("ADDED_IN_C")
    if ab == "REMOVED": events.append("REMOVED_IN_B")
    if bc == "REMOVED": events.append("REMOVED_IN_C")
    if ab == "CHANGED": events.append("CHANGED_A_TO_B")
    if bc == "CHANGED": events.append("CHANGED_B_TO_C")
    if ab == "CHANGED" and bc == "CHANGED" and ac == "UNCHANGED": events.append("REVERTED_TO_A")
    elif ab == "CHANGED" and bc == "CHANGED": events.append("CHANGED_BOTH")
    return events


def _timeline_pattern(events: list[str], ab: str, bc: str, ac: str) -> str:
    if "NOT_COMPARABLE" in {ab, bc, ac}: return "NOT_COMPARABLE"
    if {ab, bc, ac} == {"NOT_AVAILABLE"}: return "NOT_AVAILABLE"
    for priority in ("REVERTED_TO_A", "CHANGED_BOTH", "ADDED_IN_B", "ADDED_IN_C", "REMOVED_IN_B", "REMOVED_IN_C", "CHANGED_A_TO_B", "CHANGED_B_TO_C"):
        if priority in events: return priority
    if ab == bc == ac == "UNCHANGED": return "UNCHANGED"
    return "NOT_COMPARABLE"


@bounded_rows
def compare_rows(
    run_rows: dict[str, Iterable[dict[str, Any]]],
    key_fields: tuple[str, ...],
    compare_fields: tuple[str, ...],
    numeric_fields: tuple[str, ...] = (),
    definition_field: str | None = None,
    availability: dict[str, Any] | None = None,
    diagnostic_fields: tuple[str, ...] = (),
    require_field_evidence: bool = False,
    compatibility_companions: dict[str, tuple[str, ...]] | None = None,
    pair_contexts: dict[str, dict[str, Any]] | None = None,
    unavailable_blank_fields: tuple[str, ...] = (),
    definition_fingerprint_contract: bool = False,
    nullable_keys: tuple[str, ...] = (),
    mixed_numeric_fields: tuple[str, ...] = (),
) -> list[dict[str, Any]]:
    labels = list(run_rows)
    if len(labels) not in {2, 3}:
        raise ValueError("Comparison requires exactly two or three runs")
    indexed: dict[str, dict[tuple[str, ...], dict[str, Any]]] = {}
    available: dict[str, EvidenceAvailability] = {}
    for label, rows in run_rows.items():
        indexed[label], invalid = index_rows(rows, key_fields, nullable_keys)
        decision = coerce_availability((availability or {}).get(label, True))
        available[label] = rejected_evidence(decision, invalid) if invalid else decision
    fingerprint_field = "definition_sha256" if definition_fingerprint_contract else ""
    if fingerprint_field and (fingerprint_field not in compare_fields or not definition_field):
        raise ValueError("Definition comparison requires a fingerprint and a sanitized rendering")
    evidence_indexes = {
        label: _row_evidence_index(available[label], key_fields) for label in labels
    }
    keys = sorted({key for rows in indexed.values() for key in rows})
    budget = current_budget()
    if budget is not None:
        budget.account_result_rows(len(keys))
    canonical_variants: dict[tuple[str, ...], set[tuple[str, ...]]] = {}
    for key in keys:
        canonical = tuple(stable_key(value) for value in key)
        canonical_variants.setdefault(canonical, set()).add(key)
    ambiguous_keys = {
        key for variants in canonical_variants.values() if len(variants) > 1 for key in variants
    }

    def context_for(pair_name: str, left_label: str, right_label: str) -> dict[str, Any]:
        supplied = (pair_contexts or {}).get(pair_name)
        if isinstance(supplied, dict):
            return {**supplied, "left": left_label, "right": right_label}
        return {
            "schema_version": "legacy-compare-rows-call",
            "left": left_label, "right": right_label,
            "intent": "SAME_SOURCE_HISTORY", "same_source": True,
            "distinct_sources": False, "temporal": True,
            "coverage_compatible": available[left_label].visibility_scope == available[right_label].visibility_scope,
            "identity_mapping": "EXACT_LOGICAL_IDENTIFIERS",
            "reason": "Legacy direct caller supplied no source contract; compatibility behavior retained for this API call.",
        }
    results: list[dict[str, Any]] = []
    for key in keys:
        records = {
            label: indexed[label].get(key) if available[label].can_observe else None
            for label in labels
        }
        pair_indexes = ((0, 1, "A_TO_B"), (1, 2, "B_TO_C"), (0, 2, "A_TO_C"))
        field_comparisons: dict[str, dict[str, dict[str, Any]]] = {}

        def field_state(label: str, field: str) -> str:
            record = records[label]
            if record is None:
                return available[label].state if not available[label].can_observe else "ABSENT"
            if require_field_evidence:
                evidence = evidence_indexes[label].get(key, {})
                state = str(evidence.get("fields", {}).get(field, {}).get("state") or "UNAVAILABLE")
                if state != "AVAILABLE":
                    return state
            value = record.get(field)
            if value is None or stable_text(value).strip() == "":
                return "UNAVAILABLE"
            if field in unavailable_blank_fields and stable_text(value).upper() in {"UNKNOWN", "UNAVAILABLE", "NOT_EVALUATED", "N/A"}:
                return "UNAVAILABLE"
            if require_field_evidence and field in {"minimum_value", "maximum_value"} and not valid_native_extremum(stable_text(value), record):
                return "INVALID_NATIVE_VALUE"
            if field in numeric_fields and (field not in mixed_numeric_fields or record.get("value_kind") == "NUMBER"):
                parsed = number(value)
                if parsed is None:
                    return "INVALID_METRIC"
                if field in NONNEGATIVE_INTEGER_METRICS and (parsed < 0 or parsed != parsed.to_integral_value()):
                    return "INVALID_METRIC"
                if field in {"max_length", "max_size_kb"} and parsed == -1:
                    return "UNBOUNDED"
                if field == "row_count" and "row_count_type" in (compatibility_companions or {}).get(field, ()) and (
                    record.get("row_count_type") not in {"EXACT", "ESTIMATED"}
                    or record.get("row_count_type") == "EXACT" and record.get("exact_count_status", "EXACT") != "EXACT"
                ):
                    return "INVALID_METRIC"
            return "AVAILABLE"

        def pair_status(left_index: int, right_index: int, pair_name: str) -> str:
            left_label, right_label = labels[left_index], labels[right_index]
            left_record, right_record = records[left_label], records[right_label]
            if any(
                available[label].state == "FAILED"
                or key in indexed[label] and not available[label].can_observe
                for label in (left_label, right_label)
            ):
                field_comparisons[pair_name] = {
                    field: _unavailable_field(
                        field_state(left_label, field), field_state(right_label, field),
                        "A rejected category cannot establish a comparison for this field.",
                    )
                    for field in compare_fields
                }
                return "NOT_COMPARABLE"
            if key in ambiguous_keys:
                return "IDENTITY_MAPPING_AMBIGUOUS"
            if left_record is None or right_record is None:
                observed_label = right_label if left_record is None else left_label
                if require_field_evidence and (left_record is not None or right_record is not None) and not any(
                    field_state(observed_label, field) == "AVAILABLE" for field in compare_fields
                ):
                    return "NOT_COMPARABLE"
                return _presence_status(
                    left_record, right_record, available[left_label], available[right_label],
                    context_for(pair_name, left_label, right_label),
                )
            if not compare_fields:
                return "UNCHANGED"

            per_field = {}
            for field in compare_fields:
                if field == fingerprint_field:
                    per_field[field] = _definition_pair_evidence(left_record, right_record, field, definition_field)
                    continue
                left_state, right_state = field_state(left_label, field), field_state(right_label, field)
                if (left_state, right_state) != ("AVAILABLE", "AVAILABLE"):
                    per_field[field] = _unavailable_field(left_state, right_state, "A field lacks an observed valid value in at least one run.")
                    continue
                left_value, right_value = left_record[field], right_record[field]
                if require_field_evidence:
                    per_field[field] = _field_pair_evidence(
                        evidence_indexes[left_label].get(key), evidence_indexes[right_label].get(key),
                        field, number(left_value) if field in numeric_fields else stable_text(left_value),
                        number(right_value) if field in numeric_fields else stable_text(right_value),
                    )
                    continue
                companions = (compatibility_companions or {}).get(field, ())
                mismatched = [
                    name for name in companions
                    if not stable_text(left_record.get(name))
                    or stable_text(left_record.get(name)) != stable_text(right_record.get(name))
                ]
                if mismatched:
                    per_field[field] = _unavailable_field(
                        left_state, right_state, f"Metric semantics differ or are unknown: {', '.join(mismatched)}.",
                    )
                elif field in numeric_fields and (field not in mixed_numeric_fields or left_record.get("value_kind") == "NUMBER"):
                    per_field[field] = _observed_field(number(left_value), number(right_value), "Compatible numeric values were observed.")
                else:
                    per_field[field] = _observed_field(stable_text(left_value), stable_text(right_value), "Both field representations were observed.")
            field_comparisons[pair_name] = per_field
            return _combine_field_statuses(per_field)

        pairs = {"A_TO_B": pair_status(0, 1, "A_TO_B")}
        pair_context_output = {
            name: context_for(name, labels[left], labels[right])
            for left, right, name in pair_indexes if right < len(labels)
        }
        if len(labels) == 3:
            pairs["B_TO_C"] = pair_status(1, 2, "B_TO_C")
            pairs["A_TO_C"] = pair_status(0, 2, "A_TO_C")
            temporal_series = all(bool(item.get("temporal")) for item in pair_context_output.values()) and (
                pair_contexts is None or all(available[label].absence_supported for label in labels)
            )
            events = _timeline_events(pairs["A_TO_B"], pairs["B_TO_C"], pairs["A_TO_C"]) if temporal_series else []
            overall = (
                _timeline_pattern(events, pairs["A_TO_B"], pairs["B_TO_C"], pairs["A_TO_C"])
                if temporal_series else "PAIR_SPECIFIC"
            )
            if not temporal_series and "NOT_COMPARABLE" in pairs.values() and (
                all(context.get("same_source") for context in pair_context_output.values())
                or set(pairs.values()) <= {"NOT_COMPARABLE", "NOT_AVAILABLE"}
            ):
                overall = "NOT_COMPARABLE"
        else:
            overall = pairs["A_TO_B"]
        def absence_reason(pair: str, verdict: str) -> str:
            context = pair_context_output[pair]
            left, right = context["left"], context["right"]
            if records[left] is None and records[right] is None or records[left] is not None and records[right] is not None:
                return "NOT_APPLICABLE"
            if verdict in {"IDENTITY_MAPPING_AMBIGUOUS", "NOT_COMPARABLE"}:
                return verdict
            if verdict in {"ADDED", "REMOVED", "ONLY_IN_A", "ONLY_IN_B"}:
                return "CATALOGUE_QUERY_COMPLETE"
            missing = left if records[left] is None else right
            if available[missing].absence_supported:
                return "PAIR_CONTEXT_UNPROVED"
            return str(available[missing].absence_evidence.get("code") or "MISSING_SIDE_COVERAGE_UNPROVED")

        row: dict[str, Any] = {
            "identity": dict(zip(key_fields, key, strict=True)), "status": overall,
            "intervals": pairs, "runs": {},
            "field_comparisons": field_comparisons,
            "pair_context": pair_context_output,
            # Full row_evidence is retained once in the category payload.  A
            # compact projection here prevents O(rows * row_evidence) growth.
            "availability": {label: available[label].as_summary_dict() for label in labels},
            "pair_availability": {
                pair: {
                    "status": status,
                    "comparable": status in {"CHANGED", "UNCHANGED", "ADDED", "REMOVED", "ONLY_IN_A", "ONLY_IN_B"},
                    "absence_reason_code": absence_reason(pair, status),
                    "absence_status": (
                        "PROVEN" if status in {"ADDED", "REMOVED", "ONLY_IN_A", "ONLY_IN_B"}
                        else "UNKNOWN" if status.startswith("PRESENT_ONLY_ON_")
                        else "NOT_APPLICABLE"
                    ),
                    "reason": "Both records contain positively observed comparable fields." if status in {"CHANGED", "UNCHANGED"} else
                              "The absent side has complete compatible same-source coverage." if status in {"ADDED", "REMOVED"} else
                              "The absent side has complete source-local coverage and exact logical mapping." if status in {"ONLY_IN_A", "ONLY_IN_B"} else
                              "One side is observed, but absence is not proved by compatible complete coverage." if status.startswith("PRESENT_ONLY_ON_") else
                              "Case/collation identity variants are unresolved and were not merged." if status == "IDENTITY_MAPPING_AMBIGUOUS" else
                              "Some fields are comparable while other fields are unavailable." if status in {"CHANGED_PARTIAL", "UNCHANGED_PARTIAL"} else
                              "Category evidence does not support a reliable absence or aligned comparison.",
                }
                for pair, status in pairs.items()
            },
        }
        if len(labels) == 3:
            row["timeline_events"] = events
            if overall == "CHANGED_BOTH": row["legacy_status_alias"] = "CHANGED_BOTH_INTERVALS"
        if key in ambiguous_keys:
            canonical = tuple(stable_key(value) for value in key)
            row["identity_mapping"] = {
                "state": "AMBIGUOUS_CASE_OR_COLLATION",
                "variants": [list(item) for item in sorted(canonical_variants[canonical])],
                "reason": "Case-fold-equivalent identifiers were preserved as distinct and not guessed equivalent.",
            }
        for label in labels:
            record = records[label]
            row["runs"][label] = {field: stable_text(record.get(field)) for field in compare_fields} if record else None
        if diagnostic_fields:
            row["diagnostics"] = {
                label: ({field: stable_text(records[label].get(field)) for field in diagnostic_fields} if records[label] else None)
                for label in labels
            }
            diagnostic_changes: dict[str, dict[str, dict[str, Any]]] = {}
            for left_index, right_index, name in pair_indexes:
                if right_index >= len(labels) or records[labels[left_index]] is None or records[labels[right_index]] is None:
                    continue
                changed = {
                    field: {
                        "left": stable_text(records[labels[left_index]].get(field)),
                        "right": stable_text(records[labels[right_index]].get(field)),
                    }
                    for field in diagnostic_fields
                    if stable_text(records[labels[left_index]].get(field))
                    != stable_text(records[labels[right_index]].get(field))
                }
                if changed:
                    diagnostic_changes[name] = changed
            if diagnostic_changes:
                row["diagnostic_changes"] = diagnostic_changes
        deltas: dict[str, Any] = {}
        for field in numeric_fields:
            values = [
                number(records[label].get(field))
                if records[label] and field_state(label, field) == "AVAILABLE"
                and (field not in mixed_numeric_fields or records[label].get("value_kind") == "NUMBER")
                else None
                for label in labels
            ]
            field_delta: dict[str, Any] = {label: json_number(values[index]) for index, label in enumerate(labels)}
            for (left_index, right_index, pair_name), name in zip(
                pair_indexes, ("B_MINUS_A", "C_MINUS_B", "C_MINUS_A"), strict=True,
            ):
                if right_index >= len(values):
                    continue
                left, right = values[left_index], values[right_index]
                comparable = field_comparisons.get(pair_name, {}).get(field, {}).get("comparable") is True
                delta, percent = numeric_change(left, right) if comparable and left is not None and right is not None else (None, None)
                field_delta[name] = delta
                field_delta[name + "_PERCENT"] = percent
            deltas[field] = field_delta
        if deltas: row["numeric_deltas"] = deltas
        if definition_field:
            row["definitions"] = {
                label: stable_text((records[label] or {}).get(definition_field)) if records[label] else None
                for label in labels
            }
            diffs = {}
            notes = {}
            for left_index, right_index, name in ((0, 1, "A_TO_B"), (1, 2, "B_TO_C"), (0, 2, "A_TO_C")):
                if right_index >= len(labels): continue
                evidence = field_comparisons.get(name, {}).get(fingerprint_field or "sha256", {})
                left_text, right_text = row["definitions"][labels[left_index]], row["definitions"][labels[right_index]]
                if (evidence.get("status") == "CHANGED" or not fingerprint_field and pairs.get(name) == "CHANGED") and left_text != right_text:
                    left = (left_text or "").splitlines()
                    right = (right_text or "").splitlines()
                    if budget is not None:
                        budget.check()
                        # SequenceMatcher has quadratic worst-case work for repeated lines.
                        require_size(len(left) * len(right), budget.limits.result_bytes, "DIFF_WORK_LIMIT")
                    diffs[name] = "\n".join(difflib.unified_diff(left, right, fromfile=labels[left_index], tofile=labels[right_index], lineterm=""))
                if definition_fingerprint_contract:
                    if evidence:
                        notes[name] = {
                            "status": evidence.get("status"),
                            "difference_visibility": evidence.get("difference_visibility", "NOT_COMPARABLE"),
                            "reason": evidence.get("reason"),
                        }
            if diffs: row["definition_diffs"] = diffs
            if notes: row["definition_difference_notes"] = notes
            if definition_fingerprint_contract:
                row["definition_evidence"] = {
                    label: definition_fingerprint_evidence(records[label]) if records[label] else None
                    for label in labels
                }
        if budget is not None:
            budget.account_result_row(row)
        results.append(row)
    return results
