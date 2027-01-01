import json

import pytest

import test_git_export_policy as publication_fixtures

from mssql_database_documenter.csv_contract import read_table, write_table
from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.publication_contract import render_publication_readme
from test_git_export_policy import (
    audit_reviewed_export, finalize_source_run, refresh_staged_checksums,
    reviewed_cases, typed_profile_run, write_publication_review,
)
from test_report_regeneration import _hashes


PROFILE = "13_Data_Profiling/COLUMN_PROFILE.csv"
DISTRIBUTION = "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv"
POLICY = "99_Git_Handoff/GIT_EXPORT_POLICY.json"
MANIFEST = "00_Run_Metadata/manifest.json"


def _export(base, run, **options):
    return create_git_export(run, output_root=base / "output", git_export_root=base / "git", **options)


def _data_cases():
    return [{
        "column_name": "ObservedMetric", "base_type": "int", "precision": 10,
        "minimum_value": "-17", "maximum_value": "21", "distribution_value": "-17",
        "serialization": "EXACT_INTEGER_TEXT",
    }, {
        "column_name": "TextFlag", "base_type": "varchar", "minimum_value": "=1+1",
        "maximum_value": "zebra", "distribution_value": "stripe",
        "serialization": "BOUNDED_NVARCHAR_4000",
    }]


@pytest.mark.parametrize("policy", ["default", "mask_unknown_text"])
def test_native_unknown_values_and_labels_are_denied(tmp_path, policy):
    cases = [case for case in publication_fixtures.TypedPublicationContractTests.valid_cases() if "category" not in case]
    cases.extend({"distribution_value": case["minimum_value"], **case} for case in _data_cases())
    cases = [case for case in cases if case["minimum_value"]]
    for case in cases:
        case.setdefault("distribution_value", case["minimum_value"])
    run = typed_profile_run(tmp_path, cases)
    before = _hashes(run)
    review = write_publication_review(run, tmp_path / "approval.json")
    options = {} if policy == "default" else {"profile_value_policy": policy, "value_review_file": review}
    staged = _export(tmp_path, run, **options)
    assert _hashes(run) == before
    for artifact, fields in ((PROFILE, ("minimum_value", "maximum_value")), (DISTRIBUTION, ("value",))):
        source_rows = read_table(run / artifact)[1]
        published = read_table(staged / artifact, spreadsheet=True)[1]
        for source, row in zip(source_rows, published, strict=True):
            for field in fields:
                if not source[field]:
                    continue
                if policy == "default":
                    assert row[field] == ""
                else:
                    assert row[field].startswith("[MASKED:") or row[field] == "[BINARY_REDACTED]"
    record = json.loads((staged / POLICY).read_bytes())
    assert record["profile_values_retained"] == 0
    assert record["profile_value_policy"] == ("aggregate_only" if policy == "default" else policy)


def test_review_grants_only_selected_fields_and_rechecks_original_values(tmp_path):
    run = typed_profile_run(tmp_path, reviewed_cases(_data_cases()))
    review = write_publication_review(run, tmp_path / "approval.json", fields={
        "ObservedMetric": ("minimum_value", "value"),
        "TextFlag": ("minimum_value", "maximum_value"),
    })
    exported = _export(tmp_path, run, profile_value_policy="mask_unknown_text", value_review_file=review)
    assert not list(exported.rglob("approval.json"))
    fields, profiles = read_table(exported / PROFILE, spreadsheet=True)
    assert profiles[0]["minimum_value"] == "-17"
    assert profiles[0]["maximum_value"].startswith("[MASKED:")
    assert profiles[1]["minimum_value"].startswith("[MASKED:")
    assert profiles[1]["maximum_value"] == "zebra"
    labels = read_table(exported / DISTRIBUTION, spreadsheet=True)[1]
    assert labels[0]["value"] == "-17" and labels[1]["value"].startswith("[MASKED:")
    assert json.loads((exported / POLICY).read_bytes())["profile_values_retained"] == 3
    assert audit_reviewed_export(exported, run, review).passed
    assert not audit_run_evidence(exported, require_git_export_policy=True).passed

    profiles[0]["minimum_value"] = "-18"
    write_table(exported / PROFILE, fields, profiles, spreadsheet=True, strict_rows=True)
    refresh_staged_checksums(exported)
    result = audit_reviewed_export(exported, run, review)
    assert not result.passed
    assert any("unauthorized typed profile value" in violation for violation in result.violations)


