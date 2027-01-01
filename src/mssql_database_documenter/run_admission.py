"""Capture local evidence into a private image before consumers parse or publish it."""

from __future__ import annotations

from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import tempfile
from time import sleep
from typing import BinaryIO, Callable

from .artifact_access import (
    ArtifactAccessError, ArtifactTree, MAX_DEPTH, MAX_ENTRIES, MAX_TREE_BYTES,
    file_identity, native_path, reject_json_constant, relative_parts, unique_json_object,
)

_CHECKSUM = "00_Run_Metadata/checksums.sha256"
_MANIFESTS = ("00_Run_Metadata/manifest.json", "manifest.json")
_CHUNK = 1024 * 1024


def _create_private_directory(directory: Path) -> None:
    if os.name != "nt":
        directory.mkdir(mode=0o700)
        return

    import ctypes
    from ctypes import wintypes

    class SecurityAttributes(ctypes.Structure):
        _fields_ = [
            ("length", wintypes.DWORD),
            ("descriptor", wintypes.LPVOID),
            ("inherit_handle", wintypes.BOOL),
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    security = ctypes.WinDLL("advapi32", use_last_error=True)
    convert = security.ConvertStringSecurityDescriptorToSecurityDescriptorW
    convert.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.LPVOID), ctypes.POINTER(wintypes.DWORD),
    ]
    convert.restype = wintypes.BOOL
    create = kernel.CreateDirectoryW
    create.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(SecurityAttributes)]
    create.restype = wintypes.BOOL
    free = kernel.LocalFree
    free.argtypes = [wintypes.HLOCAL]
    free.restype = wintypes.HLOCAL

    descriptor = wintypes.LPVOID()
    # Protected DACL. The owner, SYSTEM and administrators inherit full access.
    if not convert("D:P(A;OICI;FA;;;OW)(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)", 1, ctypes.byref(descriptor), None):
        raise ArtifactAccessError("Private artifact workspace cannot be secured")
    try:
        attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
        if not create(native_path(directory), ctypes.byref(attributes)):
            raise ArtifactAccessError("Private artifact workspace cannot be created")
    finally:
        free(descriptor)


class PrivateWorkspaceCleanupError(ArtifactAccessError):
    code = "WORKSPACE_CLEANUP_FAILED"
    message = "The private workspace could not be removed."

    def __init__(self) -> None:
        super().__init__(self.message)


def _remove_private_workspace(directory: Path, *, retry_sharing_violations: bool) -> None:
    retries = 5 if retry_sharing_violations else 0
    for attempt in range(retries + 1):
        try:
            shutil.rmtree(native_path(directory))
            return
        except OSError as error:
            if attempt == retries or getattr(error, "winerror", None) != 32:
                raise
            # A Windows handle can remain open briefly after the worker has stopped.
            sleep(0.1)


def _cleanup_private_workspace(
    directory: Path, primary_error: BaseException | None, *, retry_sharing_violations: bool,
) -> None:
    try:
        _remove_private_workspace(directory, retry_sharing_violations=retry_sharing_violations)
    except OSError:
        if not retry_sharing_violations:
            raise
        if primary_error is None:
            raise PrivateWorkspaceCleanupError() from None
        primary_error.add_note(PrivateWorkspaceCleanupError.code)


@contextmanager
def private_workspace(
    prefix: str, *, parent_path: Path | None = None, retry_sharing_violations: bool = False,
):
    parent = ArtifactTree(tempfile.gettempdir() if parent_path is None else parent_path)
    directory = parent.root / (prefix + secrets.token_hex(12))
    with parent._directory(()):
        _create_private_directory(directory)
    primary_error = None
    try:
        with ArtifactTree(directory)._directory(()):
            yield directory
    except BaseException as error:
        primary_error = error
        raise
    finally:
        _cleanup_private_workspace(directory, primary_error, retry_sharing_violations=retry_sharing_violations)


def publish_directory(
    staged: Path, destination: Path, *, before_publish: Callable[[], None] | None = None,
    retry_sharing_violations: bool = False,
) -> None:
    """Publish a completed directory without replacing an existing target."""
    parent = ArtifactTree(destination.parent)
    name = destination.name
    relative_parts(name)
    suffix = f".documenter-partial-{secrets.token_hex(12)}"
    with parent._directory(()) as (path, descriptor):
        if descriptor is None:
            linked_parent = path
        else:
            # Linux exposes an anchored pathname for directory-descriptor I/O.
            linked_parent = Path(f"/proc/self/fd/{descriptor}")
            if not os.path.samestat(linked_parent.stat(), os.fstat(descriptor)):
                raise ArtifactAccessError("The derivative destination cannot be pinned")

        partial = linked_parent / suffix
        _create_private_directory(partial)
        moved = False
        primary_error = None
        try:
            shutil.copytree(native_path(staged), native_path(partial), dirs_exist_ok=True)
            if before_publish is not None:
                before_publish()
            if descriptor is None:
                os.rename(native_path(partial), native_path(path / name))
            else:
                _rename_noreplace(descriptor, suffix, name)
            moved = True
        except BaseException as error:
            primary_error = error
            raise
        finally:
            if not moved:
                _cleanup_private_workspace(
                    partial, primary_error, retry_sharing_violations=retry_sharing_violations,
                )


