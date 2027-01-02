"""Handle-based reads of ordinary artifacts below a lexical local root."""

from __future__ import annotations

from contextlib import ExitStack, contextmanager
import io
import os
from pathlib import Path, PureWindowsPath
import re
import stat
from typing import BinaryIO, Iterator

MAX_FILE_BYTES = 256 * 1024 * 1024
MAX_TREE_BYTES = 2 * 1024 * 1024 * 1024
MAX_ENTRIES = 50_000
MAX_DEPTH = 32


class ArtifactAccessError(ValueError):
    """An artifact could not be proved safe to read."""


def unique_json_object(pairs):
    value = dict(pairs)
    if len(pairs) != len(value):
        raise ValueError("JSON evidence contains duplicate keys")
    return value


def reject_json_constant(_value):
    raise ValueError("JSON evidence contains a non-finite number")


def relative_parts(value: str | Path) -> tuple[str, ...]:
    text = str(value)
    if not text or text == ".":
        return ()
    parts = tuple(re.split(r"[/\\]", text))
    if any(
        not part or part in {".", ".."} or part.endswith((".", " "))
        or any(ord(c) < 32 or c in ':*?"<>|' for c in part)
        or PureWindowsPath(part).is_reserved()
        for part in parts
    ):
        raise ArtifactAccessError("Invalid artifact path")
    return parts


def local_path(value: str | Path) -> Path:
    path = Path(value).absolute()
    if not path.is_absolute() or (os.name == "nt" and not re.fullmatch(r"[A-Za-z]:\\", path.anchor)):
        raise ArtifactAccessError("Artifact root must use a local absolute path")
    for part in path.parts[1:]:
        relative_parts(part)
    return path


def native_path(path: Path) -> str:
    prefix = chr(92) * 2 + "?" + chr(92)
    return prefix + str(path) if os.name == "nt" else str(path)


def contained_parts(root: str | Path, path: str | Path) -> tuple[str, ...]:
    try:
        relative = local_path(path).relative_to(local_path(root))
    except ValueError as exc:
        raise ArtifactAccessError("Artifact is outside the configured root") from exc
    return relative_parts(relative)


def file_identity(info: os.stat_result) -> tuple[int, int, int, int, int, int]:
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)


if os.name == "nt":
    import ctypes
    import msvcrt
    from ctypes import wintypes

    class _FileInfo(ctypes.Structure):
        _fields_ = [
            ("attributes", wintypes.DWORD), ("created", wintypes.FILETIME),
            ("accessed", wintypes.FILETIME), ("modified", wintypes.FILETIME),
            ("volume", wintypes.DWORD), ("size_high", wintypes.DWORD),
            ("size_low", wintypes.DWORD), ("links", wintypes.DWORD),
            ("index_high", wintypes.DWORD), ("index_low", wintypes.DWORD),
        ]

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _create = _kernel.CreateFileW
    _create.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    _create.restype = wintypes.HANDLE
    _info = _kernel.GetFileInformationByHandle
    _info.argtypes = [wintypes.HANDLE, ctypes.POINTER(_FileInfo)]
    _info.restype = wintypes.BOOL
    _type = _kernel.GetFileType
    _type.argtypes = [wintypes.HANDLE]
    _type.restype = wintypes.DWORD
    _final_name = _kernel.GetFinalPathNameByHandleW
    _final_name.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
    _final_name.restype = wintypes.DWORD
    _long_name = _kernel.GetLongPathNameW
    _long_name.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    _long_name.restype = wintypes.DWORD
    _close = _kernel.CloseHandle
    _close.argtypes = [wintypes.HANDLE]
    _close.restype = wintypes.BOOL
    _INVALID_HANDLE = ctypes.c_void_p(-1).value
    _GENERIC_READ = 0x80000000
    _READ_DATA_OR_LIST_DIRECTORY = 0x01
    _READ_ATTRIBUTES = 0x80
    _drive_type = _kernel.GetDriveTypeW
    _drive_type.argtypes = [wintypes.LPCWSTR]
    _drive_type.restype = wintypes.UINT
    _LOCAL_DRIVE_TYPES = {2, 3, 6}  # Removable, fixed and RAM disk.
    _SHARE_READ = 1
    _SHARE_WRITE = 2
    _OPEN_EXISTING = 3
    _OPEN_REPARSE_POINT = 0x00200000
    _BACKUP_SEMANTICS = 0x02000000
    _DIRECTORY = 0x10
    _DISK = 1

    def _verify_final_path(handle: int, path: Path) -> None:
        buffer = ctypes.create_unicode_buffer(512)
        length = _final_name(handle, buffer, len(buffer), 0)
        if len(buffer) <= length <= 32768:
            buffer = ctypes.create_unicode_buffer(length + 1)
            length = _final_name(handle, buffer, len(buffer), 0)
        if 0 < length < len(buffer):
            final_path = buffer.value.casefold()
            requested = native_path(path)
            if final_path == requested.casefold():
                return
            # Windows returns long names for the held handle. Expand the requested
            # spelling independently and still require it to match the final path.
            length = _long_name(requested, buffer, len(buffer))
            if 0 < length < len(buffer) and final_path == buffer.value.casefold():
                return
        raise ArtifactAccessError("Artifact handle does not match its verified local path")

    def _win_open(path: Path, *, data: bool = False) -> tuple[int, _FileInfo]:
        # Ancestors are kept open without delete sharing. The file handle also
        # excludes writers while bytes are copied or streamed.
        handle = _create(
            native_path(path), _GENERIC_READ if data else _READ_ATTRIBUTES | _READ_DATA_OR_LIST_DIRECTORY,
            _SHARE_READ if data else _SHARE_READ | _SHARE_WRITE, None,
            _OPEN_EXISTING, _OPEN_REPARSE_POINT | _BACKUP_SEMANTICS, None,
        )
        if handle == _INVALID_HANDLE:
            code = ctypes.get_last_error()
            if code in {2, 3}:
                raise FileNotFoundError("Artifact is unavailable")
            raise ArtifactAccessError(f"Artifact handle cannot be acquired (Windows error {code})")
        info = _FileInfo()
        try:
            if (not _info(handle, ctypes.byref(info)) or _type(handle) != _DISK
                    or not (info.index_high or info.index_low)):
                raise ArtifactAccessError("Artifact is not an ordinary disk object")
            if info.attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ArtifactAccessError("Artifact link or reparse point is unavailable")
            if not info.attributes & _DIRECTORY and info.links != 1:
                raise ArtifactAccessError("Multiply linked artifacts are unavailable")
            _verify_final_path(handle, path)
            return handle, info
        except BaseException:
            _close(handle)
            raise


