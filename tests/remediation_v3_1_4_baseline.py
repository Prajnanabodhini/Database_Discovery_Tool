"""Explicitly selected v3.1.4 baseline probes.

The ordinary offline gate does not discover this file. Selected assertions
describe the upcoming contract and may fail against the pinned v3.1.3 baseline.
All files, inputs and boundary mocks are synthetic.
"""

import csv
import hashlib
from pathlib import Path
import tomllib
from unittest.mock import Mock

from flask import Flask
import pytest
from werkzeug.exceptions import BadRequest

from mssql_database_documenter import __version__
from mssql_database_documenter.comparison.availability import CATEGORY_CONTRACTS, infer_availability
from mssql_database_documenter.comparison.diff import compare_rows
from mssql_database_documenter.comparison.isolated import compare_run_paths_isolated
from mssql_database_documenter.comparison.loaders import RunSnapshot, load_run
from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.git_export import _sanitize_profile_values
from mssql_database_documenter.lineage.agent import RAW_COMMAND_FIELD, analyze_agent_steps
from mssql_database_documenter.profiling.read_safety import DataReadProofContext, evaluate_data_read_safety
from mssql_database_documenter.programmable_queries import SQL_AGENT_QUERY
from mssql_database_documenter.publication_contract import project_csv
from mssql_database_documenter.runtime import write_csv
from mssql_database_documenter.web.file_browser import FileBrowser, PathSecurityError
from mssql_database_documenter.web.security import protect_request


def test_db01_browser_rejects_unknown_root_and_admits_a_contained_file(tmp_path):
    output = tmp_path / "output"
    output.mkdir()
    note = output / "note.txt"
    note.write_text("Synthetic note", encoding="utf-8")
    browser = FileBrowser(output, tmp_path / "git_export")

    with pytest.raises(PathSecurityError, match="Unknown file root"):
        browser.resolve("unknown", note.name)
    assert browser.resolve("output", note.name) == note.resolve()


def test_db02_loopback_request_guard_checks_host_before_request_work():
    app = Flask(__name__)

    with app.test_request_context("/help", base_url="http://fixture.invalid"):
        with pytest.raises(BadRequest, match="not loopback"):
            protect_request()
    with app.test_request_context("/help", base_url="http://127.0.0.1"):
        protect_request()


def test_db03_run_admission_requires_a_manifest(tmp_path):
    run_root = tmp_path / "fixture-run"
    metadata = run_root / "00_Run_Metadata"
    metadata.mkdir(parents=True)

    with pytest.raises(ValueError, match="manifest"):
        load_run(run_root)

def test_db04_static_agent_evidence_keeps_a_digest_and_reference_without_body():
    command = "SELECT Value FROM dbo.Fixture"
    jobs, references, _ = analyze_agent_steps([{
        "job_name": "Synthetic job",
        "step_id": 1,
        "subsystem": "TSQL",
        RAW_COMMAND_FIELD: command,
    }])

    assert jobs[0]["command_sha256"].lower() == hashlib.sha256(command.encode("utf-8")).hexdigest()
    assert any(row["target_object"] == "Fixture" for row in references)
    assert RAW_COMMAND_FIELD not in jobs[0]
    assert not jobs[0].get("command_text_sanitized")


def test_db05_default_transport_requests_encryption_and_certificate_validation():
    settings = Settings.from_environment(env={}, dotenv_path=None)

    assert (settings.encrypt, settings.trust_server_certificate) == (True, False)


def test_db06_csv_projection_rejects_duplicate_headers_before_writing(tmp_path):
    source = tmp_path / "source.csv"
    target = tmp_path / "derivative.csv"
    source.write_text("Label,label\nalpha,beta\n", encoding="utf-8")

    with pytest.raises(ValueError, match="duplicate headers"):
        project_csv(source, target, ("Label",))
    assert not target.exists()


def test_db06_csv_projection_preserves_ordinary_structural_fields(tmp_path):
    source = tmp_path / "source.csv"
    target = tmp_path / "derivative.csv"
    write_csv(source, ("Label", "Count"), [{"Label": "Fixture", "Count": "12"}])

    count, selected, dropped = project_csv(source, target, ("Label", "Count"))

    assert (count, selected, dropped) == (1, ("Label", "Count"), ())
    with target.open(encoding="utf-8-sig", newline="") as handle:
        assert list(csv.DictReader(handle)) == [{"Label": "Fixture", "Count": "12"}]


