import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from unittest.mock import MagicMock

import main as launcher
from mssql_database_documenter.config import ConfigurationError, Settings
from mssql_database_documenter.lineage.static_sql import static_definition
from mssql_database_documenter.web.comparison_cache import comparison_footprint
from web_test_support import active_operator, csrf_headers, csrf_value, make_operator_app, signed_in_client


def write_run(output: Path, run_id: str, database: str = "School", mode: str = "metadata", *, timeline_category: str | None = None, tool_version: str = "0.3.0") -> Path:
    root = output / database / f"run_{run_id}"
    metadata = root / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    digest = lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
    source_identity = {
        "schema_version": "comparison-source-identity-v1", "state": "KNOWN",
        "source_identity_sha256": digest(f"synthetic-instance|{database}"),
        "instance_identity_sha256": digest("synthetic-instance"),
        "database_name": database, "database_collation": "Latin1_General_100_CI_AS",
        "identifier_case_mode": "CASE_INSENSITIVE", "provenance": "synthetic-test",
        "principal_evidence": {"principal_identity_sha256": digest("synthetic-reader")},
        "coverage_evidence": {"state": "CAPABILITY_OBSERVED", "permissions": {"view_definition": "GRANTED", "database_select": "GRANTED"}, "fingerprint_sha256": digest("synthetic-reader")},
    }
    summary = {"run_id": run_id, "database": database, "server_alias": "[SANITIZED]", "timestamp_utc": f"2026-01-{int(run_id):02d}T00:00:00Z", "mode": mode, "status": "COMPLETED", "tool_version": tool_version, "sql_server_version": "16", "sample_rows": 0, "exact_row_counts": False, "completed_stage_count": 20, "warning_error_count": 0, "source_identity": source_identity}
    lifecycle = {
        "schema_version": "run-lifecycle-v1", "run_kind": "full-discovery",
        "intended_operation": "full-discovery", "terminal_state": "COMPLETE",
        "legacy_status": "COMPLETED", "operation_status": "SUCCESS",
        "discovery_completeness": "COMPLETE", "completion_coverage": "20/20",
        "failed_stage_ids": [], "completed_stage_count": 20,
        "accounted_stage_count": 20, "expected_stage_count": 20,
    }
    (metadata / "manifest.json").write_text(json.dumps({"run_id": run_id, "database": database, "configuration": {"discovery_mode": mode}, "stages": [], "lifecycle": lifecycle}), encoding="utf-8")
    (metadata / "run_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    table_path = root / "04_Tables" / "TABLE_CATALOGUE.csv"
    table_path.parent.mkdir()
    with table_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("schema_name", "object_name", "temporal_type_desc", "is_memory_optimized", "inferred_category"))
        writer.writeheader()
        writer.writerow({"schema_name": "dbo", "object_name": "T" + run_id, "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": "UNKNOWN"})
        if timeline_category is not None:
            writer.writerow({"schema_name": "dbo", "object_name": "Timeline", "temporal_type_desc": "NON_TEMPORAL_TABLE", "is_memory_optimized": "0", "inferred_category": timeline_category})
    report = root / "01_Executive_Summary" / "MSSQL_EXECUTIVE_SUMMARY.md"
    report.parent.mkdir()
    report.write_text("# Full evidence\n\nEvery line remains available.\n", encoding="utf-8")
    checklist = root / "99_Git_Handoff" / "SAFE_TO_COMMIT_CHECKLIST.md"
    checklist.parent.mkdir()
    checklist.write_text("# Checklist\n\n- PASS\n", encoding="utf-8")
    sql = root / "09_Stored_Procedures" / "definition.sql"
    sql.parent.mkdir()
    sql.write_text("\n".join(f"SELECT {index};" for index in range(120)), encoding="utf-8")
    catalogue = root / "09_Stored_Procedures" / "STORED_PROCEDURE_CATALOGUE.csv"
    procedure = {
        "schema_name": "dbo", "object_name": "DefinitionProbe",
        **static_definition({"definition": f"SELECT N'run-{run_id}'"}),
    }
    with catalogue.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(procedure))
        writer.writeheader()
        writer.writerow(procedure)
    manifest_path = metadata / "manifest.json"
    checksum_path = metadata / "checksums.sha256"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"] = sorted({
        path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
    } | {checksum_path.relative_to(root).as_posix()})
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    checksum_path.write_text(
        "\n".join(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root).as_posix()}"
            for path in sorted(path for path in root.rglob("*") if path.is_file() and path != checksum_path)
        ) + "\n",
        encoding="utf-8",
    )
    return root


