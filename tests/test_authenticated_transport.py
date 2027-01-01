"""Offline regression for the SQL Server transport boundary."""

from dataclasses import replace
import json
from pathlib import Path
import sys
import traceback
from unittest.mock import MagicMock, patch

import pytest

from mssql_database_documenter.cli import main as cli_main
from mssql_database_documenter.config import Settings, TransportConfigurationError
from mssql_database_documenter.connection import (
    ConnectionTransportError, build_connection_string, connect,
)
from mssql_database_documenter.fullrun import SequentialRun, run_all, run_until
from mssql_database_documenter.inventory import run_inventory
from test_connection_lifecycle import FaultConnection
from web_test_support import csrf_headers, make_operator_app, signed_in_client


TARGET = "SchoolFixture"
HOST = "fixture-sql.example.invalid"
LOGIN = "ReaderCanaryFixture"
PASSWORD = "SyntheticValue}with;Delimiter"
DRIVER_CANARY = "RawDiagnosticCanary"
APPROVED_MODES = ("metadata", "metadata+logic", "safe-profile", "full-readonly")


class FakeDriverError(Exception):
    pass


def _settings(tmp_path, **changes):
    base = Settings(
        server=HOST, databases=(TARGET,), output_root=tmp_path / "output",
        git_export_root=tmp_path / "handoff", sanitize_server_name=False,
    )
    return replace(base, **changes)


def _sql_auth(tmp_path):
    return _settings(tmp_path, trusted_connection=False, username=LOGIN, password=PASSWORD)


def _driver(connection=None):
    driver = MagicMock()
    driver.Error = FakeDriverError
    driver.connect.return_value = connection or FaultConnection()
    return driver


def _security_fields(connection_string):
    parts = connection_string.split(";")
    assert parts.count("Encrypt=yes") == parts.count("TrustServerCertificate=no") == 1
    assert parts.count("ConnectRetryCount=0") == parts.count("ApplicationIntent=ReadOnly") == 1


def _raw_driver_message(settings):
    return DRIVER_CANARY + " " + build_connection_string(settings, TARGET)


def _assert_secret_free(text):
    lowered = text.casefold()
    for needle in (HOST, LOGIN, PASSWORD, "SyntheticValue", DRIVER_CANARY, "DRIVER={", "SERVER={", "PWD=", "UID="):
        assert needle.casefold() not in lowered


def test_default_settings_and_distributed_example_enforce_transport():
    example = Path(__file__).resolve().parents[1] / ".env.example"
    assert (Settings().encrypt, Settings().trust_server_certificate) == (True, False)
    from_env = Settings.from_environment(env={}, dotenv_path=None)
    assert (from_env.encrypt, from_env.trust_server_certificate) == (True, False)
    distributed = Settings.from_environment(env={}, dotenv_path=example)
    assert (distributed.encrypt, distributed.trust_server_certificate) == (True, False)
    _security_fields(build_connection_string(distributed, distributed.databases[0]))


@pytest.mark.parametrize(("server", "normalized"), [
    ("sql-remote.example.invalid", "tcp:sql-remote.example.invalid"),
    ("Tcp:sql-remote.example.invalid,5544", "tcp:sql-remote.example.invalid,5544"),
    (r"sql-remote.example.invalid\FIXTURE", r"tcp:sql-remote.example.invalid\FIXTURE"),
    ("localhost", "tcp:localhost"),
    ("192.0.2.11,1433", "tcp:192.0.2.11,1433"),
    ("[2001:db8::3],1433", "tcp:[2001:db8::3],1433"),
])
def test_supported_endpoint_forms_use_explicit_tcp_without_trust_bypass(tmp_path, server, normalized):
    settings = _settings(tmp_path, server=server)
    value = build_connection_string(settings, TARGET)
    assert f"SERVER={{{normalized}}}" in value
    _security_fields(value)


@pytest.mark.parametrize("server", [HOST, "warehouse-alias", r"localhost\SQLEXPRESS", "localhost", "127.0.0.1", "::1", "192.0.2.4"])
@pytest.mark.parametrize(("flags", "code"), [
    ({"encrypt": False}, "MSSQL_ENCRYPTION_REQUIRED"),
    ({"trust_server_certificate": True}, "MSSQL_CERTIFICATE_VALIDATION_REQUIRED"),
])
def test_no_endpoint_has_an_insecure_exception(tmp_path, server, flags, code):
    settings = _settings(tmp_path, server=server, **flags)
    driver = _driver()
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(TransportConfigurationError) as error:
            with connect(settings, TARGET):
                pytest.fail("insecure connection opened")
    assert error.value.code == code
    assert server not in str(error.value)
    driver.connect.assert_not_called()


