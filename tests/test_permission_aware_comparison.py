import json

import pytest

from coverage_test_support import produced_run, reseal
from mssql_database_documenter.comparison import compare_run_paths, export_comparison, load_run
from mssql_database_documenter.comparison.loaders import admit_run
from mssql_database_documenter.config import Settings
from mssql_database_documenter.csv_contract import read_table, write_table
from mssql_database_documenter.git_export import create_git_export
from test_partial_profile_evidence import file_hashes
from web_test_support import csrf_headers, make_operator_app, signed_in_client


CONTROL = "00_Run_Metadata/"
AVAILABILITY = CONTROL + "EVIDENCE_AVAILABILITY.json"
MANIFEST = CONTROL + "manifest.json"
SUMMARY = CONTROL + "run_summary.json"
VIEWS = "08_Views/VIEW_CATALOGUE.csv"


def _compare(*roots):
    return compare_run_paths([load_run(root) for root in roots])


def _view_row(result, name="Visible"):
    return next(row for row in result["categories"]["views"]["rows"] if row["identity"]["object_name"] == name)


def _json(path):
    return json.loads(path.read_bytes())


def _write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.mark.parametrize(("capability", "state"), [
    ((0, 1, 0), "LIMITED"), ((None, 1, None), "UNKNOWN"),
    ((0, 0, 0), "LIMITED"), ((1, 1, 0), "CAPABILITY_OBSERVED"),
])
def test_database_capability_and_reader_scope_never_alone_prove_absence(tmp_path, capability, state):
    a = produced_run(tmp_path, 1, "SyntheticA", permission=capability)
    b = produced_run(tmp_path, 2, "SyntheticB", views=(("Visible", "SELECT 1"),))
    persisted = _json(a / AVAILABILITY)
    assert persisted["source_identity"]["coverage_evidence"]["state"] == state
    assert not persisted["categories"]["views"]["absence_supported"]
    assert _json(a / MANIFEST)["catalogue_query_evidence"]["queries"]["views"]["row_count"] == 0
    for roots, position, expected in (
        ((a, b), "A", "PRESENT_ONLY_ON_B_OBSERVED"), ((b, a), "B", "PRESENT_ONLY_ON_A_OBSERVED"),
    ):
        result = _compare(*roots)
        row = _view_row(result)
        evidence = result["categories"]["views"]["availability_evidence"][position]
        assert evidence["absence_evidence"]["code"] == "DATABASE_CATALOGUE_VISIBILITY_UNPROVED"
        assert row["status"] == expected
        assert row["pair_availability"]["A_TO_B"]["absence_status"] == "UNKNOWN"
        assert not row.get("timeline_events")


@pytest.mark.parametrize("problem", [
    "no-query", "wrong-count", "wrong-identity", "missing-inventory", "legacy-version",
    "scope-conflict", "missing-persisted-proof", "query-error",
])
def test_missing_or_contradictory_coverage_proof_is_not_promoted(tmp_path, problem):
    left = produced_run(tmp_path, 1, "SyntheticA", views=(("OtherView", "SELECT 0"),))
    right = produced_run(tmp_path, 2, "SyntheticB", views=(("Visible", "SELECT 1"),))
    manifest_path = left / MANIFEST
    manifest = _json(manifest_path)
    document = manifest["catalogue_query_evidence"]
    if problem == "no-query":
        document["queries"].pop("views")
    elif problem == "wrong-count":
        document["queries"]["views"]["row_count"] = 2
    elif problem == "wrong-identity":
        headers, rows = read_table(left / VIEWS)
        rows[0]["object_name"] = "AHeadcountStaysTheSame"
        write_table(left / VIEWS, headers, rows, strict_rows=True)
    elif problem == "legacy-version":
        document["schema_version"] = "older-catalogue-contract"
    elif problem == "scope-conflict":
        summary = _json(left / SUMMARY)
        summary["source_identity"]["coverage_evidence"]["permissions"]["database_select"] = "DENIED"
        _write_json(left / SUMMARY, summary)
    elif problem == "missing-persisted-proof":
        availability = _json(left / AVAILABILITY)
        availability["categories"]["views"].pop("absence_evidence")
        _write_json(left / AVAILABILITY, availability)
    elif problem == "query-error":
        path = left / (CONTROL + "DISCOVERY_ERRORS.csv")
        fields, _ = read_table(path)
        write_table(path, fields, [{"query_name": "views", "stage": "programmable", "impact": "Recorded query failure"}])
    if problem == "missing-inventory":
        manifest.pop("files")
        (left / (CONTROL + "checksums.sha256")).unlink()
        _write_json(manifest_path, manifest)
    else:
        _write_json(manifest_path, manifest)
        reseal(left)
    before = (file_hashes(left), file_hashes(right))
    result = _compare(left, right)
    assert _view_row(result)["status"] in {"PRESENT_ONLY_ON_B_OBSERVED", "NOT_COMPARABLE"}
    assert not result["categories"]["views"]["availability_evidence"]["A"]["absence_supported"]
    assert (file_hashes(left), file_hashes(right)) == before


