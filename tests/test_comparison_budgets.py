"""DB-08 regressions using small private data and bounded worker fixtures."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
import errno
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from threading import Event
from time import sleep
from unittest.mock import Mock

import pytest

from mssql_database_documenter import run_admission
from mssql_database_documenter.comparison import (
    ComparisonProcessError, compare_run_paths, compare_run_paths_isolated, export_comparison,
)
from mssql_database_documenter.comparison import budgets, exporters, isolated
from mssql_database_documenter.comparison.budgets import DEFAULT_LIMITS, ComparisonBudget, count_csv
from mssql_database_documenter.comparison.process_limits import comparison_slot
from mssql_database_documenter.artifact_access import ArtifactAccessError, ArtifactTree
from mssql_database_documenter.config import Settings
from mssql_database_documenter.web import compare_api
from mssql_database_documenter.web.app import create_app
from mssql_database_documenter.web.comparison_cache import ComparisonCache, comparison_footprint
from test_comparison import write_csv, write_run
from test_partial_profile_evidence import file_hashes
from web_test_support import TEST_OPERATOR_CODE, csrf_headers, signed_in_client


TABLES = "04_Tables/TABLE_CATALOGUE.csv"
META = "00_Run_Metadata/manifest.json"


def _runs(tmp_path, count=2):
    return [
        write_run(tmp_path / "output", str(index), f"Budget{index}")
        for index in range(1, count + 1)
    ]


def _tables(root, *names):
    write_csv(root, TABLES, [{"schema_name": "dbo", "object_name": value, "temporal_type_desc": "NONE"} for value in names])


def _expect(code, action):
    with pytest.raises(ComparisonProcessError) as error:
        action()
    assert error.value.code == code
    assert "SYNTHETIC_LITERAL" not in str(error.value)


@pytest.mark.parametrize("problem,code", [
    ("manifest", "INPUT_FILE_LIMIT"),
    ("total-bytes", "INPUT_BYTES_LIMIT"),
    ("field", "INPUT_FIELD_LIMIT"),
    ("width", "INPUT_COLUMN_LIMIT"),
    ("file-rows", "INPUT_ROW_LIMIT"),
    ("all-rows", "INPUT_ROWS_LIMIT"),
    ("json-depth", "INPUT_JSON_LIMIT"),
    ("markdown-length", "INPUT_FIELD_LIMIT"),
])
def test_input_rejected_before_worker_and_source_is_preserved(tmp_path, monkeypatch, problem, code):
    runs = _runs(tmp_path)
    one, two = runs
    limits = DEFAULT_LIMITS
    if problem == "manifest":
        document = one / META
        document.write_text(document.read_text(encoding="utf-8") + " " * 4096, encoding="utf-8")
        limits = replace(limits, file_bytes=3000)
    elif problem == "total-bytes":
        size = sum(path.stat().st_size for run in runs for path in run.rglob("*") if path.is_file())
        limits = replace(limits, input_bytes=size - 1)
    elif problem == "field":
        _tables(one, "SYNTHETIC_LITERAL" * 128)
        limits = replace(limits, field_bytes=512)
    elif problem == "width":
        _tables(one, "one")
        limits = replace(limits, csv_fields=2)
    elif problem == "file-rows":
        _tables(one, "one", "two")
        limits = replace(limits, rows_per_category=1)
    elif problem == "all-rows":
        _tables(one, "one", "two")
        _tables(two, "one", "two")
        limits = replace(limits, input_rows=3)
    elif problem == "json-depth":
        (one / META).write_text('{"a":' + "[" * 52 + "1" + "]" * 52 + "}", encoding="utf-8")
    else:
        (one / "00_Run_Metadata/DISCOVERY_COVERAGE.md").write_text("x" * 640, encoding="utf-8")
        limits = replace(limits, field_bytes=512)
    before = [file_hashes(run) for run in runs]
    if problem != "markdown-length":
        worker = Mock(side_effect=AssertionError("Input rejection must precede the worker"))
        monkeypatch.setattr(isolated, "_invoke_worker", worker)
    _expect(code, lambda: compare_run_paths_isolated(runs, limits=limits, export_root=tmp_path / "exports"))
    assert [file_hashes(run) for run in runs] == before
    assert not (tmp_path / "exports").exists()


def test_csv_preflight_counts_logical_rows_and_utf8_or_spreadsheet_bytes(tmp_path, monkeypatch):
    from mssql_database_documenter.comparison import budgets
    from mssql_database_documenter.csv_contract import write_table

    path = tmp_path / "evidence.csv"
    monkeypatch.setattr(budgets, "_CHUNK_BYTES", 5)
    write_table(path, ("name", "metadata"), [
        {"name": "example", "metadata": 'line 1\r\nline 2, "quoted"'},
        {"name": "encoded", "metadata": "=\u00e9\u00e9\u00e9"},
    ], spreadsheet=True)
    limits = replace(DEFAULT_LIMITS, rows_per_category=2, csv_fields=2, field_bytes=28)
    assert count_csv(ArtifactTree(tmp_path), path.name, ComparisonBudget(limits), spreadsheet=True) == 2

    write_table(path, ("name",), [{"name": "=\u00e9\u00e9\u00e9"}], spreadsheet=True)
    small = replace(limits, field_bytes=6)
    _expect("INPUT_FIELD_LIMIT", lambda: count_csv(ArtifactTree(tmp_path), path.name, ComparisonBudget(small), spreadsheet=True))


@pytest.mark.parametrize("count", [2, 3])
def test_current_direct_isolated_and_export_reconcile(tmp_path, count):
    runs = _runs(tmp_path, count)
    for index, run in enumerate(runs):
        _tables(run, "shared", f"distinct{index}")
    before = [file_hashes(run) for run in runs]
    direct = compare_run_paths(runs)
    processed, exports = compare_run_paths_isolated(runs, export_root=tmp_path / "exports")
    assert processed == json.loads(json.dumps(direct, default=str))
    assert set(exports) == {"json", "csv", "html"}
    exported_json = json.loads(exports["json"].read_bytes())
    assert exported_json["summary"] == processed["summary"]
    assert exported_json["categories"]["tables"]["rows"] == processed["categories"]["tables"]["rows"]
    assert "distinct0" in exports["html"].read_text(encoding="utf-8")
    assert [file_hashes(run) for run in runs] == before


def test_output_rows_result_and_legacy_export_budget_do_not_publish(tmp_path):
    first, second = _runs(tmp_path)
    _tables(first, "A", "B")
    _tables(second, "A", "C")
    output = tmp_path / "exports"
    _expect("CATEGORY_ROW_LIMIT", lambda: compare_run_paths([first, second], limits=replace(DEFAULT_LIMITS, rows_per_category=2)))
    _expect("RESULT_BYTES_LIMIT", lambda: compare_run_paths_isolated(
        [first, second], export_root=output, limits=replace(DEFAULT_LIMITS, result_bytes=4096),
    ))
    assert not output.exists()
    result = compare_run_paths([first, second])
    old = export_comparison(result, output, fixed_names=True)
    before = {name: path.read_bytes() for name, path in old.items()}
    _expect("EXPORT_BYTES_LIMIT", lambda: export_comparison(
        result, output, fixed_names=True, limits=replace(DEFAULT_LIMITS, export_bytes=2048),
    ))
    assert {name: path.read_bytes() for name, path in old.items()} == before
    assert set(output.iterdir()) == set(old.values())


@pytest.fixture
def workspaces(monkeypatch):
    original = isolated.private_workspace
    seen = []
    @contextmanager
    def capture(prefix, **options):
        with original(prefix, **options) as path:
            seen.append(path)
            yield path
    monkeypatch.setattr(isolated, "private_workspace", capture)
    return seen


def _program(monkeypatch, code):
    bootstrap = "import sys; assert sys.stdin.buffer.read(1) == b'1'; "
    monkeypatch.setattr(isolated, "_BOOTSTRAP", bootstrap + code)


@pytest.mark.parametrize("mode,code", [
    ("exit", "WORKER_FAILED"),
    ("malformed", "WORKER_RESULT_INVALID"),
    ("duplicate", "WORKER_RESULT_INVALID"),
    ("oversize", "RESULT_BYTES_LIMIT"),
])
def test_faulty_worker_is_cleaned_and_never_publishes(tmp_path, monkeypatch, workspaces, mode, code):
    data = {
        "malformed": b'{"schema_version":"documenter-comparison-transfer-v1","result":{"categories":[]}}',
        "duplicate": b'{"schema_version":"documenter-comparison-transfer-v1","result":{},"result":{}}',
        "oversize": b"x" * 8193,
    }
    source = "sys.exit(2)" if mode == "exit" else f"open('result.json', 'wb').write({data[mode]!r})"
    _program(monkeypatch, source)
    runs = _runs(tmp_path)
    _expect(code, lambda: compare_run_paths_isolated(
        runs, export_root=tmp_path / "exports", limits=replace(DEFAULT_LIMITS, result_bytes=8192),
    ))
    assert len(workspaces) == 1 and not workspaces[0].exists()
    assert not (tmp_path / "exports").exists()


def test_parent_size_admission_precedes_any_json_decode(tmp_path, monkeypatch):
    (tmp_path / "result.json").write_bytes(b"x" * 1025)
    parser = Mock(side_effect=AssertionError("Oversized file reached the JSON parser"))
    monkeypatch.setattr(isolated, "parse_bounded_json", parser)
    budget = ComparisonBudget(replace(DEFAULT_LIMITS, result_bytes=1024))
    _expect("RESULT_BYTES_LIMIT", lambda: isolated._admit_result(tmp_path, "AB", budget))
    parser.assert_not_called()


def test_parent_leaves_worker_staging_unopened_until_completion(tmp_path, monkeypatch):
    original = ArtifactTree.metadata
    def metadata(tree, relative=""):
        assert str(relative) != "result.tmp", "Parent must never open the worker staging file"
        return original(tree, relative)

    monkeypatch.setattr(ArtifactTree, "metadata", metadata)
    result, _ = compare_run_paths_isolated(_runs(tmp_path))
    assert list(result["runs"]) == ["A", "B"]


def test_worker_uses_only_trusted_imports(tmp_path, monkeypatch):
    fake_path = tmp_path / "untrusted-import-directory"
    fake_path.mkdir()
    marker = tmp_path / "unexpected-import.txt"
    module = f"from pathlib import Path\nPath({str(marker)!r}).write_text('unexpected')\n"
    for name in ("sitecustomize.py", "mssql_database_documenter.py"):
        (fake_path / name).write_text(module, encoding="utf-8")
    monkeypatch.setenv("PYTHONPATH", str(fake_path))
    result, _ = compare_run_paths_isolated(_runs(tmp_path))
    assert set(result["runs"]) == {"A", "B"} and not marker.exists()


def test_os_slot_is_shared_across_independent_processes():
    source = Path(isolated.__file__).resolve().parents[2]
    code = """