@pytest.mark.parametrize("server", [r"np:localhost\FIXTURE", r"lpc:localhost\FIXTURE", r"(localdb)\Fixture", "tcp:", "sql.example.invalid,0"])
def test_non_tcp_and_invalid_endpoint_forms_are_rejected(tmp_path, server):
    settings = _settings(tmp_path, server=server)
    driver = _driver()
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(TransportConfigurationError, match="MSSQL_TCP_ENDPOINT_REQUIRED"):
            with connect(settings, TARGET):
                pytest.fail("invalid transport opened")
    driver.connect.assert_not_called()


def test_unknown_driver_is_rejected_and_its_text_is_not_published(tmp_path):
    settings = _settings(tmp_path, driver=f"Unknown driver {DRIVER_CANARY}")
    driver = _driver()
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(TransportConfigurationError, match="MSSQL_DRIVER_UNSUPPORTED") as error:
            with connect(settings, TARGET):
                pytest.fail("unapproved driver opened")
    assert settings.sanitized()["driver"] == "[UNSUPPORTED DRIVER]"
    assert settings.sanitized()["transport_status"] == "MSSQL_DRIVER_UNSUPPORTED"
    _assert_secret_free(str(error.value) + repr(settings) + json.dumps(settings.sanitized()))
    driver.connect.assert_not_called()


@pytest.mark.parametrize("major", [17, 18])
@pytest.mark.parametrize("trusted", [False, True])
def test_driver_receives_approved_flags_and_existing_authentication(tmp_path, major, trusted):
    name = f"ODBC Driver {major} for SQL Server"
    settings = replace(
        _settings(tmp_path) if trusted else _sql_auth(tmp_path),
        driver=name.lower(), query_timeout_seconds=17,
    )
    connection = FaultConnection()
    driver = _driver(connection)
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with connect(settings, TARGET) as active:
            assert active is connection
            connection.events.append(("body",))
    driver.connect.assert_called_once()
    value, = driver.connect.call_args.args
    assert f"DRIVER={{{name}}}" in value
    assert f"DATABASE={{{TARGET}}}" in value
    _security_fields(value)
    if trusted:
        assert "Trusted_Connection=yes" in value and "UID=" not in value and "PWD=" not in value
    else:
        assert "Trusted_Connection=" not in value
        assert f"UID={{{LOGIN}}}" in value and "PWD={SyntheticValue}}with;Delimiter}" in value
    assert driver.connect.call_args.kwargs == {"timeout": 17, "autocommit": False}
    assert connection.events == [("timeout", 17), ("body",), ("rollback",), ("close",)]
    assert connection.commit_calls == 0
    _assert_secret_free(repr(settings) + json.dumps(settings.sanitized()))


@pytest.mark.parametrize(("state", "diagnostic", "expected"), [
    ("08001", "SSL Provider: certificate chain is not trusted", "MSSQL_TLS_CERTIFICATE_FAILED"),
    ("08001", "certificate name mismatch", "MSSQL_TLS_CERTIFICATE_FAILED"),
    ("08001", "TLS handshake did not complete", "MSSQL_TLS_NEGOTIATION_FAILED"),
    ("IM002", "driver not installed", "MSSQL_ODBC_DRIVER_UNAVAILABLE"),
    ("28000", "reader authentication rejected", "MSSQL_AUTHENTICATION_FAILED"),
    ("HYT00", "connection timed out", "MSSQL_CONNECTION_TIMEOUT"),
    ("08001", "no more precise compatibility evidence", "MSSQL_CONNECTION_FAILED"),
])
def test_acquisition_diagnostics_are_classified_once_and_discarded(tmp_path, state, diagnostic, expected):
    settings = _sql_auth(tmp_path)
    connection = FaultConnection()
    driver = _driver(connection)
    driver.connect.side_effect = FakeDriverError(state, diagnostic + " " + _raw_driver_message(settings))
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(ConnectionTransportError) as error:
            with connect(settings, TARGET):
                pytest.fail("failed acquisition entered context")
    assert error.value.code == expected
    assert error.value.__context__ is None and error.value.__cause__ is None
    _assert_secret_free("".join(traceback.format_exception(error.value)))
    _security_fields(driver.connect.call_args.args[0])
    driver.connect.assert_called_once()
    assert connection.events == []


