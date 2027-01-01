import csv
from itertools import product
import io
import json
from pathlib import Path

import pytest

from mssql_database_documenter.comparison import compare_run_paths, load_run
from mssql_database_documenter.comparison.exporters import export_comparison
from mssql_database_documenter.config import Settings
from mssql_database_documenter.csv_contract import (
    CSV_REPRESENTATION, CSV_REPRESENTATION_FIELD, CsvContractError,
    decode_cell, encode_cell, read_records, read_table,
)
from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.report_regeneration import regenerate_reports
from mssql_database_documenter.runtime import write_csv
from test_git_export_policy import (
    finalize_source_run, refresh_staged_checksums, reviewed_cases, sample_run, typed_profile_run, write_publication_review,
)
from test_indirect_dependency_proof import _catalogues, _column, _run
from test_report_regeneration import _hashes
from web_test_support import make_operator_app, signed_in_client


FORMULA_SHAPED = ("=1+1", " +1+1", "-1+1", "@1", "\t=1+1", "\r\n=1+1", "\ufeff=1+1",
                  "\u200b=1+1", "\u00a0=1+1", "\uff1d1+1", "\u22121+1", "'=1+1")
TABLE = Path("04_Tables/TABLE_CATALOGUE.csv")
PROFILE = Path("13_Data_Profiling/COLUMN_PROFILE.csv")
VALUES = Path("13_Data_Profiling/LOW_CARDINALITY_VALUES.csv")


def _cells(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle, strict=True))


def _response_cells(response):
    return list(csv.reader(io.StringIO(response.data.decode("utf-8-sig"), newline=""), strict=True))


def _client(base):
    return signed_in_client(make_operator_app(settings=Settings(
        output_root=base / "output", git_export_root=base / "git",
    )))


def _export(base, source, **kwargs):
    return create_git_export(source, output_root=base / "output", git_export_root=base / "git", **kwargs)


def test_runtime_csv_round_trip_with_exact_logical_headers_and_values(tmp_path):
    ordinary = ("-17", "-42.00000000000000000001", "-1e-9", "2026-11-01T12:00:00+05:30",
                "00017", "ordinary, \"quoted\"\ntext", "O'Brien", "\u03a9")
    special = (*FORMULA_SHAPED, "sep=,", "CSV-TEXT-v1:PTErMQ==", "\x00text")
    path = tmp_path / "evidence.csv"
    headers = ("=2+2", "LogicalText")
    rows = [{headers[0]: str(index), headers[1]: value} for index, value in enumerate((*special, *ordinary))]
    write_csv(path, headers, rows, spreadsheet=True, strict_rows=True)
    stored = _cells(path)
    assert stored[0] == [encode_cell(headers[0]), headers[1]]
    assert all(row[1].startswith("CSV-TEXT-v1:") for row in stored[1:len(special) + 1])
    assert [row[1] for row in stored[len(special) + 1:]] == list(ordinary)
    assert read_table(path, spreadsheet=True) == (headers, rows)
    before = path.read_bytes()
    write_csv(path, *read_table(path, spreadsheet=True), spreadsheet=True, strict_rows=True)
    assert path.read_bytes() == before
    with pytest.raises(CsvContractError, match="CSV_ROW_WIDTH"):
        write_csv(path, headers, [rows[0], {headers[0]: "1"}], spreadsheet=True, strict_rows=True)
    assert path.read_bytes() == before
    assert tuple(tmp_path.iterdir()) == (path,)
    with pytest.raises(CsvContractError, match="CSV_INVALID_SHEET_TOKEN"):
        decode_cell("CSV-TEXT-v1:!")
    with pytest.raises(CsvContractError, match="CSV_NONCANONICAL_SHEET_TOKEN"):
        decode_cell("CSV-TEXT-v1:QQ==")


