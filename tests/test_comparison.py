import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from mssql_database_documenter.comparison import (
    _read_rows,
    compare_rows,
    compare_run_paths,
    compare_run_paths_isolated,
    export_comparison,
    load_run,
    row_matches_status,
    write_database_comparison,
)
from mssql_database_documenter.web.renderers import render_file
from mssql_database_documenter.lineage.static_sql import static_definition
from mssql_database_documenter.comparison.availability import (
    COLUMN_PROFILE_REQUIRED_HEADERS, SCHEMA_VERSION, build_availability_document,
)


def write_csv(root: Path, relative: str, rows: list[dict[str, object]], headers: list[str] | None = None) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = headers or (list(rows[0]) if rows else ["status"])
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def synthetic_source_identity(database: str, *, source_token: str | None = None, instance_token: str = "synthetic-instance", coverage_token: str = "synthetic-reader") -> dict[str, object]:
    source_material = source_token or f"{instance_token}|{database}"
    digest = lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
    return {
        "schema_version": "comparison-source-identity-v1", "state": "KNOWN",
        "source_identity_sha256": digest(source_material),
        "instance_identity_sha256": digest(instance_token),
        "database_name": database, "database_collation": "Latin1_General_100_CI_AS",
        "identifier_case_mode": "CASE_INSENSITIVE", "provenance": "synthetic-test",
        "principal_evidence": {"principal_identity_sha256": digest(coverage_token), "interpretation": "Synthetic."},
        "coverage_evidence": {
            "state": "CAPABILITY_OBSERVED",
            "permissions": {"view_definition": "GRANTED", "database_select": "GRANTED"},
            "fingerprint_sha256": digest(coverage_token), "interpretation": "Synthetic.",
        },
    }


def write_run(
    base: Path, run_id: str, database: str, mode: str = "metadata+logic", *,
    source_token: str | None = None, instance_token: str = "synthetic-instance",
    coverage_token: str = "synthetic-reader",
) -> Path:
    root = base / database / f"run_{run_id}"
    metadata = root / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    summary = {
        "run_id": run_id,
        "database": database,
        "server_alias": "[SANITIZED]",
        "timestamp_utc": f"2026-01-0{run_id}T00:00:00+00:00",
        "mode": mode,
        "status": "COMPLETED",
        "tool_version": "0.3.0",
        "sql_server_version": "16.0",
        "sample_rows": 10,
        "exact_row_counts": False,
        "completed_stage_count": 20,
        "warning_error_count": 0,
        "source_identity": synthetic_source_identity(
            database, source_token=source_token,
            instance_token=instance_token, coverage_token=coverage_token,
        ),
    }
    (metadata / "run_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    (metadata / "manifest.json").write_text(
        json.dumps({"run_id": run_id, "database": database, "tool_version": "0.3.0", "configuration": {"discovery_mode": mode}, "stages": []}),
        encoding="utf-8",
    )
    return root


def write_profile_contract(root: Path, rows: list[dict[str, object]]) -> None:
    completed_rows = []
    for source in rows:
        row = {header: "" for header in COLUMN_PROFILE_REQUIRED_HEADERS}
        row.update({
            "data_type": "int", "estimated_table_rows": "3", "total_rows": "3",
            "non_null_count": "3", "null_count": "0", "null_percent": "0",
            "distinct_count": "3", "distinct_percent": "100",
            "profile_status": "PROFILED", "extrema_status": "AVAILABLE",
            "extrema_semantics": "NATIVE_SQL_ORDER",
            "extrema_semantics_version": "native-sql-v1",
            "extrema_base_type": "int", "extrema_serialization": "EXACT_INTEGER_TEXT",
            "extrema_reason": "Synthetic native profile.",
        })
        row.update(source)
        completed_rows.append(row)
    write_csv(
        root, "13_Data_Profiling/COLUMN_PROFILE.csv", completed_rows,
        list(COLUMN_PROFILE_REQUIRED_HEADERS),
    )
    write_csv(
        root, "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv", [],
        ["schema_name", "object_name", "column_name", "value", "value_count", "total_rows"],
    )
    write_csv(
        root, "05_Columns/COLUMN_CATALOGUE.csv",
        [{
            "schema_name": row["schema_name"], "object_name": row["object_name"],
            "column_name": row["column_name"], "object_type": "USER_TABLE",
        } for row in completed_rows],
        ["schema_name", "object_name", "column_name", "object_type"],
    )
    manifest_path = root / "00_Run_Metadata" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["stages"] = [{"prompt": "07", "stage": "column_profile", "status": "PASS"}]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    summary_path = root / "00_Run_Metadata" / "run_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["mode"] = "safe-profile"
    summary["profile_settings"] = {"profile_row_threshold": 1000, "low_cardinality_limit": 0}
    summary_path.write_text(json.dumps(summary), encoding="utf-8")
    document = build_availability_document(
        root, manifest["stages"], run_status="COMPLETED",
        visibility_scope="scope:test",
        mode_context={"mode": "safe-profile", "profile_row_threshold": 1000, "low_cardinality_limit": 0},
        source_identity=summary["source_identity"],
    )
    (root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").write_text(
        json.dumps(document), encoding="utf-8",
    )


