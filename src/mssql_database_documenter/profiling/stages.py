"""Profiling, sampling, sensitivity, and size/shape stage ownership."""

from __future__ import annotations

import re
from typing import Any

from ..csv_contract import CsvContractError, validate_headers
from ..inventory import safe_path_component
from ..runtime import object_key as _object_key, quote_identifier as _qid
from ..runtime import write_csv as _csv, write_markdown as _md
from . import (
    SENSITIVE_CATEGORIES, build_sample_plan, known_row_estimate as _known_row_estimate,
    DataReadProofContext, evaluate_run_data_read_safety, read_size_estimates,
    sample_failure_status, sample_order_columns, sanitize_sample_rows,
    within_safety_threshold as _within_safety_threshold,
)
from .read_safety import _integer
from .read_sql import column_profile_sql, low_cardinality_sql
from .policy import SKIP_PROFILE_TYPES, mask as _mask, type_family as _type_family
from .extrema import (
    EXTREMA_SEMANTICS_VERSION, base_type_name, extrema_plan,
    serialize_extremum,
)


COLUMN_PROFILE_OUTPUT_FIELDS = (
    "server_name", "database_name", "schema_name", "object_name", "column_name",
    "data_type", "estimated_table_rows", "sensitivity_category", "masking_action",
    "sensitivity_confidence", "sensitivity_evidence", "total_rows", "non_null_count",
    "null_count", "null_percent", "distinct_count", "distinct_percent", "minimum_value",
    "maximum_value", "empty_string_count", "whitespace_string_count", "zero_count",
    "negative_count", "minimum_length", "maximum_length", "average_numeric",
    "standard_deviation_numeric", "true_count", "false_count", "candidate_unique",
    "all_null", "constant_value", "profile_status", "read_safety_reason", "extrema_status",
    "extrema_semantics", "extrema_semantics_version", "extrema_base_type",
    "extrema_serialization", "extrema_reason", "minimum_value_source_utf16_units",
    "maximum_value_source_utf16_units", "extrema_truncated",
)