def test_contradictory_present_side_source_cannot_promote_opposite_absence(tmp_path):
    left = produced_run(tmp_path, 1, "SyntheticA")
    right = produced_run(tmp_path, 2, "SyntheticB", views=(("Visible", "SELECT 1"),))
    hierarchy = right / "02_Server_Database/CONNECTION_CAPABILITIES.json"
    capabilities = _json(hierarchy)
    identity, = [entry for entry in capabilities if entry["query"] == "connection_identity"]
    identity["rows"][0]["database_source_identity_sha256"] = _json(left / SUMMARY)["source_identity"]["source_identity_sha256"]
    _write_json(hierarchy, capabilities)
    reseal(right)

    result = _compare(left, right)
    assert result["categories"]["views"]["availability_evidence"]["A"]["absence_supported"]
    assert result["runs"]["B"]["source_identity"]["coverage_validation"] == "CAPABILITY_SOURCE_IDENTITY_CONFLICT"
    assert result["pair_contexts"]["A_TO_B"]["intent"] == "UNCERTAIN_SOURCE"
    assert _view_row(result)["status"] == "PRESENT_ONLY_ON_B_OBSERVED"


def test_completed_empty_view_query_proves_only_in_b_and_reverse(tmp_path):
    # The present-side reader need only prove the observed row in a cross-source comparison.
    left = produced_run(tmp_path, 1, "SyntheticA")
    right = produced_run(tmp_path, 2, "SyntheticB", permission=(0, 1, 0), views=(("Visible", "SELECT 1"),))
    assert read_table(left / VIEWS)[1] == []
    for roots, label, status in (((left, right), "A", "ONLY_IN_B"), ((right, left), "B", "ONLY_IN_A")):
        result = _compare(*roots)
        row = _view_row(result)
        assert row["status"] == status
        pair = row["pair_availability"]["A_TO_B"]
        assert pair["absence_status"] == "PROVEN"
        assert pair["absence_reason_code"] == "CATALOGUE_QUERY_COMPLETE"
        available = result["categories"]["views"]["availability_evidence"][label]
        assert available["absence_evidence"]["row_count"] == 0
        assert not available["observed_supported"]

    failed = produced_run(tmp_path, 3, "SyntheticA", fail_query="views")
    result = _compare(failed, right)
    assert _view_row(result)["status"] == "PRESENT_ONLY_ON_B_OBSERVED"
    assert not result["categories"]["views"]["availability_evidence"]["A"]["absence_supported"]
    assert not result["categories"]["sql_agent_jobs"]["availability_evidence"]["A"]["absence_supported"]


def test_distinct_same_name_instances_and_reader_scope_preserve_observed_fields(tmp_path):
    left = produced_run(tmp_path, 1, instance="instance-one", reader="reader-a",
                        permission=(1, 1, 0), views=(("Same", "SELECT 1"), ("Changed", "SELECT 1")))
    right = produced_run(tmp_path, 2, instance="instance-two", reader="reader-b",
                         permission=(0, 1, 0), views=(("Same", "SELECT 1"), ("Changed", "SELECT 2")))
    result = _compare(left, right)
    assert result["pair_contexts"]["A_TO_B"]["intent"] == "CROSS_SOURCE_STRUCTURAL"
    assert _view_row(result, "Same")["status"] == "UNCHANGED"
    assert _view_row(result, "Changed")["status"] == "CHANGED"
    for meta in result["runs"].values():
        encoded = json.dumps(meta["source_identity"])
        assert "synthetic-capture-server" not in encoded and "synthetic-capture-principal" not in encoded


