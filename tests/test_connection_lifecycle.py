import io
import json
from contextlib import redirect_stderr
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from mssql_database_documenter.cli import main as cli_main
from mssql_database_documenter.config import Settings
from mssql_database_documenter.connection import ConnectionCleanupError, ConnectionTransportError, connect
from mssql_database_documenter.fullrun import DiscoveryCancelled, SequentialRun
from mssql_database_documenter.inventory import run_inventory
from mssql_database_documenter.redaction import redact_text


class FaultConnection:
    def __init__(
        self, *, timeout_error=None, rollback_error=None, close_error=None, database="School",
    ) -> None:
        self.events = []
        self.database = database
        self.timeout_error = timeout_error
        self.rollback_error = rollback_error
        self.close_error = close_error
        self.commit_calls = 0
        self._timeout = None

    @property
    def timeout(self):
        return self._timeout

    @timeout.setter
    def timeout(self, value):
        self.events.append(("timeout", value))
        if self.timeout_error:
            raise self.timeout_error
        self._timeout = value

    def rollback(self):
        self.events.append(("rollback",))
        if self.rollback_error:
            raise self.rollback_error

    def close(self):
        self.events.append(("close",))
        if self.close_error:
            raise self.close_error

    def commit(self):
        self.commit_calls += 1
        raise AssertionError("commit must never be called")

    def cursor(self):
        cursor = MagicMock()
        cursor.description = [("database_name",)]
        cursor.fetchall.return_value = [(self.database,)]
        cursor.fetchone.return_value = (self.database,)
        return cursor


