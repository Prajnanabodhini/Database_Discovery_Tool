"""Focused boundary checks for the v3.1.4 regression inventory."""

from contextlib import contextmanager
import json
from pathlib import Path

import pytest

from mssql_database_documenter.config import Settings
from mssql_database_documenter.csv_contract import CSV_REPRESENTATION
from mssql_database_documenter.lineage.agent import RAW_COMMAND_FIELD, analyze_agent_steps
from test_agent_lineage import DATABASE, _step
from web_test_support import csrf_headers, make_operator_app, signed_in_client


@pytest.mark.parametrize("route", ["/raw", "/download"])
@pytest.mark.parametrize("extension", [".txt", ".csv"])
def test_http_response_modes_keep_artifact_authority_and_release_handles(tmp_path, monkeypatch, route, extension):
    output = tmp_path / "output"
    output.mkdir()
    relative = f"ordinary-fixture{extension}"
    content = b"name,value\r\nFixture,42\r\n" if extension == ".csv" else b"ordinary fixture bytes"
    (output / relative).write_bytes(content)
    app = make_operator_app(settings=Settings(output_root=output, git_export_root=tmp_path / "git"), testing=False)
    browser = app.extensions["documenter_browser"]
    original = browser.file
    events = []

    @contextmanager
    def counted_file(*args, **kwargs):
        with original(*args, **kwargs) as item:
            events.append("opened")
            try:
                yield item
            finally:
                events.append("released")

    monkeypatch.setattr(browser, "file", counted_file)
    client = signed_in_client(app)
    query = {"root": "output", "path": relative}
    with client.get(route, query_string=query) as response:
        assert response.status_code == 200 and b"fixture" in response.data.lower()
        assert response.headers["Cache-Control"] == "no-store"
        if extension == ".csv":
            assert response.headers["X-Documenter-CSV-Representation"] == CSV_REPRESENTATION
        size = response.content_length
    with client.head(route, query_string=query) as response:
        assert response.status_code == 200 and response.data == b""
        assert response.content_length == size
        assert response.headers["Cache-Control"] == "no-store"
    with client.get(route, query_string=query, headers={"Range": "bytes=0-3"}) as response:
        assert response.status_code == 206 and len(response.data) == 4
        assert response.headers["Content-Range"] == f"bytes 0-3/{size}"
    with client.get(route, query_string=query, headers={"Range": "bytes=50000-50001"}) as response:
        assert response.status_code == 416
        assert b"ordinary fixture bytes" not in response.data and b"Fixture,42" not in response.data
    assert events == ["opened", "released"] * 4
    assert client.post("/logout", headers=csrf_headers(client)).status_code == 303
    for method in ("GET", "HEAD"):
        with client.open(route, method=method, query_string=query, headers={"Range": "bytes=0-3"}) as response:
            assert response.status_code == 303 and response.location == "/login"
    assert events == ["opened", "released"] * 4
    assert (output / relative).read_bytes() == content


@pytest.mark.parametrize(("subsystem", "text", "classification", "external", "dynamic", "target_tokens"), [
    ("TSQL", "SELECT Value FROM RemoteFixture.dbo.FixtureRows", "TSQL_OPAQUE", False, False, ("RemoteFixture", "FixtureRows")),
    ("TSQL", "SELECT Value FROM OPENQUERY(FixtureProvider, 'FixtureArgument')", "TSQL_OPAQUE", False, False, ("FixtureProvider", "FixtureArgument")),
    ("TSQL", "EXEC sys.sp_executesql N'SELECT 1 AS FixtureAlias'", "DYNAMIC_TSQL_OPAQUE", False, True, ("FixtureAlias",)),
    ("POWERSHELL", "FixturePowerShellArgument", "POWERSHELL_OPAQUE", True, False, ("FixturePowerShellArgument",)),
    ("CMDEXEC", "FixtureCommandArgument", "CMDEXEC_OPAQUE", True, False, ("FixtureCommandArgument",)),
    ("SSIS", "FixturePackageArgument", "SSIS_OPAQUE", True, False, ("FixturePackageArgument",)),
], ids=("three-part", "opaque-provider", "dynamic-tsql", "powershell", "cmdexec", "ssis"))
def test_agent_opaque_steps_keep_structural_evidence_without_targets(subsystem, text, classification, external, dynamic, target_tokens):
    step = _step(text, subsystem)
    jobs, references, edges = analyze_agent_steps([step], database=DATABASE, catalog={("dbo", "FixtureRows"): "tables"})
    job, = jobs
    reference, = references
    edge, = edges
    assert job["command_classification"] == classification
    assert job["command_sha256"] == step["command_sha256"].upper()
    assert job["dynamic_sql_opaque"] is reference["dynamic_sql_opaque"] is edge["dynamic_sql_opaque"] is dynamic
    assert reference["external_reference"] is edge["external_dependency"] is external
    assert reference["operation"] == edge["operation"] == "OPAQUE"
    assert reference["reference_kind"] == ("DYNAMIC_SQL" if dynamic else "OPAQUE")
    assert edge["classification"] == "OPAQUE_STEP"
    assert edge["source"] == edge["destination"] == "UNKNOWN"
    assert reference["evidence_class"] == edge["evidence_class"] == "INFERENCE"
    assert all(not reference[key] for key in ("target_server", "target_database", "target_schema", "target_object"))
    assert RAW_COMMAND_FIELD not in job and "command_text_sanitized" not in job
    assert all(token not in json.dumps((jobs, references, edges)) for token in target_tokens)


def test_agent_analyzer_has_no_execution_primitives():
    path = Path(__file__).resolve().parents[1] / "src/mssql_database_documenter/lineage/agent.py"
    source = path.read_text(encoding="utf-8")
    for forbidden in ("subprocess", "os.system", "Popen(", "shell=True", "pyodbc"):
        assert forbidden not in source