class ArtifactTree:
    """Never resolve a source name through a redirect or reopen a checked file by path."""

    def __init__(self, root: str | Path) -> None:
        self.root = local_path(root)
        self._anchor: tuple[Path, int | None] | None = None

    @contextmanager
    def pinned(self):
        """Keep the checked root chain for a group of artifact reads."""
        if self._anchor is not None:
            yield self
            return
        with self._directory(()) as anchor:
            rooted = ArtifactTree(self.root)
            rooted._anchor = anchor
            try:
                yield rooted
            finally:
                rooted._anchor = None

    @contextmanager
    def _directory(self, parts: tuple[str, ...]):
        combined = parts if self._anchor is not None else (*self.root.parts[1:], *parts)
        path = self.root if self._anchor is not None else Path(self.root.anchor)
        with ExitStack() as held:
            if os.name == "nt":
                path = self.root
                handle = None
                if self._anchor is None:
                    if _drive_type(path.anchor) not in _LOCAL_DRIVE_TYPES:
                        raise ArtifactAccessError("Artifact volume is not a supported local drive")
                    # Traversal does not require list access to an enclosing profile directory.
                    # Inspect those components, then verify the root itself by its native name.
                    for ancestor in reversed(path.parents):
                        if str(ancestor) == path.anchor:
                            continue
                        facts = os.lstat(native_path(ancestor))
                        if (
                            not stat.S_ISDIR(facts.st_mode)
                            or facts.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                        ):
                            raise ArtifactAccessError("Artifact root has a linked or invalid ancestor")
                    handle, info = _win_open(path)
                    held.callback(_close, handle)
                    if not info.attributes & _DIRECTORY:
                        raise ArtifactAccessError("Artifact root is not a directory")
                for name in parts:
                    path = path / name
                    handle, info = _win_open(path)
                    held.callback(_close, handle)
                    if not info.attributes & _DIRECTORY:
                        raise ArtifactAccessError("Artifact directory is unavailable")
                yield path, None
                if handle is not None:
                    _verify_final_path(handle, path)
            else:
                if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
                    raise ArtifactAccessError("Verified artifact handles are unavailable on this platform")
                options = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY
                if self._anchor is None:
                    descriptor = os.open(path, options)
                    held.callback(os.close, descriptor)
                else:
                    descriptor = self._anchor[1]
                links = []
                for name in combined:
                    parent = descriptor
                    descriptor = os.open(name, options, dir_fd=parent)
                    held.callback(os.close, descriptor)
                    links.append((parent, name, descriptor))
                    path = path / name
                yield path, descriptor
                for parent, name, child in links:
                    observed = os.stat(name, dir_fd=parent, follow_symlinks=False)
                    original = os.fstat(child)
                    if not stat.S_ISDIR(observed.st_mode) or not os.path.samestat(observed, original):
                        raise ArtifactAccessError("Artifact directory identity changed")

    def names(self, relative: str | Path = "") -> list[str]:
        try:
            with self._directory(relative_parts(relative)) as (path, descriptor):
                target = native_path(path) if descriptor is None else descriptor
                with os.scandir(target) as entries:
                    names = []
                    for entry in entries:
                        if len(names) >= MAX_ENTRIES:
                            raise ArtifactAccessError("Artifact directory exceeds the entry limit")
                        names.append(entry.name)
                return sorted(names)
        except FileNotFoundError:
            raise FileNotFoundError("Artifact directory is unavailable") from None
        except OSError:
            raise ArtifactAccessError("Artifact directory cannot be verified") from None

    def metadata(self, relative: str | Path = "") -> os.stat_result:
        parts = relative_parts(relative)
        try:
            if not parts:
                with self._directory(()) as (path, descriptor):
                    return os.stat(native_path(path), follow_symlinks=False) if descriptor is None else os.fstat(descriptor)
            with self._directory(parts[:-1]) as (parent, descriptor):
                if descriptor is None:
                    path = parent / parts[-1]
                    handle, _ = _win_open(path)
                    try:
                        info = os.stat(native_path(path), follow_symlinks=False)
                    finally:
                        _close(handle)
                else:
                    info = os.stat(parts[-1], dir_fd=descriptor, follow_symlinks=False)
                if stat.S_ISLNK(info.st_mode):
                    raise ArtifactAccessError("Artifact link or reparse point is unavailable")
                if not stat.S_ISDIR(info.st_mode) and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
                    raise ArtifactAccessError("Artifact is not an ordinary file or directory")
                return info
        except FileNotFoundError:
            raise FileNotFoundError("Artifact is unavailable") from None
        except OSError:
            raise ArtifactAccessError("Artifact metadata cannot be verified") from None

    @contextmanager
    def open(self, relative: str | Path) -> Iterator[tuple[BinaryIO, os.stat_result]]:
        parts = relative_parts(relative)
        if not parts:
            raise ArtifactAccessError("An artifact file is required")
        with ExitStack() as held:
            try:
                parent, descriptor = held.enter_context(self._directory(parts[:-1]))
                name = parts[-1]
                if descriptor is None:
                    handle, native = _win_open(parent / name, data=True)
                    try:
                        if native.attributes & _DIRECTORY:
                            raise ArtifactAccessError("Artifact is not an ordinary file")
                        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
                    except BaseException:
                        _close(handle)
                        raise
                else:
                    initial = os.stat(name, dir_fd=descriptor, follow_symlinks=False)
                    if not stat.S_ISREG(initial.st_mode) or initial.st_nlink != 1:
                        raise ArtifactAccessError("Artifact is not a single-link ordinary file")
                    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=descriptor)
                try:
                    stream = held.enter_context(os.fdopen(fd, "rb"))
                except BaseException:
                    os.close(fd)
                    raise
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ArtifactAccessError("Artifact is not a single-link ordinary file")
                if descriptor is not None and file_identity(initial) != file_identity(info):
                    raise ArtifactAccessError("Artifact identity changed at open")
                if info.st_size > MAX_FILE_BYTES:
                    raise ArtifactAccessError("Artifact exceeds the file size limit")
            except FileNotFoundError:
                raise FileNotFoundError("Artifact is unavailable") from None
            except OSError:
                raise ArtifactAccessError("Artifact file cannot be verified") from None
            yield stream, info
            if file_identity(os.fstat(stream.fileno())) != file_identity(info):
                raise ArtifactAccessError("Artifact changed during the read")

    @contextmanager
    def text(self, relative: str | Path, *, errors: str = "strict", newline: str | None = None):
        with self.open(relative) as (stream, _):
            handle = io.TextIOWrapper(stream, encoding="utf-8-sig", errors=errors, newline=newline)
            try:
                yield handle
            finally:
                handle.detach()

    def read(self, relative: str | Path) -> bytes:
        with self.open(relative) as (stream, before):
            data = stream.read(MAX_FILE_BYTES + 1)
            if len(data) != before.st_size or file_identity(os.fstat(stream.fileno())) != file_identity(before):
                raise ArtifactAccessError("Artifact changed during the read")
            return data


def is_artifact_file(path: Path) -> bool:
    try:
        return stat.S_ISREG(ArtifactTree(path.parent).metadata(path.name).st_mode)
    except FileNotFoundError:
        return False