def test_history_requires_ordered_windows_and_compatible_scope(tmp_path):
    a = produced_run(tmp_path, 1, views=(("Changed", "SELECT 1"), ("Removed", "SELECT 1")))
    b = produced_run(tmp_path, 2, views=(("Changed", "SELECT 2"), ("Added", "SELECT 1")))
    c = produced_run(tmp_path, 3, views=(("Changed", "SELECT 1"), ("Added", "SELECT 1")))
    result = _compare(a, b, c)
    assert result["pair_contexts"]["A_TO_B"]["temporal"]
    assert _view_row(result, "Changed")["status"] == "REVERTED_TO_A"
    assert _view_row(result, "Added")["intervals"]["A_TO_B"] == "ADDED"
    assert _view_row(result, "Removed")["intervals"]["A_TO_B"] == "REMOVED"

    reverse = _compare(b, a)
    assert reverse["pair_contexts"]["A_TO_B"]["intent"] == "SAME_SOURCE_STRUCTURAL_UNORDERED"
    assert _view_row(reverse, "Added")["status"] == "PRESENT_ONLY_ON_A_OBSERVED"
    overlap = produced_run(tmp_path, 1, end_day=2, views=())
    assert not _compare(overlap, b)["pair_contexts"]["A_TO_B"]["temporal"]
    changed_reader = produced_run(tmp_path, 2, reader="changed-reader", views=(("Changed", "SELECT 2"),))
    mixed = _compare(a, changed_reader, c)
    assert not mixed["pair_contexts"]["A_TO_B"]["coverage_compatible"]
    assert _view_row(mixed, "Changed")["intervals"]["A_TO_B"] == "CHANGED"
    assert _view_row(mixed, "Changed")["timeline_events"] == []

    different_instance = produced_run(tmp_path, 3, instance="different-instance", views=(("Changed", "SELECT 1"),))
    mixed = _compare(a, b, different_instance)
    assert mixed["pair_contexts"]["A_TO_B"]["temporal"]
    assert mixed["pair_contexts"]["B_TO_C"]["intent"] == "CROSS_SOURCE_STRUCTURAL"
    assert _view_row(mixed, "Changed")["timeline_events"] == []


def test_case_collision_legacy_handoff_and_web_status_agree(tmp_path):
    output, git_root = tmp_path / "output", tmp_path / "git"
    a = produced_run(output, 1, "SyntheticA", views=())
    b = produced_run(output, 2, "SyntheticB", views=(("Visible", "SELECT 1"),))
    legacy = create_git_export(a, output_root=output, git_export_root=git_root)
    before = (file_hashes(a), file_hashes(b), file_hashes(legacy))
    with admit_run(load_run(legacy)) as (admitted, _):
        assert not admitted.evidence_availability("views").absence_supported
    compared = _compare(a, b)
    row = _view_row(compared)
    assert row["status"] == "ONLY_IN_B"
    paths = export_comparison(compared, output)
    stored = next(record for record in read_table(paths["csv"], spreadsheet=True)[1] if record["category"] == "views")
    assert row["pair_availability"] == json.loads(stored["pair_availability"])
    assert row == _view_row(_json(paths["json"]))
    assert "CATALOGUE_QUERY_COMPLETE" in paths["html"].read_text(encoding="utf-8")
    app = make_operator_app(settings=Settings(output_root=output, git_export_root=git_root))
    with signed_in_client(app) as client:
        response = client.post("/api/compare", json={"runs": [
            f"output:SyntheticA/{a.name}", f"output:SyntheticB/{b.name}",
        ]}, headers=csrf_headers(client))
        assert response.status_code == 200
        summary = response.get_json()
        result = client.get(f"/api/compare/{summary['id']}", query_string={
            "category": "views", "status": "ONLY_IN_B", "per_page": 1,
        }).get_json()
        assert result["rows"] == [row]
        assert result["summary"]["primary_status_counts"] == {"ONLY_IN_B": 1}
        assert result["global_summary"] == compared["summary"]

    variant = produced_run(output, 3, "SyntheticA", views=(("visible", "SELECT 1"),))
    collision = _compare(variant, b)["categories"]["views"]["rows"]
    assert {record["status"] for record in collision} == {"IDENTITY_MAPPING_AMBIGUOUS"}
    assert (file_hashes(a), file_hashes(b), file_hashes(legacy)) == before

