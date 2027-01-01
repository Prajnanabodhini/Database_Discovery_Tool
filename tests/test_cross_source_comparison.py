import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from coverage_test_support import produced_run

from mssql_database_documenter.comparison import compare_rows, compare_run_paths, export_comparison, load_run
from mssql_database_documenter.comparison.availability import SCHEMA_VERSION
from mssql_database_documenter.comparison.engine import CATALOGUES
from mssql_database_documenter.comparison.source_identity import build_source_identity, coerce_source_identity, pair_context
from mssql_database_documenter.queries import QUERIES
from mssql_database_documenter.safety import validate_read_only_sql


COLUMN_HEADERS = (
    "schema_name", "object_name", "column_name", "data_type", "max_length",
    "precision", "scale", "is_nullable", "is_identity", "is_computed",
)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def source_identity(database: str, source_token: str, coverage_token: str = "reader") -> dict[str, object]:
    return {
        "schema_version": "comparison-source-identity-v1", "state": "KNOWN",
        "source_identity_sha256": digest(source_token),
        "instance_identity_sha256": digest(source_token.split("|", 1)[0]),
        "database_name": database, "database_collation": "Latin1_General_100_CI_AS",
        "identifier_case_mode": "CASE_INSENSITIVE", "provenance": "synthetic-test",
        "principal_evidence": {"principal_identity_sha256": digest(coverage_token)},
        "coverage_evidence": {
            "state": "CAPABILITY_OBSERVED",
            "permissions": {"view_definition": "GRANTED", "database_select": "GRANTED"},
            "fingerprint_sha256": digest(coverage_token),
        },
    }


def column(name: str = "Id", data_type: str = "int") -> dict[str, object]:
    return {
        "schema_name": "dbo", "object_name": "Student", "column_name": name,
        "data_type": data_type, "max_length": "4", "precision": "10", "scale": "0",
        "is_nullable": "0", "is_identity": "0", "is_computed": "0",
    }


