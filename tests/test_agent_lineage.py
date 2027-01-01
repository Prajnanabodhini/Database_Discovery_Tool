"""Offline SQL Agent authorization, data minimization and compatibility."""

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from unittest.mock import Mock, call, patch

import pytest

from mssql_database_documenter.agent_evidence import AGENT_CSV_HEADERS, AGENT_EVIDENCE_SCHEMA
from mssql_database_documenter.cli import main
from mssql_database_documenter.comparison import compare_run_paths, export_comparison, load_run
from mssql_database_documenter.config import ConfigurationError, Settings
from mssql_database_documenter.contracts import DISCOVERY_CAPABILITY_MATRIX, EXTRA_OUTPUTS
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.git_export import create_git_export
from mssql_database_documenter.lineage.agent import RAW_COMMAND_FIELD, analyze_agent_steps
from mssql_database_documenter.programmable_queries import (
    SQL_AGENT_ACCESS_QUERY, SQL_AGENT_IDENTITY_QUERY, SQL_AGENT_QUERIES,
    SQL_AGENT_QUERY, SQL_AGENT_ROW_LIMIT,
)
from mssql_database_documenter.report_regeneration import regenerate_reports
from mssql_database_documenter.run_admission import checksum_records, inventory_names
from mssql_database_documenter.artifact_access import ArtifactTree
from mssql_database_documenter.runtime import write_csv
from mssql_database_documenter.safety import ReadOnlyCursor, UnsafeSqlError, validate_read_only_sql
from test_web_app import write_run
from web_test_support import csrf_headers, make_operator_app, signed_in_client


SYNTHETIC_MARKER = "FixtureCanaryPurpleSparrow"
PRINCIPAL = "1a" * 32
JOB_ID = "97f0a5c6-82d3-4613-9372-bf6797bd08bb"
DATABASE = "School"
CATALOGUE = "16_Pipelines/SQL_AGENT_JOB_CATALOGUE.csv"
PIPELINE = "16_Pipelines/PIPELINE_CATALOGUE.csv"
LINEAGE = "15_Lineage/LINEAGE_EDGES.csv"
RISKS = "18_Risks_Uncertainties/RISK_AND_UNCERTAINTY_REGISTER.csv"
ERRORS = "00_Run_Metadata/DISCOVERY_ERRORS.csv"


def _settings(tmp_path):
    return Settings(
        server="synthetic-server", databases=(DATABASE,), configured_databases=(DATABASE, "OtherFixture"),
        output_root=tmp_path / "output", git_export_root=tmp_path / "git",
        discover_sql_agent_jobs=True, sql_agent_requested=True,
        sql_agent_approved_database=DATABASE, sql_agent_approved_principal_sha256=PRINCIPAL,
    )


def _driver(*, identity=(DATABASE, PRINCIPAL.upper(), 3, 16), permissions=(1, 1, 1), rows=()):
    driver = Mock()
    driver.fetchone.side_effect = [identity, permissions]
    driver.description = [(name,) for name in SQL_AGENT_QUERY.columns]
    driver.fetchmany.return_value = list(rows)
    return driver


def _step(command, subsystem="TSQL"):
    return {
        "job_id": JOB_ID, "job_enabled": 1, "step_id": 1, "subsystem": subsystem,
        "command_sha256": hashlib.sha256(command.encode("utf-16-le")).hexdigest(),
        RAW_COMMAND_FIELD: command, "job_name": SYNTHETIC_MARKER,
        "description": SYNTHETIC_MARKER, "step_name": SYNTHETIC_MARKER,
        "schedule_name": SYNTHETIC_MARKER, "database_name": SYNTHETIC_MARKER,
        "unrecognized_field": SYNTHETIC_MARKER,
    }


def _seal(root, changes):
    tree = ArtifactTree(root)
    manifest_path = root / "00_Run_Metadata/manifest.json"
    checksums = "00_Run_Metadata/checksums.sha256"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update(changes)
    manifest["files"] = sorted(set(inventory_names(tree)) | {checksums})
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    records = checksum_records(tree, manifest["files"], exclude=checksums)
    (root / checksums).write_text("\n".join(records) + "\n", encoding="utf-8")


def _assert_unpublished(root):
    for path in Path(root).rglob("*"):
        if path.is_file():
            assert SYNTHETIC_MARKER.encode("ascii") not in path.read_bytes(), path.name


