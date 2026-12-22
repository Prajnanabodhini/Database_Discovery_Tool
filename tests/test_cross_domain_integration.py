import csv
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import socket
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from mssql_database_documenter.cli import main as cli_main
from mssql_database_documenter.comparison import load_run
from mssql_database_documenter.comparison.availability import (
    COLUMN_PROFILE_REQUIRED_HEADERS,
    build_availability_document,
    coerce_availability,
)
from mssql_database_documenter.comparison.source_identity import coerce_source_identity
from mssql_database_documenter.config import Settings
from mssql_database_documenter.lineage.static_sql import (
    definition_fingerprint_evidence,
    static_definition,
)
from mssql_database_documenter.profiling.read_safety import evaluate_data_read_safety
from mssql_database_documenter.report_regeneration import regenerate_reports
from mssql_database_documenter.runtime import write_csv, write_json, write_markdown
from mssql_database_documenter.web.app import create_app


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _source_identity(database: str, token: str) -> dict[str, object]:
    return {
        "schema_version": "comparison-source-identity-v1",
        "state": "KNOWN",
        "source_identity_sha256": _digest(f"source|{token}|{database}"),
        "instance_identity_sha256": _digest(f"instance|{token}"),
        "database_name": database,
        "database_collation": "Latin1_General_100_CI_AS",
        "identifier_case_mode": "CASE_INSENSITIVE",
        "provenance": "I08-FX-02-synthetic",
        "principal_evidence": {
            "principal_identity_sha256": _digest(f"reader|{token}"),
            "interpretation": "Synthetic opaque principal evidence.",
        },
        "coverage_evidence": {
            "state": "CAPABILITY_OBSERVED",
            "permissions": {"view_definition": "GRANTED", "database_select": "GRANTED"},
            "fingerprint_sha256": _digest(f"coverage|{token}"),
            "interpretation": "Synthetic capability evidence.",
        },
    }


def _profile_row(*, data_type: str, status: str, maximum: str) -> dict[str, object]:
    row: dict[str, object] = {header: "" for header in COLUMN_PROFILE_REQUIRED_HEADERS}
    row.update({
        "server_name": "[SANITIZED]", "database_name": "School",
        "schema_name": "dbo", "object_name": "Student", "column_name": "StudentId",
        "data_type": data_type, "estimated_table_rows": "2", "total_rows": "2",
        "non_null_count": "2", "null_count": "0", "null_percent": "0",
        "distinct_count": "2", "distinct_percent": "100", "minimum_value": "1",
        "maximum_value": maximum, "profile_status": status,
        "extrema_status": "AVAILABLE" if maximum else "NOT_EVALUATED",
        "extrema_semantics": "NATIVE_SQL_ORDER",
        "extrema_semantics_version": "native-sql-v1",
        "extrema_base_type": data_type, "extrema_serialization": "EXACT_INTEGER_TEXT",
        "extrema_reason": "Synthetic bounded profile evidence.",
    })
    return row


