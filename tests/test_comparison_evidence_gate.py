from decimal import Decimal
import json

import pytest

from mssql_database_documenter.comparison import compare_run_paths, compare_run_paths_isolated, load_run, row_matches_status
from mssql_database_documenter.comparison.availability import SCHEMA_VERSION
from mssql_database_documenter.config import Settings
from mssql_database_documenter.csv_contract import read_table
from mssql_database_documenter.lineage.static_sql import static_definition
from test_comparison import write_csv, write_profile_contract, write_run
from test_partial_profile_evidence import file_hashes, profile_row
from web_test_support import csrf_headers, make_operator_app, signed_in_client


SIZE = "04_Tables/TABLE_SIZE_PROFILE.csv"
SHAPE = "04_Tables/TABLE_SHAPE_PROFILE.csv"
COLUMNS = "05_Columns/COLUMN_CATALOGUE.csv"
VIEWS = "08_Views/VIEW_CATALOGUE.csv"
PROCEDURES = "09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv"
TRIGGERS = "11_Triggers/TRIGGER_CATALOGUE.csv"
METRICS = "02_Server_Database/DATABASE_SUMMARY_METRICS.json"
PROFILE = "13_Data_Profiling/COLUMN_PROFILE.csv"
KEY = {"schema_name": "dbo", "object_name": "T"}


def _size(name="T", count="0", kind="EXACT"):
    return {**KEY, "object_name": name, "row_count": count, "row_count_type": kind,
            "reserved_kb": "10", "used_kb": "8", "data_kb": "4"}


def _shape():
    return {**_size(), "column_count": 1, "nullable_columns": 0, "identity_columns": 0, "computed_columns": 0}


def _column():
    return {**KEY, "column_name": "K", "data_type": "int", "max_length": "4", "precision": "10",
            "scale": "0", "is_nullable": "0", "is_identity": "0", "is_computed": "0"}


def _definition(sql="SELECT 1"):
    return {**KEY, **static_definition({"definition": sql})}


def _runs(tmp_path, count=2):
    return [write_run(tmp_path / "output", str(index), "School") for index in range(1, count + 1)]


def _compared(runs):
    return compare_run_paths([load_run(run) for run in runs])


def _assert_rejected(category):
    rows = category["rows"]
    assert category["availability_evidence"]["A"]["state"] == "FAILED"
    assert not category["availability_evidence"]["A"]["absence_supported"]
    assert rows
    for row in rows:
        assert row["status"] == "NOT_COMPARABLE"
        assert row["runs"]["A"] is None
        assert not row.get("definition_diffs")
        assert all(
            data["A"] is None and data["B_MINUS_A"] is None and data["B_MINUS_A_PERCENT"] is None
            for data in row.get("numeric_deltas", {}).values()
        )
        assert not row_matches_status(row, "CHANGED_ONLY")


@pytest.mark.parametrize(("path", "categories", "record"), [
    (SIZE, ("row_counts", "table_sizes"), _size),
    (SHAPE, ("table_shapes",), _shape),
    (COLUMNS, ("columns", "data_types"), _column),
    (PROCEDURES, ("procedures", "definition_hashes"), _definition),
    (VIEWS, ("views", "definition_hashes"), _definition),
    ("03_Schemas/SCHEMA_CATALOGUE.csv", ("schemas",), lambda: {"schema_name": "dbo", "owner_name": "owner"}),
])
def test_duplicate_artifacts_contribute_no_comparison_payload(tmp_path, path, categories, record):
    runs = _runs(tmp_path)
    first, second = record(), record()
    # Keep the identity and vary a non-key value when possible.
    if path in {PROCEDURES, VIEWS}:
        second = _definition("SELECT 2")
    elif "row_count" in second:
        second["row_count"] = "21"
    elif "precision" in second:
        second["precision"] = "12"
    write_csv(runs[0], path, [first, second])
    write_csv(runs[1], path, [first])
    result = _compared(runs)
    for category in categories:
        _assert_rejected(result["categories"][category])


