"""Regression checks for machine-verified Prompt 14 evidence."""

import json
from pathlib import Path

import pytest

from v314_traceability import (
    TraceabilityError, check_anchor, match_criteria, read_runs, relative_file, resolve_test, test_names as defined_tests,
    verify_finding_tests,
)


HERE = Path(__file__).resolve().parent


def _matrix_row():
    return {"id": "T01", "prompt": "14", "criterion": "Trace the finding", "finding_ids": ["DB-01"]}


def _ledger_row():
    return {"id": "T01", "prompt": "14", "expected": "Trace the finding", "related_finding_ids": ["DB-01"]}


@pytest.mark.parametrize("alteration", ["duplicate", "missing", "owner", "finding"])
def test_trace_rejects_duplicate_missing_or_mismatched_criteria(alteration):
    matrix = [_matrix_row()]
    ledger = [_ledger_row()]
    if alteration == "duplicate":
        ledger.append(ledger[0].copy())
    elif alteration == "missing":
        ledger.clear()
    elif alteration == "owner":
        ledger[0]["prompt"] = "13"
    else:
        ledger[0]["related_finding_ids"] = ["DB-02"]
    with pytest.raises(TraceabilityError):
        match_criteria(matrix, ledger)
    assert match_criteria(matrix, [_ledger_row()])[0][1]["id"] == "T01"


def test_trace_keeps_skipped_and_parameterized_results_distinct(tmp_path):
    report = tmp_path / "selection.json"
    negative = "tests/test_example.py::test_negative[limited]"
    positive = "tests/test_example.py::Fixture::test_positive"
    case = {"line": 12, "xfail": False}
    data = {
        "marker_expression": "not live", "exit": 0,
        "nodes": {
            negative: {**case, "phases": {"setup": "skipped", "teardown": "passed"}, "skip_reason": "fixture capability absent"},
            positive: {**case, "phases": {"setup": "passed", "call": "passed", "teardown": "passed"}},
        },
    }
    report.write_text(json.dumps(data), encoding="utf-8")
    collected = read_runs([report])
    assert resolve_test("tests/test_example.py::test_positive", collected) == [positive]
    assert resolve_test("tests/test_example.py::test_negative", collected) == [negative]
    assert collected[negative][0]["status"] == "SKIPPED"
    with pytest.raises(TraceabilityError, match="unverified case"):
        verify_finding_tests({"id": "DB-01", "negative_tests": [negative], "positive_tests": [positive]}, collected)
    data["nodes"][negative]["xfail"] = True
    report.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(TraceabilityError, match="xfail"):
        read_runs([report])


def test_trace_catalogue_names_existing_source_and_regression_definitions():
    catalogue = json.loads((HERE / "v314_finding_trace.json").read_bytes())
    assert len({row["id"] for row in catalogue["findings"]}) == len(catalogue["findings"]) == 12
    assert len(catalogue["historical_test_replacements"]) == 11
    for row in catalogue["findings"]:
        assert row["baseline_expectation"] and row["runtime_boundary"]
        assert all((HERE.parent / path).is_file() for path in row["implementation"])
        for selector in (*row["negative_tests"], *row["positive_tests"]):
            file, _, name = selector.partition("::")
            assert name in defined_tests((HERE.parent / file).read_bytes())


def test_trace_reports_reference_valid_anchors_inside_evidence_root(tmp_path):
    evidence = tmp_path / "report.md"
    evidence.write_text('<a id="T03"></a>\n# Prompt 14 acceptance\n', encoding="utf-8")
    content = relative_file(tmp_path, "report.md").read_text(encoding="utf-8")
    assert check_anchor(content, "T03")
    assert check_anchor(content, "prompt-14-acceptance")
    assert not check_anchor(content, "T99")
    for invalid in ("../outside.md", r"..\outside.md", "/outside.md", "C:/outside.md"):
        with pytest.raises(TraceabilityError):
            relative_file(tmp_path, invalid)
