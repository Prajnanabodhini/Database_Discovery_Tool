"""Offline containment and admission checks using ordinary disposable artifacts."""

import hashlib
import json
import os
from unittest.mock import Mock

import pytest

from mssql_database_documenter.artifact_access import ArtifactAccessError, ArtifactTree
from mssql_database_documenter.comparison import compare_run_paths, compare_run_paths_isolated, load_run
from mssql_database_documenter.comparison import isolated
from mssql_database_documenter.config import Settings
from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.report_regeneration import regenerate_reports
from mssql_database_documenter.run_admission import snapshot_tree

from test_path_containment import _directory_link
from test_web_app import write_run
from web_test_support import signed_in_client, make_operator_app


def test_guarded_read_and_invalid_relative_names(tmp_path):
    (tmp_path / "note.txt").write_bytes(b"contained note")
    guard = ArtifactTree(tmp_path)
    assert guard.read("note.txt") == b"contained note"
    for invalid in ("nested/../note.txt", "note.txt:other", str(tmp_path / "note.txt"), "note.txt."):
        with pytest.raises(ArtifactAccessError, match="Invalid artifact path"):
            guard.read(invalid)
    with pytest.raises(ArtifactAccessError, match="ordinary file"):
        (tmp_path / "directory").mkdir()
        guard.read("directory")


@pytest.mark.skipif(os.name != "nt", reason="Windows short-name aliases")
def test_windows_guard_accepts_an_ordinary_artifact_through_short_names(tmp_path):
    import ctypes
    from ctypes import wintypes
    from pathlib import Path

    root = tmp_path / "Documenter Synthetic Evidence"
    directory = root / "Documenter Synthetic Reports"
    directory.mkdir(parents=True)
    original = directory / "Documenter Synthetic Note.txt"
    payload = b"ordinary synthetic artifact"
    original.write_bytes(payload)

    get_short_name = ctypes.WinDLL("kernel32", use_last_error=True).GetShortPathNameW
    get_short_name.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    get_short_name.restype = wintypes.DWORD
    buffer = ctypes.create_unicode_buffer(32768)
    length = get_short_name(str(original), buffer, len(buffer))
    if not 0 < length < len(buffer):
        pytest.skip("Windows could not provide a short name for the synthetic fixture")
    short_file = Path(buffer.value)
    short_root = short_file.parents[1]
    relative = short_file.relative_to(short_root)
    if (
        short_root.name.casefold() == root.name.casefold()
        or short_file.parent.name.casefold() == directory.name.casefold()
        or short_file.name.casefold() == original.name.casefold()
    ):
        pytest.skip("8.3 alias creation is unavailable for the synthetic fixture")

    assert original.samefile(short_file)
    assert ArtifactTree(root).read(original.relative_to(root)) == payload
    with ArtifactTree(short_root).pinned() as guard:
        assert guard.names(relative.parent) == [original.name]
        assert guard.metadata(relative).st_size == len(payload)
        assert guard.read(relative) == payload


@pytest.mark.skipif(os.name != "nt", reason="Windows native path identity verification")
@pytest.mark.parametrize("exists", [True, False])
def test_windows_guard_rejects_a_handle_for_a_different_path(tmp_path, exists):
    from mssql_database_documenter import artifact_access

    source = tmp_path / "ordinary.txt"
    source.write_bytes(b"ordinary synthetic artifact")
    other = tmp_path / "different.txt"
    if exists:
        other.write_bytes(b"another synthetic artifact")

    handle, _ = artifact_access._win_open(source)
    try:
        with pytest.raises(ArtifactAccessError, match="handle does not match"):
            artifact_access._verify_final_path(handle, other)
    finally:
        artifact_access._close(handle)


@pytest.mark.parametrize("location", ["inside", "outside"])
def test_guarded_read_rejects_redirected_directory(location, tmp_path):
    root = tmp_path / "evidence"
    target = (root if location == "inside" else tmp_path) / "other"
    _directory_link(root / "nested", target)
    (target / "note.txt").write_text("unavailable test note", encoding="utf-8")

    with pytest.raises(ArtifactAccessError):
        ArtifactTree(root).read("nested/note.txt")


def test_guard_rejects_multiply_linked_file(tmp_path):
    source = tmp_path / "ordinary.txt"
    source.write_text("temporary file", encoding="utf-8")
    try:
        os.link(source, tmp_path / "linked.txt")
    except OSError:
        pytest.skip("Hard links are unavailable on this filesystem or identity")
    with pytest.raises(ArtifactAccessError):
        ArtifactTree(tmp_path).read("linked.txt")