def test_timeout_setup_primary_keeps_only_safe_secondary_cleanup_reasons(tmp_path):
    settings = _sql_auth(tmp_path)
    diagnostic = FakeDriverError("HY000", _raw_driver_message(settings))
    connection = FaultConnection(timeout_error=diagnostic, rollback_error=diagnostic, close_error=diagnostic)
    driver = _driver(connection)
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(ConnectionTransportError, match="MSSQL_QUERY_TIMEOUT_SETUP_FAILED") as error:
            with connect(settings, TARGET):
                pytest.fail("failed timeout setup entered context")
    assert error.value.cleanup_diagnostics == (
        "rollback failed (MSSQL_ROLLBACK_FAILED)", "close failed (MSSQL_CLOSE_FAILED)",
    )
    _assert_secret_free("".join(traceback.format_exception(error.value)))
    assert connection.events == [("timeout", 60), ("rollback",), ("close",)]
    driver.connect.assert_called_once()


def test_direct_and_cli_entry_points_reject_before_work_and_remain_offline(tmp_path, capsys):
    settings = _settings(tmp_path, encrypt=False)
    driver = _driver()
    with (
        patch.dict(sys.modules, {"pyodbc": driver}),
        patch.object(Settings, "from_environment", return_value=settings),
        patch("mssql_database_documenter.fullrun._new_run_directory") as full_reserve,
        patch("mssql_database_documenter.inventory._new_run_directory") as inv_reserve,
    ):
        for action in (
            lambda: SequentialRun(settings, TARGET), lambda: run_inventory(settings, TARGET),
            lambda: run_all(settings), lambda: run_until(settings, "05"),
        ):
            with pytest.raises(TransportConfigurationError, match="MSSQL_ENCRYPTION_REQUIRED"):
                action()
        for argv in (
            ["test-connection"], ["inventory"], ["programmable-objects"],
            *(["--mode", mode, "all"] for mode in APPROVED_MODES),
        ):
            assert cli_main(argv) == 2
            error = capsys.readouterr().err
            assert "MSSQL_ENCRYPTION_REQUIRED" in error
            _assert_secret_free(error)
        assert cli_main(["dry-run"]) == 0
        captured = capsys.readouterr()
        payload = json.loads(captured.out)
        assert not payload["connection_attempted"]
        assert payload["transport_verification"] == "NOT_TESTED"
        assert payload["configuration"]["transport_status"] == "MSSQL_ENCRYPTION_REQUIRED"
        assert captured.err == ""
        _assert_secret_free(captured.out)
    full_reserve.assert_not_called()
    inv_reserve.assert_not_called()
    driver.connect.assert_not_called()
    assert not settings.output_root.exists()


def test_dashboard_rejects_all_live_actions_before_job_and_allows_truthful_dry_run(tmp_path):
    settings = replace(_sql_auth(tmp_path), trust_server_certificate=True)
    app = make_operator_app(settings=settings)
    client = signed_in_client(app)
    headers = csrf_headers(client)
    driver = _driver()
    jobs = app.extensions["documenter_jobs"]
    with patch.dict(sys.modules, {"pyodbc": driver}), patch.object(jobs, "start", wraps=jobs.start) as start_job:
        for action in ("test-connection", *APPROVED_MODES):
            response = client.post(f"/api/jobs/{action}", json={"database": TARGET}, headers=headers)
            assert response.status_code == 400
            assert "MSSQL_CERTIFICATE_VALIDATION_REQUIRED" in response.json["error"]
            _assert_secret_free(response.get_data(as_text=True))
        start_job.assert_not_called()
        assert client.get("/api/jobs/current").json["status"] == "IDLE"
        response = client.post("/api/jobs/dry-run", json={}, headers=headers)
        assert response.status_code == 202
        job = jobs.wait(response.json["id"], timeout=5)
        assert not job.result["connection_attempted"]
        assert job.result["transport_verification"] == "NOT_TESTED"
    driver.connect.assert_not_called()
    expected_rejection = "MSSQL_CERTIFICATE_VALIDATION_REQUIRED"
    assert client.get("/api/config").json["configuration"]["transport_status"] == expected_rejection
    assert expected_rejection in client.get("/").get_data(as_text=True)
    _assert_secret_free(client.get("/api/config").get_data(as_text=True))
    assert not settings.output_root.exists()