def write_column_run(
    base: Path, run_id: str, database: str, source_token: str,
    rows: list[dict[str, object]], *, complete: bool = True,
    coverage_token: str = "reader", include_source_identity: bool = True,
) -> Path:
    root = base / database / f"run_{run_id}"
    metadata = root / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    identity = source_identity(database, source_token, coverage_token)
    summary = {
        "run_id": run_id, "database": database, "timestamp_utc": f"2026-01-{int(run_id):02d}T00:00:00+00:00",
        "mode": "metadata", "status": "COMPLETED", "tool_version": "0.3.0",
        "warning_error_count": 0,
    }
    if include_source_identity:
        summary["source_identity"] = identity
    (metadata / "run_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    manifest = {
        "run_id": run_id, "database": database, "timestamp_utc": summary["timestamp_utc"],
        "tool_version": "0.3.0", "configuration": {"discovery_mode": "metadata"},
        "stages": [{"prompt": "04", "stage": "metadata", "status": "PASS"}],
    }
    (metadata / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    path = root / "05_Columns" / "COLUMN_CATALOGUE.csv"
    path.parent.mkdir(parents=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMN_HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    coverage = identity["coverage_evidence"]
    availability = {
        "state": "AVAILABLE_COMPLETE" if complete else "AVAILABLE_PARTIAL",
        "reason": "Synthetic positive category coverage." if complete else "Synthetic partial category coverage.",
        "provenance": "synthetic-test", "artifact_present": True,
        "absence_supported": complete, "observed_supported": bool(rows),
        "visibility_scope": coverage["fingerprint_sha256"],
    }
    document = {
        "schema_version": SCHEMA_VERSION,
        "source_identity": identity if include_source_identity else {},
        "categories": {"columns": availability},
    }
    (metadata / "EVIDENCE_AVAILABILITY.json").write_text(json.dumps(document), encoding="utf-8")
    return root


def file_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*") if path.is_file()
    }


class CrossSourceComparisonTests(unittest.TestCase):
    def test_registered_query_builds_separated_safe_identity_without_raw_values(self) -> None:
        query = next(item for item in QUERIES if item.name == "connection_identity")
        validate_read_only_sql(query.sql)
        self.assertIn("database_source_identity_sha256", query.sql)
        self.assertIn("HAS_PERMS_BY_NAME", query.sql)
        first = build_source_identity(
            {
                "server_name": "private-host", "login_name": "private-user",
                "database_name": "School", "server_instance_identity_sha256": digest("server-a"),
                "database_source_identity_sha256": digest("server-a|School"),
                "principal_identity_sha256": digest("principal"),
                "has_view_definition": 1, "has_database_select": 1,
            },
            {"collation_name": "Latin1_General_100_CI_AS"}, database_name="School",
        )
        second = build_source_identity(
            {
                "database_name": "School", "server_instance_identity_sha256": digest("server-b"),
                "database_source_identity_sha256": digest("server-b|School"),
                "principal_identity_sha256": digest("principal"),
                "has_view_definition": 1, "has_database_select": 1,
            },
            {"collation_name": "Latin1_General_100_CS_AS"}, database_name="School",
        )
        serialized = json.dumps(first)
        self.assertNotIn("private-host", serialized)
        self.assertNotIn("private-user", serialized)
        self.assertNotEqual(first["source_identity_sha256"], second["source_identity_sha256"])
        self.assertEqual(first["identifier_case_mode"], "CASE_INSENSITIVE")
        self.assertEqual(second["identifier_case_mode"], "CASE_SENSITIVE")
        self.assertIn("not permission", first["principal_evidence"]["interpretation"])
        allowlisted = coerce_source_identity({**first, "server_name": "private-host", "login_name": "private-user"})
        self.assertNotIn("server_name", allowlisted)
        self.assertNotIn("login_name", allowlisted)
        limited = build_source_identity(
            {
                "database_name": "School", "server_instance_identity_sha256": digest("server-a"),
                "database_source_identity_sha256": digest("server-a|School"),
                "principal_identity_sha256": digest("principal"),
                "has_view_definition": 0, "has_database_select": 1,
            },
            {"collation_name": "Latin1_General_100_CI_AS"}, database_name="School",
        )
        context = pair_context(
            "A", "B", first, limited,
            left_timestamp="2026-01-01T00:00:00+00:00",
            right_timestamp="2026-01-02T00:00:00+00:00",
        )
        self.assertTrue(context["same_source"])
        self.assertFalse(context["coverage_compatible"])

    def test_cross_source_observed_fields_compare_changed_and_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "SchoolA", "server|SchoolA", [column("Same"), column("Changed", "int")])
            second = write_column_run(base, "2", "SchoolB", "server|SchoolB", [column("Same"), column("Changed", "bigint")])
            result = compare_run_paths([load_run(first), load_run(second)])
            rows = {row["identity"]["column_name"]: row for row in result["categories"]["columns"]["rows"]}
            self.assertEqual(rows["Same"]["status"], "UNCHANGED")
            self.assertEqual(rows["Changed"]["status"], "CHANGED")
            self.assertEqual(rows["Changed"]["pair_context"]["A_TO_B"]["intent"], "CROSS_SOURCE_STRUCTURAL")
            self.assertEqual(rows["Changed"]["pair_availability"]["A_TO_B"]["absence_status"], "NOT_APPLICABLE")
            self.assertIn("Cross-source", " ".join(result["warnings"]))

    def test_cross_source_presence_requires_positive_missing_side_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            complete_empty = produced_run(base, 1, "SchoolA")
            observed = produced_run(base, 2, "SchoolB", views=(("Observed", "SELECT 1"),))
            proved = compare_run_paths([load_run(complete_empty), load_run(observed)])["categories"]["views"]["rows"][0]
            self.assertEqual(proved["status"], "ONLY_IN_B")
            self.assertEqual(proved["pair_availability"]["A_TO_B"]["absence_status"], "PROVEN")

            partial_empty = produced_run(base, 3, "SchoolA", permission=(0, 1, 0))
            unknown = compare_run_paths([load_run(partial_empty), load_run(observed)])["categories"]["views"]["rows"][0]
            self.assertEqual(unknown["status"], "PRESENT_ONLY_ON_B_OBSERVED")
            self.assertEqual(unknown["pair_availability"]["A_TO_B"]["absence_status"], "UNKNOWN")

    def test_same_source_permission_change_blocks_absence_but_not_observed_fields(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "School", "server|School", [column()], coverage_token="reader-a")
            hidden = write_column_run(base, "2", "School", "server|School", [])
            hidden_summary_path = hidden / "00_Run_Metadata" / "run_summary.json"
            hidden_summary = json.loads(hidden_summary_path.read_text(encoding="utf-8"))
            hidden_summary["source_identity"]["coverage_evidence"].update({
                "state": "LIMITED",
                "permissions": {"view_definition": "DENIED", "database_select": "GRANTED"},
                "fingerprint_sha256": digest("same-reader-limited-coverage"),
            })
            hidden_summary_path.write_text(json.dumps(hidden_summary), encoding="utf-8")
            presence = compare_run_paths([load_run(first), load_run(hidden)])["categories"]["columns"]["rows"][0]
            self.assertEqual(presence["status"], "PRESENT_ONLY_ON_A_OBSERVED")
            self.assertFalse(presence["pair_context"]["A_TO_B"]["coverage_compatible"])

            observed = write_column_run(base, "3", "School", "server|School", [column(data_type="bigint")])
            observed_summary_path = observed / "00_Run_Metadata" / "run_summary.json"
            observed_summary = json.loads(observed_summary_path.read_text(encoding="utf-8"))
            observed_summary["source_identity"]["coverage_evidence"].update(hidden_summary["source_identity"]["coverage_evidence"])
            observed_summary_path.write_text(json.dumps(observed_summary), encoding="utf-8")
            changed = compare_run_paths([load_run(first), load_run(observed)])["categories"]["columns"]["rows"][0]
            self.assertEqual(changed["status"], "CHANGED")

    def test_same_database_name_different_server_is_not_history_and_mixed_three_run_has_no_timeline(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "School", "server-a|School", [column(data_type="int")])
            second = write_column_run(base, "2", "School", "server-a|School", [column(data_type="bigint")])
            third = write_column_run(base, "3", "School", "server-b|School", [column(data_type="int")])
            result = compare_run_paths([load_run(first), load_run(second), load_run(third)])
            row = result["categories"]["columns"]["rows"][0]
            self.assertEqual(row["status"], "PAIR_SPECIFIC")
            self.assertEqual(row["intervals"], {"A_TO_B": "CHANGED", "B_TO_C": "CHANGED", "A_TO_C": "UNCHANGED"})
            self.assertEqual(row["timeline_events"], [])
            self.assertEqual(result["pair_contexts"]["A_TO_B"]["intent"], "SAME_SOURCE_STRUCTURAL_UNORDERED")
            self.assertEqual(result["pair_contexts"]["B_TO_C"]["intent"], "CROSS_SOURCE_STRUCTURAL")

    def test_case_collisions_are_preserved_and_unresolved(self) -> None:
        rows = compare_rows(
            {"A": [{"schema": "dbo", "name": "Student", "type": "int"}], "B": [{"schema": "dbo", "name": "student", "type": "int"}]},
            ("schema", "name"), ("type",),
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual({row["identity"]["name"] for row in rows}, {"Student", "student"})
        self.assertEqual({row["status"] for row in rows}, {"IDENTITY_MAPPING_AMBIGUOUS"})

    def test_cross_source_logical_keys_never_reuse_server_local_object_ids(self) -> None:
        self.assertEqual(CATALOGUES["external_read_safety"].keys, ("schema_name", "object_name"))
        self.assertNotIn("object_id", CATALOGUES["row_level_security_read_safety"].keys)
        self.assertEqual(CATALOGUES["database_files"].keys, ("file_name",))
        self.assertEqual(CATALOGUES["filegroups"].keys, ("filegroup_name",))
        rows = compare_rows(
            {
                "A": [{"schema_name": "dbo", "object_name": "ExternalStudent", "object_id": "3", "kind": "EXTERNAL_TABLE"}],
                "B": [{"schema_name": "dbo", "object_name": "ExternalStudent", "object_id": "900", "kind": "EXTERNAL_TABLE"}],
            },
            CATALOGUES["external_read_safety"].keys, ("kind",),
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "UNCHANGED")

    def test_legacy_identity_and_omitted_fields_remain_conservative(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "A", "server|A", [column(data_type="int")], include_source_identity=False)
            second = write_column_run(base, "2", "B", "server|B", [column(data_type="bigint")], include_source_identity=False)
            result = compare_run_paths([load_run(first), load_run(second)])
            row = result["categories"]["columns"]["rows"][0]
            self.assertEqual(row["status"], "CHANGED")
            self.assertEqual(row["pair_context"]["A_TO_B"]["intent"], "UNCERTAIN_SOURCE")

        omitted = compare_rows(
            {"A": [{"name": "p", "hash": "abc"}], "B": [{"name": "p", "hash": ""}]},
            ("name",), ("hash",), availability={"A": True, "B": True},
            unavailable_blank_fields=("hash",),
        )[0]
        self.assertEqual(omitted["status"], "NOT_COMPARABLE")
        self.assertEqual(omitted["field_comparisons"]["A_TO_B"]["hash"]["right_state"], "UNAVAILABLE")

    def test_conflicting_persisted_source_identity_downgrades_to_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "School", "server|School", [column()])
            second = write_column_run(base, "2", "School", "server|School", [column()])
            summary_path = first / "00_Run_Metadata" / "run_summary.json"
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            summary["source_identity"]["source_identity_sha256"] = digest("conflicting-source")
            summary_path.write_text(json.dumps(summary), encoding="utf-8")

            loaded = load_run(first)
            self.assertEqual(loaded.source_identity()["state"], "UNKNOWN")
            self.assertEqual(loaded.source_identity()["provenance"], "conflicting-persisted-source-identity")
            result = compare_run_paths([loaded, load_run(second)])
            self.assertEqual(result["pair_contexts"]["A_TO_B"]["intent"], "UNCERTAIN_SOURCE")

    def test_cross_source_exports_reconcile_and_leave_sources_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            first = write_column_run(base, "1", "SchoolA", "server|SchoolA", [column(data_type="int")])
            second = write_column_run(base, "2", "SchoolB", "server|SchoolB", [column(data_type="bigint")])
            before = {"A": file_hashes(first), "B": file_hashes(second)}
            result = compare_run_paths([load_run(first), load_run(second)])
            exports = export_comparison(result, base / "exports")
            self.assertEqual(set(exports), {"json", "csv", "html"})
            self.assertIn("pair_context", exports["csv"].read_text(encoding="utf-8-sig"))
            self.assertIn("Pair evidence", exports["html"].read_text(encoding="utf-8"))
            parsed = json.loads(exports["json"].read_text(encoding="utf-8"))
            self.assertEqual(parsed["schema_version"], 7)
            category = parsed["categories"]["columns"]
            self.assertEqual(category["count"], sum(category["summary"]["primary_status_counts"].values()))
            self.assertEqual(before, {"A": file_hashes(first), "B": file_hashes(second)})


if __name__ == "__main__":
    unittest.main()