@pytest.mark.skipif(os.name != "nt", reason="Windows native handle sharing verification")
def test_windows_guarded_file_handle_keeps_its_object_until_close(tmp_path):
    path = tmp_path / "note.txt"
    path.write_text("before", encoding="utf-8")
    with ArtifactTree(tmp_path).open("note.txt") as (stream, _):
        with pytest.raises(PermissionError):
            path.rename(tmp_path / "moved.txt")
        with pytest.raises(PermissionError):
            path.write_text("replacement", encoding="utf-8")
        assert stream.read() == b"before"
    path.rename(tmp_path / "moved.txt")
    assert (tmp_path / "moved.txt").read_bytes() == b"before"


@pytest.mark.skipif(os.name != "nt", reason="Windows native directory sharing verification")
def test_windows_pinned_directory_cannot_be_renamed_until_release(tmp_path):
    directory = tmp_path / "ordinary"
    directory.mkdir()
    (directory / "note.txt").write_text("local note", encoding="utf-8")
    renamed = tmp_path / "renamed"

    with ArtifactTree(directory).pinned() as pinned:
        with pytest.raises(PermissionError):
            directory.rename(renamed)
        assert pinned.read("note.txt") == b"local note"
    directory.rename(renamed)
    assert (renamed / "note.txt").read_bytes() == b"local note"


def test_snapshot_remains_stable_and_source_change_blocks_publication(tmp_path):
    path = tmp_path / "note.txt"
    path.write_bytes(b"before")
    with snapshot_tree(tmp_path) as frozen:
        image = frozen.root
        path.write_bytes(b"later")
        assert (image / "note.txt").read_bytes() == b"before"
        with pytest.raises(ArtifactAccessError, match="changed during processing"):
            frozen.verify_unchanged()
    assert not image.exists()
    assert path.read_bytes() == b"later"


@pytest.mark.parametrize("change", ["stale", "extra", "record-only", "malformed"])
def test_invalid_current_run_blocked_before_comparison_worker(change, tmp_path, monkeypatch):
    output = tmp_path / "output"
    first = write_run(output, "01")
    second = write_run(output, "02")
    table = first / "04_Tables" / "TABLE_CATALOGUE.csv"
    controls = first / "00_Run_Metadata"
    if change == "stale":
        table.write_bytes(table.read_bytes() + b"\n")
    elif change == "malformed":
        manifest = controls / "manifest.json"
        manifest.write_text("[", encoding="utf-8")
        checksum = controls / "checksums.sha256"
        rows = checksum.read_text(encoding="utf-8").splitlines()
        rows = [
            f"{hashlib.sha256(manifest.read_bytes()).hexdigest()}  00_Run_Metadata/manifest.json"
            if row.endswith("  00_Run_Metadata/manifest.json") else row for row in rows
        ]
        checksum.write_text("\n".join(rows) + "\n", encoding="utf-8")
    else:
        extra = first / "note.txt"
        extra.write_bytes(b"unlisted artifact")
        if change == "record-only":
            with (controls / "checksums.sha256").open("a", encoding="utf-8") as handle:
                handle.write(f"{hashlib.sha256(extra.read_bytes()).hexdigest()}  note.txt\n")
    worker = Mock()
    monkeypatch.setattr(isolated, "_invoke_worker", worker)

    with pytest.raises(ArtifactAccessError):
        compare_run_paths([first, second])
    with pytest.raises(ArtifactAccessError):
        compare_run_paths_isolated([first, second], export_root=tmp_path / "comparison")
    worker.assert_not_called()
    assert not (tmp_path / "comparison").exists()


def test_run_control_and_descendant_redirects_do_not_reach_consumers(tmp_path, monkeypatch):
    output = tmp_path / "output"
    first = write_run(output, "01")
    second = write_run(output, "02")
    outside = tmp_path / "unavailable"
    outside.mkdir()
    canary = "synthetic unavailable content"
    (outside / "safe.txt").write_text(canary, encoding="utf-8")
    _directory_link(first / "nested", outside)
    worker = Mock()
    monkeypatch.setattr(isolated, "_invoke_worker", worker)

    with pytest.raises(ArtifactAccessError) as error:
        compare_run_paths_isolated([first, second])
    worker.assert_not_called()
    assert canary not in str(error.value)
    with pytest.raises(GitExportError) as error:
        create_git_export(first, output_root=output, git_export_root=tmp_path / "git")
    assert canary not in str(error.value)
    audit = audit_run_evidence(first)
    assert not audit.passed
    assert canary not in str(audit.violations)
    assert not (tmp_path / "git").exists()

    control_root = output / "School" / "run_03"
    for name in ("manifest.json", "run_summary.json"):
        (outside / name).write_text(json.dumps({"info": canary}), encoding="utf-8")
    _directory_link(control_root / "00_Run_Metadata", outside)
    with pytest.raises(ArtifactAccessError) as error:
        load_run(control_root)
    assert canary not in str(error.value)