def test_profile_duplicate_and_false_persisted_complete_are_rejected(tmp_path):
    runs = _runs(tmp_path)
    common = profile_row("K")
    for root in runs:
        write_profile_contract(root, [common])
    fields, profile = read_table(runs[0] / PROFILE)
    write_csv(runs[0], PROFILE, [profile[0], {**profile[0], "null_percent": "10"}], list(fields))
    result = _compared(runs)
    _assert_rejected(result["categories"]["column_profiles"])


@pytest.mark.parametrize("corruption", ["width", "blank-identity", "claimed-complete-after-failure"])
def test_bad_csv_or_failed_stage_survives_as_explicit_uncertainty(tmp_path, corruption):
    runs = _runs(tmp_path)
    for root in runs:
        write_csv(root, SIZE, [_size(count="5")])
    if corruption == "width":
        with (runs[0] / SIZE).open("a", encoding="utf-8") as handle:
            handle.write("dbo,T,0,EXACT,10,8,4,extra\n")
    elif corruption == "blank-identity":
        write_csv(runs[0], SIZE, [_size(name=" ")])
    else:
        meta = runs[0] / "00_Run_Metadata"
        manifest = json.loads((meta / "manifest.json").read_bytes())
        manifest["stages"] = [{"stage": "table_size_shape", "status": "FAILED"}]
        (meta / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        (meta / "EVIDENCE_AVAILABILITY.json").write_text(json.dumps({
            "schema_version": SCHEMA_VERSION, "categories": {"row_counts": {
                "state": "AVAILABLE_COMPLETE", "artifact_present": True, "observed_supported": True,
                "absence_supported": True, "visibility_scope": "scope:test",
            }},
        }), encoding="utf-8")
    _assert_rejected(_compared(runs)["categories"]["row_counts"])


def test_shape_only_compares_addressable_metrics(tmp_path):
    runs = _runs(tmp_path)
    fields = list(_shape())
    write_csv(runs[0], SHAPE, [{**_shape(), "row_count": 12, "row_count_type": "ESTIMATED",
                              "nullable_columns": ""}], fields)
    write_csv(runs[1], SHAPE, [{**_shape(), "row_count": 14, "column_count": 3,
                              "nullable_columns": "invalid"}], fields)
    result = _compared(runs)["categories"]["table_shapes"]["rows"][0]
    assert result["status"] == "CHANGED_PARTIAL"
    assert result["numeric_deltas"]["row_count"]["B_MINUS_A"] is None
    assert result["numeric_deltas"]["nullable_columns"]["B_MINUS_A"] is None
    assert result["field_comparisons"]["A_TO_B"]["nullable_columns"]["right_state"] == "INVALID_METRIC"
    assert result["numeric_deltas"]["column_count"]["B_MINUS_A"] == 2


def test_summary_json_types_precision_and_malformed_values(tmp_path):
    runs = _runs(tmp_path)
    metrics = [
        '{"count": 9007199254740993, "metric": 1.00000000000000000001, "zero": 0, "blank": null, "typed": false}',
        '{"count": 9007199254740994, "metric": 1.00000000000000000002, "zero": 5, "blank": null, "typed": 0}',
    ]
    for root, document in zip(runs, metrics, strict=True):
        path = root / METRICS
        path.parent.mkdir()
        path.write_text(document, encoding="utf-8")
    rows = {row["identity"]["metric"]: row for row in _compared(runs)["categories"]["database_summary"]["rows"]}
    assert rows["count"]["numeric_deltas"]["value"]["A"] == "9007199254740993"
    assert rows["count"]["numeric_deltas"]["value"]["B_MINUS_A"] == 1
    assert Decimal(str(rows["count"]["numeric_deltas"]["value"]["B_MINUS_A_PERCENT"])) > 0
    assert Decimal(str(rows["metric"]["numeric_deltas"]["value"]["B_MINUS_A"])) == Decimal("0.00000000000000000001")
    assert rows["zero"]["numeric_deltas"]["value"]["B_MINUS_A_PERCENT"] is None
    assert rows["zero"]["numeric_deltas"]["value"]["B_MINUS_A"] == 5
    for name in ("blank", "typed"):
        assert rows[name]["status"] == "NOT_COMPARABLE"
        assert rows[name]["numeric_deltas"]["value"]["B_MINUS_A"] is None
    (runs[0] / METRICS).write_text('{"count": 2, "count": 9}', encoding="utf-8")
    _assert_rejected(_compared(runs)["categories"]["database_summary"])


def test_trigger_separates_definition_and_observed_enablement(tmp_path):
    runs = _runs(tmp_path)
    for root, flag in zip(runs, ("0", "1"), strict=True):
        write_csv(root, TRIGGERS, [{
            "parent_schema_name": "dbo", "object_name": "tr", "is_disabled": flag,
            **static_definition({"definition": "SELECT 1"}),
        }])
    trigger = _compared(runs)["categories"]["triggers"]["rows"][0]
    assert trigger["status"] == "CHANGED"
    assert trigger["field_comparisons"]["A_TO_B"]["definition_sha256"]["status"] == "UNCHANGED"
    assert trigger["field_comparisons"]["A_TO_B"]["is_disabled"]["status"] == "CHANGED"
    fields, right = read_table(runs[1] / TRIGGERS)
    right[0]["definition_available"] = "False"
    write_csv(runs[1], TRIGGERS, right, list(fields))
    result = _compared(runs)
    row = result["categories"]["triggers"]["rows"][0]
    assert row["status"] == "CHANGED_PARTIAL"
    assert row["definition_evidence"]["B"]["state"] == "CONTRADICTORY_CAPTURE"
    assert not row.get("definition_diffs")
    assert result["categories"]["definition_hashes"]["rows"][0]["status"] == "NOT_COMPARABLE"
    right[0]["definition_available"] = "True"
    right[0]["definition_sha256"] = "0" * 64
    write_csv(runs[1], TRIGGERS, right, list(fields))
    result = _compared(runs)
    assert result["categories"]["triggers"]["rows"][0]["definition_difference_notes"]["A_TO_B"]["difference_visibility"] == "MISMATCHED_VISIBLE_CAPTURE"


def test_actual_profile_metrics_cannot_promote_invalid_native_extrema(tmp_path):
    runs = _runs(tmp_path)
    for root, value in zip(runs, ("1", "2147483648"), strict=True):
        write_profile_contract(root, [profile_row("K", minimum=value)])
    row = _compared(runs)["categories"]["column_profiles"]["rows"][0]
    assert row["status"] == "UNCHANGED_PARTIAL"
    assert row["field_comparisons"]["A_TO_B"]["minimum_value"]["right_state"] == "INVALID_NATIVE_VALUE"
    assert row["numeric_deltas"]["distinct_count"]["B_MINUS_A"] == 0


def test_rejected_timeline_web_worker_and_exports_agree(tmp_path):
    runs = _runs(tmp_path, 3)
    write_csv(runs[0], SIZE, [_size(count="9007199254740993")])
    write_csv(runs[1], SIZE, [_size(count="9007199254740992"), _size(count="42")])
    write_csv(runs[2], SIZE, [_size(count="9007199254740994")])
    hashes = [file_hashes(root) for root in runs]
    snapshots = [load_run(root) for root in runs]
    direct = compare_run_paths(snapshots)
    isolated, exports = compare_run_paths_isolated(snapshots, export_root=tmp_path / "output", timeout_seconds=90)
    assert isolated["summary"] == direct["summary"]
    assert isolated["categories"]["row_counts"]["rows"] == direct["categories"]["row_counts"]["rows"]
    row = direct["categories"]["row_counts"]["rows"][0]
    assert row["status"] == "NOT_COMPARABLE"
    assert row["timeline_events"] == []
    assert row["intervals"] == {"A_TO_B": "NOT_COMPARABLE", "B_TO_C": "NOT_COMPARABLE", "A_TO_C": "CHANGED"}
    assert row["numeric_deltas"]["row_count"]["C_MINUS_A"] == 1
    assert row["numeric_deltas"]["row_count"]["B_MINUS_A"] is None
    assert sum(direct["summary"]["primary_status_counts"].values()) == direct["summary"]["row_count"]
    csv_row = next(item for item in read_table(exports["csv"], spreadsheet=True)[1] if item["category"] == "row_counts")
    document = json.loads(exports["json"].read_bytes())
    assert json.loads(csv_row["field_comparisons"]) == row["field_comparisons"]
    assert json.loads(csv_row["numeric_deltas"]) == row["numeric_deltas"]
    assert document["categories"]["row_counts"]["rows"][0] == row
    html = exports["html"].read_text(encoding="utf-8")
    assert "A rejected category cannot establish a comparison" in html
    assert "9007199254740993" in html

    app = make_operator_app(settings=Settings(output_root=tmp_path / "output", git_export_root=tmp_path / "git"))
    with signed_in_client(app) as client:
        reply = client.post("/api/compare", json={"runs": [f"output:School/{root.name}" for root in runs]}, headers=csrf_headers(client))
        assert reply.status_code == 200
        reference = reply.get_json()["id"]
        page = client.get(f"/api/compare/{reference}", query_string={
            "category": "row_counts", "status": "NOT_COMPARABLE", "issues": "true", "page": 1, "per_page": 1,
        }).get_json()
        assert page["total"] == 1 and page["rows"][0] == row
        assert page["summary"]["primary_status_counts"] == {"NOT_COMPARABLE": 1}
        empty = client.get(f"/api/compare/{reference}", query_string={
            "category": "row_counts", "status": "NOT_COMPARABLE", "page": 2, "per_page": 1,
        }).get_json()
        assert empty["rows"] == [] and empty["total"] == 1
    assert [file_hashes(root) for root in runs] == hashes



def test_registered_generic_catalogues_reject_duplicate_identities_independently(tmp_path):
    from mssql_database_documenter.comparison.diff import NONNEGATIVE_IDENTITY_FIELDS
    from mssql_database_documenter.comparison.engine import CATALOGUES

    runs = _runs(tmp_path)
    omitted = {
        "tables", "columns", "schemas", "row_counts", "table_sizes", "table_shapes",
        "views", "procedures", "functions", "triggers", "column_profiles",
        # Agent evidence requires its separate manifest authorization and producer contract.
        "sql_agent_jobs",
    }
    for name, spec in CATALOGUES.items():
        if name in omitted:
            continue
        row = {
            field: "1" if field in NONNEGATIVE_IDENTITY_FIELDS or field in spec.numeric else "Fixture"
            for field in (*spec.keys, *spec.fields)
        }
        write_csv(runs[0], spec.path, [row, row])
        write_csv(runs[1], spec.path, [row])
    result = _compared(runs)
    for name in CATALOGUES.keys() - omitted:
        _assert_rejected(result["categories"][name])


def test_structured_exact_count_error_disqualifies_only_the_affected_row(tmp_path):
    runs = _runs(tmp_path)
    for root in runs:
        write_csv(root, SIZE, [_size(count="12"), _size(name="Independent", count="21")])
    write_csv(runs[0], "00_Run_Metadata/DISCOVERY_ERRORS.csv", [{
        "prompt": "06", "stage": "exact_row_count", "schema_name": "dbo", "object_name": "T",
        "query_name": "configured_exact_row_count", "impact": "Object-level evidence unavailable",
    }])
    rows = {
        row["identity"]["object_name"]: row
        for row in _compared(runs)["categories"]["row_counts"]["rows"]
    }
    assert rows["T"]["status"] == "NOT_COMPARABLE"
    assert rows["T"]["numeric_deltas"]["row_count"]["B_MINUS_A"] is None
    assert rows["Independent"]["status"] == "UNCHANGED"
    assert rows["Independent"]["numeric_deltas"]["row_count"]["B_MINUS_A"] == 0