@pytest.mark.parametrize(("changes", "expected"), [
    ({"discover_sql_agent_jobs": False}, "DISABLED"),
    ({"discovery_mode": "metadata"}, "MODE_DISABLED"),
    ({"sql_agent_requested": False}, "NOT_REQUESTED"),
    ({"sql_agent_approved_database": ""}, "SCOPE_UNAPPROVED"),
    ({"sql_agent_approved_principal_sha256": "unverified"}, "SCOPE_UNAPPROVED"),
    ({"sql_agent_approved_database": "OtherFixture"}, "SCOPE_UNAPPROVED"),
    ({"databases": (DATABASE, "OtherFixture")}, "SCOPE_UNAPPROVED"),
])
def test_agent_without_exact_local_scope_makes_zero_driver_calls(tmp_path, changes, expected):
    driver = _driver()
    assert ReadOnlyCursor(driver).read_sql_agent(replace(_settings(tmp_path), **changes)) == (expected, [])
    driver.execute.assert_not_called()


@pytest.mark.parametrize(("identity", "permissions", "expected", "probe_count"), [
    ((DATABASE, PRINCIPAL, 4, 16), (1, 1, 1), "SERVER_UNSUPPORTED", 1),
    ((DATABASE, PRINCIPAL, 3, 12), (1, 1, 1), "SERVER_UNSUPPORTED", 1),
    ((DATABASE, PRINCIPAL, None, 16), (1, 1, 1), "CAPABILITY_UNKNOWN", 1),
    (("OtherFixture", PRINCIPAL, 3, 16), (1, 1, 1), "IDENTITY_MISMATCH", 1),
    ((DATABASE, "2b" * 32, 3, 16), (1, 1, 1), "IDENTITY_MISMATCH", 1),
    ((DATABASE, PRINCIPAL, 3, 16), (0, 0, 0), "ACCESS_DENIED", 2),
    ((DATABASE, PRINCIPAL, 3, 16), (1, 0, 1), "ACCESS_DENIED", 2),
    ((DATABASE, PRINCIPAL, 3, 16), (1, 1, None), "CAPABILITY_UNKNOWN", 2),
])
def test_capability_and_principal_fail_closed_before_catalogue(tmp_path, identity, permissions, expected, probe_count):
    driver = _driver(identity=identity, permissions=permissions)
    assert ReadOnlyCursor(driver).read_sql_agent(_settings(tmp_path)) == (expected, [])
    probes = [call(SQL_AGENT_IDENTITY_QUERY.sql), call(SQL_AGENT_ACCESS_QUERY.sql)]
    assert driver.execute.call_args_list == probes[:probe_count]
    driver.fetchmany.assert_not_called()


@pytest.mark.parametrize("with_lineage", [False, True])
def test_only_fixed_catalogue_executes_with_exact_scope_and_lineage_parameter(tmp_path, with_lineage):
    driver = _driver(rows=[(JOB_ID, 1, 1, "TSQL", "A" * 64, None)])
    status, rows = ReadOnlyCursor(driver).read_sql_agent(
        replace(_settings(tmp_path), sql_agent_approve_static_lineage=with_lineage)
    )
    assert status == "COLLECTED"
    assert rows[0]["command_sha256"] == "A" * 64
    assert driver.execute.call_args_list == [
        call(SQL_AGENT_IDENTITY_QUERY.sql), call(SQL_AGENT_ACCESS_QUERY.sql),
        call(SQL_AGENT_QUERY.sql, int(with_lineage), DATABASE),
    ]
    driver.fetchmany.assert_called_once_with(SQL_AGENT_ROW_LIMIT + 1)
    for spec in SQL_AGENT_QUERIES:
        validate_read_only_sql(spec.sql)
        assert spec.sql.strip().startswith("SELECT ")
    assert "CASE WHEN ? = 1" in SQL_AGENT_QUERY.sql
    assert "DATALENGTH(js.command)" in SQL_AGENT_QUERY.sql
    assert not any(field in SQL_AGENT_QUERY.sql.casefold() for field in ("j.name", "js.step_name", "schedule", "description"))


