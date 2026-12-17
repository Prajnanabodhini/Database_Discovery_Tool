import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main as launcher
from mssql_database_documenter.cli import main as cli_main
from mssql_database_documenter.config import ConfigurationError, Settings
from mssql_database_documenter.connection import build_connection_string, connect
from mssql_database_documenter.fullrun import SequentialRun, run_all, run_until
from mssql_database_documenter.inventory import run_inventory
from mssql_database_documenter.web.app import create_app


class DatabaseAllowlistTests(unittest.TestCase):
    def test_single_multi_and_whitespace_selection_preserve_canonical_identity(self) -> None:
        single = Settings.from_environment(
            env={"MSSQL_SERVER": "sql01", "MSSQL_DATABASE": "  School  "},
            dotenv_path=None,
        )
        self.assertEqual(single.database_allowlist(), ("School",))
        self.assertEqual(single.with_database_override(" School ").databases, ("School",))

        multi = Settings.from_environment(
            env={"MSSQL_SERVER": "sql01", "MSSQL_DATABASES": " Main, Archive "},
            dotenv_path=None,
        )
        selected = multi.with_database_override("Archive")
        self.assertEqual(selected.databases, ("Archive",))
        self.assertEqual(selected.configured_databases, ("Main", "Archive"))
        self.assertEqual(selected.sanitized()["databases"], ["Archive"])
        self.assertEqual(selected.sanitized()["configured_databases"], ["Main", "Archive"])
        self.assertEqual(multi.with_database_override(None).selected_databases(), ("Main", "Archive"))

    def test_exact_case_policy_allows_distinct_configured_identities_but_rejects_ambiguous_input(self) -> None:
        settings = Settings.from_environment(
            env={"MSSQL_DATABASES": "School,school"}, dotenv_path=None,
        )
        self.assertEqual(settings.with_database_override("School").databases, ("School",))
        self.assertEqual(settings.with_database_override("school").databases, ("school",))
        with self.assertRaisesRegex(ConfigurationError, "case-ambiguous"):
            settings.with_database_override("SCHOOL")
        with self.assertRaisesRegex(ConfigurationError, "exact configured identity"):
            Settings(databases=("School",)).with_database_override("school")

    def test_empty_duplicate_unknown_and_malformed_configuration_or_selection_is_rejected(self) -> None:
        for env in (
            {"MSSQL_DATABASES": "One,,Two"},
            {"MSSQL_DATABASES": "One,One"},
        ):
            with self.subTest(env=env), self.assertRaises(ConfigurationError):
                Settings.from_environment(env=env, dotenv_path=None)
        settings = Settings(databases=("School",))
        for selection in ("", "   ", "Unknown", "Bad\nName", "X" * 129, 123):
            with self.subTest(selection=selection), self.assertRaises(ConfigurationError):
                settings.with_database_override(selection)

    def test_connection_boundary_rejects_before_driver_connection(self) -> None:
        driver = MagicMock()
        settings = Settings(server="sql01", databases=("School",))
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ConfigurationError):
                with connect(settings, "Other"):
                    self.fail("unconfigured connection opened")
        driver.connect.assert_not_called()
        with self.assertRaises(ConfigurationError):
            build_connection_string(settings, "Other")
        narrowed = Settings(
            server="sql01", databases=("Archive",),
            configured_databases=("School", "Archive"),
        )
        with self.assertRaisesRegex(ConfigurationError, "selected operation scope"):
            build_connection_string(narrowed, "School")

    def test_direct_run_inventory_and_fullrun_helpers_reject_before_output_reservation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            settings = Settings(
                server="sql01", databases=("Other",),
                configured_databases=("School",), output_root=output,
            )
            with patch("mssql_database_documenter.fullrun._new_run_directory") as full_reserve:
                with self.assertRaises(ConfigurationError):
                    SequentialRun(settings, "Other")
                full_reserve.assert_not_called()
            with patch("mssql_database_documenter.inventory._new_run_directory") as inventory_reserve:
                with self.assertRaises(ConfigurationError):
                    run_inventory(settings, "Other")
                inventory_reserve.assert_not_called()
            with patch("mssql_database_documenter.fullrun.SequentialRun") as sequential:
                with self.assertRaises(ConfigurationError):
                    run_all(settings)
                with self.assertRaises(ConfigurationError):
                    run_until(settings, "04")
                sequential.assert_not_called()
            self.assertFalse(output.exists())

    def test_cli_rejects_unknown_and_empty_explicit_target_without_connection_or_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            output = base / "output"
            env_file = base / ".env"
            env_file.write_text(
                f"MSSQL_SERVER=sql01\nMSSQL_DATABASE=School\nOUTPUT_ROOT={output}\n",
                encoding="utf-8",
            )
            for target in ("Unknown", ""):
                for command in ("inventory", "dry-run"):
                    with self.subTest(target=target, command=command), patch("mssql_database_documenter.connection.connect") as connection, patch("sys.stderr", new_callable=io.StringIO) as error:
                        result = cli_main(["--env-file", str(env_file), "--database", target, command])
                        self.assertEqual(result, 2)
                        self.assertIn("ERROR:", error.getvalue())
                        self.assertNotIn("sql01", error.getvalue())
                        connection.assert_not_called()
                        self.assertFalse(output.exists())

    def test_top_level_wrapper_forwards_explicit_empty_target_for_rejection(self) -> None:
        with patch("mssql_database_documenter.cli.main", return_value=2) as package_cli:
            self.assertEqual(launcher.main(["cli", "--mode", "metadata", "--database", ""]), 2)
        self.assertIn("--database", package_cli.call_args.args[0])
        self.assertEqual(package_cli.call_args.args[0][package_cli.call_args.args[0].index("--database") + 1], "")

    def test_web_rejects_invalid_selection_before_job_submission(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            settings = Settings(server="sql01", databases=("School",), output_root=output, web_auto_open_browser=False)
            app = create_app(settings=settings, testing=True)
            client = app.test_client()
            client.get("/")
            with client.session_transaction() as session:
                token = session["csrf_token"]
            headers = {"X-CSRF-Token": token}
            with patch("mssql_database_documenter.connection.connect") as connection:
                for action in ("test-connection", "dry-run"):
                    for payload in ({"database": "Unknown"}, {"database": ""}, {"database": "school"}, {"database": 123}):
                        with self.subTest(action=action, payload=payload):
                            response = client.post(f"/api/jobs/{action}", json=payload, headers=headers)
                            self.assertEqual(response.status_code, 400)
                connection.assert_not_called()
            self.assertIsNone(app.extensions["documenter_jobs"].current())
            self.assertFalse(output.exists())

    def test_offline_dry_run_remains_available_without_live_configuration(self) -> None:
        output = io.StringIO()
        with patch("sys.stdout", output):
            self.assertEqual(cli_main(["--env-file", "missing.env", "dry-run"]), 0)
        self.assertIn('"connection_attempted": false', output.getvalue())


if __name__ == "__main__":
    unittest.main()