@pytest.mark.parametrize("successful", [False, True])
def test_cli_and_dashboard_test_connection_share_secure_driver_boundary(tmp_path, capsys, successful):
    settings = _sql_auth(tmp_path)
    connection = FaultConnection(database=TARGET)
    driver = _driver(connection)
    if not successful:
        driver.connect.side_effect = FakeDriverError("08001", "certificate verify failed " + _raw_driver_message(settings))
    app = make_operator_app(settings=settings)
    client = signed_in_client(app)
    with patch.dict(sys.modules, {"pyodbc": driver}), patch.object(Settings, "from_environment", return_value=settings):
        assert cli_main(["test-connection"]) == (0 if successful else 2)
        captured = capsys.readouterr()
        response = client.post("/api/jobs/test-connection", json={"database": TARGET}, headers=csrf_headers(client))
        assert response.status_code == 202
        job = app.extensions["documenter_jobs"].wait(response.json["id"], timeout=5)
    if successful:
        assert json.loads(captured.out)["transport_verification"] == "ODBC_CONNECTION_ESTABLISHED"
        assert job.status == "COMPLETED"
        assert job.result["transport_verification"] == "ODBC_CONNECTION_ESTABLISHED"
        assert connection.events == [("timeout", 60), ("rollback",), ("close",)] * 2
    else:
        assert "MSSQL_TLS_CERTIFICATE_FAILED" in captured.err
        assert job.status == "FAILED" and "MSSQL_TLS_CERTIFICATE_FAILED" in job.error
        assert connection.events == []
    assert driver.connect.call_count == 2
    for driver_call in driver.connect.call_args_list:
        _security_fields(driver_call.args[0])
    _assert_secret_free(captured.out + captured.err + json.dumps(job.public()))
    assert not settings.output_root.exists()


@pytest.mark.parametrize(("operation", "code"), [
    ("cursor", "MSSQL_CURSOR_SETUP_FAILED"),
    ("execute", "MSSQL_CONNECTION_PROBE_FAILED"),
])
def test_connection_probe_cleans_up_and_withholds_native_diagnostics(tmp_path, capsys, operation, code):
    settings = _sql_auth(tmp_path)
    connection = MagicMock()
    diagnostic = FakeDriverError("08001", _raw_driver_message(settings))
    if operation == "cursor":
        connection.cursor.side_effect = diagnostic
    else:
        connection.cursor.return_value.execute.side_effect = diagnostic
    driver = _driver(connection)
    with patch.dict(sys.modules, {"pyodbc": driver}), patch.object(Settings, "from_environment", return_value=settings):
        assert cli_main(["test-connection"]) == 2
    captured = capsys.readouterr()
    assert code in captured.err
    _assert_secret_free(captured.out + captured.err)
    driver.connect.assert_called_once()
    connection.rollback.assert_called_once_with()
    connection.close.assert_called_once_with()
    assert not settings.output_root.exists()


def test_connection_probe_masks_returned_server_and_login_even_with_legacy_flag(tmp_path, capsys):
    settings = _sql_auth(tmp_path)
    connection = MagicMock()
    cursor = connection.cursor.return_value
    cursor.description = (("server_name",), ("login_name",), ("database_name",))
    cursor.fetchall.return_value = [(HOST, LOGIN, TARGET)]
    driver = _driver(connection)
    with patch.dict(sys.modules, {"pyodbc": driver}), patch.object(Settings, "from_environment", return_value=settings):
        assert cli_main(["test-connection"]) == 0
    captured = capsys.readouterr()
    _assert_secret_free(captured.out + captured.err)
    row = json.loads(captured.out)["results"][0]["rows"][0]
    assert row == {"server_name": "[SANITIZED]", "login_name": "[REDACTED]", "database_name": TARGET}


def test_discovery_records_only_the_sanitized_transport_failure(tmp_path):
    settings = _sql_auth(tmp_path)
    connection = FaultConnection()
    driver = _driver(connection)
    driver.connect.side_effect = FakeDriverError("08001", "hostname mismatch " + _raw_driver_message(settings))
    run = SequentialRun(settings, TARGET)
    with patch.dict(sys.modules, {"pyodbc": driver}):
        with pytest.raises(ConnectionTransportError, match="MSSQL_TLS_CERTIFICATE_FAILED"):
            run.run()
    summary = json.loads(run.artifact("run_summary.json").read_text(encoding="utf-8"))
    assert summary["operation_status"] == "FAILED"
    errors = run.artifact("DISCOVERY_ERRORS.csv").read_text(encoding="utf-8-sig")
    assert "MSSQL_TLS_CERTIFICATE_FAILED" in errors
    for path in run.root.rglob("*"):
        if path.is_file():
            _assert_secret_free(path.read_text(encoding="utf-8-sig", errors="replace"))
    driver.connect.assert_called_once()
    assert connection.events == []