def _rename_noreplace(parent: int, source: str, destination: str) -> None:
    import ctypes

    libc = ctypes.CDLL(None, use_errno=True)
    try:
        rename = libc.renameat2
    except AttributeError:
        raise ArtifactAccessError("Atomic no-replace publication is unavailable") from None
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(parent, os.fsencode(source), parent, os.fsencode(destination), 1) != 0:
        error = ctypes.get_errno()
        if error == errno.EEXIST:
            raise FileExistsError("Artifact destination already exists")
        raise ArtifactAccessError("Artifact derivative could not be finalized")


def copy_verified(
    tree: ArtifactTree, relative: str, destination: BinaryIO | None, *,
    remaining: int, check: Callable[[], None] | None = None,
) -> tuple:
    with tree.open(relative) as (stream, info):
        if info.st_size > remaining:
            raise ArtifactAccessError("Artifact inventory exceeds the byte limit")
        digest = hashlib.sha256()
        size = 0
        while chunk := stream.read(_CHUNK):
            if check is not None:
                check()
            size += len(chunk)
            if size > info.st_size:
                raise ArtifactAccessError("Artifact size changed while reading")
            digest.update(chunk)
            if destination is not None:
                destination.write(chunk)
        identity = file_identity(info)
        if size != info.st_size or file_identity(os.fstat(stream.fileno())) != identity:
            raise ArtifactAccessError("Artifact changed while reading")
        return identity, digest.hexdigest()


def _capture(
    tree: ArtifactTree, destination: Path | None, *,
    admit_file: Callable[[str, int], None] | None = None, check: Callable[[], None] | None = None,
) -> tuple[dict, dict]:
    with tree.pinned() as pinned:
        return _capture_pinned(pinned, destination, admit_file=admit_file, check=check)


def _capture_pinned(
    tree: ArtifactTree, destination: Path | None, *,
    admit_file: Callable[[str, int], None] | None, check: Callable[[], None] | None,
) -> tuple[dict, dict]:
    files: dict = {}
    directories: dict = {}
    remaining = MAX_TREE_BYTES

    def collect(relative: str, depth: int) -> None:
        nonlocal remaining
        if depth > MAX_DEPTH:
            raise ArtifactAccessError("Artifact inventory exceeds the depth limit")
        if check is not None:
            check()
        before = tree.metadata(relative)
        directories[relative] = file_identity(before)
        if destination is not None:
            (destination / relative).mkdir()
        seen: set[str] = set()
        for name in tree.names(relative):
            path = f"{relative}/{name}" if relative else name
            if len(files) + len(directories) >= MAX_ENTRIES:
                raise ArtifactAccessError("Artifact inventory exceeds the entry limit")
            # Names from the filesystem must round-trip without aliasing.
            if relative_parts(name) != (name,) or name.casefold() in seen:
                raise ArtifactAccessError("Artifact inventory contains ambiguous names")
            seen.add(name.casefold())
            info = tree.metadata(path)
            if stat.S_ISDIR(info.st_mode):
                collect(path, depth + 1)
                continue
            if admit_file is not None:
                admit_file(path, info.st_size)
            output = nullcontext(None) if destination is None else (destination / path).open("xb")
            with output as handle:
                files[path] = copy_verified(tree, path, handle, remaining=remaining, check=check)
            remaining -= info.st_size
            if file_identity(info) != files[path][0]:
                raise ArtifactAccessError("Artifact identity changed during admission")
        if file_identity(tree.metadata(relative)) != directories[relative]:
            raise ArtifactAccessError("Artifact directory changed during admission")

    try:
        collect("", 0)
        # A file inspected early in the walk may have changed later in admission.
        for path, identity in directories.items():
            if file_identity(tree.metadata(path)) != identity:
                raise ArtifactAccessError("Artifact directory changed during admission")
        for path, (identity, _) in files.items():
            if file_identity(tree.metadata(path)) != identity:
                raise ArtifactAccessError("Artifact identity changed during admission")
    except FileNotFoundError:
        raise ArtifactAccessError("Artifact inventory changed or is unavailable") from None
    return files, directories


@dataclass(frozen=True, slots=True)
class FrozenTree:
    source: ArtifactTree
    root: Path
    files: dict
    directories: dict

    def verify_unchanged(self, *, check: Callable[[], None] | None = None) -> None:
        if _capture(self.source, None, check=check) != (self.files, self.directories):
            raise ArtifactAccessError("Source evidence changed during processing")

    def file_inventory(self) -> list[dict[str, object]]:
        return [
            {"path": name, "size": identity[2], "sha256": digest}
            for name, (identity, digest) in sorted(self.files.items(), key=lambda item: item[0].casefold())
        ]


