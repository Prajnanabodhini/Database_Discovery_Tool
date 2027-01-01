"""Cross-domain contracts for the v3.1.4 reader and synthetic discovery paths."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import main as launcher
from mssql_database_documenter.artifact_access import ArtifactAccessError
from mssql_database_documenter.cli import main as cli_main
from mssql_database_documenter.comparison import compare_run_paths, load_run
from mssql_database_documenter.comparison.loaders import admit_run
from mssql_database_documenter.config import Settings
from mssql_database_documenter.csv_contract import CSV_REPRESENTATION, read_table
from mssql_database_documenter.fullrun import SequentialRun, run_all
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.inventory import run_inventory
from mssql_database_documenter.profiling.extrema import extrema_plan
from mssql_database_documenter.profiling.read_safety import READ_CATALOGUE_FIELDS
from mssql_database_documenter.profiling.read_sql import LINKED_SERVER_SQL, column_profile_sql
from mssql_database_documenter.programmable_queries import PROGRAMMABLE_QUERIES
from mssql_database_documenter.queries import METADATA_QUERIES, QUERIES, SECURITY_METADATA_QUERIES
from mssql_database_documenter.report_regeneration import regenerate_reports
from test_git_export_policy import audit_reviewed_export, reviewed_cases, typed_profile_run, write_publication_review
from test_partial_profile_evidence import file_hashes
from web_test_support import csrf_headers, make_operator_app, signed_in_client


HOST = "fixture-discovery.invalid"
LOGIN = "IntegrationFixtureLogin"
PASSWORD = "SyntheticIntegrationCredential"
DIAGNOSTIC = "SyntheticCertificateDiagnostic"
DB_A = "IntegrationA"
DB_B = "IntegrationB"
MANIFEST = "00_Run_Metadata/manifest.json"
SUMMARY = "00_Run_Metadata/run_summary.json"
AVAILABILITY = "00_Run_Metadata/EVIDENCE_AVAILABILITY.json"
TABLES = "04_Tables/TABLE_CATALOGUE.csv"
PROFILES = "13_Data_Profiling/COLUMN_PROFILE.csv"
PROFILE_SQL = column_profile_sql(
    "dbo", "Measurements", "ObservedMetric", extrema_plan("[ObservedMetric]", "int", "int"), distinct=False,
)
_CATALOGUE = {item.sql: item for item in QUERIES + METADATA_QUERIES + SECURITY_METADATA_QUERIES + PROGRAMMABLE_QUERIES}


def _json(path, value=None):
    if value is None:
        return json.loads(path.read_bytes())
    path.write_text(json.dumps(value), encoding="utf-8")


def _reference(run):
    return f"output:{run.parent.name}/{run.name}"


def _settings(tmp_path, **changes):
    return replace(Settings(
        server=HOST, trusted_connection=False, username=LOGIN, password=PASSWORD,
        databases=(DB_A, DB_B), output_root=tmp_path / "output", git_export_root=tmp_path / "handoff",
        sample_tables=False, sample_views=False, profile_distinct_values=False,
    ), **changes)


class FixtureDriver:
    """Registered catalogue responses and one deterministic positive profile."""

    Error = RuntimeError

    def __init__(self, monkeypatch, *, observed_database=None, limited=False, tls_failure=False):
        self.sql_calls = []
        self.reads = []
        self.connections = []
        self.connect = Mock(side_effect=self._connect)
        self.observed_database = observed_database
        self.limited = limited
        self.tls_failure = tls_failure
        monkeypatch.setitem(sys.modules, "pyodbc", self)

    def _connect(self, connection_string, **options):
        if self.tls_failure:
            raise RuntimeError("08001", "SSL Provider: certificate chain refused " + DIAGNOSTIC + connection_string)
        assert options["autocommit"] is False
        assert "Encrypt=yes;" in connection_string and "TrustServerCertificate=no;" in connection_string
        database = next(name for name in (DB_A, DB_B) if f"DATABASE={{{name}}};" in connection_string)
        cursor = Mock()
        permission = int(not self.limited)
        schema = {"database_name": database, "schema_name": "dbo"}
        table = {**schema, "object_name": "Measurements", "object_id": 10}
        rows_by_name = {
            "connection_identity": [{
                "database_name": self.observed_database or database, "server_name": HOST, "login_name": LOGIN,
                "server_instance_identity_sha256": "a" * 64,
                "database_source_identity_sha256": ("b" if database == DB_A else "c") * 64,
                "principal_identity_sha256": "d" * 64, "has_view_definition": 1,
                "has_database_select": 1, "is_database_owner_context": permission,
            }],
            "database_capabilities": [{"database_name": database, "collation_name": "Latin1_General_100_CI_AS"}],
            "server_capabilities": [{"product_version": "16.0", "engine_edition": 3}],
            "schemas": [{**schema, "schema_id": 1}],
            "tables": [{**table, "is_ms_shipped": False, "read_proof_column_count": 2}],
            "columns": [
                {**table, "column_id": ordinal, "object_type": "USER_TABLE", "column_name": name,
                 "data_type": "int", "system_data_type": "int", "is_computed": computed,
                 "is_hidden": False, "is_assembly_type": False, "precision": 10, "scale": 0, "max_length": 4,
                 "is_nullable": False, "computed_definition": "[ObservedMetric]+1" if computed else None}
                for ordinal, name, computed in ((1, "ObservedMetric", False), (2, "DerivedMetric", True))
            ],
            "table_sizes": [{**table, "row_count_type": "ESTIMATED", "row_count": 2}],
        }
        if database == DB_B:
            rows_by_name["views"] = [{
                **schema, "object_name": "OnlyObservedInB", "object_id": 11, "definition": "SELECT 1 AS Fixture", "read_proof_column_count": 1,
            }]

        def execute(sql):
            query = _CATALOGUE.get(sql)
            if query is not None:
                self.sql_calls.append(query.name)
                if self.limited and query.name == "dependencies":
                    raise RuntimeError("Synthetic SELECT permission was denied")
                rows = rows_by_name.get(query.name, [])
                fields = query.columns or tuple(dict.fromkeys((
                    *(tuple(rows[0]) if rows else SequentialRun._programmable_headers(query.name)),
                    *READ_CATALOGUE_FIELDS.get(query.name, ()),
                )))
            elif sql == LINKED_SERVER_SQL:
                self.sql_calls.append("linked_server_metadata")
                fields, rows = ("name",), []
            else:
                self.reads.append(sql)
                assert sql == PROFILE_SQL, "Unexpected dynamic SQL in the synthetic driver"
                rows = [{"total_rows": 2, "non_null_count": 2, "distinct_count": None,
                         "minimum_value": -17, "maximum_value": 21}]
                fields = tuple(rows[0])
            cursor.description = [(field,) for field in fields]
            values = [tuple(row.get(field) for field in fields) for row in rows]
            cursor.fetchall.return_value = values
            cursor.fetchone.return_value = values[0] if values else None

        cursor.execute.side_effect = execute
        connection = SimpleNamespace(cursor=Mock(return_value=cursor), rollback=Mock(), close=Mock())
        self.connections.append(connection)
        return connection


def _job(client, action, fields):
    response = client.post(action, json=fields, headers=csrf_headers(client))
    assert response.status_code == 202, response.get_data(as_text=True)
    manager = client.application.extensions["documenter_jobs"]
    job = manager.wait(response.json["id"], timeout=40)
    return job, client.get(f"/api/jobs/{job.id}").json


def _assert_private_strings_absent(text):
    for marker in (HOST, LOGIN, PASSWORD, DIAGNOSTIC):
        assert marker not in text


def test_production_like_discovery_browse_worker_and_reviewed_handoff(tmp_path, monkeypatch):
    settings = _settings(tmp_path, discover_security_metadata=True)
    driver = FixtureDriver(monkeypatch)
    app = make_operator_app(settings=settings, testing=False)
    anonymous = app.test_client()
    assert anonymous.post("/api/jobs/metadata", json={"database": DB_A}).status_code == 401
    assert anonymous.get("/api/runs").status_code == 401
    driver.connect.assert_not_called()
    assert not settings.output_root.exists()

    client = signed_in_client(app)
    metadata, response = _job(client, "/api/jobs/metadata", {"database": DB_A})
    assert metadata.status == "COMPLETED", response
    assert metadata.result["run_lifecycle"][0]["run_kind"] == "full-discovery"
    first = Path(metadata.result["run_directories"][0])
    assert _json(first / SUMMARY)["sql_agent_evidence"]["status"] == "MODE_DISABLED"
    assert _json(first / SUMMARY)["discovery_completeness"] == "COMPLETE"
    assert not driver.reads

    profile, response = _job(client, "/api/jobs/safe-profile", {"database": DB_B})
    assert profile.status == "COMPLETED", response
    second = Path(profile.result["run_directories"][0])
    assert _json(second / SUMMARY)["sql_agent_evidence"]["status"] == "DISABLED"
    assert driver.reads == [PROFILE_SQL]
    assert len(driver.connections) == 2
    assert not ({"sql_agent_jobs", "sql_agent_jobsteps", "sql_agent_schedules"} & set(driver.sql_calls))
    for connection in driver.connections:
        connection.rollback.assert_called_once()
        connection.close.assert_called_once()
    rows = {row["column_name"]: row for row in read_table(second / PROFILES)[1]}
    assert rows["ObservedMetric"]["profile_status"] == "PROFILED"
    assert rows["DerivedMetric"]["profile_status"] == "SKIPPED_COMPUTED"

    before = {run: file_hashes(run) for run in (first, second)}
    listed = client.get("/api/runs").json["runs"]
    assert {_reference(first), _reference(second)} == {run["ref"] for run in listed}
    for path in (TABLES, MANIFEST):
        file_response = client.get("/file", query_string={
            "root": "output", "path": f"{second.parent.name}/{second.name}/{path}",
        })
        assert file_response.status_code == 200
        _assert_private_strings_absent(file_response.get_data(as_text=True))

    compare = client.post("/api/compare", json={"runs": [_reference(first), _reference(second)], "export": True}, headers=csrf_headers(client))
    assert compare.status_code == 200, compare.json
    result = compare.json
    uri = f"/api/compare/{result['id']}"
    view = client.get(uri + "?category=views&per_page=1").json
    assert view["rows"][0]["status"] == "PRESENT_ONLY_ON_B_OBSERVED"
    assert view["rows"][0]["pair_availability"]["A_TO_B"]["absence_status"] == "UNKNOWN"
    profile_result = client.get(uri + "?category=column_profiles&per_page=100").json
    assert all(
        value is None
        for row in profile_result["rows"] for values in row.get("numeric_deltas", {}).values()
        for key, value in values.items() if "MINUS" in key
    )
    assert _json(Path(result["exports"]["json"]))["summary"] == result["summary"]

    regenerated, response = _job(client, "/api/jobs/regenerate-reports", {"run_ref": _reference(second)})
    assert regenerated.status == "COMPLETED", response
    manifest = _json(Path(regenerated.result["manifest"]))
    assert manifest["source_artifact_integrity"] == "VERIFIED" and not manifest["database_connection_attempted"]
    refreshed = file_hashes(Path(regenerated.result["destination"]))
    for line in Path(regenerated.result["checksums"]).read_text().splitlines():
        digest, name = line.split("  ", 1)
        assert refreshed[name] == digest

    exported, response = _job(client, "/api/git-export", {"run_ref": _reference(second)})
    assert exported.status == "COMPLETED", response
    derivative = Path(exported.result["git_export"])
    assert _json(derivative / MANIFEST)["csv_representation"] == CSV_REPRESENTATION
    assert all(not row["minimum_value"] for row in read_table(derivative / PROFILES, spreadsheet=True)[1])
    assert {run: file_hashes(run) for run in (first, second)} == before

    # The distinct reviewed case grants one exact field to the independent
    # publication verifier. It is separate from the default Web export above.
    reviewed = typed_profile_run(tmp_path / "review-case", reviewed_cases([{
        "column_name": "ObservedMetric", "base_type": "int", "precision": 10,
        "minimum_value": "-17", "maximum_value": "21", "distribution_value": "-17",
        "serialization": "EXACT_INTEGER_TEXT",
    }]))
    prior = file_hashes(reviewed)
    approval = write_publication_review(reviewed, tmp_path / "synthetic-review.json", fields={"ObservedMetric": ("minimum_value",)})
    approved = create_git_export(reviewed, output_root=tmp_path / "review-case/output",
                                 git_export_root=tmp_path / "review-case/handoff",
                                 value_review_file=approval, profile_value_policy="mask_unknown_text")
    assert read_table(approved / PROFILES, spreadsheet=True)[1][0]["minimum_value"] == "-17"
    assert audit_reviewed_export(approved, reviewed, approval).passed
    assert file_hashes(reviewed) == prior
    replacement = signed_in_client(app)
    assert replacement.get(uri).status_code == 404
    assert client.get(uri).status_code == 401
    assert driver.connect.call_count == 2
    for path in (*result["exports"].values(), regenerated.result["manifest"], str(derivative / MANIFEST)):
        _assert_private_strings_absent(Path(path).read_text(encoding="utf-8-sig"))


def test_launcher_tls_failure_and_scope_rejection_before_driver(tmp_path, monkeypatch):
    settings = _settings(tmp_path)
    monkeypatch.setattr(Settings, "from_environment", lambda **_: settings)
    driver = FixtureDriver(monkeypatch, tls_failure=True)
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        assert launcher.main(["cli", "--mode", "metadata", "--database", "NotAllowlisted"]) == 2
        assert cli_main(["dry-run"]) == 0
    assert json.loads(stdout.getvalue())["connection_attempted"] is False
    driver.connect.assert_not_called()
    assert not settings.output_root.exists()

    app = make_operator_app(settings=settings, testing=False)
    client = signed_in_client(app)
    invalid = client.post("/api/jobs/metadata", json={"database": DB_A, "include_sql_agent": True}, headers=csrf_headers(client))
    assert invalid.status_code == 400
    driver.connect.assert_not_called()
    job, payload = _job(client, "/api/jobs/metadata", {"database": DB_A})
    assert job.status == "FAILED"
    assert "MSSQL_TLS_CERTIFICATE_FAILED" in payload["error"]
    assert driver.connect.call_count == 1 and not driver.sql_calls and not driver.reads
    retained, = list(settings.output_root.glob(f"{DB_A}/run_*"))
    failed = _json(retained / SUMMARY)
    assert failed["operation_status"] == "FAILED" and failed["discovery_completeness"] == "PARTIAL"
    assert _json(retained / SUMMARY)["sql_agent_evidence"]["status"] == "MODE_DISABLED"
    _assert_private_strings_absent(json.dumps(payload))
    _assert_private_strings_absent((retained / MANIFEST).read_text(encoding="utf-8"))
    _assert_private_strings_absent((retained / "00_Run_Metadata/DISCOVERY_ERRORS.csv").read_text(encoding="utf-8-sig"))


@pytest.mark.parametrize("entry", ["inventory", "full", "launcher-probe", "web-probe"])
def test_observed_database_must_match_before_metadata_work(tmp_path, monkeypatch, entry):
    settings = _settings(tmp_path, databases=(DB_A,), discovery_mode="metadata")
    monkeypatch.setattr(Settings, "from_environment", lambda **_: settings)
    driver = FixtureDriver(monkeypatch, observed_database="OtherSyntheticDatabase")
    if entry == "launcher-probe":
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            assert launcher.main(["test-connection"]) == 2
        message = stderr.getvalue()
    elif entry == "web-probe":
        app = make_operator_app(settings=settings, testing=False)
        job, payload = _job(signed_in_client(app), "/api/jobs/test-connection", {"database": DB_A})
        assert job.status == "FAILED"
        message = payload["error"]
    else:
        with pytest.raises(RuntimeError) as error:
            run_inventory(settings, DB_A) if entry == "inventory" else run_all(settings)
        message = str(error.value)
    assert "MSSQL_DATABASE_IDENTITY_MISMATCH" in message
    assert "OtherSyntheticDatabase" not in message
    assert driver.sql_calls == ["connection_identity"] and not driver.reads
    connection, = driver.connections
    connection.rollback.assert_called_once()
    connection.close.assert_called_once()
    assert not list(settings.output_root.glob(f"{DB_A}/run_*/{TABLES}"))


def _legacy_fixture(root, number, *, version="0.3.3", **extra):
    source = root / "Legacy" / f"run_{number}"
    (source / "00_Run_Metadata").mkdir(parents=True)
    _json(source / MANIFEST, {
        "database": "Legacy", "run_id": number, "tool_version": version,
        "configuration": {"discovery_mode": "metadata+logic"}, **extra,
    })
    tables = source / TABLES
    tables.parent.mkdir()
    tables.write_text("schema_name,object_name,temporal_type_desc\ndbo,Observed,NONE\n", encoding="utf-8")
    return source


@pytest.mark.parametrize("revision", ["0.3.2", "0.3.3", "legacy-export", "unknown-schema", "wrong-contract"])
def test_legacy_and_unknown_readers_keep_source_bytes_and_withhold_proof(tmp_path, revision):
    output = tmp_path / "output"
    native = _legacy_fixture(output, "ref")
    fields = {"publication_status": "COMPLETED", "publication_contract_version": "4"} if revision == "legacy-export" else {}
    old = _legacy_fixture(output, "old", version=revision if revision.startswith("0.") else "0.3.3", **fields)
    if revision == "unknown-schema":
        _json(old / AVAILABILITY, {"schema_version": "future-unrecognized-v99", "categories": {}})
    if revision == "wrong-contract":
        _json(old / MANIFEST, {**_json(old / MANIFEST), "csv_representation": "incompatible"})
    before = file_hashes(old)
    if revision == "wrong-contract":
        with pytest.raises(ArtifactAccessError, match="publication provenance"):
            compare_run_paths([old, native])
    else:
        with admit_run(load_run(old)) as (admitted, frozen):
            assert admitted.summary["artifact_integrity"] == "LEGACY_UNVERIFIED"
            evidence = admitted.evidence_availability("tables")
            assert not evidence.absence_supported
            assert not admitted.evidence_availability("sql_agent_jobs").observed_supported
            assert admitted.summary["terminal_state"] == "UNKNOWN_LEGACY"
            if revision == "unknown-schema":
                assert evidence.provenance == "unsupported-contract-version"
            frozen.verify_unchanged()
    if revision == "legacy-export":
        with pytest.raises(ValueError, match="canonical"):
            regenerate_reports(load_run(old), output)
        settings = Settings(output_root=output, git_export_root=tmp_path / "handoff")
        app = make_operator_app(settings=settings, testing=False)
        client = signed_in_client(app)
        for action in ("/api/jobs/regenerate-reports", "/api/git-export"):
            response = client.post(action, json={"run_ref": _reference(old)}, headers=csrf_headers(client))
            assert response.status_code == 400 and "canonical" in response.json["error"]
        assert app.extensions["documenter_jobs"].current() is None
    with pytest.raises(GitExportError):
        create_git_export(old, output_root=output, git_export_root=tmp_path / "handoff")
    assert file_hashes(old) == before
    assert not (tmp_path / "handoff").exists()


@pytest.mark.parametrize("malformed", [
    '{"configuration": ["unexpected"]}',
    '{"configuration": {}, "database": "Legacy", "database": "Conflicting"}',
])
def test_malformed_control_documents_fail_before_report_work(tmp_path, malformed):
    output = tmp_path / "output"
    run = _legacy_fixture(output, "wrong")
    (run / MANIFEST).write_text(malformed, encoding="utf-8")
    persisted = file_hashes(run)
    with pytest.raises(ArtifactAccessError, match="control document"):
        regenerate_reports(load_run(run), output)
    assert file_hashes(run) == persisted
    assert not (output / "report_regenerations").exists()



def test_actual_launcher_inventory_and_partial_profile_preserve_lifecycle(tmp_path, monkeypatch):
    settings = _settings(tmp_path, discovery_mode="safe-profile")
    monkeypatch.setattr(Settings, "from_environment", lambda **_: settings)
    driver = FixtureDriver(monkeypatch, limited=True)

    def run_cli(command, args):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            assert command(args) == 0
        return json.loads(stdout.getvalue())

    full = run_cli(launcher.main, ["cli", "--mode", "metadata", "--database", DB_A])
    assert full["runs"][0]["discovery_completeness"] == "COMPLETE"
    assert full["runs"][0]["sql_agent_evidence"]["status"] == "MODE_DISABLED"
    inventory = run_cli(cli_main, ["--database", DB_A, "inventory"])
    assert inventory["runs"][0]["operation_status"] == "SUCCESS"
    entry = inventory["runs"][0]
    assert entry["run_kind"] == "direct-inventory" and entry["intended_operation"] == "metadata-inventory"
    with admit_run(load_run(Path(entry["run_directory"]))) as (admitted, _):
        assert not admitted.evidence_availability("tables").absence_supported
    staged = run_cli(cli_main, ["--database", DB_B, "profile"])
    assert staged["operation_status"] == "SUCCESS_WITH_WARNINGS"
    assert staged["discovery_completeness"] == "PARTIAL"
    assert staged["runs"][0]["run_kind"] == "staged-discovery"
    root = Path(staged["run_directories"][0])
    rows = {row["column_name"]: row for row in read_table(root / PROFILES)[1]}
    assert rows["ObservedMetric"]["profile_status"] == "SKIPPED_UNSAFE_OR_UNPROVEN_DATA_DEPENDENCY"
    assert "DEPENDENCIES" in rows["ObservedMetric"]["read_safety_reason"]
    assert not rows["ObservedMetric"]["minimum_value"]
    assert _json(root / SUMMARY)["sql_agent_evidence"]["status"] == "DISABLED"
    preserved = file_hashes(root)
    with pytest.raises(GitExportError, match="not complete"):
        create_git_export(root, output_root=settings.output_root, git_export_root=settings.git_export_root)
    assert file_hashes(root) == preserved and not settings.git_export_root.exists()
    assert driver.connect.call_count == 3 and not driver.reads


def test_malformed_authenticated_web_controls_do_not_start_jobs(tmp_path):
    app = make_operator_app(settings=_settings(tmp_path), testing=False)
    client = signed_in_client(app)
    for path in ("/api/jobs/start", "/api/jobs/metadata", "/api/jobs/regenerate-reports", "/api/git-export"):
        response = client.post(path, json=["invalid-object-shape"], headers=csrf_headers(client))
        assert response.status_code == 400
    assert app.extensions["documenter_jobs"].current() is None
    assert not (tmp_path / "output").exists()
    assert not (tmp_path / "handoff").exists()


def test_cli_resolved_metadata_mode_rejects_agent_intent_before_work(tmp_path, monkeypatch):
    settings = _settings(tmp_path, discovery_mode="metadata")
    monkeypatch.setattr(Settings, "from_environment", lambda **_: settings)
    driver = FixtureDriver(monkeypatch)
    output = io.StringIO()
    with redirect_stderr(output):
        assert cli_main(["--database", DB_A, "--include-sql-agent", "all"]) == 2
    assert "SQL Agent intent requires an eligible discovery action" in output.getvalue()
    driver.connect.assert_not_called()
    assert not settings.output_root.exists()