@pytest.mark.parametrize("problem", ["stale", "duplicate", "field", "inside"])
def test_private_review_rejects_stale_or_ambiguous_authority_without_export(tmp_path, problem):
    run = typed_profile_run(tmp_path, reviewed_cases(_data_cases()))
    path = run / "approval.json" if problem == "inside" else tmp_path / "approval.json"
    review = write_publication_review(run, path)
    document = json.loads(review.read_bytes())
    if problem == "stale":
        fields, rows = read_table(run / PROFILE)
        rows[0]["minimum_value"] = "-19"
        write_table(run / PROFILE, fields, rows)
        finalize_source_run(run)
    elif problem == "duplicate":
        document["columns"].append(dict(document["columns"][0]))
    elif problem == "field":
        document["columns"][0]["fields"].append("any")
    review.write_text(json.dumps(document), encoding="utf-8")
    if problem == "inside":
        finalize_source_run(run)
    original = _hashes(run)
    with pytest.raises(GitExportError, match="Publication review"):
        _export(tmp_path, run, profile_value_policy="mask_unknown_text", value_review_file=review)
    assert not (tmp_path / "git").exists()
    assert _hashes(run) == original


def test_verifier_rejects_reconciled_counter_tamper_and_legacy_derivative_is_private(tmp_path):
    run = typed_profile_run(tmp_path, reviewed_cases(_data_cases()))
    exported = _export(tmp_path, run)
    record = json.loads((exported / POLICY).read_bytes())
    manifest = json.loads((exported / MANIFEST).read_bytes())
    record["profile_values_retained"] = 1
    manifest["git_export"] = record
    (exported / POLICY).write_text(json.dumps(record), encoding="utf-8")
    (exported / MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    (exported / "99_Git_Handoff/PUBLICATION_README.md").write_text(render_publication_readme(record), encoding="utf-8")
    refresh_staged_checksums(exported)
    audit = audit_run_evidence(exported, require_git_export_policy=True)
    assert not audit.passed
    assert any("retained value count" in violation for violation in audit.violations)

    manifest["publication_contract_version"] = "4"
    (exported / MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    refresh_staged_checksums(exported)
    before = _hashes(exported)
    with pytest.raises(GitExportError, match="not a canonical source"):
        create_git_export(exported, output_root=tmp_path / "git", git_export_root=tmp_path / "second")
    assert _hashes(exported) == before
    assert not (tmp_path / "second").exists()




def test_changed_review_during_handoff_removes_partial_destination(tmp_path, monkeypatch):
    import mssql_database_documenter.git_export as handoff

    run = typed_profile_run(tmp_path, reviewed_cases(_data_cases()))
    review = write_publication_review(run, tmp_path / "approval.json")
    before = _hashes(run)
    original_audit = handoff.audit_run_evidence

    def revoke_after_audit(*args, **kwargs):
        result = original_audit(*args, **kwargs)
        assert result.passed
        review.write_text("{}", encoding="utf-8")
        return result

    monkeypatch.setattr(handoff, "audit_run_evidence", revoke_after_audit)
    with pytest.raises(GitExportError, match="review changed"):
        _export(tmp_path, run, profile_value_policy="mask_unknown_text", value_review_file=review)
    assert not (tmp_path / "git/MSSQL/School/run_20260101").exists()
    assert not list((tmp_path / "git").rglob(".documenter-partial-*"))
    assert _hashes(run) == before