class ProfilingStagesMixin:
    """Domain stages mixed into the sequential orchestrator."""

    @staticmethod
    def _sensitivity_identity(row: dict[str, Any]) -> tuple[str, str, str]:
        return (
            str(row.get("schema_name") or ""),
            str(row.get("object_name") or ""),
            str(row.get("column_name") or ""),
        )

    def _reconcile_profile_sensitivity(self, final_rows: list[dict[str, Any]]) -> None:
        """Apply final classifications to all earlier persisted profile values."""
        final_by_identity = {
            self._sensitivity_identity(row): row
            for row in final_rows
        }

        profile_rows = self.data.get("column_profile")
        if isinstance(profile_rows, list):
            for profile in profile_rows:
                final = final_by_identity.get(self._sensitivity_identity(profile))
                if final is None:
                    continue
                category = str(final["sensitivity_category"])
                profile.update({
                    "sensitivity_category": category,
                    "masking_action": final["masking_action"],
                    "sensitivity_confidence": final["confidence"],
                    "sensitivity_evidence": final["evidence"],
                })
                for field in ("minimum_value", "maximum_value"):
                    profile[field] = _mask(
                        profile.get(field), category, self.mask_salt,
                        self.settings.profile_mask_sensitive_data,
                    )
            _csv(
                self.artifact("COLUMN_PROFILE.csv"),
                tuple(profile_rows[0]) if profile_rows else COLUMN_PROFILE_OUTPUT_FIELDS,
                profile_rows,
            )

        low_cardinality_rows = self.data.get("low_cardinality_values")
        if isinstance(low_cardinality_rows, list):
            for value_row in low_cardinality_rows:
                final = final_by_identity.get(self._sensitivity_identity(value_row))
                if final is None:
                    continue
                category = str(final["sensitivity_category"])
                value_row.update({
                    "sensitivity_category": category,
                    "masking_action": final["masking_action"],
                    "sensitivity_confidence": final["confidence"],
                    "sensitivity_evidence": final["evidence"],
                })
                value_row["value"] = _mask(
                    value_row.get("value"), category, self.mask_salt,
                    self.settings.profile_mask_sensitive_data,
                )
            _csv(
                self.artifact("LOW_CARDINALITY_VALUES.csv"),
                tuple(low_cardinality_rows[0]) if low_cardinality_rows else (
                    "server_name", "database_name", "schema_name", "object_name",
                    "column_name", "value", "value_count", "total_rows",
                ),
                low_cardinality_rows,
            )

    def prompt09_sensitivity(self) -> None:
        rows = []
        descriptions: dict[tuple[str, str, str], str] = {}
        for prop in self.data.get("extended_properties", []):
            key = (str(prop.get("schema_name") or ""), str(prop.get("object_name") or ""), str(prop.get("column_name") or ""))
            descriptions[key] = descriptions.get(key, "") + " " + str(prop.get("property_value") or "")
        for column in self.data["columns"]:
            key = (str(column["schema_name"]), str(column["object_name"]), str(column["column_name"]))
            evidence_text = f"{column['column_name']} {descriptions.get(key, '')}"
            sample_result = self.data.get("sample_sensitivity", {}).get(key)
            result = sample_result or self.classify_column(
                str(column["column_name"]), schema=str(column["schema_name"]),
                table=str(column["object_name"]), extended_property=descriptions.get(key, ""),
            )
            profile = next((
                item for item in self.data.get("column_profile", ())
                if self._sensitivity_identity(item) == key
            ), None)
            if (
                profile is not None
                and str(profile.get("sensitivity_category") or "") in SENSITIVE_CATEGORIES
                and result.category not in SENSITIVE_CATEGORIES
            ):
                final = {
                    "category": profile["sensitivity_category"],
                    "action": profile["masking_action"],
                    "confidence": profile["sensitivity_confidence"],
                    "evidence": profile["sensitivity_evidence"],
                }
            else:
                final = {
                    "category": result.category,
                    "action": result.action,
                    "confidence": result.confidence,
                    "evidence": result.evidence,
                }
            rows.append({
                "server_name": "[SANITIZED]", "database_name": self.database,
                "schema_name": column["schema_name"], "object_name": column["object_name"],
                "column_name": column["column_name"], "data_type": column["data_type"],
                "sensitivity_category": final["category"], "masking_action": final["action"],
                "evidence": final["evidence"],
                "evidence_class": "INFERENCE" if final["category"] not in {"Unknown", "Non-sensitive"} else "UNKNOWN",
                "confidence": final["confidence"],
            })
        self.data["sensitivity"] = rows
        self._reconcile_profile_sensitivity(rows)
        _csv(self.artifact("SENSITIVITY_CLASSIFICATION.csv"), tuple(rows[0]) if rows else (), rows)

    def prompt08_samples(self) -> None:
        if not self.mode_policy.samples:
            _md(self.root / "14_Samples" / "README.md", "# Samples\n\nDisabled by configuration.")
            _csv(self.artifact("MASKING_REPORT.csv"), ("schema_name", "object_name", "object_type", "column_name", "category", "action", "confidence", "evidence"), [])
            _csv(self.artifact("SAMPLE_INDEX.csv"), ("schema_name", "object_name", "object_type", "requested_rows", "returned_rows", "ordering_strategy", "status", "eligibility_reason", "eligibility_evidence", "masked_sensitive_column_count"), [])
            self.data["sample_index"] = []
            return
        columns_by_object: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
        for column in self.data["columns"]:
            identity = (
                str(column.get("schema_name") or ""), str(column.get("object_name") or ""),
                str(column.get("object_type") or "UNKNOWN"),
            )
            columns_by_object.setdefault(identity, []).append(column)
        masking_rows: list[dict[str, Any]] = []
        sample_index: list[dict[str, Any]] = []
        sample_rows_by_object: dict[str, list[dict[str, Any]]] = {}
        sample_sensitivity: dict[tuple[str, str, str], Any] = {}
        sizes = read_size_estimates(self.data.get("table_sizes", ()))
        property_text: dict[tuple[str, str, str], str] = {}
        for prop in self.data.get("extended_properties", []):
            prop_key = (str(prop.get("schema_name") or ""), str(prop.get("object_name") or ""), str(prop.get("column_name") or ""))
            property_text[prop_key] = property_text.get(prop_key, "") + " " + str(prop.get("property_value") or "")
        for (schema, obj, object_type), columns in sorted(columns_by_object.items()):
            key = f"{schema}.{obj}"
            ordered_columns = sorted(columns, key=lambda item: _integer(item.get("column_id")) or 0)
            root_id = columns[0].get("object_id")
            if any(column.get("object_id") != root_id for column in columns):
                root_id = None
            safe_columns = [
                col for col in ordered_columns
                if not col.get("is_computed") and not col.get("is_hidden")
            ]
            headers = [str(col["column_name"]) for col in safe_columns]
            try:
                validate_headers(headers)
            except CsvContractError as exc:
                sample_index.append({
                    "schema_name": schema, "object_name": obj, "object_type": object_type,
                    "requested_rows": self.mode_policy.sample_row_limit, "returned_rows": "",
                    "ordering_strategy": "NOT_APPLICABLE", "status": "SKIPPED_INVALID_SAMPLE_CSV_HEADER",
                    "eligibility_reason": str(exc), "eligibility_evidence": "COLUMN_CATALOGUE",
                    "masked_sensitive_column_count": 0,
                })
                continue
            primary_keys = [row for row in self.data.get("primary_keys", []) if row.get("schema_name") == schema and row.get("object_name") == obj]
            indexes = [row for row in self.data.get("indexes", []) if row.get("schema_name") == schema and row.get("object_name") == obj]
            order_columns = sample_order_columns(
                object_type, headers, primary_keys, indexes,
            )
            safety = evaluate_run_data_read_safety(
                self, schema_name=schema, object_name=obj, object_id=root_id, object_type=object_type,
                proof_context=DataReadProofContext(
                    "BOUNDED_SAMPLE", projected_columns=tuple(headers), order_columns=order_columns,
                    column_ids=tuple(col.get("column_id") for col in safe_columns),
                ),
            )
            plan = build_sample_plan(
                schema_name=schema, object_name=obj, object_type=object_type,
                requested_rows=self.mode_policy.sample_row_limit,
                sample_tables=self.mode_policy.sample_tables, sample_views=self.mode_policy.sample_views,
                sample_large_tables=self.mode_policy.sample_large_tables,
                estimated_rows=_known_row_estimate(sizes, (schema, obj)),
                profile_large_table_threshold=self.mode_policy.profile_row_threshold,
                primary_keys=primary_keys, indexes=indexes,
                read_safety=safety,
                projection_columns=headers,
            )
            raw_rows: list[dict[str, Any]] = []
            status = plan.status
            csv_failure = ""
            if plan.enabled:
                error_count = len(self.errors)
                try:
                    raw_rows = self.fetch_dynamic(
                        plan.sql, prompt="08", stage="samples", schema=schema, obj=obj,
                        query_name="bounded_sample", read_proofs=(safety,),
                    )
                except CsvContractError as exc:
                    csv_failure = str(exc)
                    status = "FAILED_SAMPLE_CSV_RESULT"
                except Exception as exc:
                    status = sample_failure_status(exc)
                else:
                    if len(self.errors) > error_count:
                        status = sample_failure_status(self.errors[-1].get("sanitized_message", ""))
                    elif any(row.keys() != set(headers) for row in raw_rows):
                        csv_failure = "CSV_SAMPLE_RESULT_WIDTH"
                        status = "FAILED_SAMPLE_CSV_RESULT"
                        raw_rows = []
                    else:
                        status = "SAMPLED" if raw_rows else "EMPTY"
            sanitized = sanitize_sample_rows(
                raw_rows,
                column_names=headers,
                classify=lambda column_name, values: self.classify_column(
                    column_name, schema=schema, table=obj,
                    extended_property=property_text.get((schema, obj, column_name), ""),
                    values=values,
                ),
                salt=self.mask_salt,
            )
            for name, result in sanitized.classifications.items():
                sample_sensitivity[(schema, obj, name)] = result
                masking_rows.append({
                    "schema_name": schema, "object_name": obj, "object_type": object_type,
                    "column_name": name,
                    "category": result.category, "action": result.action,
                    "confidence": result.confidence, "evidence": result.evidence,
                })
            safe_rows = list(sanitized.rows)
            if not csv_failure:
                path = self.root / "14_Samples" / f"{safe_path_component(schema)}__{safe_path_component(obj)}.csv"
                _csv(path, headers, safe_rows, strict_rows=True)
            sample_rows_by_object[key] = safe_rows
            sample_index.append({
                "schema_name": schema, "object_name": obj, "object_type": object_type,
                "requested_rows": plan.requested_rows, "returned_rows": len(safe_rows) if status in {"SAMPLED", "EMPTY"} else "",
                "ordering_strategy": plan.ordering_strategy, "status": status,
                "eligibility_reason": csv_failure or plan.eligibility_reason,
                "eligibility_evidence": "CURSOR_RESULT" if csv_failure else plan.eligibility_evidence,
                "projected_column_count": len(headers),
                "omitted_computed_or_hidden_column_count": len(ordered_columns) - len(headers),
                "masked_sensitive_column_count": sanitized.masked_sensitive_column_count,
            })
        self.data["masking"] = masking_rows
        self.data["sample_rows"] = sample_rows_by_object
        self.data["sample_sensitivity"] = sample_sensitivity
        self.data["sample_index"] = sample_index
        _csv(self.artifact("MASKING_REPORT.csv"), ("schema_name", "object_name", "object_type", "column_name", "category", "action", "confidence", "evidence"), masking_rows)
        _csv(self.artifact("SAMPLE_INDEX.csv"), ("schema_name", "object_name", "object_type", "requested_rows", "returned_rows", "ordering_strategy", "status", "eligibility_reason", "eligibility_evidence", "masked_sensitive_column_count"), sample_index)

    def prompt07_profile(self) -> None:
        sizes = read_size_estimates(self.data.get("table_sizes", ()))
        property_text: dict[tuple[str, str, str], str] = {}
        for prop in self.data.get("extended_properties", []):
            prop_key = (str(prop.get("schema_name") or ""), str(prop.get("object_name") or ""), str(prop.get("column_name") or ""))
            property_text[prop_key] = property_text.get(prop_key, "") + " " + str(prop.get("property_value") or "")
        profile_rows: list[dict[str, Any]] = []
        low_cardinality_rows: list[dict[str, Any]] = []
        safety_by_projection = {}
        for column in self.data["columns"]:
            if column.get("object_type") != "USER_TABLE":
                continue
            schema, table, name = str(column["schema_name"]), str(column["object_name"]), str(column["column_name"])
            dtype = str(column.get("data_type") or "").lower()
            system_dtype = str(column.get("system_data_type") or "").lower()
            base_dtype = base_type_name(dtype, system_dtype)
            description = property_text.get((schema, table, name), "")
            classification = self.classify_column(
                name, schema=schema, table=table, extended_property=description,
            )
            category, masking_action = classification.category, classification.action
            table_key = (schema, table)
            known_estimate = _known_row_estimate(sizes, table_key)
            estimated: int | str = known_estimate if known_estimate is not None else ""
            base = {
                "server_name": "[SANITIZED]", "database_name": self.database,
                "schema_name": schema, "object_name": table, "column_name": name,
                "data_type": dtype, "estimated_table_rows": estimated,
                "sensitivity_category": category, "masking_action": masking_action,
                "sensitivity_confidence": classification.confidence,
                "sensitivity_evidence": classification.evidence,
                "total_rows": "", "non_null_count": "", "null_count": "",
                "null_percent": "", "distinct_count": "", "distinct_percent": "", "minimum_value": "", "maximum_value": "",
                "empty_string_count": "", "whitespace_string_count": "",
                "zero_count": "", "negative_count": "", "minimum_length": "", "maximum_length": "",
                "average_numeric": "", "standard_deviation_numeric": "",
                "true_count": "", "false_count": "",
                "candidate_unique": "", "all_null": "", "constant_value": "",
                "profile_status": "",
                "read_safety_reason": "",
                "extrema_status": "NOT_ATTEMPTED",
                "extrema_semantics": "NOT_APPLICABLE",
                "extrema_semantics_version": EXTREMA_SEMANTICS_VERSION,
                "extrema_base_type": base_dtype,
                "extrema_serialization": "OMITTED",
                "extrema_reason": "Profiling was not attempted.",
                "minimum_value_source_utf16_units": "",
                "maximum_value_source_utf16_units": "",
                "extrema_truncated": False,
            }
            if known_estimate is None:
                base["profile_status"] = "SKIPPED_ROW_ESTIMATE_UNAVAILABLE"
                base["extrema_reason"] = "A trustworthy row estimate was unavailable."
            elif not _within_safety_threshold(sizes, table_key, self.mode_policy.profile_row_threshold):
                base["profile_status"] = "SKIPPED_FOR_SAFETY_LARGE_TABLE"
                base["extrema_reason"] = "The table exceeds the configured profiling threshold."
            elif base_dtype in SKIP_PROFILE_TYPES or column.get("is_assembly_type") in {True, 1, "1", "true", "True"}:
                base["profile_status"] = "SKIPPED_FOR_SAFETY_OR_TYPE"
                base["extrema_status"] = "UNSUPPORTED_TYPE"
                base["extrema_semantics"] = "UNSUPPORTED"
                base["extrema_reason"] = f"Profiling remains disabled for SQL type {base_dtype or dtype or 'UNKNOWN'}."
            elif column.get("is_computed"):
                base["profile_status"] = "SKIPPED_COMPUTED"
                base["extrema_reason"] = "Computed columns remain outside the profiling policy."
            else:
                safety = safety_by_projection.setdefault(
                    (table_key, name),
                    evaluate_run_data_read_safety(
                        self, schema_name=schema, object_name=table,
                        object_id=column.get("object_id"), object_type="USER_TABLE",
                        proof_context=DataReadProofContext(
                            "COLUMN_PROFILE", projected_columns=(name,),
                            predicate_columns=(name,),
                            column_ids=(column.get("column_id"),),
                        ),
                    ),
                )
                if not safety.allowed:
                    base["profile_status"] = safety.status
                    base["read_safety_reason"] = safety.reason_text
                    base["extrema_reason"] = safety.reason_text
                    profile_rows.append(base)
                    continue
                qcol = _qid(name)
                plan = extrema_plan(qcol, dtype, system_dtype)
                base.update({
                    "extrema_status": "PENDING" if plan.supported else "UNSUPPORTED_TYPE",
                    "extrema_semantics": plan.semantics,
                    "extrema_base_type": plan.base_type,
                    "extrema_serialization": plan.serialization,
                    "extrema_reason": plan.reason,
                })
                sql = column_profile_sql(schema, table, name, plan, distinct=bool(self.mode_policy.low_cardinality_limit))
                result = self.fetch_dynamic(
                    sql, prompt="07", stage="column_profile", schema=schema, obj=table,
                    query_name=name, read_proofs=(safety,),
                )
                if result:
                    first = dict(result[0])
                    try:
                        first["minimum_value"] = serialize_extremum(first.get("minimum_value"), plan)
                        first["maximum_value"] = serialize_extremum(first.get("maximum_value"), plan)
                    except (TypeError, ValueError) as exc:
                        first["minimum_value"] = ""
                        first["maximum_value"] = ""
                        base["extrema_status"] = "SERIALIZATION_ERROR"
                        base["extrema_reason"] = f"Native extrema were omitted: {type(exc).__name__}."
                    else:
                        if not plan.supported:
                            base["extrema_status"] = "UNSUPPORTED_TYPE"
                        elif int(first.get("non_null_count") or 0) == 0:
                            base["extrema_status"] = "NO_NON_NULL_VALUES"
                            base["extrema_reason"] = "The table is empty or every value in this column is NULL."
                        else:
                            base["extrema_status"] = "AVAILABLE"
                            minimum_units = int(first.get("minimum_value_source_utf16_units") or 0)
                            maximum_units = int(first.get("maximum_value_source_utf16_units") or 0)
                            base["extrema_truncated"] = minimum_units > 4000 or maximum_units > 4000
                            if base["extrema_truncated"]:
                                base["extrema_status"] = "AVAILABLE_BOUNDED_TRUNCATED"
                                base["extrema_reason"] = "Native SQL ordering was preserved; one or both serialized text extrema were bounded to 4000 UTF-16 code units."
                    classification = self.classify_column(
                        name, schema=schema, table=table, extended_property=description,
                        values=(first.get("minimum_value"), first.get("maximum_value")),
                    )
                    category, masking_action = classification.category, classification.action
                    base.update({
                        "sensitivity_category": category, "masking_action": masking_action,
                        "sensitivity_confidence": classification.confidence,
                        "sensitivity_evidence": classification.evidence,
                    })
                    first["minimum_value"] = _mask(first.get("minimum_value"), category, self.mask_salt, self.settings.profile_mask_sensitive_data)
                    first["maximum_value"] = _mask(first.get("maximum_value"), category, self.mask_salt, self.settings.profile_mask_sensitive_data)
                    base.update(first)
                    total = int(first["total_rows"]); non_null = int(first["non_null_count"])
                    distinct_value = first.get("distinct_count")
                    distinct_count = int(distinct_value) if distinct_value is not None else None
                    base["null_count"] = total - non_null
                    base["null_percent"] = round(((total - non_null) * 100.0 / total), 4) if total else 0.0
                    base["distinct_percent"] = round((distinct_count * 100.0 / non_null), 4) if distinct_count is not None and non_null else ""
                    base["candidate_unique"] = (non_null == distinct_count and total == non_null) if distinct_count is not None else "NOT_EVALUATED"
                    base["all_null"] = int(first["non_null_count"]) == 0
                    base["constant_value"] = (distinct_count <= 1 and non_null > 0) if distinct_count is not None else "NOT_EVALUATED"
                    base["profile_status"] = "PROFILED"
                    if plan.supported and self.mode_policy.low_cardinality_limit and distinct_count is not None and distinct_count <= self.mode_policy.low_cardinality_limit:
                        distribution_limit = self.mode_policy.low_cardinality_limit + 1
                        distribution_sql = low_cardinality_sql(schema, table, name, plan, distribution_limit)
                        distribution = self.fetch_dynamic(
                            distribution_sql, prompt="07", stage="low_cardinality", schema=schema, obj=table,
                            query_name=name, read_proofs=(safety,),
                        )
                        distribution = [
                            {
                                **item,
                                "value": serialize_extremum(item.get("value"), plan),
                                "value_truncated": int(item.get("value_source_utf16_units") or 0) > 4000,
                            }
                            for item in distribution
                        ]
                        classification = self.classify_column(
                            name, schema=schema, table=table, extended_property=description,
                            values=(item.get("value") for item in distribution),
                        )
                        category, masking_action = classification.category, classification.action
                        base.update({
                            "sensitivity_category": category, "masking_action": masking_action,
                            "sensitivity_confidence": classification.confidence,
                            "sensitivity_evidence": classification.evidence,
                        })
                        for value_row in distribution[: self.mode_policy.low_cardinality_limit + 1]:
                            low_cardinality_rows.append({
                                "server_name": "[SANITIZED]", "database_name": self.database,
                                "schema_name": schema, "object_name": table, "column_name": name,
                                "sensitivity_category": category, "masking_action": masking_action,
                                "sensitivity_confidence": classification.confidence,
                                "sensitivity_evidence": classification.evidence,
                                "value": _mask(value_row.get("value"), category, self.mask_salt, self.settings.profile_mask_sensitive_data),
                                "value_source_utf16_units": value_row.get("value_source_utf16_units", ""),
                                "value_truncated": value_row.get("value_truncated", False),
                                "value_count": value_row.get("value_count"),
                                "total_rows": first["total_rows"],
                                "value_percent": round((int(value_row.get("value_count") or 0) * 100.0 / total), 4) if total else 0.0,
                            })
                else:
                    base["profile_status"] = "ERROR_RECORDED"
                    base["extrema_status"] = "ERROR_RECORDED"
                    base["extrema_reason"] = "The profiling query returned no result row; the error/limitation record is authoritative."
            profile_rows.append(base)
        self.data["column_profile"] = profile_rows
        self.data["low_cardinality_values"] = low_cardinality_rows
        _csv(self.artifact("COLUMN_PROFILE.csv"), tuple(profile_rows[0]) if profile_rows else COLUMN_PROFILE_OUTPUT_FIELDS, profile_rows)
        _csv(self.artifact("LOW_CARDINALITY_VALUES.csv"), tuple(low_cardinality_rows[0]) if low_cardinality_rows else ("server_name", "database_name", "schema_name", "object_name", "column_name", "value", "value_count", "total_rows"), low_cardinality_rows)

    def prompt06_size_shape(self) -> None:
        columns = self.data["columns"]
        sizes = read_size_estimates(self.data.get("table_sizes", ()))
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for row in columns:
            if row.get("object_type") == "USER_TABLE":
                key = str(row["schema_name"]), str(row["object_name"])
                grouped.setdefault(key, []).append(row)
        rows = []
        for key, cols in sorted(grouped.items()):
            size = sizes.get(key, {})
            known_estimate = _known_row_estimate(sizes, key)
            estimated_rows: int | str = known_estimate if known_estimate is not None else ""
            row_count: int | str = estimated_rows
            row_count_type = "ESTIMATED"
            exact_count_status = "NOT_REQUESTED_OR_OUTSIDE_THRESHOLD"
            read_safety_reason = ""
            if (
                self.mode_policy.exact_counts
                and _within_safety_threshold(sizes, key, self.mode_policy.exact_count_ceiling)
            ):
                schema_name, object_name = key
                root_id = cols[0].get("object_id")
                if any(column.get("object_id") != root_id for column in cols):
                    root_id = None
                safety = evaluate_run_data_read_safety(
                    self, schema_name=schema_name, object_name=object_name,
                    object_id=root_id, object_type="USER_TABLE",
                    proof_context=DataReadProofContext(
                        "EXACT_ROW_COUNT", count_only=True,
                    ),
                )
                if not safety.allowed:
                    exact_count_status = safety.status
                    read_safety_reason = safety.reason_text
                else:
                    exact = self.fetch_dynamic(
                        f"SELECT COUNT_BIG(*) AS exact_rows FROM {_qid(schema_name)}.{_qid(object_name)}",
                        prompt="06", stage="exact_row_count", schema=schema_name, obj=object_name,
                        query_name="configured_exact_row_count", read_proofs=(safety,),
                    )
                    exact_count_status = "EXECUTED_EMPTY"
                    count = _integer(exact[0].get("exact_rows")) if len(exact) == 1 else None
                    if count is not None and count >= 0:
                        row_count = count
                        row_count_type = "EXACT"
                        exact_count_status = "EXACT"
                        size["row_count"] = row_count
                        size["row_count_type"] = row_count_type
            family_counts = {family: 0 for family in ("STRING", "NUMERIC", "DATE_TIME", "BINARY", "OTHER")}
            for col in cols:
                family_counts[_type_family(str(col.get("data_type") or ""))] += 1
            rows.append({
                "server_name": "[SANITIZED]", "database_name": self.database,
                "schema_name": cols[0]["schema_name"], "object_name": cols[0]["object_name"],
                "estimated_rows": estimated_rows, "row_count": row_count, "column_count": len(cols),
                "nullable_columns": sum(bool(c.get("is_nullable")) for c in cols),
                "identity_columns": sum(bool(c.get("is_identity")) for c in cols),
                "computed_columns": sum(bool(c.get("is_computed")) for c in cols),
                "identifier_columns": sum(bool(re.search(r"(^id$|id$|_id$)", str(c.get("column_name") or ""), re.I)) for c in cols),
                "string_columns": family_counts["STRING"], "numeric_columns": family_counts["NUMERIC"],
                "date_time_columns": family_counts["DATE_TIME"], "binary_columns": family_counts["BINARY"],
                "other_type_columns": family_counts["OTHER"],
                "large_object_columns": sum(str(c.get("data_type", "")).lower() in SKIP_PROFILE_TYPES for c in cols),
                "evidence_type": "FACT", "row_count_type": row_count_type,
                "exact_count_status": exact_count_status,
                "read_safety_reason": read_safety_reason,
            })
        self.data["table_shape"] = rows
        self.data["table_sizes"] = list(sizes.values())
        if self.data["table_sizes"]:
            _csv(self.artifact("TABLE_SIZE_PROFILE.csv"), tuple(self.data["table_sizes"][0]), self.data["table_sizes"])
        _csv(self.artifact("TABLE_SHAPE_PROFILE.csv"), tuple(rows[0]) if rows else ("server_name", "database_name", "schema_name", "object_name", "estimated_rows", "column_count"), rows)