@pytest.mark.parametrize("headers", [("Value", "Value"), ("Value", "value"), ("Value", "\uff36alue")])
def test_dynamic_sample_stops_before_query_for_ambiguous_projected_names(tmp_path, headers):
    catalogue = _catalogues()
    obj = catalogue["tables"][0]
    catalogue["columns"][:2] = [_column(obj, header, index) for index, header in enumerate(headers, 1)]
    run, _, calls = _run(tmp_path, catalogue)
    run.prompt08_samples()
    row = next(row for row in run.data["sample_index"] if row["object_name"] == "BaseFixture")
    assert row["status"] == "SKIPPED_INVALID_SAMPLE_CSV_HEADER"
    assert row["eligibility_reason"].startswith("CSV_DUPLICATE_HEADER")
    assert all("BaseFixture" not in sql for sql in calls)
    assert not (run.root / "14_Samples/dbo__BaseFixture.csv").exists()


@pytest.mark.parametrize(("columns", "values", "reason"), [
    (("LookupId",), ("=1+1",), ""),
    (("LookupId", "LookupId"), ("=1+1", "second"), "CSV_SAMPLE_RESULT_HEADER"),
    (("LookupId",), ("=1+1", "second"), "CSV_SAMPLE_RESULT_WIDTH"),
])
def test_dynamic_sample_checks_cursor_result_and_browser_delivery(tmp_path, columns, values, reason):
    run, driver, _ = _run(tmp_path, _catalogues())
    existing_execute = driver.execute.side_effect

    def execute(sql):
        existing_execute(sql)
        if sql.startswith("SELECT TOP (3)") and "BaseFixture" in sql:
            driver.description = [(column,) for column in columns]
            driver.fetchall.return_value = [values]

    driver.execute.side_effect = execute
    run.prompt08_samples()
    artifact = run.root / "14_Samples/dbo__BaseFixture.csv"
    row = next(row for row in run.data["sample_index"] if row["object_name"] == "BaseFixture")
    if reason:
        assert row["status"] == "FAILED_SAMPLE_CSV_RESULT"
        assert row["eligibility_reason"] == reason
        assert not artifact.exists()
    else:
        assert row["status"] == "SAMPLED"
        original = artifact.read_bytes()
        fields, samples = read_table(artifact)
        assert fields == ("LookupId",) and len(samples) == 1
        query = {"path": artifact.relative_to(tmp_path / "output").as_posix()}
        client = _client(tmp_path)
        for route in ("/raw", "/download"):
            with client.get(route, query_string=query) as response:
                assert response.status_code == 200
                assert response.headers["X-Documenter-CSV-Representation"] == CSV_REPRESENTATION
                assert _response_cells(response) == [[fields[0]], [encode_cell(samples[0][fields[0]])]]
        assert artifact.read_bytes() == original


def test_dynamic_sample_header_remains_logical_until_dashboard_download(tmp_path):
    catalogue = _catalogues()
    header = "=1+1"
    catalogue["columns"][0] = _column(catalogue["tables"][0], header, 1)
    catalogue["primary_keys"][0]["column_name"] = header
    run, driver, _ = _run(tmp_path, catalogue)
    existing_execute = driver.execute.side_effect

    def execute(sql):
        existing_execute(sql)
        if sql.startswith("SELECT TOP (3)") and "BaseFixture" in sql:
            driver.description = [(header,)]
            driver.fetchall.return_value = [(7,)]

    driver.execute.side_effect = execute
    run.prompt08_samples()
    artifact = run.root / "14_Samples/dbo__BaseFixture.csv"
    assert read_table(artifact)[0] == (header,)
    query = {"path": artifact.relative_to(tmp_path / "output").as_posix()}
    with _client(tmp_path).get("/download", query_string=query) as response:
        assert response.status_code == 200
        assert _response_cells(response)[0] == [encode_cell(header)]