class WebAppTests(unittest.TestCase):
    def make_app(self, base: Path):
        settings = Settings(server="sql01", databases=("School",), output_root=base / "output", git_export_root=base / "git_export", web_auto_open_browser=False)
        return make_operator_app(settings=settings, testing=True)

    def test_main_help_and_default_launcher_wiring(self) -> None:
        completed = subprocess.run([sys.executable, str(Path(launcher.__file__).resolve()), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0)
        self.assertIn("Read-only MSSQL documentation dashboard", completed.stdout)
        with patch("mssql_database_documenter.web.app.run_web", return_value=0) as run_web:
            self.assertEqual(launcher.main([]), 0)
            run_web.assert_called_once()

    def test_operator_guide_has_required_safe_sequence(self) -> None:
        guide = (Path(launcher.__file__).resolve().parent / "OPERATOR_RUN_GUIDE.md").read_text(encoding="utf-8")
        positions = [guide.index(label) for label in ("Dry Run", "Test Connection", "Metadata", "Metadata + Logic", "Safe Profile", "Create Git export")]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("Run A and Run B, plus optional Run C", guide)
        self.assertIn("do not expose it to a network interface", guide)
        self.assertIn("What each mode actually permits", guide)
        self.assertIn("resolved_mode_policy", guide)
        self.assertIn("Exact counts", guide)

    def test_html_feature_checklist_is_fully_approved(self) -> None:
        checklist = (Path(launcher.__file__).resolve().parent / "HTML_FEATURE_CHECKLIST.md").read_text(encoding="utf-8")
        self.assertNotIn("- [ ]", checklist)
        for heading in ("Dashboard", "File browser", "Rendering", "Execution", "Compare"):
            self.assertIn(f"## {heading}", checklist)
        self.assertIn("Overall result: **PASS**", checklist)

    def test_import_has_no_output_or_git_export_side_effects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(launcher.__file__).resolve().parent
            environment = dict(os.environ)
            environment["PYTHONPATH"] = os.pathsep.join((str(project_root), str(project_root / "src")))
            completed = subprocess.run(
                [sys.executable, "-c", "import main; import mssql_database_documenter.fullrun"],
                cwd=directory,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertFalse((Path(directory) / "output").exists())
            self.assertFalse((Path(directory) / "git_export").exists())

    def test_all_top_level_command_routes_and_windows_launchers(self) -> None:
        with patch("mssql_database_documenter.web.app.run_web", return_value=0) as run_web:
            self.assertEqual(launcher.main(["web", "--no-browser"]), 0)
            run_web.assert_called_once_with(Path(".env"), auto_open=False)
        with patch("mssql_database_documenter.cli.main", return_value=0) as cli_main:
            self.assertEqual(launcher.main(["test-connection"]), 0)
            cli_main.assert_called_once_with(["--env-file", ".env", "test-connection"])
        for mode in ("metadata", "metadata+logic", "safe-profile", "full-readonly"):
            with self.subTest(mode=mode), patch("mssql_database_documenter.cli.main", return_value=0) as cli_main:
                self.assertEqual(launcher.main(["cli", "--mode", mode]), 0)
                cli_main.assert_called_once_with(["--env-file", ".env", "--mode", mode, "all"])
        for name, command in (("run_dashboard.bat", "main.py web"), ("run_metadata.bat", "main.py cli --mode metadata")):
            source = (Path(launcher.__file__).resolve().parent / name).read_text(encoding="utf-8")
            self.assertIn('if exist ".venv\\Scripts\\python.exe"', source)
            self.assertIn('set "PYTHON_EXE=python"', source)
            self.assertIn(command, source)
            self.assertIn("exit /b %EXIT_CODE%", source)
            self.assertNotIn("password", source.casefold())

    def test_app_is_lazy_loopback_only_and_has_security_headers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            app = self.make_app(base)
            self.assertFalse((base / "output").exists())
            self.assertFalse((base / "git_export").exists())
            response = signed_in_client(app).get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"MSSQL Documenter 0.3.4 candidate", response.data)
            for label in (b"Dry Run", b"Test Connection", b"Metadata + Logic", b"Safe Profile", b"Full Read-Only", b"Regenerate Reports", b"Create Git export", b"Job ID", b"Elapsed"):
                self.assertIn(label, response.data)
            self.assertNotIn(b"Generate Reports", response.data)
            self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
            self.assertEqual(response.headers["X-Frame-Options"], "DENY")
            self.assertEqual(response.headers["Cross-Origin-Opener-Policy"], "same-origin")
            self.assertNotIn(b"https://", response.data)
            self.assertNotIn(b"http://", response.data)
            self.assertFalse((base / "output").exists())
        with self.assertRaises(ConfigurationError):
            make_operator_app(settings=Settings(web_host="0.0.0.0"), testing=True)

    def test_host_origin_routes_and_secret_sanitization(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            settings = Settings(server="private-sql", databases=("School",), trusted_connection=False, username="reader-user", password="top-secret", output_root=base / "output", git_export_root=base / "git")
            app = make_operator_app(settings=settings, testing=True)
            client = signed_in_client(app)
            dashboard = client.get("/")
            self.assertEqual(dashboard.status_code, 200)
            self.assertNotIn(b"private-sql", dashboard.data)
            self.assertNotIn(b"reader-user", dashboard.data)
            self.assertNotIn(b"top-secret", dashboard.data)
            self.assertEqual(client.get("/", headers={"Host": "attacker.example"}).status_code, 400)
            token = csrf_value(client)
            cross_origin = client.post(
                "/api/jobs/dry-run",
                json={},
                headers={"X-CSRF-Token": token, "Origin": "http://attacker.example"},
            )
            self.assertEqual(cross_origin.status_code, 403)
            for route in ("/", "/browser?root=output", "/compare", "/help"):
                with self.subTest(route=route):
                    self.assertEqual(client.get(route).status_code, 200)
            help_page = client.get("/help")
            for label in (b"v3.1.4 / package 0.3.4", b"What this project does", b"Why the steps are gradual", b"Output evidence", b"Safety model", b"Troubleshooting", b"Evidence labels"):
                self.assertIn(label, help_page.data)
            self.assertIn(b"How can I verify what a mode really did?", help_page.data)
            self.assertIn(b"Metadata modes prohibit table/view data scans", help_page.data)
            dashboard = client.get("/")
            for label in (b"Use these steps in order", b"What do these settings mean?", b"Action explanations", b"When is a run ready to export?", b"Open the full help guide"):
                self.assertIn(label, dashboard.data)
            comparison_page = client.get("/compare")
            for label in (b"Run A", b"Run B", b"Run C", b"Changed only", b"Only in source A", b"Observed only on B", b"Object type", b"Schema", b"Severity", b"Database", b"Warnings/errors only", b"Run A</th>", b"A ", b"Pair evidence", b"Field evidence", b"Diagnostic fields", b"Numeric values/deltas", b"Definition comparisons"):
                self.assertIn(label, comparison_page.data)
            self.assertIn(b'id="compare-pager"', comparison_page.data)
            self.assertIn(b'class="sidebar"', comparison_page.data)
            for route in ("/api/shell", "/api/sql", "/api/eval", "/api/python"):
                with self.subTest(route=route):
                    self.assertEqual(client.post(route, headers=csrf_headers(client)).status_code, 404)

    def test_csrf_action_allowlist_invalid_database_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            app = self.make_app(Path(directory))
            client = signed_in_client(app)
            self.assertEqual(client.post("/api/jobs/dry-run", json={}).status_code, 403)
            headers = csrf_headers(client)
            self.assertEqual(client.post("/api/jobs/arbitrary-shell", json={}, headers=headers).status_code, 400)
            self.assertEqual(client.post("/api/jobs/metadata", json={"database": "NotAllowed"}, headers=headers).status_code, 400)
            response = client.post("/api/jobs/dry-run", json={"database": "School"}, headers=headers)
            self.assertEqual(response.status_code, 202)
            job = app.extensions["documenter_jobs"].wait(response.get_json()["id"])
            self.assertEqual(job.status, "COMPLETED")
            self.assertGreater(job.result["validated_query_count"], 0)
            self.assertFalse((Path(directory) / "output").exists())

    def test_connection_cleanup_failure_marks_web_job_failed_and_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            settings = Settings(
                server="private-sql", databases=("School",),
                trusted_connection=False, username="private-reader", password="top-secret",
                output_root=base / "output", git_export_root=base / "git_export",
                web_auto_open_browser=False,
            )
            app = make_operator_app(settings=settings, testing=True)
            client = signed_in_client(app)
            headers = csrf_headers(client)
            cursor = MagicMock()
            cursor.description = [("database_name",)]
            cursor.fetchall.return_value = [("School",)]
            connection = MagicMock()
            connection.cursor.return_value = cursor
            connection.rollback.side_effect = RuntimeError(
                "PWD=top-secret private-reader private-sql"
            )
            driver = MagicMock()
            driver.connect.return_value = connection

            with patch.dict(sys.modules, {"pyodbc": driver}):
                response = client.post(
                    "/api/jobs/test-connection",
                    json={"database": "School"}, headers=headers,
                )
                self.assertEqual(response.status_code, 202)
                job = app.extensions["documenter_jobs"].wait(response.get_json()["id"])

            self.assertEqual(job.status, "FAILED")
            self.assertIn("connection cleanup failed", job.error.casefold())
            for secret in ("top-secret", "private-reader", "private-sql"):
                self.assertNotIn(secret, job.error)
            connection.rollback.assert_called_once_with()
            connection.close.assert_called_once_with()
            driver.connect.assert_called_once()
            self.assertFalse((base / "output").exists())

    def test_console_connection_check_creates_no_runtime_roots(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            env_file = base / ".env"
            output_root = base / "runtime-output"
            git_root = base / "runtime-git"
            env_file.write_text(
                f"MSSQL_SERVER=sql01\nMSSQL_DATABASE=School\nOUTPUT_ROOT={output_root}\nGIT_EXPORT_ROOT={git_root}\n",
                encoding="utf-8",
            )
            cursor = MagicMock()
            cursor.description = [("database_name",)]
            cursor.fetchall.return_value = [("School",)]
            connection = MagicMock()
            connection.cursor.return_value = cursor
            context = MagicMock()
            context.__enter__.return_value = connection
            context.__exit__.return_value = False
            with patch("mssql_database_documenter.connection.connect", return_value=context), patch("sys.stdout"):
                self.assertEqual(launcher.main(["--env-file", str(env_file), "test-connection"]), 0)
            self.assertFalse(output_root.exists())
            self.assertFalse(git_root.exists())

    def test_browser_raw_access_traversal_and_run_registry(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = write_run(base / "output", "1")
            app = self.make_app(base)
            client = signed_in_client(app)
            self.assertEqual(client.get("/browser?root=output").status_code, 200)
            browser_page = client.get("/browser?root=output&path=School/run_1")
            self.assertIn(b"Database", browser_page.data)
            self.assertIn(b"run_1", browser_page.data)
            self.assertIn(b"Git Export", browser_page.data)
            self.assertEqual(client.get("/file?root=output&path=../secret").status_code, 403)
            relative = (run / "01_Executive_Summary" / "MSSQL_EXECUTIVE_SUMMARY.md").relative_to(base / "output").as_posix()
            raw = client.get("/raw", query_string={"root": "output", "path": relative})
            self.assertEqual(raw.status_code, 200)
            self.assertIn(b"Every line remains available", raw.data)
            raw.close()
            sql_relative = (run / "09_Stored_Procedures" / "definition.sql").relative_to(base / "output").as_posix()
            sql_page = client.get("/file", query_string={"root": "output", "path": sql_relative, "per_page": 50})
            self.assertIn(b"Copy full SQL", sql_page.data)
            self.assertIn(b"Open raw", sql_page.data)
            self.assertIn(b"Download", sql_page.data)
            self.assertIn(b"Next", sql_page.data)
            runs = client.get("/api/runs").get_json()["runs"]
            self.assertEqual(runs[0]["run_id"], "1")
            detail = client.get("/run", query_string={"ref": runs[0]["ref"]})
            self.assertIn(b"Registry path", detail.data)
            self.assertIn(b"Errors", detail.data)
            self.assertIn(b"Warnings", detail.data)

    def test_historical_run_keeps_its_original_tool_version(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = write_run(base / "output", "1", tool_version="0.3.3")
            before = {path: path.read_bytes() for path in run.rglob("*") if path.is_file()}
            client = signed_in_client(self.make_app(base))
            listing = client.get("/api/runs")
            self.assertEqual(listing.status_code, 200)
            record = listing.get_json()["runs"][0]
            self.assertEqual(record["tool_version"], "0.3.3")
            detail = client.get("/run", query_string={"ref": record["ref"]})
            self.assertEqual(detail.status_code, 200)
            self.assertIn(b"<dt>Tool</dt><dd>0.3.3</dd>", detail.data)
            self.assertIn(b"MSSQL Documenter 0.3.4 candidate", detail.data)
            self.assertEqual({path: path.read_bytes() for path in run.rglob("*") if path.is_file()}, before)

    def test_two_run_compare_and_explicit_git_export_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            write_run(base / "output", "1")
            write_run(base / "output", "2")
            app = self.make_app(base)
            client = signed_in_client(app)
            headers = csrf_headers(client)
            refs = [item["ref"] for item in client.get("/api/runs").get_json()["runs"]]
            compared = client.post("/api/compare", json={"runs": refs, "export": False}, headers=headers)
            self.assertEqual(compared.status_code, 200)
            payload = compared.get_json()
            self.assertIsNone(payload["exports"])
            rows = client.get(f"/api/compare/{payload['id']}?category=tables").get_json()
            self.assertEqual(rows["total"], 2)
            self.assertFalse((base / "output" / "comparisons").exists())

            exported = client.post("/api/git-export", json={"run_ref": refs[0]}, headers=headers)
            self.assertEqual(exported.status_code, 202)
            job = app.extensions["documenter_jobs"].wait(exported.get_json()["id"])
            self.assertEqual(job.status, "COMPLETED")
            self.assertTrue((base / "git_export").is_dir())
            git_page = client.get("/browser?root=git_export")
            self.assertIn(b"PRIVACY-CONTROLLED GIT EXPORT", git_page.data)
            dashboard = client.get("/")
            self.assertIn(b"<strong>2</strong><span>recent indexed runs</span>", dashboard.data)

    def test_production_web_comparison_uses_isolated_worker_without_implicit_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            write_run(base / "output", "1")
            write_run(base / "output", "2")
            app = self.make_app(base)
            app.testing = False
            client = signed_in_client(app)
            refs = [item["ref"] for item in client.get("/api/runs").get_json()["runs"]]
            response = client.post(
                "/api/compare",
                json={"runs": refs, "export": False},
                headers=csrf_headers(client),
            )
            self.assertEqual(response.status_code, 200)
            payload = response.get_json()
            self.assertIsNone(payload["exports"])
            self.assertEqual(
                client.get(f"/api/compare/{payload['id']}?category=tables").get_json()["total"],
                2,
            )
            self.assertFalse((base / "output" / "comparisons").exists())

    def test_report_regeneration_is_run_selected_offline_and_source_preserving(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = write_run(base / "output", "1")
            before = {path.relative_to(source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in source.rglob("*") if path.is_file()}
            app = self.make_app(base)
            client = signed_in_client(app)
            headers = csrf_headers(client)
            reference = client.get("/api/runs").get_json()["runs"][0]["ref"]
            self.assertEqual(client.post("/api/jobs/reports", json={}, headers=headers).status_code, 400)
            with patch("mssql_database_documenter.web.api.connect", side_effect=AssertionError("database connection attempted")) as connect:
                response = client.post("/api/jobs/regenerate-reports", json={"run_ref": reference}, headers=headers)
                self.assertEqual(response.status_code, 202)
                job = app.extensions["documenter_jobs"].wait(response.get_json()["id"])
            connect.assert_not_called()
            self.assertEqual(job.status, "COMPLETED")
            self.assertEqual({path.relative_to(source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in source.rglob("*") if path.is_file()}, before)
            destination = Path(job.result["destination"]).resolve()
            self.assertNotIn(source.resolve(), destination.parents)
            relative = Path(job.result["html"]).resolve().relative_to((base / "output").resolve()).as_posix()
            page = client.get("/file", query_string={"root": "output", "path": relative})
            self.assertEqual(page.status_code, 200)
            self.assertIn(b"Regenerated report", page.data)

    def test_three_run_comparison_filters_raw_metadata_and_explicit_exports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            categories = {"2": "CORE", "3": "LOOKUP"}
            created = {
                run_id: write_run(base / "output", run_id, timeline_category=categories.get(run_id))
                for run_id in ("1", "2", "3")
            }
            app = self.make_app(base)
            client = signed_in_client(app)
            headers = csrf_headers(client)
            registered = client.get("/api/runs").get_json()["runs"]
            refs = [item["ref"] for item in sorted(registered, key=lambda item: item["run_id"])]
            response = client.post("/api/compare", json={"runs": refs, "export": False}, headers=headers)
            self.assertEqual(response.status_code, 200)
            payload = response.get_json()
            self.assertIn("category_metadata", payload)
            self.assertEqual(payload["source_identity_schema"], "comparison-source-identity-v1")
            self.assertEqual(payload["definition_fingerprint_schema"], "sql-definition-exact-v1")
            self.assertIn("A_TO_B", payload["pair_contexts"])
            self.assertIn("availability_evidence", payload["category_metadata"]["tables"])
            self.assertIsInstance(payload["category_metadata"]["tables"]["availability"]["A"], bool)
            self.assertIn("does not infer cause", payload["semantic_note"])
            comparison_id = payload["id"]
            self.assertEqual(payload["summary"]["scope"], "GLOBAL_ALL_CATEGORY_ROWS")
            self.assertEqual(payload["summary"]["row_count"], sum(payload["categories"].values()))
            self.assertEqual(payload["summary"]["row_count"], sum(payload["summary"]["primary_status_counts"].values()))
            dbo = client.get(f"/api/compare/{comparison_id}?category=tables&schema=dbo").get_json()
            self.assertEqual(dbo["total"], 4)
            self.assertEqual(client.get(f"/api/compare/{comparison_id}?category=tables&schema=missing").get_json()["total"], 0)
            added = client.get(f"/api/compare/{comparison_id}?category=tables&status=ADDED").get_json()
            changed = client.get(f"/api/compare/{comparison_id}?category=tables&status=CHANGED_ONLY").get_json()
            self.assertNotIn("Timeline", {row["identity"].get("object_name") for row in added["rows"]})
            self.assertIn("Timeline", {row["identity"].get("object_name") for row in changed["rows"]})
            uncertain = client.get(f"/api/compare/{comparison_id}?category=tables&status=PRESENT_ONLY_ON_B_OBSERVED").get_json()
            self.assertIn("Timeline", {row["identity"].get("object_name") for row in uncertain["rows"]})
            for filtered in (added, changed, uncertain):
                self.assertEqual(filtered["summary"]["scope"], "CATEGORY_FILTERED_ROWS")
                self.assertEqual(filtered["summary"]["row_count"], filtered["total"])
                self.assertEqual(filtered["total"], sum(filtered["summary"]["primary_status_counts"].values()))
            definition_changed = client.get(f"/api/compare/{comparison_id}?category=procedures&status=CHANGED_ONLY").get_json()
            self.assertEqual(definition_changed["total"], 1)
            self.assertEqual(definition_changed["rows"][0]["status"], "PAIR_SPECIFIC")
            self.assertEqual(
                definition_changed["rows"][0]["definition_evidence"]["A"]["scheme"],
                "sql-definition-exact-v1",
            )
            self.assertEqual(definition_changed["summary"]["row_count"], definition_changed["total"])
            self.assertEqual(client.get(f"/api/compare/{comparison_id}?category=tables&database=Other").get_json()["total"], 0)
            exported = client.post("/api/compare", json={"runs": refs, "export": True}, headers=headers).get_json()["exports"]
            self.assertEqual(set(exported), {"html", "csv", "json"})
            self.assertTrue(all(Path(path).is_file() for path in exported.values()))

    def test_partial_field_status_is_filterable_and_summary_reconciles(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            app = self.make_app(Path(directory))
            row = {
                "identity": {"schema_name": "dbo", "object_name": "T", "column_name": "C"},
                "status": "CHANGED_PARTIAL",
                "intervals": {"A_TO_B": "CHANGED_PARTIAL"},
                "timeline_events": [],
                "runs": {"A": {"null_percent": "0"}, "B": {"null_percent": "50"}},
                "field_comparisons": {
                    "A_TO_B": {
                        "null_percent": {"status": "CHANGED", "comparable": True},
                        "minimum_value": {"status": "NOT_COMPARABLE", "comparable": False},
                    }
                },
                "diagnostics": {"A": {"profile_status": "PROFILED"}, "B": {"profile_status": "ERROR_RECORDED"}},
                "diagnostic_changes": {"A_TO_B": {"profile_status": {"left": "PROFILED", "right": "ERROR_RECORDED"}}},
            }
            client = signed_in_client(app)
            cache = active_operator(client).comparisons
            result = {
                "categories": {"column_profiles": {"rows": [row], "summary": {}}},
                "summary": {},
            }
            cache.put("partial", result, comparison_footprint(result, cache.limits.cache_bytes))
            for query in ("status=CHANGED_ONLY", "issues=true"):
                payload = client.get(f"/api/compare/partial?category=column_profiles&{query}&page=1&per_page=1").get_json()
                self.assertEqual(payload["total"], 1)
                self.assertEqual(payload["rows"][0]["status"], "CHANGED_PARTIAL")
                self.assertEqual(payload["summary"]["row_count"], 1)
                self.assertEqual(sum(payload["summary"]["primary_status_counts"].values()), 1)

    def test_cross_source_presence_status_filters_and_pagination_reconcile(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            app = self.make_app(Path(directory))
            rows = [
                {
                    "identity": {"schema_name": "dbo", "object_name": "OnlyA"},
                    "status": "ONLY_IN_A", "intervals": {"A_TO_B": "ONLY_IN_A"},
                    "timeline_events": [], "runs": {"A": {"type": "U"}, "B": None},
                    "pair_context": {"A_TO_B": {"intent": "CROSS_SOURCE_STRUCTURAL"}},
                    "pair_availability": {"A_TO_B": {"status": "ONLY_IN_A", "absence_status": "PROVEN"}},
                },
                {
                    "identity": {"schema_name": "dbo", "object_name": "ObservedB"},
                    "status": "PRESENT_ONLY_ON_B_OBSERVED",
                    "intervals": {"A_TO_B": "PRESENT_ONLY_ON_B_OBSERVED"},
                    "timeline_events": [], "runs": {"A": None, "B": {"type": "U"}},
                    "pair_context": {"A_TO_B": {"intent": "UNCERTAIN_SOURCE"}},
                    "pair_availability": {"A_TO_B": {"status": "PRESENT_ONLY_ON_B_OBSERVED", "absence_status": "UNKNOWN"}},
                },
            ]
            client = signed_in_client(app)
            cache = active_operator(client).comparisons
            result = {"categories": {"tables": {"rows": rows, "summary": {}}}, "summary": {}}
            cache.put("cross", result, comparison_footprint(result, cache.limits.cache_bytes))
            for requested, expected in (("ONLY_IN_A", "OnlyA"), ("PRESENT_ONLY_ON_B_OBSERVED", "ObservedB")):
                payload = client.get(f"/api/compare/cross?category=tables&status={requested}&page=1&per_page=1").get_json()
                self.assertEqual(payload["total"], 1)
                self.assertEqual(payload["rows"][0]["identity"]["object_name"], expected)
                self.assertEqual(payload["summary"]["row_count"], 1)
                self.assertEqual(sum(payload["summary"]["primary_status_counts"].values()), 1)


if __name__ == "__main__":
    unittest.main()