def test_db07_agent_scope_defaults_to_disabled_without_explicit_intent():
    settings = Settings.from_environment(env={}, dotenv_path=None)

    assert not settings.discover_sql_agent_jobs


def test_db07_disabled_agent_never_reaches_the_metadata_fetch_boundary(tmp_path):
    settings = Settings.from_environment(
        env={
            "MSSQL_DATABASE": "FixtureDb",
            "DISCOVERY_MODE": "metadata+logic",
            "DISCOVER_SQL_AGENT_JOBS": "false",
            "OUTPUT_ROOT": str(tmp_path / "output"),
        },
        dotenv_path=None,
    )
    run = SequentialRun(settings, "FixtureDb")
    run.fetch = Mock(return_value=[])

    run.prompt05_programmable()

    assert run.fetch.call_count > 0
    assert all(call.args[0] != SQL_AGENT_QUERY for call in run.fetch.call_args_list)
    assert run.data["sql_agent_jobs"] == []


def test_db08_invalid_comparison_count_stops_before_the_worker(tmp_path, monkeypatch):
    spawn = Mock(side_effect=AssertionError("Worker started for invalid comparison count"))
    monkeypatch.setattr("mssql_database_documenter.comparison.isolated.subprocess.run", spawn)
    snapshot = RunSnapshot("Fixture", tmp_path, "output", {}, {})

    with pytest.raises(ValueError, match="two or three"):
        compare_run_paths_isolated([snapshot])
    spawn.assert_not_called()


def test_db09_unproved_profile_value_is_transformed_in_the_staged_copy(tmp_path):
    artifact = tmp_path / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
    write_csv(
        artifact,
        ("schema_name", "object_name", "column_name", "minimum_value"),
        [{"schema_name": "dbo", "object_name": "Fixture", "column_name": "Measure", "minimum_value": "17"}],
    )

    masked, omitted, _ = _sanitize_profile_values(
        tmp_path, policy="mask_unknown_text", salt="synthetic-seed", evidence={},
    )

    assert masked + omitted == 1
    with artifact.open(encoding="utf-8-sig", newline="") as handle:
        assert next(csv.DictReader(handle))["minimum_value"] != "17"


def test_r01_missing_column_evidence_denies_a_requested_projection():
    decision = evaluate_data_read_safety(
        current_database="FixtureDb",
        schema_name="dbo",
        object_name="Fixture",
        object_id=1,
        tables=({"schema_name": "dbo", "object_name": "Fixture", "object_id": 1, "object_type": "USER_TABLE"},),
        proof_context=DataReadProofContext(read_kind="sample", projected_columns=("Value",)),
        catalog_completeness={
            "objects": True, "columns": False, "dependencies": True, "synonyms": True,
            "external_tables": True, "security_predicates": True,
        },
    )

    assert not decision.allowed
    assert "INCOMPLETE_SAFETY_CATALOGUE_COLUMNS" in decision.reasons


def test_r02_missing_metric_observation_does_not_produce_a_numeric_delta():
    rows = compare_rows(
        {"A": [{"name": "Fixture", "count": ""}], "B": [{"name": "Fixture", "count": "2"}]},
        key_fields=("name",),
        compare_fields=("count",),
        numeric_fields=("count",),
        availability={"A": False, "B": True},
    )

    assert len(rows) == 1
    assert rows[0]["status"] == "NOT_COMPARABLE"
    delta = rows[0].get("numeric_deltas", {}).get("count", {})
    assert delta.get("B_MINUS_A") is None
    assert delta.get("B_MINUS_A_PERCENT") is None


def test_r03_header_only_catalogue_without_scope_cannot_prove_absence(tmp_path):
    paths, stage = CATEGORY_CONTRACTS["columns"]
    for relative in paths:
        write_csv(tmp_path / relative, ("column_name",), [])

    decision = infer_availability(
        tmp_path,
        "columns",
        {"stages": [{"stage": stage, "status": "PASS"}]},
        {"status": "COMPLETED"},
        visibility_scope="UNKNOWN",
    )

    assert not decision.absence_supported


def test_d01_source_and_package_version_metadata_agree():
    manifest = Path(__file__).resolve().parents[1] / "pyproject.toml"
    assert tomllib.loads(manifest.read_text(encoding="utf-8"))["project"]["version"] == __version__