def test_web_auth_then_guarded_render_raw_range_and_download(tmp_path, monkeypatch):
    output = tmp_path / "output"
    output.mkdir()
    (output / "note.txt").write_text("ordinary fixture", encoding="utf-8")
    outside = tmp_path / "unavailable"
    outside.mkdir()
    marker = b"unavailable fixture content"
    (outside / "note.txt").write_bytes(marker)
    _directory_link(output / "redirected", outside)
    app = make_operator_app(settings=Settings(output_root=output, git_export_root=tmp_path / "git"), testing=False)
    browser = app.extensions["documenter_browser"]
    original_file = browser.file
    touched = Mock(wraps=original_file)
    monkeypatch.setattr(browser, "file", touched)

    anonymous = app.test_client()
    for route in ("/file", "/raw", "/download"):
        assert anonymous.get(route, query_string={"path": "note.txt"}).status_code == 303
    touched.assert_not_called()

    client = signed_in_client(app)
    for route in ("/file", "/raw", "/download"):
        blocked = client.get(route, query_string={"path": "redirected/note.txt"})
        assert blocked.status_code == 403 and marker not in blocked.data
        with client.get(route, query_string={"path": "note.txt"}) as response:
            assert response.status_code == 200
            assert b"ordinary fixture" in response.data
    with client.get("/download?path=note.txt", headers={"Range": "bytes=0-7"}) as response:
        assert response.status_code == 206
        assert response.data == b"ordinary"


def test_legacy_source_stays_unverified_and_publication_requires_proof(tmp_path):
    output = tmp_path / "output"
    original = write_run(output, "01")
    modern = write_run(output, "02")
    manifest = original / "00_Run_Metadata" / "manifest.json"
    document = json.loads(manifest.read_bytes())
    document.pop("files")
    manifest.write_text(json.dumps(document), encoding="utf-8")
    (original / "00_Run_Metadata" / "checksums.sha256").unlink()
    prior = manifest.read_bytes()

    result = compare_run_paths([original, modern])
    assert result["runs"]["A"]["artifact_integrity"] == "LEGACY_UNVERIFIED"
    assert result["runs"]["B"]["artifact_integrity"] == "VERIFIED"
    with pytest.raises(GitExportError):
        create_git_export(original, output_root=output, git_export_root=tmp_path / "git")
    assert manifest.read_bytes() == prior
    assert not (tmp_path / "git").exists()


def test_regeneration_cancel_before_publish_removes_partial_derivative(tmp_path, monkeypatch):
    from mssql_database_documenter import report_regeneration

    output = tmp_path / "output"
    source = write_run(output, "01")
    snapshot = load_run(source)
    real_write = report_regeneration._write_reports
    cancelled = False

    def render_then_cancel(*args):
        result = real_write(*args)
        nonlocal cancelled
        cancelled = True
        return result

    monkeypatch.setattr(report_regeneration, "_write_reports", render_then_cancel)
    with pytest.raises(ValueError, match="cancelled"):
        regenerate_reports(snapshot, output, cancel_requested=lambda: cancelled)
    assert not list((output / "report_regenerations").rglob("*partial*"))
    assert not list((output / "report_regenerations").rglob("regen_*"))
    assert (source / "00_Run_Metadata" / "manifest.json").is_file()


def test_mocked_file_identity_change_is_denied_before_bytes_are_returned(tmp_path, monkeypatch):
    from mssql_database_documenter import artifact_access

    (tmp_path / "note.txt").write_bytes(b"ordinary fixture")
    original = artifact_access.file_identity
    calls = 0

    def observe_identity(info):
        nonlocal calls
        calls += 1
        identity = original(info)
        if calls == 1:
            return (*identity[:-1], identity[-1] + 1)
        return identity

    monkeypatch.setattr(artifact_access, "file_identity", observe_identity)
    with pytest.raises(ArtifactAccessError, match="changed"):
        ArtifactTree(tmp_path).read("note.txt")


@pytest.mark.skipif(os.name != "nt", reason="Windows native access-rights behavior")
def test_root_handle_can_be_proved_without_list_access_to_its_parent(tmp_path, monkeypatch):
    from mssql_database_documenter import artifact_access

    root = tmp_path / "output"
    root.mkdir()
    (root / "note.txt").write_bytes(b"ordinary file")
    native_open = artifact_access._win_open

    def refuse_parent_handle(path, **kwargs):
        if path == tmp_path:
            raise AssertionError("Artifact root verification must not open its enclosing profile directory")
        return native_open(path, **kwargs)

    monkeypatch.setattr(artifact_access, "_win_open", refuse_parent_handle)
    assert ArtifactTree(root).read("note.txt") == b"ordinary file"
