"""OS enforcement for the local comparison slot and its disposable worker."""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import os
import signal
import stat
import threading

from .budgets import ComparisonLimits, ComparisonProcessError


_PROCESS_SLOT = threading.Lock()
_SLOT_OWNER = threading.local()


def _busy() -> ComparisonProcessError:
    return ComparisonProcessError("COMPARISON_BUSY", "A comparison is already active. Try again when it finishes.")


def _unavailable() -> ComparisonProcessError:
    return ComparisonProcessError("COMPARISON_LIMITS_UNAVAILABLE", "The operating system could not enforce comparison limits")


@contextmanager
def comparison_slot():
    """Immediate backpressure across local entry points and application instances."""
    if getattr(_SLOT_OWNER, "active", False):
        yield
        return
    if not _PROCESS_SLOT.acquire(blocking=False):
        raise _busy()
    try:
        with _operating_system_slot():
            _SLOT_OWNER.active = True
            try:
                yield
            finally:
                _SLOT_OWNER.active = False
    finally:
        _PROCESS_SLOT.release()


if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    def _api(name, result, *arguments):
        call = getattr(_kernel, name)
        call.restype = result
        call.argtypes = arguments
        return call

    _close = _api("CloseHandle", wintypes.BOOL, wintypes.HANDLE)
    _create_mutex = _api("CreateMutexW", wintypes.HANDLE, wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    _wait = _api("WaitForSingleObject", wintypes.DWORD, wintypes.HANDLE, wintypes.DWORD)
    _release = _api("ReleaseMutex", wintypes.BOOL, wintypes.HANDLE)
    _create_job = _api("CreateJobObjectW", wintypes.HANDLE, wintypes.LPVOID, wintypes.LPCWSTR)
    _set_job = _api(
        "SetInformationJobObject", wintypes.BOOL, wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD,
    )
    _assign = _api("AssignProcessToJobObject", wintypes.BOOL, wintypes.HANDLE, wintypes.HANDLE)
    _query_job = _api(
        "QueryInformationJobObject", wintypes.BOOL, wintypes.HANDLE, ctypes.c_int,
        wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
    )
    _get_user = ctypes.WinDLL("advapi32", use_last_error=True).GetUserNameW
    _get_user.restype = wintypes.BOOL
    _get_user.argtypes = [wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    _JOB_FLAGS = 0x0008 | 0x0200 | 0x2000  # ACTIVE_PROCESS | JOB_MEMORY | KILL_ON_JOB_CLOSE.

    class _BasicLimits(ctypes.Structure):
        _fields_ = [
            ("process_user_time", ctypes.c_int64), ("job_user_time", ctypes.c_int64),
            ("flags", wintypes.DWORD),
            ("min_working_set", ctypes.c_size_t), ("max_working_set", ctypes.c_size_t),
            ("active_processes", wintypes.DWORD), ("affinity", ctypes.c_size_t),
            ("priority_class", wintypes.DWORD), ("scheduling_class", wintypes.DWORD),
        ]

    class _ExtendedLimits(ctypes.Structure):
        _fields_ = [
            ("basic", _BasicLimits), ("io_counters", ctypes.c_uint64 * 6),
            ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
            ("peak_process_memory", ctypes.c_size_t), ("peak_job_memory", ctypes.c_size_t),
        ]

    @contextmanager
    def _operating_system_slot():
        name = ctypes.create_unicode_buffer(257)
        size = wintypes.DWORD(len(name))
        if not _get_user(name, ctypes.byref(size)):
            raise _unavailable()
        account = hashlib.sha256(name.value.casefold().encode("utf-8")).hexdigest()
        mutex = _create_mutex(None, False, r"Global\SchoolERP.Documenter.Comparison." + account)
        if not mutex:
            raise _unavailable()
        try:
            status = _wait(mutex, 0)
            if status == 258:  # WAIT_TIMEOUT
                raise _busy()
            if status not in {0, 0x80}:  # WAIT_OBJECT_0 / WAIT_ABANDONED
                raise _unavailable()
            try:
                yield
            finally:
                _release(mutex)
        finally:
            _close(mutex)

    @contextmanager
    def worker_limits(process, limits: ComparisonLimits):
        """Bind the waiting child to a Job before transmitting its start byte."""
        if process._handle is None:
            raise _unavailable()
        job = _create_job(None, None)
        if not job:
            raise _unavailable()
        try:
            state = _ExtendedLimits()
            state.basic.flags = _JOB_FLAGS
            state.basic.active_processes = 1
            state.job_memory = limits.memory_bytes
            if not _set_job(job, 9, ctypes.byref(state), ctypes.sizeof(state)):
                raise _unavailable()
            if not _assign(job, int(process._handle)):
                raise _unavailable()
            yield
        finally:
            _close(job)

else:
    @contextmanager
    def _operating_system_slot():
        if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
            raise _unavailable()
        import fcntl

        flags = os.O_CREAT | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_RDWR | os.O_NONBLOCK
        path = f"/tmp/schoolerp-documenter-comparison-{os.getuid()}.lock"
        try:
            descriptor = os.open(path, flags, 0o600)
        except OSError:
            raise _unavailable() from None
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1 or info.st_mode & 0o077:
                raise _unavailable()
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise _busy() from None
            except OSError:
                raise _unavailable() from None
            yield
        finally:
            os.close(descriptor)

    @contextmanager
    def worker_limits(process, limits: ComparisonLimits):
        """Linux uses a new session and hard limits applied by the worker."""
        yield


def terminate_worker(process) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        process.kill()
    elif os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait(timeout=5)


def apply_worker_self_limits(limits: ComparisonLimits) -> None:
    if os.name == "nt":
        state = _ExtendedLimits()
        if (
            not _query_job(None, 9, ctypes.byref(state), ctypes.sizeof(state), None)
            or state.basic.flags & _JOB_FLAGS != _JOB_FLAGS
            or state.basic.active_processes != 1
            or not 0 < state.job_memory <= limits.memory_bytes
        ):
            raise _unavailable()
        return
    import resource

    for kind, ceiling in (
        (resource.RLIMIT_AS, limits.memory_bytes),
        (resource.RLIMIT_CPU, limits.wall_seconds),
        (resource.RLIMIT_FSIZE, limits.result_bytes),
    ):
        _, hard = resource.getrlimit(kind)
        effective = ceiling if hard == resource.RLIM_INFINITY else min(ceiling, hard)
        resource.setrlimit(kind, (effective, effective))