@pytest.mark.parametrize(("sample_policy", "profile_policy"), tuple(product(
    ("exclude", "masked_only"), ("mask_unknown_text", "aggregate_only"),
)))
def test_actual_git_policy_matrix_has_safe_dynamic_headers_and_cells(tmp_path, sample_policy, profile_policy):
    source, sample = sample_run(tmp_path)
    write_csv(source / TABLE, ("schema_name", "object_name"), [{"schema_name": "dbo", "object_name": "=1+1"}])
    write_csv(sample, ("=2+2", "StudentId"), [{"=2+2": " +1+1", "StudentId": -17}])
    finalize_source_run(source)
    original = _hashes(source)
    result = _export(tmp_path, source, sample_policy=sample_policy, profile_value_policy=profile_policy)
    manifest = json.loads((result / "00_Run_Metadata/manifest.json").read_text(encoding="utf-8"))
    assert manifest["csv_representation"] == manifest["git_export"]["csv_representation"] == CSV_REPRESENTATION
    assert _cells(result / TABLE)[1][1] == encode_cell("=1+1")
    assert read_table(result / TABLE, spreadsheet=True)[1] == read_table(source / TABLE)[1]
    exported = result / sample.relative_to(source)
    if sample_policy == "masked_only":
        assert _cells(exported)[0] == [encode_cell("=2+2"), "StudentId"]
        fields, rows = read_table(exported, spreadsheet=True)
        assert fields == ("=2+2", "StudentId")
        assert all(value.startswith("[PUBMASK:") for value in rows[0].values())
    else:
        assert not exported.exists()
    assert audit_run_evidence(result, require_git_export_policy=True).passed
    assert _hashes(source) == original


@pytest.mark.parametrize(("location", "code"), [
    ("header", "CSV_UNENCODED_SHEET_TEXT"), ("cell", "CSV_UNENCODED_SHEET_TEXT"),
    ("width", "CSV_ROW_WIDTH"), ("collision", "CSV_DUPLICATE_HEADER"),
])
def test_independent_publication_audit_rejects_malformed_spreadsheet_after_rehash(tmp_path, location, code):
    source, sample = sample_run(tmp_path)
    published = _export(tmp_path, source, sample_policy="masked_only")
    path = published / sample.relative_to(source)
    stored = _cells(path)
    if location == "header":
        stored[0][0] = "=1+1"
    elif location == "cell":
        stored[1][0] = "\u00a0=1+1"
    elif location == "collision":
        stored[0][1] = stored[0][0].swapcase()
    else:
        stored[1].append("extra")
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle).writerows(stored)
    refresh_staged_checksums(published)
    result = audit_run_evidence(published, require_git_export_policy=True)
    assert not result.passed
    assert any(code in violation for violation in result.violations)


@pytest.mark.parametrize("bad_rows", [(("Value", "\uff36alue"), ("1", "2")), (("Value",), ("1", "2"))])
def test_git_export_rejects_malformed_sample_without_partial_publication(tmp_path, bad_rows):
    source, sample = sample_run(tmp_path)
    with sample.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle).writerows(bad_rows)
    finalize_source_run(source)
    original = _hashes(source)
    with pytest.raises(GitExportError, match="malformed"):
        _export(tmp_path, source, sample_policy="masked_only")
    assert not (tmp_path / "git").exists() or not any((tmp_path / "git").rglob("*"))
    assert _hashes(source) == original