def test_final_application_cursor_preserves_local_reads_and_reserves_system_scope(tmp_path):
    driver = _driver()
    cursor = ReadOnlyCursor(driver)
    local = "SELECT t.[Value], N'ordinary.note.text' FROM [dbo].[Fixture] AS t"
    cursor.execute(local)
    for sql in (
        "SELECT Value FROM [OtherFixture].[dbo].[Catalogue]",
        SQL_AGENT_QUERY.sql, SQL_AGENT_ACCESS_QUERY.sql, SQL_AGENT_IDENTITY_QUERY.sql,
    ):
        with pytest.raises(UnsafeSqlError):
            cursor.execute(sql)
    assert driver.execute.call_args_list == [call(local)]
    with pytest.raises(ConfigurationError, match="reserved"):
        replace(_settings(tmp_path), databases=("msdb",), configured_databases=("msdb",)).selected_databases()


def test_static_pipeline_projects_only_local_catalogued_names_and_structural_data():
    command = "INSERT INTO dbo.Target SELECT FixtureCanaryPurpleSparrow FROM dbo.Source"
    job = _step(command)
    catalog = {("dbo", "Target"): "tables", ("dbo", "Source"): "tables"}
    jobs, refs, edges = analyze_agent_steps([job], database=DATABASE, catalog=catalog)
    assert {(row["operation"], row["target_object"]) for row in refs} == {("READ", "Source"), ("WRITE", "Target")}
    assert {(edge["operation"], edge["confidence"]) for edge in edges} == {("READ", "MEDIUM"), ("WRITE", "MEDIUM")}
    assert tuple(jobs[0]) == AGENT_CSV_HEADERS["sql_agent_job_catalogue.csv"]
    assert jobs[0]["command_sha256"] == job["command_sha256"].upper()
    assert jobs[0]["step_name"] == "Step 1"
    assert RAW_COMMAND_FIELD not in json.dumps((jobs, refs, edges))
    assert SYNTHETIC_MARKER not in json.dumps((jobs, refs, edges))

    proc = _step("EXEC dbo.LoadFixture")
    _, proc_refs, _ = analyze_agent_steps([proc], catalog={("dbo", "LoadFixture"): "procedures"})
    assert [(row["operation"], row["target_object"]) for row in proc_refs] == [("CALL", "LoadFixture")]


@pytest.mark.parametrize(("command", "subsystem", "classification"), [
    (f"SELECT Value FROM dbo.{SYNTHETIC_MARKER}", "TSQL", "TSQL_OPAQUE"),
    (f"SELECT Value FROM {SYNTHETIC_MARKER}.dbo.Source", "TSQL", "TSQL_OPAQUE"),
    (f"SELECT '{SYNTHETIC_MARKER}' FROM dbo.Source", "TSQL", "TSQL_OPAQUE"),
    (f"EXEC dbo.LoadFixture '{SYNTHETIC_MARKER}'", "TSQL", "TSQL_OPAQUE"),
    (f"Write-Output {SYNTHETIC_MARKER}", "PowerShell", "POWERSHELL_OPAQUE"),
    (f"echo {SYNTHETIC_MARKER}", "CmdExec", "CMDEXEC_OPAQUE"),
    (SYNTHETIC_MARKER, SYNTHETIC_MARKER, "UNKNOWN_OPAQUE"),
])
def test_unproven_agent_content_is_opaque(command, subsystem, classification):
    job = _step(command, subsystem)
    job["command_sha256"] = SYNTHETIC_MARKER
    jobs, refs, edges = analyze_agent_steps(
        [job], database=DATABASE, catalog={("dbo", "Source"): "tables", ("dbo", "LoadFixture"): "procedures"},
    )
    assert jobs[0]["command_classification"] == classification
    assert jobs[0]["command_sha256"] == ""
    assert len(refs) == 1 and refs[0]["operation"] == "OPAQUE"
    assert all(not refs[0][name] for name in ("target_schema", "target_database", "target_server", "target_object"))
    assert SYNTHETIC_MARKER not in json.dumps((jobs, refs, edges))


def test_dynamic_agent_command_stays_opaque_and_registered_artifacts_remain():
    job = _step("EXEC sys.sp_executesql N'SELECT 1'")
    jobs, refs, _ = analyze_agent_steps([job], catalog={})
    assert jobs[0]["command_classification"] == "DYNAMIC_TSQL_OPAQUE"
    assert refs[0]["dynamic_sql_opaque"]
    assert not refs[0]["target_object"]
    expected = {"SQL_AGENT_STEP_REFERENCES.csv", "SQL_AGENT_PIPELINE_EDGES.csv"}
    assert expected.issubset(EXTRA_OUTPUTS)
    assert expected.issubset(DISCOVERY_CAPABILITY_MATRIX["agent_jobs"])


