import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from mssql_database_documenter.comparison import compare_run_paths, export_comparison, load_run
from mssql_database_documenter.comparison.availability import (
    COLUMN_PROFILE_REQUIRED_HEADERS, SCHEMA_VERSION, build_availability_document,
)


def write_csv(path: Path, headers: tuple[str, ...] | list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def profile_row(
    column: str, *, status: str = "PROFILED", null_percent: object = "0",
    distinct_count: object = "3", minimum: object = "1", maximum: object = "3",
    extrema_status: str = "AVAILABLE",
) -> dict[str, object]:
    row: dict[str, object] = {header: "" for header in COLUMN_PROFILE_REQUIRED_HEADERS}
    row.update({
        "schema_name": "dbo", "object_name": "SyntheticProfile", "column_name": column,
        "data_type": "int", "estimated_table_rows": "3", "profile_status": status,
        "read_safety_reason": "", "extrema_status": extrema_status,
        "extrema_semantics": "NATIVE_SQL_ORDER",
        "extrema_semantics_version": "native-sql-v1", "extrema_base_type": "int",
        "extrema_serialization": "EXACT_INTEGER_TEXT", "extrema_reason": "Synthetic profile evidence.",
    })
    if status == "PROFILED":
        row.update({
            "total_rows": "3", "non_null_count": "3", "null_count": "0",
            "null_percent": null_percent, "distinct_count": distinct_count,
            "distinct_percent": "100", "minimum_value": minimum, "maximum_value": maximum,
            "zero_count": "0", "negative_count": "0", "average_numeric": "2.0",
            "standard_deviation_numeric": "1.0", "candidate_unique": "True",
            "all_null": "False", "constant_value": "False",
        })
        if extrema_status not in {"AVAILABLE", "AVAILABLE_BOUNDED_TRUNCATED"}:
            row["minimum_value"] = ""
            row["maximum_value"] = ""
    elif status == "SKIPPED_FOR_SAFETY_OR_TYPE":
        row.update({"extrema_status": "UNSUPPORTED_TYPE", "extrema_semantics": "UNSUPPORTED"})
    elif status == "ERROR_RECORDED":
        row.update({"extrema_status": "ERROR_RECORDED", "extrema_reason": "Synthetic object-level error."})
    return row


def write_run(
    base: Path, run_id: str, rows: list[dict[str, object]], *,
    errors: list[dict[str, object]] | None = None, mode: str = "safe-profile",
    threshold: int = 1000, persist: bool = True,
) -> Path:
    root = base / "School" / f"run_{run_id}"
    metadata = root / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    stages = [{"prompt": "07", "stage": "column_profile", "status": "PASS"}]
    lifecycle = {
        "schema_version": "run-lifecycle-v1", "terminal_state": "COMPLETE_WITH_WARNINGS" if errors else "COMPLETE",
        "legacy_status": "COMPLETED_WITH_WARNINGS" if errors else "COMPLETED",
        "operation_status": "SUCCESS_WITH_WARNINGS" if errors else "SUCCESS",
        "discovery_completeness": "COMPLETE",
    }
    day = int("".join(character for character in run_id if character.isdigit()) or "1")
    summary = {
        "run_id": run_id, "database": "School", "mode": mode,
        "timestamp_utc": f"2026-01-{day:02d}T00:00:00+00:00",
        "status": lifecycle["legacy_status"], "lifecycle": lifecycle,
        "profile_settings": {"profile_row_threshold": threshold, "low_cardinality_limit": 0},
        "source_identity": {
            "schema_version": "comparison-source-identity-v1", "state": "KNOWN",
            "source_identity_sha256": hashlib.sha256(b"synthetic-instance|School").hexdigest(),
            "instance_identity_sha256": hashlib.sha256(b"synthetic-instance").hexdigest(),
            "database_name": "School", "database_collation": "Latin1_General_100_CI_AS",
            "identifier_case_mode": "CASE_INSENSITIVE", "provenance": "synthetic-test",
            "principal_evidence": {"principal_identity_sha256": hashlib.sha256(b"synthetic-reader").hexdigest()},
            "coverage_evidence": {"state": "CAPABILITY_OBSERVED", "permissions": {"view_definition": "GRANTED", "database_select": "GRANTED"}, "fingerprint_sha256": hashlib.sha256(b"synthetic-reader").hexdigest()},
        },
    }
    manifest = {
        "run_id": run_id, "database": "School", "timestamp_utc": summary["timestamp_utc"],
        "stages": stages, "lifecycle": lifecycle,
        "configuration": {"discovery_mode": mode},
    }
    (metadata / "run_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    (metadata / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    write_csv(
        root / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        COLUMN_PROFILE_REQUIRED_HEADERS, rows,
    )
    write_csv(
        root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
        ("schema_name", "object_name", "column_name", "value", "value_count", "total_rows"), [],
    )
    write_csv(
        root / "05_Columns" / "COLUMN_CATALOGUE.csv",
        ("schema_name", "object_name", "column_name", "object_type"),
        [{
            "schema_name": row["schema_name"], "object_name": row["object_name"],
            "column_name": row["column_name"], "object_type": "USER_TABLE",
        } for row in rows],
    )
    error_rows = errors or []
    write_csv(
        metadata / "DISCOVERY_ERRORS.csv",
        ("prompt", "stage", "database", "schema_name", "object_name", "query_name", "error_type", "sanitized_message", "impact", "continuation"),
        error_rows,
    )
    if persist:
        document = build_availability_document(
            root, stages, run_status=summary["status"], errors=error_rows,
            visibility_scope="scope:synthetic",
            mode_context={"mode": mode, "profile_row_threshold": threshold, "low_cardinality_limit": 0},
        source_identity=summary["source_identity"],
        )
        (metadata / "EVIDENCE_AVAILABILITY.json").write_text(json.dumps(document), encoding="utf-8")
    return root


def file_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*") if path.is_file()
    }