def test_legacy_preview_and_current_git_download_preserve_logical_representation(tmp_path):
    source, _ = sample_run(tmp_path)
    legacy = "'=1+1"
    literal = "CSV-TEXT-v1:PTErMQ=="
    headers = ("schema_name", "object_name")
    logical = [{"schema_name": "dbo", "object_name": value} for value in (legacy, literal, "\uff1d1+1")]
    write_csv(source / TABLE, headers, logical)
    finalize_source_run(source)
    original = _hashes(source)
    exported = _export(tmp_path, source)
    client = _client(tmp_path)
    for root, parent, path in (
        ("output", tmp_path / "output", source / TABLE),
        ("git_export", tmp_path / "git", exported / TABLE),
    ):
        query = {"root": root, "path": path.relative_to(parent).as_posix()}
        with client.get("/file", query_string=query) as preview:
            assert preview.status_code == 200
            assert literal.encode("utf-8") in preview.data
            assert b"=1+1" in preview.data
        for route in ("/raw", "/download"):
            with client.get(route, query_string=query) as response:
                assert response.status_code == 200
                assert response.headers["X-Documenter-CSV-Representation"] == CSV_REPRESENTATION
                fields, records = read_records(io.StringIO(response.data.decode("utf-8-sig"), newline=""), spreadsheet=True)
                assert fields == headers
                assert list(records) == [tuple(row.values()) for row in logical]
                assert _response_cells(response)[1:] == [["dbo", encode_cell(row["object_name"])] for row in logical]
    assert _hashes(source) == original
    (exported / TABLE).write_text("schema_name,object_name\ndbo,=1+1\n", encoding="utf-8")
    with client.get("/download", query_string=query) as response:
        assert response.status_code == 403
    bad = source / "bad-width.csv"
    bad.write_text("Header\n=1+1,extra\n", encoding="utf-8")
    for route in ("/file", "/raw", "/download"):
        with client.get(route, query_string={"path": bad.relative_to(tmp_path / "output").as_posix()}) as response:
            assert response.status_code == 403
            assert b"=1+1" not in response.data


def test_comparison_and_regeneration_use_exact_logical_csv_without_rewriting(tmp_path):
    source = typed_profile_run(tmp_path, reviewed_cases([{
        "column_name": "=1+1", "base_type": "int", "precision": 10, "minimum_value": "-17",
        "maximum_value": "-1", "distribution_value": "-17", "serialization": "EXACT_INTEGER_TEXT",
    }, {
        "column_name": "DateValue", "base_type": "date", "minimum_value": "2026-01-01",
        "maximum_value": "2026-02-01", "serialization": "ISO_8601",
        "category": "Non-sensitive", "evidence": "OVERRIDE: reviewed synthetic date fixture",
    }]))
    write_csv(source / TABLE, ("schema_name", "object_name"), [{"schema_name": "dbo", "object_name": "=2+2"}])
    finalize_source_run(source)
    original = _hashes(source)
    review = write_publication_review(source, tmp_path / "review.json")
    publication = _export(tmp_path, source, profile_value_policy="mask_unknown_text", value_review_file=review)
    assert any(
        row["column_name"] == "DateValue" and row["minimum_value"] == "2026-01-01"
        for row in read_table(publication / PROFILE, spreadsheet=True)[1]
    )
    for path, name, value in ((PROFILE, "minimum_value", "-17"), (VALUES, "value", "-17")):
        _, rows = read_table(publication / path, spreadsheet=True)
        assert any(row["column_name"] == "=1+1" and row[name] == value for row in rows)
    comparison = compare_run_paths([str(source), str(publication)])
    outputs = export_comparison(comparison, tmp_path / "output")
    document = json.loads(outputs["json"].read_text(encoding="utf-8"))
    fields, records = read_table(outputs["csv"], spreadsheet=True)
    assert CSV_REPRESENTATION_FIELD in fields
    assert document[CSV_REPRESENTATION_FIELD] == CSV_REPRESENTATION
    for category in ("tables", "column_profiles"):
        csv_rows = [row for row in records if row["category"] == category]
        json_rows = document["categories"][category]["rows"]
        assert csv_rows
        assert [json.loads(row["identity"]) for row in csv_rows] == [row["identity"] for row in json_rows]
        assert [json.loads(row["runs"]) for row in csv_rows] == [row["runs"] for row in json_rows]
    with _client(tmp_path).get("/download", query_string={"path": outputs["csv"].relative_to(tmp_path / "output").as_posix()}) as response:
        assert response.status_code == 200
        assert response.data == outputs["csv"].read_bytes()
    regeneration = regenerate_reports(load_run(source), tmp_path / "output")
    regenerated_files = _hashes(regeneration["destination"])
    assert not any(name.endswith(".csv") for name in regenerated_files)
    assert "TABLE_CATALOGUE.csv" in regeneration["markdown"].read_text(encoding="utf-8")
    assert _hashes(source) == original