def test_agent_row_budget_and_unknown_projection_fail_closed(tmp_path):
    driver = _driver(rows=[()] * (SQL_AGENT_ROW_LIMIT + 1))
    assert ReadOnlyCursor(driver).read_sql_agent(_settings(tmp_path)) == ("ROW_LIMIT_EXCEEDED", [])
    driver = _driver()
    driver.description = [(SYNTHETIC_MARKER,)]
    assert ReadOnlyCursor(driver).read_sql_agent(_settings(tmp_path)) == ("METADATA_UNRECOGNIZED", [])
    driver.fetchmany.assert_not_called()


def test_stage_never_records_driver_diagnostic_text(tmp_path):
    driver = _driver()
    driver.execute.side_effect = [None, None, RuntimeError(SYNTHETIC_MARKER)]
    run = SequentialRun(_settings(tmp_path), DATABASE)
    run.cursor = ReadOnlyCursor(driver)
    run.fetch = Mock(return_value=[])
    run.prompt05_programmable()
    assert run.data["sql_agent_status"] == "READ_FAILED"
    assert run.errors[0]["sanitized_message"] == "READ_FAILED"
    run._write_control_files(final=False)
    run._snapshot_integrity()
    assert load_run(run.root).evidence_availability("sql_agent_jobs").reason == "READ_FAILED"
    assert SYNTHETIC_MARKER not in json.dumps((run.data, run.errors))
    _assert_unpublished(run.root)


def test_current_method_retains_safe_evidence_through_stage_and_consumers(tmp_path):
    settings = replace(_settings(tmp_path), sql_agent_approve_static_lineage=True)
    run = SequentialRun(settings, DATABASE)
    job = _step(f"SELECT {SYNTHETIC_MARKER} FROM dbo.Source")
    values = tuple(job[field] for field in SQL_AGENT_QUERY.columns)
    run.cursor = ReadOnlyCursor(_driver(rows=[values]))
    run.fetch = Mock(return_value=[])
    run.data["tables"] = [{"schema_name": "dbo", "object_name": "Source"}]
    run.prompt05_programmable()
    run.prompt11_lineage()
    run._pipelines()
    run._write_control_files(final=False)
    run._snapshot_integrity()
    snapshot = load_run(run.root)
    assert snapshot.csv(CATALOGUE)[0]["job_name"] == f"Job {JOB_ID}"
    assert snapshot.csv(LINEAGE)[0]["target_object"] == "Source"
    assert snapshot.csv(PIPELINE)[0]["source"] == "School.dbo.Source"
    assert snapshot.evidence_availability("sql_agent_jobs").state == "AVAILABLE_PARTIAL"
    assert not snapshot.evidence_availability("sql_agent_jobs").absence_supported
    client = signed_in_client(make_operator_app(settings=settings))
    relative = run.artifact("SQL_AGENT_JOB_CATALOGUE.csv").relative_to(settings.output_root).as_posix()
    raw = client.get("/raw", query_string={"root": "output", "path": relative})
    assert raw.status_code == 200 and b"command_sha256" in raw.data
    assert SYNTHETIC_MARKER.encode() not in raw.data
    _assert_unpublished(run.root)