class ComparisonTests(unittest.TestCase):
    def test_isolated_worker_matches_direct_result_and_exports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "SchoolA", source_token="school-a")
            second = write_run(base, "2", "SchoolB", source_token="school-b")
            write_csv(first, "04_Tables/TABLE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "Shared", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "CORE"}])
            write_csv(second, "04_Tables/TABLE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "Shared", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "LOOKUP"}])
            snapshots = [load_run(first), load_run(second)]
            direct = compare_run_paths(snapshots)
            isolated, exports = compare_run_paths_isolated(
                snapshots, export_root=base / "exports", timeout_seconds=60,
            )
            self.assertEqual(isolated["summary"], direct["summary"])
            self.assertEqual(isolated["categories"]["tables"]["rows"], direct["categories"]["tables"]["rows"])
            self.assertEqual(set(exports or {}), {"json", "csv", "html"})
            self.assertTrue(all(path.is_file() for path in (exports or {}).values()))

    def test_compare_rows_reports_unchanged_changed_and_added(self) -> None:
        rows = compare_rows(
            {
                "A": [{"schema": "dbo", "name": "same", "type": "int"}, {"schema": "dbo", "name": "changed", "type": "int"}],
                "B": [{"schema": "dbo", "name": "same", "type": "int"}, {"schema": "dbo", "name": "changed", "type": "bigint"}, {"schema": "dbo", "name": "only_b", "type": "int"}],
            },
            ("schema", "name"),
            ("type",),
        )
        statuses = {row["identity"]["name"]: row["status"] for row in rows}
        self.assertEqual(statuses, {"changed": "CHANGED", "only_b": "ADDED", "same": "UNCHANGED"})

    def test_rls_predicate_comparison_preserves_identity_and_enablement_change(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School", "metadata")
            second = write_run(base, "2", "School", "metadata")
            common = {
                "target_object_id": "3", "target_schema": "dbo",
                "target_object": "Student", "policy_object_id": "8",
                "policy_schema": "security", "policy_name": "StudentFilterPolicy",
                "predicate_id": "2", "predicate_type": "FILTER",
                "operation_desc": "ALL",
            }
            relative = "04_Tables/SECURITY_PREDICATES.csv"
            write_csv(first, relative, [{**common, "is_enabled": "0"}])
            write_csv(second, relative, [{**common, "is_enabled": "1"}])
            availability = {
                "state": "AVAILABLE_COMPLETE",
                "reason": "metadata stage passed",
                "provenance": "test",
                "artifact_present": True,
                "absence_supported": True,
                "observed_supported": True,
                "visibility_scope": "scope:test",
            }
            for root in (first, second):
                (root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").write_text(
                    json.dumps({
                        "schema_version": SCHEMA_VERSION,
                        "categories": {
                            "row_level_security_read_safety": availability,
                        },
                    }),
                    encoding="utf-8",
                )

            category = compare_run_paths([
                load_run(first), load_run(second),
            ])["categories"]["row_level_security_read_safety"]

            self.assertEqual(category["status"], "AVAILABLE")
            self.assertEqual(category["count"], 1)
            row = category["rows"][0]
            self.assertEqual(row["status"], "CHANGED")
            self.assertEqual(row["identity"], {
                "target_schema": "dbo", "target_object": "Student",
                "policy_schema": "security", "policy_name": "StudentFilterPolicy",
                "predicate_type": "FILTER", "operation_desc": "ALL",
            })
            self.assertEqual(row["runs"]["A"]["is_enabled"], "0")
            self.assertEqual(row["runs"]["B"]["is_enabled"], "1")

    def test_two_run_comparison_reports_removed(self) -> None:
        rows = compare_rows(
            {"A": [{"schema": "dbo", "name": "removed", "type": "int"}], "B": []},
            ("schema", "name"),
            ("type",),
        )
        self.assertEqual(rows[0]["status"], "REMOVED")

    def test_three_run_timeline_numeric_deltas_and_definition_diff(self) -> None:
        rows = compare_rows(
            {
                "A": [{"name": "proc", "count": "100", "hash": "a", "definition": "SELECT 1"}],
                "B": [{"name": "proc", "count": "120", "hash": "b", "definition": "SELECT 2"}, {"name": "new", "count": "5", "hash": "x", "definition": "SELECT 3"}],
                "C": [{"name": "proc", "count": "100", "hash": "a", "definition": "SELECT 1"}, {"name": "new", "count": "5", "hash": "x", "definition": "SELECT 3"}],
            },
            ("name",),
            ("count", "hash"),
            ("count",),
            "definition",
        )
        by_name = {row["identity"]["name"]: row for row in rows}
        self.assertEqual(by_name["new"]["status"], "ADDED_IN_B")
        self.assertEqual(by_name["proc"]["status"], "REVERTED_TO_A")
        delta = by_name["proc"]["numeric_deltas"]["count"]
        self.assertEqual((delta["A"], delta["B"], delta["C"]), (100.0, 120.0, 100.0))
        self.assertEqual(delta["B_MINUS_A"], 20.0)
        self.assertEqual(delta["C_MINUS_B"], -20.0)
        self.assertEqual(delta["C_MINUS_A_PERCENT"], 0.0)
        self.assertIn("-SELECT 1", by_name["proc"]["definition_diffs"]["A_TO_B"])

    def test_all_required_three_run_timeline_patterns(self) -> None:
        rows = compare_rows(
            {
                "A": [{"name": "remove_b", "v": "1"}, {"name": "remove_c", "v": "1"}, {"name": "both", "v": "1"}, {"name": "revert", "v": "1"}],
                "B": [{"name": "remove_c", "v": "1"}, {"name": "both", "v": "2"}, {"name": "revert", "v": "2"}],
                "C": [{"name": "add_c", "v": "1"}, {"name": "both", "v": "3"}, {"name": "revert", "v": "1"}],
            },
            ("name",),
            ("v",),
        )
        by_name = {row["identity"]["name"]: row for row in rows}
        self.assertEqual(by_name["add_c"]["status"], "ADDED_IN_C")
        self.assertEqual(by_name["remove_b"]["status"], "REMOVED_IN_B")
        self.assertEqual(by_name["remove_c"]["status"], "REMOVED_IN_C")
        self.assertEqual(by_name["both"]["status"], "CHANGED_BOTH")
        self.assertEqual(by_name["revert"]["status"], "REVERTED_TO_A")
        self.assertEqual(by_name["both"]["legacy_status_alias"], "CHANGED_BOTH_INTERVALS")

    def test_normalized_keys_and_unavailable_evidence_are_not_misreported(self) -> None:
        normalized = compare_rows(
            {"A": [{"schema": " DBO ", "name": "T", "v": "1"}], "B": [{"schema": "dbo", "name": "t", "v": "1"}]},
            ("schema", "name"),
            ("v",),
        )
        self.assertEqual(len(normalized), 2)
        self.assertEqual({row["status"] for row in normalized}, {"IDENTITY_MAPPING_AMBIGUOUS"})
        self.assertTrue(all(row["identity_mapping"]["state"] == "AMBIGUOUS_CASE_OR_COLLATION" for row in normalized))
        unavailable = compare_rows(
            {"A": [{"name": "T", "v": "1"}], "B": []},
            ("name",),
            ("v",),
            availability={"A": True, "B": False},
        )
        self.assertEqual(unavailable[0]["status"], "PRESENT_ONLY_ON_A_OBSERVED")

    def test_manifested_runs_compare_and_export_without_merging_data(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            runs = {}
            for run_id, database, data_type in (("1", "A", "int"), ("2", "B", "bigint")):
                run = write_run(base, run_id, database)
                write_csv(run, "05_Columns/COLUMN_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "T", "column_name": "id", "data_type": data_type, "max_length": "4", "precision": "10", "scale": "0", "is_nullable": "0", "is_identity": "1", "is_computed": "0"}])
                runs[database] = run
            payload = write_database_comparison(base / "comparison", runs)
            self.assertTrue((base / "comparison" / "DATABASE_COMPARISON.html").is_file())
            self.assertTrue((base / "comparison" / "DATABASE_COMPARISON.csv").is_file())
            parsed = json.loads((base / "comparison" / "DATABASE_COMPARISON.json").read_text(encoding="utf-8"))
            self.assertEqual(set(parsed["runs"]), {"A", "B"})
            self.assertEqual(parsed["categories"]["columns"]["rows"][0]["status"], "CHANGED")
            self.assertEqual(parsed["pair_contexts"]["A_TO_B"]["intent"], "CROSS_SOURCE_STRUCTURAL")
            self.assertIn("Mixed databases", " ".join(payload["warnings"]))

    def test_procedure_hash_change_and_mixed_mode_warning(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School", "metadata+logic")
            second = write_run(base, "2", "School", "full-readonly")
            write_csv(first, "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "p", **static_definition({"definition": "SELECT 1"})}])
            write_csv(second, "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "p", **static_definition({"definition": "SELECT 2"})}])
            metrics_a = first / "02_Server_Database" / "DATABASE_SUMMARY_METRICS.json"
            metrics_b = second / "02_Server_Database" / "DATABASE_SUMMARY_METRICS.json"
            metrics_a.parent.mkdir(parents=True); metrics_b.parent.mkdir(parents=True)
            metrics_a.write_text(json.dumps({"tables": 10}), encoding="utf-8")
            metrics_b.write_text(json.dumps({"tables": 15}), encoding="utf-8")
            result = compare_run_paths([load_run(first), load_run(second)])
            row = result["categories"]["procedures"]["rows"][0]
            self.assertEqual(row["status"], "CHANGED")
            self.assertIn("A_TO_B", row["definition_diffs"])
            combined = result["categories"]["definition_hashes"]["rows"][0]
            self.assertEqual(combined["status"], "CHANGED")
            summary = next(item for item in result["categories"]["database_summary"]["rows"] if item["identity"]["metric"] == "tables")
            self.assertEqual(summary["numeric_deltas"]["value"]["B_MINUS_A"], 5.0)
            self.assertIn("Discovery modes differ", " ".join(result["warnings"]))
            self.assertIn("does not infer cause", result["semantic_note"])

    def test_large_sanitized_definition_fields_are_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalogue.csv"
            value = "SELECT 1 -- sanitized\n" * 10_000
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=("definition_sanitized",))
                writer.writeheader()
                writer.writerow({"definition_sanitized": value})
            self.assertEqual(_read_rows(path)[0]["definition_sanitized"], value)

    def test_multi_event_timeline_filters_match_every_interval_event(self) -> None:
        rows = compare_rows(
            {
                "A": [{"name": "readded", "value": "old"}, {"name": "reverted", "value": "old"}],
                "B": [{"name": "added_changed", "value": "first"}, {"name": "reverted", "value": "new"}],
                "C": [
                    {"name": "added_changed", "value": "second"},
                    {"name": "readded", "value": "new"},
                    {"name": "reverted", "value": "old"},
                ],
            },
            ("name",),
            ("value",),
        )
        by_name = {row["identity"]["name"]: row for row in rows}
        added_changed = by_name["added_changed"]
        self.assertIn("ADDED_IN_B", added_changed["timeline_events"])
        self.assertIn("CHANGED_B_TO_C", added_changed["timeline_events"])
        self.assertTrue(row_matches_status(added_changed, "ADDED"))
        self.assertTrue(row_matches_status(added_changed, "CHANGED_ONLY"))

        readded = by_name["readded"]
        self.assertIn("REMOVED_IN_B", readded["timeline_events"])
        self.assertIn("ADDED_IN_C", readded["timeline_events"])
        self.assertTrue(row_matches_status(readded, "REMOVED"))
        self.assertTrue(row_matches_status(readded, "ADDED"))
        reverted = by_name["reverted"]
        self.assertIn("REVERTED_TO_A", reverted["timeline_events"])
        self.assertTrue(row_matches_status(reverted, "CHANGED_ONLY"))

    def test_global_and_category_summary_scopes_are_exact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School")
            second = write_run(base, "2", "School")
            write_csv(first, "04_Tables/TABLE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "T", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "CORE"}])
            write_csv(second, "04_Tables/TABLE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "T", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "LOOKUP"}])
            result = compare_run_paths([load_run(first), load_run(second)])

            category_total = 0
            for name, payload in result["categories"].items():
                with self.subTest(category=name):
                    self.assertEqual(payload["count"], payload["summary"]["row_count"])
                    self.assertEqual(
                        payload["summary"]["row_count"],
                        sum(payload["summary"]["primary_status_counts"].values()),
                    )
                    self.assertEqual(payload["summary"]["scope"], "CATEGORY_ALL_ROWS")
                    category_total += payload["count"]
            self.assertEqual(result["summary"]["scope"], "GLOBAL_ALL_CATEGORY_ROWS")
            self.assertEqual(result["summary"]["row_count"], category_total)
            self.assertEqual(
                result["summary"]["row_count"],
                sum(result["summary"]["primary_status_counts"].values()),
            )

    def test_static_html_export_survives_safe_renderer_with_full_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            runs = []
            for run_id, count, definition in (
                ("1", 100, "SELECT 1"),
                ("2", 120, "SELECT 2"),
                ("3", 100, "SELECT 1"),
            ):
                run = write_run(base / "runs", run_id, "School")
                write_csv(run, "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "LoadStudents", **static_definition({"definition": definition})}])
                metrics = run / "02_Server_Database" / "DATABASE_SUMMARY_METRICS.json"
                metrics.parent.mkdir(parents=True, exist_ok=True)
                metrics.write_text(json.dumps({"student_count": count}), encoding="utf-8")
                runs.append(load_run(run))
            result = compare_run_paths(runs)
            result["warnings"].append("Review comparison evidence carefully.")
            paths = export_comparison(result, base / "output")
            source = paths["html"].read_text(encoding="utf-8")
            exported_json = json.loads(paths["json"].read_text(encoding="utf-8"))
            with paths["csv"].open(encoding="utf-8-sig", newline="") as handle:
                csv_rows = list(csv.DictReader(handle))

            self.assertNotIn("<script", source.casefold())
            self.assertEqual(exported_json["schema_version"], 7)
            self.assertEqual(exported_json["definition_fingerprint_schema"], "sql-definition-exact-v1")
            self.assertIn("category_availability", csv_rows[0])
            self.assertIn("Availability evidence", source)
            self.assertTrue(any("REVERTED_TO_A" in row["timeline_events"] for row in csv_rows))
            for expected in (
                "Run A", "Run B", "Run C", "Review comparison evidence carefully.",
                "Global summary", "procedures", "A→B", "B→C", "A→C",
                "REVERTED_TO_A", "student_count", "B_MINUS_A", "-SELECT 1",
            ):
                self.assertIn(expected, source)

            rendered = render_file(paths["html"])
            self.assertEqual(rendered["kind"], "html")
            self.assertTrue(rendered["trusted"])
            self.assertIn("Run comparison export", rendered["html"])
            self.assertIn("LoadStudents", rendered["html"])
            self.assertIn("REVERTED_TO_A", rendered["html"])
            self.assertIn("-SELECT 1", rendered["html"])

    def test_header_only_legacy_placeholder_does_not_create_false_added(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School", "metadata")
            second = write_run(base, "2", "School", "metadata+logic")
            write_csv(first, "08_Views/VIEW_CATALOGUE.csv", [], ["schema_name", "object_name", "definition_sha256", "definition_sanitized"])
            write_csv(second, "08_Views/VIEW_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "v", "definition_sha256": "x", "definition_sanitized": "SELECT 1"}])

            result = compare_run_paths([load_run(first), load_run(second)])
            view = result["categories"]["views"]
            self.assertEqual(view["availability_evidence"]["A"]["state"], "UNKNOWN_LEGACY")
            self.assertEqual(view["availability_evidence"]["B"]["state"], "AVAILABLE_PARTIAL")
            self.assertEqual(view["availability"], {"A": True, "B": True})
            self.assertEqual(view["rows"][0]["status"], "PRESENT_ONLY_ON_B_OBSERVED")
            self.assertFalse(view["rows"][0]["pair_availability"]["A_TO_B"]["comparable"])

    def test_persisted_complete_empty_category_supports_genuine_added(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School")
            second = write_run(base, "2", "School")
            write_csv(first, "04_Tables/TABLE_CATALOGUE.csv", [], ["schema_name", "object_name", "temporal_type_desc", "is_memory_optimized", "inferred_category"])
            write_csv(second, "04_Tables/TABLE_CATALOGUE.csv", [{"schema_name": "dbo", "object_name": "T", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "CORE"}])
            complete_empty = {"state": "AVAILABLE_COMPLETE", "reason": "metadata stage passed", "provenance": "test", "artifact_present": True, "absence_supported": True, "observed_supported": True, "visibility_scope": "scope:test"}
            complete_rows = {**complete_empty, "reason": "metadata stage passed with one row"}
            for root, entry in ((first, complete_empty), (second, complete_rows)):
                (root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").write_text(json.dumps({"schema_version": SCHEMA_VERSION, "categories": {"tables": entry}}), encoding="utf-8")

            result = compare_run_paths([load_run(first), load_run(second)])
            self.assertEqual(result["categories"]["tables"]["rows"][0]["status"], "ADDED")

    def test_three_run_uncertainty_does_not_emit_false_timeline_events_or_deltas(self) -> None:
        rows = compare_rows(
            {
                "A": [{"name": "T", "count": "10"}],
                "B": [],
                "C": [{"name": "T", "count": "15"}],
            },
            ("name",), ("count",), ("count",),
            availability={
                "A": {"state": "AVAILABLE_COMPLETE", "artifact_present": True, "absence_supported": True, "observed_supported": True},
                "B": {"state": "SKIPPED_BY_MODE", "artifact_present": True, "absence_supported": False, "observed_supported": False},
                "C": {"state": "AVAILABLE_COMPLETE", "artifact_present": True, "absence_supported": True, "observed_supported": True},
            },
        )
        row = rows[0]
        self.assertEqual(row["intervals"]["A_TO_B"], "PRESENT_ONLY_ON_A_OBSERVED")
        self.assertEqual(row["intervals"]["B_TO_C"], "PRESENT_ONLY_ON_B_OBSERVED")
        self.assertEqual(row["intervals"]["A_TO_C"], "CHANGED")
        self.assertEqual(row["status"], "NOT_COMPARABLE")
        self.assertEqual(row["timeline_events"], [])
        self.assertIsNone(row["numeric_deltas"]["count"]["B_MINUS_A"])
        self.assertEqual(row["numeric_deltas"]["count"]["C_MINUS_A"], 5.0)

    def test_availability_document_distinguishes_complete_skipped_failed_and_unsupported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_csv(root, "03_Schemas/SCHEMA_CATALOGUE.csv", [], ["schema_name", "owner_name"])
            complete = build_availability_document(root, [{"stage": "metadata", "status": "PASS"}], run_status="COMPLETED", visibility_scope="scope:test")
            self.assertEqual(complete["schema_version"], SCHEMA_VERSION)
            self.assertEqual(complete["categories"]["schemas"]["state"], "AVAILABLE_COMPLETE")
            self.assertTrue(complete["categories"]["schemas"]["absence_supported"])

            skipped = build_availability_document(root, [{"stage": "programmable_objects", "status": "SKIPPED_BY_MODE", "reason": "metadata mode"}], run_status="COMPLETED")
            self.assertEqual(skipped["categories"]["views"]["state"], "SKIPPED_BY_MODE")
            failed = build_availability_document(root, [{"stage": "metadata", "status": "FAILED"}], run_status="FAILED")
            self.assertEqual(failed["categories"]["schemas"]["state"], "FAILED")

            write_csv(root, "02_Server_Database/MSSQL_FEATURE_SUPPORT_OVERVIEW.csv", [{"query_name": "security_principals", "feature_family": "security_principals", "status": "UNSUPPORTED", "row_count": "0", "evidence": "engine does not expose feature"}])
            unsupported = build_availability_document(root, [{"stage": "metadata", "status": "PASS"}], run_status="COMPLETED")
            self.assertEqual(unsupported["categories"]["security_principals"]["state"], "UNSUPPORTED")
            disabled = build_availability_document(root, [{"stage": "programmable_objects", "status": "PASS"}], run_status="COMPLETED", disabled_categories=("sql_agent_jobs",))
            self.assertEqual(disabled["categories"]["sql_agent_jobs"]["state"], "SKIPPED_BY_MODE")

    def test_persisted_complete_contract_is_rejected_when_artifact_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = write_run(Path(directory), "1", "School")
            entry = {"state": "AVAILABLE_COMPLETE", "reason": "claimed complete", "provenance": "test", "artifact_present": True, "absence_supported": True, "observed_supported": True, "visibility_scope": "scope:test"}
            (root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json").write_text(json.dumps({"schema_version": SCHEMA_VERSION, "categories": {"tables": entry}}), encoding="utf-8")
            decision = load_run(root).evidence_availability("tables")
            self.assertEqual(decision.state, "FAILED")
            self.assertEqual(decision.provenance, "contract-integrity-check")

    def test_changed_visibility_scope_suppresses_absence_and_field_claims(self) -> None:
        complete = {"state": "AVAILABLE_COMPLETE", "artifact_present": True, "absence_supported": True, "observed_supported": True}
        rows = compare_rows(
            {"A": [{"name": "T", "value": "old"}], "B": [{"name": "T", "value": "new"}, {"name": "OnlyB", "value": "x"}]},
            ("name",), ("value",),
            availability={
                "A": {**complete, "visibility_scope": "principal:a"},
                "B": {**complete, "visibility_scope": "principal:b"},
            },
        )
        self.assertEqual({row["status"] for row in rows}, {"CHANGED", "PRESENT_ONLY_ON_B_OBSERVED"})

    def test_legacy_lexical_extrema_are_not_compared_with_native_v1(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            legacy = write_run(base, "1", "School", "safe-profile")
            native = write_run(base, "2", "School", "safe-profile")
            common = {
                "schema_name": "dbo", "object_name": "Numbers", "column_name": "Value",
                "null_percent": "0", "distinct_count": "3", "profile_status": "PROFILED",
            }
            write_csv(legacy, "13_Data_Profiling/COLUMN_PROFILE.csv", [{**common, "minimum_value": "10", "maximum_value": "2"}])
            write_csv(native, "13_Data_Profiling/COLUMN_PROFILE.csv", [{**common, "minimum_value": "2", "maximum_value": "100", "extrema_semantics_version": "native-sql-v1"}])

            result = compare_run_paths([load_run(legacy), load_run(native)])
            row = result["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["status"], "NOT_COMPARABLE")
            self.assertEqual(row["runs"]["A"]["minimum_value"], "[NOT_COMPARABLE_LEGACY_EXTREMA]")
            self.assertEqual(row["runs"]["B"]["maximum_value"], "[NOT_COMPARABLE_LEGACY_EXTREMA]")
            self.assertIn("legacy lexical/unknown", " ".join(result["warnings"]))

    def test_native_v1_extrema_changes_remain_comparable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_run(base, "1", "School", "safe-profile")
            second = write_run(base, "2", "School", "safe-profile")
            common = {
                "schema_name": "dbo", "object_name": "Numbers", "column_name": "Value",
                "null_percent": "0", "distinct_count": "3", "profile_status": "PROFILED",
                "extrema_semantics_version": "native-sql-v1",
            }
            write_profile_contract(first, [{**common, "minimum_value": "2", "maximum_value": "100"}])
            write_profile_contract(second, [{**common, "minimum_value": "-2", "maximum_value": "100"}])
            row = compare_run_paths([load_run(first), load_run(second)])["categories"]["column_profiles"]["rows"][0]
            self.assertEqual(row["status"], "CHANGED")
            self.assertEqual(row["runs"]["A"]["minimum_value"], "2")
            self.assertEqual(row["runs"]["B"]["minimum_value"], "-2")


if __name__ == "__main__":
    unittest.main()