class ConnectionLifecycleTests(unittest.TestCase):
    def settings(self, **overrides):
        values = {"server": "sql01", "databases": ("School",)}
        values.update(overrides)
        return Settings(**values)

    def driver(self, connection):
        driver = MagicMock()
        driver.connect.return_value = connection
        return driver

    def test_rollback_failure_still_attempts_close_exactly_once(self) -> None:
        settings = self.settings()
        connection = MagicMock()
        connection.rollback.side_effect = RuntimeError("synthetic rollback failure")
        driver = MagicMock()
        driver.connect.return_value = connection

        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(RuntimeError):
                with connect(settings, "School"):
                    pass

        connection.rollback.assert_called_once_with()
        connection.close.assert_called_once_with()
        driver.connect.assert_called_once()

    def test_acquisition_failure_performs_no_cleanup_and_no_retry(self) -> None:
        connection = FaultConnection()
        driver = self.driver(connection)
        acquisition_error = OSError("synthetic acquisition failure")
        driver.connect.side_effect = acquisition_error

        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ConnectionTransportError) as raised:
                with connect(self.settings(), "School"):
                    self.fail("body must not be entered")

        self.assertEqual(raised.exception.code, "MSSQL_CONNECTION_FAILED")
        self.assertNotIn(str(acquisition_error), str(raised.exception))
        self.assertIsNone(raised.exception.__context__)
        self.assertEqual(connection.events, [])
        driver.connect.assert_called_once()

    def test_timeout_setup_failure_is_primary_and_connection_is_cleaned(self) -> None:
        timeout_error = ValueError("synthetic timeout assignment failure")
        connection = FaultConnection(timeout_error=timeout_error)
        driver = self.driver(connection)

        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ValueError) as raised:
                with connect(self.settings(), "School"):
                    self.fail("body must not be entered")

        self.assertIs(raised.exception, timeout_error)
        self.assertEqual(
            connection.events,
            [("timeout", 60), ("rollback",), ("close",)],
        )

    def test_timeout_setup_primary_survives_both_cleanup_failures(self) -> None:
        timeout_error = ValueError("synthetic timeout assignment failure")
        connection = FaultConnection(
            timeout_error=timeout_error,
            rollback_error=RuntimeError("synthetic rollback failure"),
            close_error=RuntimeError("synthetic close failure"),
        )
        driver = self.driver(connection)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ValueError) as raised:
                with connect(self.settings(), "School"):
                    pass

        self.assertIs(raised.exception, timeout_error)
        self.assertEqual(len(getattr(timeout_error, "cleanup_diagnostics")), 2)
        self.assertEqual(connection.events[-2:], [("rollback",), ("close",)])

    def test_normal_exit_rolls_back_then_closes_without_commit(self) -> None:
        connection = FaultConnection()
        driver = self.driver(connection)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with connect(self.settings(), "School") as acquired:
                self.assertIs(acquired, connection)
                connection.events.append(("body",))

        self.assertEqual(
            connection.events,
            [("timeout", 60), ("body",), ("rollback",), ("close",)],
        )
        self.assertEqual(connection.commit_calls, 0)

    def test_body_exception_is_preserved_after_cleanup(self) -> None:
        connection = FaultConnection()
        driver = self.driver(connection)
        primary = LookupError("synthetic query failure")
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(LookupError) as raised:
                with connect(self.settings(), "School"):
                    raise primary

        self.assertIs(raised.exception, primary)
        self.assertEqual(connection.events[-2:], [("rollback",), ("close",)])

    def test_keyboard_interrupt_is_not_swallowed_and_cleanup_runs(self) -> None:
        connection = FaultConnection()
        driver = self.driver(connection)
        interrupt = KeyboardInterrupt("synthetic cancellation")
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(KeyboardInterrupt) as raised:
                with connect(self.settings(), "School"):
                    raise interrupt

        self.assertIs(raised.exception, interrupt)
        self.assertEqual(connection.events[-2:], [("rollback",), ("close",)])

    def test_cleanup_interrupt_is_preserved_after_both_attempts(self) -> None:
        interrupt = KeyboardInterrupt("synthetic cleanup interrupt")
        connection = FaultConnection(
            rollback_error=RuntimeError("synthetic rollback failure"),
            close_error=interrupt,
        )
        driver = self.driver(connection)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(KeyboardInterrupt) as raised:
                with connect(self.settings(), "School"):
                    pass

        self.assertIs(raised.exception, interrupt)
        self.assertEqual(connection.events[-2:], [("rollback",), ("close",)])
        self.assertIn("rollback failed", redact_text(interrupt))

    def test_close_only_failure_surfaces_cleanup_error(self) -> None:
        connection = FaultConnection(close_error=RuntimeError("synthetic close failure"))
        driver = self.driver(connection)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ConnectionCleanupError) as raised:
                with connect(self.settings(), "School"):
                    pass

        self.assertIn("close failed", str(raised.exception))
        self.assertEqual(connection.events[-2:], [("rollback",), ("close",)])

    def test_both_cleanup_failures_are_retained_and_sanitized(self) -> None:
        settings = self.settings(
            server="private-sql", trusted_connection=False,
            username="private-reader", password="top-secret",
        )
        raw = "PWD=top-secret private-sql private-reader"
        connection = FaultConnection(
            rollback_error=RuntimeError("rollback " + raw),
            close_error=RuntimeError("close " + raw),
        )
        driver = self.driver(connection)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ConnectionCleanupError) as raised:
                with connect(settings, "School"):
                    pass

        message = str(raised.exception)
        self.assertIn("rollback failed", message)
        self.assertIn("close failed", message)
        for secret in ("top-secret", "private-sql", "private-reader"):
            self.assertNotIn(secret, message)
        self.assertEqual(connection.events.count(("close",)), 1)

    def test_primary_error_wins_and_receives_sanitized_cleanup_notes(self) -> None:
        settings = self.settings(
            server="private-sql", trusted_connection=False,
            username="private-reader", password="top-secret",
        )
        cleanup_message = "PWD=top-secret private-sql private-reader"
        connection = FaultConnection(
            rollback_error=RuntimeError(cleanup_message),
            close_error=RuntimeError(cleanup_message),
        )
        driver = self.driver(connection)
        primary = ValueError("primary query failure")
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with self.assertRaises(ValueError) as raised:
                with connect(settings, "School"):
                    raise primary

        self.assertIs(raised.exception, primary)
        diagnostics = getattr(primary, "cleanup_diagnostics")
        self.assertEqual(len(diagnostics), 2)
        rendered = redact_text(
            primary,
            sensitive_values=(settings.server, settings.username, settings.password),
        )
        self.assertIn("primary query failure", rendered)
        self.assertIn("rollback failed", rendered)
        self.assertIn("close failed", rendered)
        for secret in ("top-secret", "private-sql", "private-reader"):
            self.assertNotIn(secret, rendered)

    def test_driver_contract_remains_read_only_single_connection(self) -> None:
        connection = FaultConnection()
        driver = self.driver(connection)
        settings = self.settings(query_timeout_seconds=17)
        with patch.dict(sys.modules, {"pyodbc": driver}):
            with connect(settings, "School"):
                pass

        driver.connect.assert_called_once()
        args, kwargs = driver.connect.call_args
        self.assertIn("ApplicationIntent=ReadOnly", args[0])
        self.assertIn("Trusted_Connection=yes", args[0])
        self.assertEqual(kwargs, {"timeout": 17, "autocommit": False})
        self.assertEqual(connection.events[0], ("timeout", 17))
        self.assertEqual(connection.commit_calls, 0)

    def test_fullrun_cleanup_failure_is_manifested_as_partial_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            settings = self.settings(
                trusted_connection=False, username="private-reader", password="top-secret",
                output_root=Path(directory) / "output",
            )
            connection = FaultConnection(
                rollback_error=RuntimeError("PWD=top-secret private-reader sql01"),
            )
            driver = self.driver(connection)
            run = SequentialRun(settings, "School", stop_after="03")
            run.prompt02_safety = MagicMock()
            run.prompt03_connection = MagicMock()

            with patch.dict(sys.modules, {"pyodbc": driver}):
                with self.assertRaises(ConnectionCleanupError):
                    run.run()

            summary = json.loads(
                run.artifact("run_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(summary["terminal_state"], "PARTIAL_FAILURE")
            self.assertEqual(summary["stop_reason"], "CONNECTION_CLEANUP_FAILURE")
            evidence = run.artifact("DISCOVERY_ERRORS.csv").read_text(encoding="utf-8-sig")
            self.assertIn("connection_cleanup", evidence)
            self.assertNotIn("top-secret", evidence)
            self.assertNotIn("private-reader", evidence)
            self.assertEqual(connection.events.count(("close",)), 1)

    def test_fullrun_cancellation_is_preserved_with_cleanup_diagnostic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            settings = self.settings(
                trusted_connection=False, username="private-reader", password="top-secret",
                output_root=Path(directory) / "output",
            )
            connection = FaultConnection(
                rollback_error=RuntimeError("PWD=top-secret private-reader sql01"),
            )
            driver = self.driver(connection)
            decisions = iter((False, False, True))
            run = SequentialRun(
                settings, "School", cancel_requested=lambda: next(decisions),
            )
            run.prompt02_safety = MagicMock()
            run.prompt03_connection = MagicMock()
            run.prompt04_metadata = MagicMock()

            with patch.dict(sys.modules, {"pyodbc": driver}):
                with self.assertRaises(DiscoveryCancelled) as raised:
                    run.run()

            self.assertIn("cleanup failure", redact_text(raised.exception).casefold())
            summary = json.loads(
                run.artifact("run_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(summary["terminal_state"], "CANCELLED")
            self.assertEqual(
                summary["stop_reason"], "OPERATOR_CANCELLATION_WITH_CLEANUP_FAILURE",
            )
            evidence = run.artifact("DISCOVERY_ERRORS.csv").read_text(encoding="utf-8-sig")
            self.assertIn("connection_cleanup", evidence)
            self.assertNotIn("top-secret", evidence)
            self.assertEqual(connection.events.count(("close",)), 1)

    def test_inventory_cleanup_failure_repairs_manifest_without_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            settings = self.settings(
                trusted_connection=False, username="private-reader", password="top-secret",
                output_root=Path(directory) / "output",
            )
            connection = FaultConnection(
                rollback_error=RuntimeError("PWD=top-secret private-reader sql01"),
            )
            driver = self.driver(connection)
            with (
                patch.dict(sys.modules, {"pyodbc": driver}),
                patch("mssql_database_documenter.inventory.METADATA_QUERIES", ()),
                patch("mssql_database_documenter.inventory.SECURITY_METADATA_QUERIES", ()),
            ):
                with self.assertRaises(RuntimeError):
                    run_inventory(settings, "School")

            run_root = next((Path(directory) / "output" / "School").glob("run_*"))
            summary = json.loads(
                (run_root / "00_Run_Metadata" / "run_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(summary["terminal_state"], "PARTIAL_FAILURE")
            errors = (run_root / "00_Run_Metadata" / "DISCOVERY_ERRORS.csv").read_text(encoding="utf-8-sig")
            self.assertIn("connection cleanup failed", errors.casefold())
            self.assertNotIn("top-secret", errors)
            self.assertNotIn("private-reader", errors)
            self.assertEqual(connection.events.count(("close",)), 1)

    def test_cli_connection_check_returns_failure_with_sanitized_cleanup_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text(
                "MSSQL_SERVER=private-sql\nMSSQL_DATABASE=School\n"
                "MSSQL_TRUSTED_CONNECTION=false\nMSSQL_USERNAME=private-reader\n"
                "MSSQL_PASSWORD=top-secret\n",
                encoding="utf-8",
            )
            connection = FaultConnection(
                close_error=RuntimeError("PWD=top-secret private-reader private-sql"),
            )
            driver = self.driver(connection)
            stderr = io.StringIO()
            with patch.dict(sys.modules, {"pyodbc": driver}), redirect_stderr(stderr):
                result = cli_main(["--env-file", str(env_file), "test-connection"])

            self.assertEqual(result, 2)
            self.assertIn("connection cleanup failed", stderr.getvalue().casefold())
            for secret in ("top-secret", "private-reader", "private-sql"):
                self.assertNotIn(secret, stderr.getvalue())
            self.assertEqual(connection.events.count(("close",)), 1)


if __name__ == "__main__":
    unittest.main()