@contextmanager
def snapshot_tree(
    source: str | Path, *, workspace: Path | None = None,
    admit_file: Callable[[str, int], None] | None = None, check: Callable[[], None] | None = None,
):
    tree = ArtifactTree(source)
    directory = private_workspace("documenter-artifacts-") if workspace is None else nullcontext(workspace)
    with directory as staging:
        if staging.is_relative_to(tree.root):
            raise ArtifactAccessError("Artifact source contains its own private staging area")
        parent = staging / (tree.root.parent.name or "source")
        parent.mkdir()
        root = parent / (tree.root.name or "run")
        files, directories = _capture(tree, root, admit_file=admit_file, check=check)
        yield FrozenTree(tree, root, files, directories)


def verify_run_inventory(
    frozen: FrozenTree, *, require_proof: bool = False,
    read_manifest: Callable[[Path, str], object] | None = None,
) -> str:
    actual = set(frozen.files)
    manifests = [name for name in _MANIFESTS if name in actual]
    if len(manifests) != 1:
        raise ArtifactAccessError("Run manifest is missing or ambiguous")
    try:
        if read_manifest is None:
            manifest = json.loads(
                (frozen.root / manifests[0]).read_text(encoding="utf-8-sig"),
                object_pairs_hook=unique_json_object, parse_constant=reject_json_constant,
            )
        else:
            manifest = read_manifest(frozen.root, manifests[0])
    except (ValueError, UnicodeError, RecursionError):
        raise ArtifactAccessError("Run manifest is unreadable or invalid") from None
    if not isinstance(manifest, dict):
        raise ArtifactAccessError("Run manifest is invalid")
    inventory = manifest.get("files")
    if inventory in (None, []) and _CHECKSUM not in actual and not require_proof:
        return "LEGACY_UNVERIFIED"
    if not isinstance(inventory, list) or not all(isinstance(item, str) for item in inventory):
        raise ArtifactAccessError("Run manifest file inventory is missing or invalid")

    def normalized(name: str) -> str:
        parts = relative_parts(name)
        if not parts or "/".join(parts) != name:
            raise ArtifactAccessError("Run inventory contains an invalid path")
        return name

    declared = {normalized(name) for name in inventory}
    if len(declared) != len(inventory) or declared != actual:
        raise ArtifactAccessError("Run manifest inventory does not match actual files")
    if _CHECKSUM not in actual:
        raise ArtifactAccessError("Run checksum inventory is missing")
    records: dict[str, str] = {}
    try:
        with (frozen.root / _CHECKSUM).open(encoding="utf-8") as stream:
            for row in stream:
                matched = re.fullmatch(r"([0-9a-fA-F]{64})  ([^\r\n]+)", row.rstrip("\r\n"))
                if not matched or len(records) >= MAX_ENTRIES:
                    raise ArtifactAccessError("Run checksum inventory contains a malformed record")
                digest, name = matched.groups()
                name = normalized(name)
                if name in records:
                    raise ArtifactAccessError("Run checksum inventory contains a duplicate record")
                records[name] = digest.lower()
    except UnicodeError:
        raise ArtifactAccessError("Run checksum inventory is unreadable") from None
    if records.keys() != actual - {_CHECKSUM}:
        raise ArtifactAccessError("Run checksum inventory does not match actual files")
    if any(records[name] != frozen.files[name][1] for name in records):
        raise ArtifactAccessError("Run checksum validation failed")
    return "VERIFIED"


@contextmanager
def snapshot_file(tree: ArtifactTree, relative: str):
    with private_workspace("documenter-file-") as workspace:
        with tempfile.TemporaryFile("w+b", dir=workspace) as payload:
            identity, _ = copy_verified(tree, relative, payload, remaining=MAX_TREE_BYTES)
            payload.seek(0)
            yield payload, identity[2]


def inventory_names(tree: ArtifactTree) -> list[str]:
    with tree.pinned() as pinned:
        return _inventory_names(pinned)


def _inventory_names(tree: ArtifactTree) -> list[str]:
    files = []
    pending = [""]
    seen = 0
    while pending:
        parent = pending.pop()
        for name in tree.names(parent):
            seen += 1
            relative = f"{parent}/{name}" if parent else name
            if relative_parts(name) != (name,) or seen > MAX_ENTRIES or len(relative_parts(relative)) > MAX_DEPTH:
                raise ArtifactAccessError("Artifact inventory exceeds the admissible path or size limits")
            if stat.S_ISDIR(tree.metadata(relative).st_mode):
                pending.append(relative)
            else:
                files.append(relative)
    if len({name.casefold() for name in files}) != len(files):
        raise ArtifactAccessError("Artifact inventory contains ambiguous names")
    return sorted(files)


def checksum_records(tree: ArtifactTree, paths: list[str], *, exclude: str) -> list[str]:
    remaining = MAX_TREE_BYTES
    records = []
    with tree.pinned() as pinned:
        for name in paths:
            if name == exclude:
                continue
            identity, digest = copy_verified(pinned, name, None, remaining=remaining)
            remaining -= identity[2]
            records.append(f"{digest}  {name}")
    return records