def test_dashboard_and_cli_intent_are_explicit_and_default_off(tmp_path):
    settings = replace(_settings(tmp_path), discover_sql_agent_jobs=False, sql_agent_requested=False)
    env_settings = Settings.from_environment(env={"SQL_AGENT_REQUESTED": "true"}, dotenv_path=None)
    assert not env_settings.discover_sql_agent_jobs and not env_settings.sql_agent_requested
    assert not Settings().discover_sql_agent_jobs
    client = signed_in_client(make_operator_app(settings=settings))
    assert b'id="include-sql-agent"' not in client.get("/").data

    enabled = replace(settings, discover_sql_agent_jobs=True)
    app = make_operator_app(settings=enabled)
    client = signed_in_client(app)
    page = client.get("/").data
    assert b'id="include-sql-agent"' in page
    assert b'id="include-sql-agent" checked' not in page
    headers = csrf_headers(client)
    with patch("mssql_database_documenter.web.api.run_all", return_value=[]) as web_run:
        assert client.post("/api/jobs/metadata+logic", json={"include_sql_agent": True}, headers=headers).status_code == 400
        assert client.post("/api/jobs/metadata", json={"database": DATABASE, "include_sql_agent": True}, headers=headers).status_code == 400
        assert client.post("/api/jobs/metadata+logic", json={"database": DATABASE, "include_sql_agent": "true"}, headers=headers).status_code == 400
        started = client.post("/api/jobs/metadata+logic", json={"database": DATABASE, "include_sql_agent": True}, headers=headers)
        assert started.status_code == 202
        app.extensions["documenter_jobs"].wait(started.json["id"], timeout=5)
        assert web_run.call_args.args[0].sql_agent_requested
    with patch.object(Settings, "from_environment", return_value=enabled), patch(
        "mssql_database_documenter.fullrun.run_all", return_value=[]
    ) as cli_run:
        assert main(["--include-sql-agent", "all"]) == 2
        cli_run.assert_not_called()
        assert main(["--database", DATABASE, "--include-sql-agent", "all"]) == 0
        assert cli_run.call_args.args[0].sql_agent_requested


def test_legacy_agent_content_stays_private_in_web_comparison_regeneration_and_handoff(tmp_path):
    settings = _settings(tmp_path)
    source = write_run(settings.output_root, "1")
    other = write_run(settings.output_root, "2")
    original_files = {
        CATALOGUE: [{"job_name": SYNTHETIC_MARKER, "step_id": "1", "command_text_sanitized": SYNTHETIC_MARKER}],
        PIPELINE: [
            {"job_name": "", "origin": "dbo.Ordinary", "source": "dbo.Ordinary", "destination": "UNKNOWN"},
            {"job_name": SYNTHETIC_MARKER, "origin": f"SQL Agent job: {SYNTHETIC_MARKER}", "source": SYNTHETIC_MARKER, "destination": "UNKNOWN"},
        ],
        LINEAGE: [{"source_schema": "SQL_AGENT", "source_type": "SQL_AGENT_STEP", "source_object": SYNTHETIC_MARKER}],
        RISKS: [{"category": "Access or Discovery Limitation", "object_context": "", "observation": "Unavailable", "uncertainty": SYNTHETIC_MARKER}],
        ERRORS: [{"query_name": "sql_agent_jobs", "sanitized_message": SYNTHETIC_MARKER}],
    }
    for relative, rows in original_files.items():
        write_csv(source / relative, tuple(rows[0]), rows)
    object_report = "20_Object_Documentation/Tables/dbo__Fixture.md"
    doc = source / object_report
    doc.parent.mkdir(parents=True)
    doc.write_text(f"# Fixture table\n\n## Lineage\n\n| {SYNTHETIC_MARKER} |\n", encoding="utf-8")
    _seal(source, {"warnings": [SYNTHETIC_MARKER]})
    before = {path.relative_to(source): path.read_bytes() for path in source.rglob("*") if path.is_file()}
    snapshot = load_run(source)
    assert snapshot.csv(CATALOGUE) == []
    assert snapshot.evidence_availability("sql_agent_jobs").state == "UNKNOWN_LEGACY"
    assert len(snapshot.csv(PIPELINE)) == 1
    result = compare_run_paths([snapshot, load_run(other)])
    assert SYNTHETIC_MARKER not in json.dumps(result)
    comparison = export_comparison(result, tmp_path / "comparison")
    _assert_unpublished(comparison["json"].parent)
    regenerated = regenerate_reports(snapshot, settings.output_root)
    _assert_unpublished(regenerated["destination"])
    handoff = create_git_export(source, output_root=settings.output_root, git_export_root=settings.git_export_root)
    _assert_unpublished(handoff)

    client = signed_in_client(make_operator_app(settings=settings))
    for relative in [*original_files, "00_Run_Metadata/manifest.json", object_report]:
        for route in ("/file", "/raw", "/download"):
            response = client.get(route, query_string={"root": "output", "path": f"{DATABASE}/run_1/{relative}"})
            assert response.status_code == (403 if relative == CATALOGUE else 200)
            assert SYNTHETIC_MARKER.encode() not in response.data
            if relative == PIPELINE:
                assert b"dbo.Ordinary" in response.data
            response.close()
    assert {path.relative_to(source): path.read_bytes() for path in source.rglob("*") if path.is_file()} == before