class PartialProfileEvidenceTests(unittest.TestCase):
    def test_actual_error_recorded_under_pass_stage_is_partial_per_field(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            error = {
                "prompt": "07", "stage": "column_profile", "database": "School",
                "schema_name": "dbo", "object_name": "SyntheticProfile",
                "query_name": "FailedColumn", "error_type": "PermissionError",
                "sanitized_message": "Synthetic access limitation", "impact": "Object-level evidence unavailable",
                "continuation": "Object skipped; stage continued",
            }
            root = write_run(
                Path(directory), "1",
                [profile_row("GoodColumn"), profile_row("FailedColumn", status="ERROR_RECORDED")],
                errors=[error],
            )
            document = json.loads((root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").read_text(encoding="utf-8"))
            category = document["categories"]["column_profiles"]
            self.assertEqual(document["schema_version"], SCHEMA_VERSION)
            self.assertEqual(category["state"], "AVAILABLE_PARTIAL")
            self.assertTrue(category["absence_supported"])
            self.assertEqual(category["identity_coverage"]["state"], "COMPLETE")
            evidence = {item["identity"]["column_name"]: item for item in category["row_evidence"]}
            self.assertEqual(evidence["GoodColumn"]["fields"]["null_percent"]["state"], "AVAILABLE")
            self.assertEqual(evidence["FailedColumn"]["row_state"], "INACCESSIBLE")
            self.assertTrue(all(
                item["state"] == "INACCESSIBLE"
                for item in evidence["FailedColumn"]["fields"].values()
            ))
            summary = json.loads((root / "00_Run_Metadata" / "run_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["status"], "COMPLETED_WITH_WARNINGS")

    def test_partial_fields_compare_without_false_unchanged_or_timeline(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", [profile_row("Metric", null_percent="0", extrema_status="ERROR_RECORDED")])
            second = write_run(base, "2", [profile_row("Metric", null_percent="50", extrema_status="ERROR_RECORDED")])
            third = write_run(base, "3", [profile_row("Metric", null_percent="0", extrema_status="ERROR_RECORDED")])
            row = compare_run_paths([load_run(first), load_run(second), load_run(third)])["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["intervals"], {
                "A_TO_B": "CHANGED_PARTIAL", "B_TO_C": "CHANGED_PARTIAL",
                "A_TO_C": "UNCHANGED_PARTIAL",
            })
            self.assertEqual(row["status"], "PAIR_SPECIFIC")
            self.assertEqual(row["timeline_events"], [])
            self.assertEqual(row["field_comparisons"]["A_TO_B"]["null_percent"]["status"], "CHANGED")
            self.assertEqual(row["field_comparisons"]["A_TO_B"]["minimum_value"]["status"], "NOT_COMPARABLE")
            self.assertEqual(row["numeric_deltas"]["null_percent"]["B_MINUS_A"], 50.0)
            self.assertIsNone(row["numeric_deltas"]["distinct_count"]["B_MINUS_A"] if not row["field_comparisons"]["A_TO_B"]["distinct_count"]["comparable"] else None)

    def test_profile_statuses_preserve_zero_false_skip_failure_and_not_applicable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            rows = [
                profile_row("Observed"),
                profile_row("Large", status="SKIPPED_FOR_SAFETY_LARGE_TABLE"),
                profile_row("Unsupported", status="SKIPPED_FOR_SAFETY_OR_TYPE"),
                profile_row("Computed", status="SKIPPED_COMPUTED"),
                profile_row("Unsafe", status="SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY"),
                profile_row("Failed", status="ERROR_RECORDED"),
                profile_row("AllNull", extrema_status="NO_NON_NULL_VALUES", minimum="", maximum=""),
            ]
            root = write_run(Path(directory), "1", rows)
            category = json.loads((root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").read_text(encoding="utf-8"))["categories"]["column_profiles"]
            evidence = {item["identity"]["column_name"]: item for item in category["row_evidence"]}
            self.assertEqual(evidence["Observed"]["fields"]["zero_count"]["state"], "AVAILABLE")
            self.assertEqual(evidence["Observed"]["fields"]["all_null"]["state"], "AVAILABLE")
            self.assertEqual(evidence["Observed"]["fields"]["all_null"]["unit"], "BOOLEAN")
            for name in ("Large", "Unsupported", "Computed", "Unsafe"):
                self.assertEqual(evidence[name]["row_state"], "SKIPPED")
            self.assertEqual(evidence["Failed"]["row_state"], "FAILED")
            self.assertEqual(evidence["AllNull"]["fields"]["minimum_value"]["state"], "NOT_APPLICABLE")

    def test_empty_missing_malformed_duplicate_legacy_and_feature_states_differ(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            empty = write_run(base, "1", [])
            empty_decision = load_run(empty).evidence_availability("column_profiles")
            self.assertEqual(empty_decision.state, "AVAILABLE_PARTIAL")
            self.assertFalse(empty_decision.absence_supported)
            self.assertEqual(empty_decision.identity_coverage["state"], "COMPLETE_EMPTY")

            missing = write_run(base, "2", [], persist=False)
            (missing / "13_Data_Profiling" / "COLUMN_PROFILE.csv").unlink()
            missing_document = build_availability_document(
                missing, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            self.assertEqual(missing_document["categories"]["column_profiles"]["state"], "AVAILABLE_PARTIAL")

            duplicate = write_run(base, "3", [profile_row("Dup"), profile_row("Dup")], persist=False)
            duplicate_document = build_availability_document(
                duplicate, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            self.assertEqual(duplicate_document["categories"]["column_profiles"]["state"], "FAILED")

            duplicate_catalogue = write_run(base, "3b", [profile_row("One")], persist=False)
            write_csv(
                duplicate_catalogue / "05_Columns" / "COLUMN_CATALOGUE.csv",
                ("schema_name", "object_name", "column_name", "object_type"),
                [
                    {"schema_name": "dbo", "object_name": "SyntheticProfile", "column_name": "One", "object_type": "USER_TABLE"},
                    {"schema_name": "DBO", "object_name": "syntheticprofile", "column_name": "ONE", "object_type": "USER_TABLE"},
                ],
            )
            duplicate_catalogue_document = build_availability_document(
                duplicate_catalogue, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            duplicate_catalogue_category = duplicate_catalogue_document["categories"]["column_profiles"]
            self.assertEqual(duplicate_catalogue_category["state"], "AVAILABLE_PARTIAL")
            self.assertFalse(duplicate_catalogue_category["absence_supported"])

            malformed = write_run(base, "4", [profile_row("Bad")], persist=False)
            write_csv(
                malformed / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
                ("schema_name", "object_name", "column_name", "profile_status"),
                [{"schema_name": "dbo", "object_name": "SyntheticProfile", "column_name": "Bad", "profile_status": "PROFILED"}],
            )
            malformed_document = build_availability_document(
                malformed, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            self.assertEqual(malformed_document["categories"]["column_profiles"]["state"], "FAILED")

            legacy = write_run(base, "5", [profile_row("Legacy")], persist=False)
            contract = legacy / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json"
            contract.write_text(json.dumps({"schema_version": "comparison-evidence-availability-v1", "categories": {}}), encoding="utf-8")
            before = file_hashes(legacy)
            legacy_decision = load_run(legacy).evidence_availability("column_profiles")
            self.assertEqual(legacy_decision.state, "AVAILABLE_PARTIAL")
            self.assertFalse(legacy_decision.absence_supported)
            self.assertEqual(before, file_hashes(legacy))

            feature = write_run(base, "6", [], persist=False)
            write_csv(
                feature / "02_Server_Database" / "MSSQL_FEATURE_SUPPORT_OVERVIEW.csv",
                ("query_name", "feature_family", "status", "evidence"),
                [{"query_name": "external_tables", "feature_family": "external", "status": "UNSUPPORTED", "evidence": "Synthetic unsupported feature"}],
            )
            feature_document = build_availability_document(
                feature, [{"stage": "metadata", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic",
            )
            self.assertEqual(feature_document["categories"]["external_read_safety"]["state"], "UNSUPPORTED")
            self.assertNotEqual(feature_document["categories"]["tables"]["state"], "UNSUPPORTED")

            malformed_value = write_run(base, "7", [profile_row("BadNumber", null_percent="not-a-number")], persist=False)
            malformed_value_document = build_availability_document(
                malformed_value, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            self.assertEqual(malformed_value_document["categories"]["column_profiles"]["state"], "FAILED")
            self.assertIn("invalid null_percent", malformed_value_document["categories"]["column_profiles"]["reason"])

            missing_metric = write_run(base, "8", [profile_row("MissingMetric", null_percent="")], persist=False)
            missing_metric_document = build_availability_document(
                missing_metric, [{"stage": "column_profile", "status": "PASS"}], run_status="COMPLETED",
                visibility_scope="scope:synthetic", mode_context={"mode": "safe-profile"},
            )
            missing_category = missing_metric_document["categories"]["column_profiles"]
            self.assertEqual(missing_category["state"], "AVAILABLE_PARTIAL")
            self.assertEqual(missing_category["row_evidence"][0]["fields"]["null_percent"]["state"], "UNAVAILABLE")

    def test_mixed_mode_masking_and_exact_estimate_semantics_are_not_comparable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", [profile_row("Metric")], mode="safe-profile", threshold=1000)
            second = write_run(base, "2", [profile_row("Metric", minimum="[MASKED:0123456789abcdef]")], mode="full-readonly", threshold=2000)
            row = compare_run_paths([load_run(first), load_run(second)])["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["status"], "NOT_COMPARABLE")
            self.assertEqual(row["field_comparisons"]["A_TO_B"]["minimum_value"]["right_state"], "MASKED")
            self.assertTrue(all(value["B_MINUS_A"] is None for value in row["numeric_deltas"].values()))

            from mssql_database_documenter.comparison import compare_rows
            counts = compare_rows(
                {
                    "A": [{"schema": "dbo", "table": "T", "row_count": "10", "row_count_type": "ESTIMATED"}],
                    "B": [{"schema": "dbo", "table": "T", "row_count": "10", "row_count_type": "EXACT"}],
                },
                ("schema", "table"), ("row_count",), ("row_count",),
                diagnostic_fields=("row_count_type",),
                compatibility_companions={"row_count": ("row_count_type",)},
            )[0]
            self.assertEqual(counts["status"], "NOT_COMPARABLE")
            self.assertIsNone(counts["numeric_deltas"]["row_count"]["B_MINUS_A"])
            self.assertIn("A_TO_B", counts["diagnostic_changes"])

    def test_producer_loader_comparison_and_all_export_formats_preserve_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", [profile_row("Metric", null_percent="0")])
            second = write_run(base, "2", [profile_row("Metric", null_percent="50")])
            before = {"A": file_hashes(first), "B": file_hashes(second)}
            result = compare_run_paths([load_run(first), load_run(second)])
            row = result["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["status"], "CHANGED")
            self.assertEqual(row["field_comparisons"]["A_TO_B"]["null_percent"]["status"], "CHANGED")
            exports = export_comparison(result, base / "exports")
            self.assertEqual(set(exports), {"json", "csv", "html"})
            for path in exports.values():
                self.assertTrue(path.is_file())
            self.assertIn("field_comparisons", exports["json"].read_text(encoding="utf-8"))
            self.assertIn("field_comparisons", exports["csv"].read_text(encoding="utf-8-sig"))
            self.assertIn("Field evidence", exports["html"].read_text(encoding="utf-8"))
            exported_json = json.loads(exports["json"].read_text(encoding="utf-8"))
            self.assertEqual(
                len(exported_json["categories"]["column_profiles"]["availability_evidence"]["A"]["row_evidence"]),
                1,
            )
            with exports["csv"].open(encoding="utf-8-sig", newline="") as handle:
                csv_row = next(row for row in csv.DictReader(handle) if row["category"] == "column_profiles")
                csv_availability = json.loads(csv_row["category_availability"])["A"]
            self.assertNotIn("row_evidence", csv_availability)
            self.assertEqual(csv_availability["row_evidence_count"], 1)
            self.assertEqual(len(csv_availability["row_evidence_sha256"]), 64)
            category = result["categories"]["column_profiles"]
            self.assertEqual(category["count"], sum(category["summary"]["primary_status_counts"].values()))
            self.assertEqual(len(category["availability_evidence"]["A"]["row_evidence"]), 1)
            self.assertNotIn("row_evidence", row["availability"]["A"])
            self.assertEqual(
                row["availability"]["A"]["identity_coverage"],
                category["availability_evidence"]["A"]["identity_coverage"],
            )
            self.assertEqual(before, {"A": file_hashes(first), "B": file_hashes(second)})

    def test_not_evaluated_and_bounded_extrema_are_not_exact_field_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            left_row = profile_row("Metric", extrema_status="AVAILABLE_BOUNDED_TRUNCATED")
            right_row = profile_row("Metric", extrema_status="AVAILABLE_BOUNDED_TRUNCATED")
            left_row.update({"candidate_unique": "NOT_EVALUATED", "constant_value": "NOT_EVALUATED"})
            right_row.update({"candidate_unique": "NOT_EVALUATED", "constant_value": "NOT_EVALUATED"})
            first = write_run(base, "1", [left_row])
            second = write_run(base, "2", [right_row])

            evidence = load_run(first).evidence_availability("column_profiles").row_evidence[0]["fields"]
            self.assertEqual(evidence["candidate_unique"]["state"], "NOT_REQUESTED")
            self.assertEqual(evidence["constant_value"]["state"], "NOT_REQUESTED")
            self.assertEqual(evidence["minimum_value"]["state"], "BOUNDED_REPRESENTATION")
            row = compare_run_paths([load_run(first), load_run(second)])["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["field_comparisons"]["A_TO_B"]["minimum_value"]["status"], "NOT_COMPARABLE")
            self.assertEqual(row["status"], "UNCHANGED_PARTIAL")


if __name__ == "__main__":
    unittest.main()