def _write_integration_run(
    output_root: Path, *, database: str, run_id: str, token: str,
    data_type: str, definition_secret: str, incomplete_profile: bool,
) -> Path:
    root = output_root / database / f"run_{run_id}"
    identity = _source_identity(database, token)
    stages = [
        {"prompt": "04", "stage": "metadata", "status": "PASS"},
        {"prompt": "05", "stage": "programmable_objects", "status": "PASS"},
        {"prompt": "07", "stage": "column_profile", "status": "PASS"},
    ]
    lifecycle = {
        "schema_version": "run-lifecycle-v1", "run_kind": "full-discovery",
        "intended_operation": "full-discovery", "terminal_state": "COMPLETE_WITH_WARNINGS" if incomplete_profile else "COMPLETE",
        "legacy_status": "COMPLETED_WITH_WARNINGS" if incomplete_profile else "COMPLETED",
        "operation_status": "SUCCESS_WITH_WARNINGS" if incomplete_profile else "SUCCESS",
        "discovery_completeness": "COMPLETE", "completion_coverage": "20/20",
        "failed_stage_ids": [], "completed_stage_count": 20,
        "accounted_stage_count": 20, "expected_stage_count": 20,
    }
    write_json(root / "00_Run_Metadata" / "manifest.json", {
        "run_id": run_id, "database": database, "tool_version": "0.3.3",
        "configuration": {"discovery_mode": "safe-profile"},
        "stages": stages, "lifecycle": lifecycle,
    })
    write_json(root / "00_Run_Metadata" / "run_summary.json", {
        "run_id": run_id, "database": database, "timestamp_utc": f"2026-08-{int(run_id):02d}T00:00:00+00:00",
        "mode": "safe-profile", "status": lifecycle["legacy_status"],
        "source_identity": identity,
    })
    write_markdown(root / "00_Run_Metadata" / "DISCOVERY_COVERAGE.md", "# Synthetic coverage\n\nI08 integration fixture only.")
    write_markdown(root / "01_Executive_Summary" / "MSSQL_EXECUTIVE_SUMMARY.md", "# Synthetic summary\n\nNo private evidence.")
    write_csv(
        root / "05_Columns" / "COLUMN_CATALOGUE.csv",
        (
            "schema_name", "object_name", "column_name", "data_type",
            "max_length", "precision", "scale", "is_nullable",
            "is_identity", "is_computed",
        ),
        [{
            "schema_name": "dbo", "object_name": "Student", "column_name": "StudentId",
            "data_type": data_type, "max_length": "8" if data_type == "bigint" else "4",
            "precision": "19" if data_type == "bigint" else "10", "scale": "0",
            "is_nullable": "0", "is_identity": "1", "is_computed": "0",
        }],
    )
    definition = static_definition({
        "schema_name": "dbo", "object_name": "LoadStudent",
        "definition": f"CREATE PROC dbo.LoadStudent AS SELECT password='{definition_secret}'",
    })
    write_csv(
        root / "09_Stored_Procedures" / "STORED_PROCEDURE_CATALOGUE.csv",
        tuple(definition), [definition],
    )
    profile = _profile_row(
        data_type=data_type,
        status="ERROR_RECORDED" if incomplete_profile else "PROFILED",
        maximum="" if incomplete_profile else "2",
    )
    write_csv(
        root / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        COLUMN_PROFILE_REQUIRED_HEADERS, [profile],
    )
    write_csv(
        root / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
        ("schema_name", "object_name", "column_name", "value", "value_count", "total_rows"),
        [],
    )
    errors = ([{
        "stage": "column_profile", "schema_name": "dbo", "object_name": "Student",
        "query_name": "StudentId", "error_type": "PermissionError",
        "sanitized_message": "Synthetic access limitation", "impact": "profile field unavailable",
    }] if incomplete_profile else [])
    if errors:
        write_csv(root / "00_Run_Metadata" / "DISCOVERY_ERRORS.csv", tuple(errors[0]), errors)
    availability = build_availability_document(
        root, stages, run_status=str(lifecycle["legacy_status"]), errors=errors,
        visibility_scope=str(identity["coverage_evidence"]["fingerprint_sha256"]),
        mode_context={"mode": "safe-profile", "profile_row_threshold": 100000},
        source_identity=identity,
    )
    write_json(root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json", availability)
    persisted = "\n".join(
        path.read_text(encoding="utf-8-sig", errors="replace")
        for path in root.rglob("*") if path.is_file()
    )
    if definition_secret in persisted:
        raise AssertionError("Synthetic definition secret crossed the sanitized persistence boundary")
    return root


def _hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*")) if path.is_file()
    }