import sys
sys.path.insert(0, sys.argv[1])
from mssql_database_documenter.comparison.process_limits import comparison_slot
from mssql_database_documenter.comparison import ComparisonProcessError
try:
    with comparison_slot():
        print("acquired")
except ComparisonProcessError as exc:
    print(exc.code)
"""
    with comparison_slot():
        refused = subprocess.run(
            [sys._base_executable, "-I", "-S", "-B", "-c", code, str(source)],
            capture_output=True, text=True, timeout=8,
        )
        assert refused.returncode == 0, refused.stderr
        assert refused.stdout.strip() == "COMPARISON_BUSY"


@pytest.mark.parametrize("cancel", [False, True])
def test_worker_deadline_and_cancellation_terminate_and_cleanup(tmp_path, monkeypatch, workspaces, cancel):
    _program(monkeypatch, "import time; open('started', 'w').close(); time.sleep(8)")
    runs = _runs(tmp_path)
    stopped = []
    original = isolated.terminate_worker
    def terminate(process):
        original(process)
        stopped.append(process.poll())
    monkeypatch.setattr(isolated, "terminate_worker", terminate)

    cancelled = (lambda: any((path / "started").is_file() for path in workspaces)) if cancel else None
    _expect("COMPARISON_CANCELLED" if cancel else "COMPARISON_TIMEOUT", lambda: compare_run_paths_isolated(
        runs, export_root=tmp_path / "exports", timeout_seconds=4 if cancel else 1.5, cancelled=cancelled,
    ))
    assert stopped and stopped[0] is not None and not workspaces[0].exists()
    assert not (tmp_path / "exports").exists()


@pytest.fixture
def sharing_lock(monkeypatch):
    remove = run_admission.shutil.rmtree
    attempts = []
    delays = []

    def simulate(*, failures, winerror=32, before_remove=lambda: None, real_delays=False):
        def rmtree(path, *args, **kwargs):
            if not Path(path).name.startswith("mssql-comparison-"):
                return remove(path, *args, **kwargs)
            attempts.append(path)
            before_remove()
            if len(attempts) <= failures:
                error = PermissionError(errno.EACCES, "SYNTHETIC_LITERAL", str(path))
                error.winerror = winerror
                raise error
            return remove(path, *args, **kwargs)

        def pause(seconds):
            delays.append(seconds)
            if real_delays:
                sleep(seconds)

        monkeypatch.setattr(run_admission, "sleep", pause, raising=False)
        monkeypatch.setattr(run_admission.shutil, "rmtree", rmtree)

    yield simulate, attempts, delays
    for path in set(attempts):
        if Path(path).exists():
            remove(path)


@pytest.mark.parametrize("outcome", ["success", "deadline", "cancel"])
def test_transient_windows_workspace_lock_recovers_before_export(tmp_path, monkeypatch, workspaces, sharing_lock, outcome):
    runs = _runs(tmp_path)
    export_root = tmp_path / "exports"

    def still_private():
        assert not export_root.exists()

    simulate, attempts, delays = sharing_lock
    simulate(failures=2, before_remove=still_private, real_delays=True)
    if outcome == "success":
        result, exports = compare_run_paths_isolated(runs, export_root=export_root)
        assert set(result["runs"]) == {"A", "B"}
        assert set(exports) == {"json", "csv", "html"}
    else:
        _program(monkeypatch, "import time; open('started', 'w').close(); time.sleep(8)")
        cancel = (lambda: any((path / "started").is_file() for path in workspaces)) if outcome == "cancel" else None
        expected = "COMPARISON_CANCELLED" if cancel else "COMPARISON_TIMEOUT"
        _expect(expected, lambda: compare_run_paths_isolated(
            runs, export_root=export_root, timeout_seconds=4 if cancel else 1.5, cancelled=cancel,
        ))
        assert not export_root.exists()

    assert 3 <= len(attempts) <= 6 and len(delays) == len(attempts) - 1
    assert len(workspaces) == 1 and not workspaces[0].exists()


@pytest.mark.parametrize(("worker_fails", "winerror", "attempt_count"), [(False, 32, 6), (True, 32, 6), (False, 5, 1)])
def test_workspace_removal_failure_is_bounded_and_blocks_publication(
    tmp_path, monkeypatch, workspaces, sharing_lock, worker_fails, winerror, attempt_count,
):
    runs = _runs(tmp_path)
    export_root = tmp_path / "exports"
    simulate, attempts, delays = sharing_lock
    simulate(failures=100, winerror=winerror)
    if worker_fails:
        _program(monkeypatch, "sys.exit(2)")

    expected = "WORKER_FAILED" if worker_fails else "WORKSPACE_CLEANUP_FAILED"
    with pytest.raises(ComparisonProcessError) as error:
        compare_run_paths_isolated(runs, export_root=export_root)

    assert error.value.code == expected
    assert "SYNTHETIC_LITERAL" not in str(error.value)
    assert ("WORKSPACE_CLEANUP_FAILED" in getattr(error.value, "__notes__", ())) == worker_fails
    assert len(attempts) == attempt_count and len(delays) == attempt_count - 1
    assert sum(delays) <= 0.5
    assert len(workspaces) == 1 and workspaces[0].exists()
    assert not export_root.exists()


def test_source_change_during_workspace_cleanup_blocks_export(tmp_path, workspaces, sharing_lock):
    runs = _runs(tmp_path)
    export_root = tmp_path / "exports"

    def change_source():
        _tables(runs[0], "replaced during removal")

    simulate, _, _ = sharing_lock
    simulate(failures=0, before_remove=change_source)
    with pytest.raises(ArtifactAccessError, match="Source evidence changed"):
        compare_run_paths_isolated(runs, export_root=export_root)

    assert len(workspaces) == 1 and not workspaces[0].exists()
    assert not export_root.exists()


def test_dashboard_reports_secondary_workspace_cleanup_failure(tmp_path, monkeypatch, sharing_lock):
    _runs(tmp_path)
    _program(monkeypatch, "sys.exit(2)")
    simulate, attempts, _ = sharing_lock
    simulate(failures=100)
    app = create_app(
        settings=Settings(output_root=tmp_path / "output", git_export_root=tmp_path / "git"),
        testing=True, operator_code=TEST_OPERATOR_CODE,
    )
    client = signed_in_client(app)
    references = [row["ref"] for row in client.get("/api/runs").get_json()["runs"]]
    failed = client.post("/api/compare", json={"runs": references, "export": True}, headers=csrf_headers(client))

    assert failed.status_code == 500
    assert failed.get_json()["code"] == "WORKER_FAILED"
    assert failed.get_json()["cleanup_code"] == "WORKSPACE_CLEANUP_FAILED"
    assert "The private workspace could not be removed." in failed.get_json()["error"]
    assert b"SYNTHETIC_LITERAL" not in failed.data
    assert len(attempts) == 6 and not (tmp_path / "output" / "comparisons").exists()


@pytest.mark.skipif(os.name != "nt", reason="Windows comparison Job allocation test")
def test_windows_job_enforces_worker_memory_before_work(tmp_path, monkeypatch, workspaces):
    target_commit = 48 * 1024 * 1024
    script = (
        "exec(" + repr(
            "try:\n"
            "    sample = bytearray(52 * 1024 * 1024)\n"
            "except MemoryError:\n"
            "    open('result.json', 'w').write("
            "'{\"schema_version\":\"documenter-comparison-transfer-v1\",\"error\":\"WORKER_MEMORY_LIMIT\"}')\n"
            "else:\n"
            "    sys.exit(5)\n"
        ) + ")"
    )
    _program(monkeypatch, script)
    _expect("WORKER_MEMORY_LIMIT", lambda: compare_run_paths_isolated(
        _runs(tmp_path), limits=replace(DEFAULT_LIMITS, memory_bytes=target_commit),
    ))
    assert not workspaces[0].exists()


def test_cache_bytes_count_and_fixed_expiry_with_no_touch_extension():
    now = [0.0]
    results = [{"rows": [None, str(i) * 64]} for i in range(4)]
    costs = [comparison_footprint(result, 10_000) for result in results]
    assert len(set(costs)) == 1
    assert costs[0] > comparison_footprint({"rows": [None]}, 10_000)
    limits = replace(DEFAULT_LIMITS, cache_bytes=2 * costs[0], cache_count=3, cache_seconds=30)
    cache = ComparisonCache(limits, clock=lambda: now[0])
    for index in range(3):
        cache.put(str(index), results[index], costs[index])
    assert cache.get("0") is None and cache.get("1") == results[1]
    now[0] = 29
    assert cache.get("2") == results[2]
    now[0] = 30
    assert cache.get("1") is None and cache.get("2") is None
    _expect("CACHE_BYTES_LIMIT", lambda: cache.put("large", results[3], limits.cache_bytes + 1))
    cache.revoke()

    bounded_count = ComparisonCache(replace(limits, cache_bytes=10_000, cache_count=1))
    bounded_count.put("first", results[0], costs[0])
    bounded_count.put("second", results[1], costs[1])
    assert bounded_count.get("first") is None and bounded_count.get("second") == results[1]
    bounded_count.revoke()
    _expect("COMPARISON_CANCELLED", lambda: bounded_count.put("stale", results[0], costs[0]))


def _web_app(root: Path, **limits):
    return create_app(
        settings=Settings(output_root=root / "output", git_export_root=root / "git"),
        testing=True, operator_code=TEST_OPERATOR_CODE, comparison_limits=replace(DEFAULT_LIMITS, **limits),
    )


def _request(client, runs, *, export=False):
    references = [f"output:{run.parent.name}/{run.name}" for run in runs]
    return client.post("/api/compare", json={"runs": references, "export": export}, headers=csrf_headers(client))


def test_web_admission_backpressure_and_revocation_precede_private_work(tmp_path, monkeypatch):
    runs = _runs(tmp_path)
    app = _web_app(tmp_path)
    other_app = _web_app(tmp_path)
    ready = Event()
    release = Event()

    def controlled_worker(_runs, *, cancelled, **_kwargs):
        ready.set()
        assert release.wait(4)
        assert cancelled()
        raise ComparisonProcessError("COMPARISON_CANCELLED", "Comparison cancelled")

    monkeypatch.setattr(compare_api, "compare_run_paths_isolated", controlled_worker)
    browser = other_app.extensions["documenter_browser"]
    inspect_ref = Mock(side_effect=AssertionError("Busy comparison read input"))
    monkeypatch.setattr(browser, "resolve_run_ref", inspect_ref)

    first = signed_in_client(app)
    other = signed_in_client(other_app)
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(_request, first, runs, export=True)
        try:
            assert ready.wait(4)
            rejected = _request(other, runs)
            assert rejected.status_code == 429 and rejected.json["code"] == "COMPARISON_BUSY"
            inspect_ref.assert_not_called()
            _expect("COMPARISON_BUSY", lambda: compare_run_paths(runs))
            signed_in_client(app)
        finally:
            release.set()
        assert pending.result(timeout=5).status_code == 401
    assert not (tmp_path / "output/comparisons").exists()


def test_web_private_cache_filters_and_owner_replacement(tmp_path):
    runs = _runs(tmp_path)
    for run in runs:
        _tables(run, "First", "Second")
    app = _web_app(tmp_path, cache_count=1)
    client = signed_in_client(app)
    result = _request(client, runs)
    assert result.status_code == 200
    identifier = result.json["id"]
    uri = f"/api/compare/{identifier}?category=tables&per_page=1&search=Second"
    assert client.get(uri).json["rows"][0]["identity"]["object_name"] == "Second"
    another = _request(client, runs)
    assert another.status_code == 200 and client.get(uri).status_code == 404
    second_uri = f"/api/compare/{another.json['id']}?category=tables"
    replacement = signed_in_client(app)
    assert replacement.get(second_uri).status_code == 404
    assert client.get(second_uri).status_code == 401



def _completed_exports(root):
    return sorted((root / "comparisons").glob("compare_*"))


@pytest.mark.parametrize("phase", ["before", "after"])
def test_web_export_deadline_respects_commit_boundary(tmp_path, monkeypatch, phase):
    runs = _runs(tmp_path)
    before = [file_hashes(run) for run in runs]
    client = signed_in_client(_web_app(tmp_path))
    now = [budgets.monotonic()]
    publish = exporters.publish_directory

    def at_boundary(staged, destination, **options):
        if phase == "before":
            now[0] += DEFAULT_LIMITS.wall_seconds + 1
        publish(staged, destination, **options)
        if phase == "after":
            now[0] += DEFAULT_LIMITS.wall_seconds + 1

    monkeypatch.setattr(budgets, "monotonic", lambda: now[0])
    monkeypatch.setattr(exporters, "publish_directory", at_boundary)
    response = _request(client, runs, export=True)
    finals = _completed_exports(tmp_path / "output")
    assert [file_hashes(run) for run in runs] == before
    if phase == "before":
        assert response.status_code == 504 and response.json["code"] == "COMPARISON_TIMEOUT"
        assert not finals
    else:
        assert response.status_code == 200
        assert len(finals) == 1
        assert {Path(path) for path in response.json["exports"].values()} == set(finals[0].iterdir())
        assert client.get(f"/api/compare/{response.json['id']}?category=tables").status_code == 200


@pytest.mark.parametrize("phase", ["before", "after"])
def test_web_export_session_replacement_keeps_committed_effect_private(tmp_path, monkeypatch, phase):
    runs = _runs(tmp_path)
    app = _web_app(tmp_path)
    client = signed_in_client(app)
    publish = exporters.publish_directory

    def at_boundary(staged, destination, **options):
        if phase == "before":
            assert app.extensions["documenter_operator"].sign_in(TEST_OPERATOR_CODE) is not None
        publish(staged, destination, **options)
        if phase == "after":
            assert app.extensions["documenter_operator"].sign_in(TEST_OPERATOR_CODE) is not None

    monkeypatch.setattr(exporters, "publish_directory", at_boundary)
    response = _request(client, runs, export=True)
    assert response.status_code == 401
    assert not response.json.get("exports")
    assert len(_completed_exports(tmp_path / "output")) == (1 if phase == "after" else 0)


@pytest.fixture
def fail_export_cleanup(tmp_path, monkeypatch):
    staging = tmp_path / "temporary-fixtures"
    staging.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(staging))
    monkeypatch.setattr(run_admission, "sleep", lambda _seconds: None)
    remove = run_admission.shutil.rmtree

    def deny(*prefixes):
        attempts = []

        def cleanup(path, *args, **kwargs):
            name = Path(path).name
            if name.startswith(prefixes):
                attempts.append(name)
                error = PermissionError(errno.EACCES, "SYNTHETIC_LITERAL", str(path))
                error.winerror = 32
                raise error
            return remove(path, *args, **kwargs)

        monkeypatch.setattr(run_admission.shutil, "rmtree", cleanup)
        return attempts

    return deny


@pytest.mark.parametrize("also_partial", [False, True])
def test_web_export_staging_cleanup_denial_prevents_commit(tmp_path, fail_export_cleanup, also_partial):
    runs = _runs(tmp_path)
    before = [file_hashes(run) for run in runs]
    prefixes = ("documenter-comparison-export-",)
    if also_partial:
        prefixes += (".documenter-partial-",)
    attempts = fail_export_cleanup(*prefixes)
    client = signed_in_client(_web_app(tmp_path))
    response = _request(client, runs, export=True)

    assert response.status_code == 500
    assert response.json["code"] == "WORKSPACE_CLEANUP_FAILED"
    assert response.json.get("cleanup_code") == ("WORKSPACE_CLEANUP_FAILED" if also_partial else None)
    assert b"SYNTHETIC_LITERAL" not in response.data
    assert len(attempts) == (12 if also_partial else 6)
    assert not _completed_exports(tmp_path / "output")
    assert [file_hashes(run) for run in runs] == before


def test_legacy_comparison_staging_failure_preserves_previous_export(tmp_path, fail_export_cleanup):
    result = compare_run_paths(_runs(tmp_path))
    target = tmp_path / "legacy"
    previous = export_comparison(result, target, fixed_names=True)
    before = {name: path.read_bytes() for name, path in previous.items()}
    attempts = fail_export_cleanup("documenter-comparison-export-")

    _expect("WORKSPACE_CLEANUP_FAILED", lambda: export_comparison(
        {**result, "semantic_note": "New fixture note"}, target, fixed_names=True,
    ))
    assert len(attempts) == 6
    assert {name: path.read_bytes() for name, path in previous.items()} == before


def test_legacy_comparison_committed_export_survives_backup_cleanup_denial(tmp_path, fail_export_cleanup, caplog):
    result = compare_run_paths(_runs(tmp_path))
    target = tmp_path / "legacy"
    export_comparison(result, target, fixed_names=True)
    attempts = fail_export_cleanup(".documenter-comparison-fixed-")

    paths = export_comparison({**result, "semantic_note": "New fixture note"}, target, fixed_names=True)
    assert set(paths) == {"json", "csv", "html"}
    assert all(path.is_file() for path in paths.values())
    assert json.loads(paths["json"].read_bytes())["semantic_note"] == "New fixture note"
    assert len(attempts) == 6
    assert "WORKSPACE_CLEANUP_FAILED" in caplog.text
    assert "SYNTHETIC_LITERAL" not in caplog.text