class CrossDomainIntegrationTests(unittest.TestCase):
    def test_i08_fx01_incomplete_read_proof_and_schema_transitions_fail_closed(self) -> None:
        incomplete = evaluate_data_read_safety(
            current_database="School", schema_name="dbo", object_name="Student",
            object_id=1, object_type="USER_TABLE",
            tables=({"schema_name": "dbo", "object_name": "Student", "object_id": 1, "object_type": "USER_TABLE"},),
            catalog_completeness={"objects": True, "dependencies": False, "synonyms": True, "external_tables": True, "security_predicates": True},
        )
        self.assertFalse(incomplete.allowed)
        self.assertEqual(incomplete.status, "SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY")
        self.assertTrue(any("INCOMPLETE" in reason for reason in incomplete.reasons))

        self.assertEqual(coerce_availability({"schema_version": "comparison-evidence-availability-v1"}).state, "UNKNOWN_LEGACY")
        self.assertEqual(coerce_source_identity(None)["state"], "UNKNOWN")
        self.assertEqual(definition_fingerprint_evidence({"definition_sha256": "a" * 64})["state"], "LEGACY_UNVERSIONED")

    def test_i08_fx02_producer_persistence_web_compare_export_and_regeneration_are_offline(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            output_root = base / "evidence"
            first = _write_integration_run(
                output_root, database="SchoolA", run_id="1", token="instance-a",
                data_type="int", definition_secret="I08_PRIVATE_A", incomplete_profile=False,
            )
            second = _write_integration_run(
                output_root, database="SchoolB", run_id="2", token="instance-b",
                data_type="bigint", definition_secret="I08_PRIVATE_B", incomplete_profile=True,
            )
            before = {first: _hashes(first), second: _hashes(second)}
            settings = Settings(
                server="blocked-sql", databases=("SchoolA", "SchoolB"),
                output_root=output_root, git_export_root=base / "publication",
                web_auto_open_browser=False,
            )
            blocked_driver = SimpleNamespace(connect=lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("driver connection attempted")))
            with (
                patch.dict(sys.modules, {"pyodbc": blocked_driver}),
                patch("mssql_database_documenter.connection.connect", side_effect=AssertionError("database connection attempted")) as connect,
                patch.object(socket.socket, "connect", side_effect=AssertionError("network socket attempted")) as network,
            ):
                app = create_app(settings=settings, testing=True)
                client = app.test_client()
                client.get("/")
                with client.session_transaction() as session:
                    token = session["csrf_token"]
                runs = client.get("/api/runs").get_json()["runs"]
                refs = [item["ref"] for item in sorted(runs, key=lambda item: item["database"]) if item["database"] in {"SchoolA", "SchoolB"}]
                response = client.post(
                    "/api/compare", json={"runs": refs, "export": True},
                    headers={"X-CSRF-Token": token},
                )
                self.assertEqual(response.status_code, 200)
                payload = response.get_json()
                self.assertEqual(payload["schema_version"], 7)
                self.assertEqual(payload["definition_fingerprint_schema"], "sql-definition-exact-v1")
                comparison_id = payload["id"]
                columns = client.get(f"/api/compare/{comparison_id}?category=columns&status=CHANGED_ONLY&page=1&per_page=1").get_json()
                self.assertEqual(columns["total"], 1)
                self.assertEqual(columns["rows"][0]["status"], "CHANGED")
                definitions = client.get(f"/api/compare/{comparison_id}?category=procedures&status=CHANGED_ONLY").get_json()
                self.assertEqual(definitions["total"], 1)
                note = definitions["rows"][0]["definition_difference_notes"]["A_TO_B"]
                self.assertEqual(note["difference_visibility"], "WITHHELD_OR_REDACTED")
                profiles = client.get(f"/api/compare/{comparison_id}?category=column_profiles&issues=true").get_json()
                self.assertGreaterEqual(profiles["total"], 1)
                self.assertTrue(all(
                    value is None
                    for row in profiles["rows"]
                    for metric in (row.get("numeric_deltas") or {}).values()
                    for key, value in metric.items() if "MINUS" in key
                ))
                self.assertEqual(columns["summary"]["row_count"], columns["total"])
                self.assertTrue(all(Path(path).is_file() for path in payload["exports"].values()))

                regenerated = regenerate_reports(load_run(first), output_root)
                regenerated_text = regenerated["markdown"].read_text(encoding="utf-8")
                self.assertIn("09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", regenerated_text)
                self.assertIn("CURRENT", regenerated_text)

                safe_file = client.get("/file", query_string={
                    "root": "output",
                    "path": (first / "00_Run_Metadata" / "manifest.json").relative_to(output_root).as_posix(),
                })
                self.assertEqual(safe_file.status_code, 200)
                unsafe_file = client.get("/file", query_string={"root": "output", "path": "../outside.txt"})
                self.assertIn(unsafe_file.status_code, {400, 403, 404})

                env_file = base / "integration.env"
                env_file.write_text(
                    f"OUTPUT_ROOT={output_root}\nGIT_EXPORT_ROOT={base / 'publication'}\nMSSQL_SERVER=blocked-sql\nMSSQL_DATABASES=SchoolA,SchoolB\n",
                    encoding="utf-8",
                )
                stdout = io.StringIO()
                with redirect_stdout(stdout):
                    self.assertEqual(cli_main(["--env-file", str(env_file), "dry-run"]), 0)
                self.assertFalse(json.loads(stdout.getvalue())["connection_attempted"])
                connect.assert_not_called()
                network.assert_not_called()

            self.assertEqual(_hashes(first), before[first])
            self.assertEqual(_hashes(second), before[second])
            emitted = "\n".join(
                path.read_text(encoding="utf-8-sig", errors="replace")
                for root in (output_root / "comparisons", output_root / "report_regenerations")
                if root.exists() for path in root.rglob("*") if path.is_file()
            )
            self.assertNotIn("I08_PRIVATE_A", emitted)
            self.assertNotIn("I08_PRIVATE_B", emitted)


if __name__ == "__main__":
    unittest.main()
