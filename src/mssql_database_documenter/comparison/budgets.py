"""Finite comparison policy and streaming bounds for private evidence."""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, fields
import json
import math
from functools import wraps
import os
import re
from time import monotonic
from typing import Any, Callable, TextIO

from ..artifact_access import ArtifactTree, reject_json_constant, unique_json_object


class ComparisonProcessError(RuntimeError):
    """A safe comparison failure, with no artifact contents or private paths."""

    def __init__(self, code: str, message: str | None = None) -> None:
        super().__init__(code if message is None else message)
        self.code = "WORKER_FAILED" if message is None else code


@dataclass(frozen=True, slots=True)
class ComparisonLimits:
    file_bytes: int
    input_bytes: int
    field_bytes: int
    csv_fields: int
    rows_per_category: int
    input_rows: int
    memory_bytes: int
    wall_seconds: int
    result_bytes: int
    export_bytes: int
    cache_bytes: int
    cache_count: int
    cache_seconds: int

    def __post_init__(self) -> None:
        if any(type(getattr(self, field.name)) is not int or getattr(self, field.name) < 1 for field in fields(self)):
            raise ValueError("Comparison limits must be positive integers")


_MIB = 1024 * 1024
DEFAULT_LIMITS = ComparisonLimits(
    file_bytes=32 * _MIB, input_bytes=96 * _MIB, field_bytes=4 * _MIB,
    csv_fields=256, rows_per_category=50_000, input_rows=150_000,
    memory_bytes=1024 * _MIB, wall_seconds=180, result_bytes=32 * _MIB,
    export_bytes=96 * _MIB, cache_bytes=96 * _MIB, cache_count=4, cache_seconds=600,
)


class ComparisonBudget:
    def __init__(
        self, limits: ComparisonLimits, *, timeout_seconds: float | None = None,
        cancelled: Callable[[], bool] | None = None,
    ) -> None:
        if timeout_seconds is not None and (not math.isfinite(timeout_seconds) or timeout_seconds < 0):
            raise ValueError("Comparison timeout must be finite and nonnegative")
        self.limits = limits
        duration = limits.wall_seconds if timeout_seconds is None else min(limits.wall_seconds, timeout_seconds)
        self.deadline = monotonic() + duration
        self.cancelled = cancelled
        self.input_bytes = 0
        self.input_rows = 0
        self.result_rows = 0
        self.result_row_bytes = 0
        self.output_bytes = 0

    def check(self) -> None:
        if self.cancelled is not None and self.cancelled():
            raise ComparisonProcessError("COMPARISON_CANCELLED", "Comparison cancelled")
        if self.remaining() <= 0:
            raise ComparisonProcessError("COMPARISON_TIMEOUT", "Comparison time limit reached")

    def remaining(self) -> float:
        return max(0.0, self.deadline - monotonic())

    def admit_file(self, _name: str, size: int) -> None:
        self.check()
        require_size(size, self.limits.file_bytes, "INPUT_FILE_LIMIT")
        self.input_bytes += size
        require_size(self.input_bytes, self.limits.input_bytes, "INPUT_BYTES_LIMIT")

    def account_input_rows(self, count: int) -> None:
        require_size(count, self.limits.rows_per_category, "INPUT_ROW_LIMIT")
        self.input_rows += count
        require_size(self.input_rows, self.limits.input_rows, "INPUT_ROWS_LIMIT")

    def account_result_rows(self, count: int) -> None:
        self.check()
        require_size(count, self.limits.rows_per_category, "CATEGORY_ROW_LIMIT")
        self.result_rows += count
        require_size(self.result_rows, self.limits.input_rows, "RESULT_ROW_LIMIT")

    def account_result_row(self, row: dict[str, Any]) -> None:
        remaining = self.limits.result_bytes - self.result_row_bytes
        self.result_row_bytes += wire_size(row, remaining)

    def account_output(self, size: int, limit: int, code: str) -> None:
        self.check()
        self.output_bytes += size
        require_size(self.output_bytes, limit, code)


_MESSAGES = {
    "INPUT_FILE_LIMIT": "A comparison artifact exceeds the per-file limit",
    "INPUT_BYTES_LIMIT": "The selected runs exceed the total input size limit",
    "INPUT_FIELD_LIMIT": "An artifact field exceeds the comparison field limit",
    "INPUT_COLUMN_LIMIT": "A CSV record exceeds the comparison column limit",
    "INPUT_ROW_LIMIT": "A CSV artifact exceeds the comparison row limit",
    "INPUT_ROWS_LIMIT": "The selected runs exceed the comparison row limit",
    "INPUT_JSON_LIMIT": "A comparison JSON artifact exceeds the structure limit",
    "CATEGORY_ROW_LIMIT": "A category exceeds the comparison row limit",
    "RESULT_ROW_LIMIT": "The result exceeds the comparison row limit",
    "RESULT_BYTES_LIMIT": "The comparison result exceeds the size limit",
    "EXPORT_BYTES_LIMIT": "The comparison export exceeds the size limit",
    "CACHE_BYTES_LIMIT": "The result exceeds the private browser cache limit",
    "DIFF_WORK_LIMIT": "A text difference exceeds the comparison complexity limit",
}


def require_size(size: int, limit: int, code: str) -> None:
    if size > limit:
        raise ComparisonProcessError(code, _MESSAGES[code])


_CURRENT: ContextVar[ComparisonBudget | None] = ContextVar("comparison_budget", default=None)


def current_budget() -> ComparisonBudget | None:
    return _CURRENT.get()


@contextmanager
def apply_budget(budget: ComparisonBudget):
    token = _CURRENT.set(budget)
    try:
        yield
    finally:
        _CURRENT.reset(token)


def wire_size(value: Any, limit: int) -> int:
    encoder = json.JSONEncoder(ensure_ascii=False, separators=(",", ":"), default=str, allow_nan=False)
    size = 0
    for chunk in encoder.iterencode(value):
        size += len(chunk.encode("utf-8"))
        require_size(size, limit, "RESULT_BYTES_LIMIT")
    return size


def bounded_rows(operation):
    """Keep the standalone in-memory comparator under the same local admission policy."""
    @wraps(operation)
    def compare(*args, **kwargs):
        if current_budget() is not None:
            return operation(*args, **kwargs)
        from .process_limits import comparison_slot
        with comparison_slot(), apply_budget(ComparisonBudget(DEFAULT_LIMITS)):
            return operation(*args, **kwargs)
    return compare


def read_bounded(tree: ArtifactTree, path: str | os.PathLike[str], limit: int, code: str) -> bytes:
    require_size(tree.metadata(path).st_size, limit, code)
    with tree.open(path) as (handle, info):
        require_size(info.st_size, limit, code)
        data = handle.read(info.st_size + 1)
        if len(data) != info.st_size:
            raise ComparisonProcessError("ARTIFACT_SIZE_CHANGED", "A comparison artifact changed while reading")
        return data


_JSON_TOKEN = re.compile(r'"(?:[^"\\]++|\\.)*+"|[\[\]{},:]|"', re.DOTALL)


def parse_bounded_json(
    text: str, limits: ComparisonLimits, *, code: str = "INPUT_JSON_LIMIT",
    field_limit: int | None = None, **options: Any,
) -> Any:
    """Check expansion and nesting before the standard decoder builds containers."""
    depth = 0
    field_limit = limits.field_bytes if field_limit is None else field_limit
    token_limit = max(128, limits.memory_bytes // 512)
    for index, match in enumerate(_JSON_TOKEN.finditer(text), 1):
        require_size(index, token_limit, code)
        token = match.group()
        if token in {"{", "["}:
            depth += 1
            require_size(depth, 48, code)
        elif token in {"}", "]"}:
            depth -= 1
        elif token.startswith('"') and len(token) > field_limit // 4:
            value = json.loads(token)
            require_size(len(value.encode("utf-8")), field_limit, "INPUT_FIELD_LIMIT")
    return json.loads(text, **options)


def read_evidence_json(tree: ArtifactTree, path: str | os.PathLike[str], *, always: bool = False, **options: Any) -> Any:
    budget = current_budget()
    options.setdefault("object_pairs_hook", unique_json_object)
    options.setdefault("parse_constant", reject_json_constant)
    if budget is None and not always:
        return json.loads(tree.read(path).decode("utf-8-sig"), **options)
    if budget is not None:
        budget.check()
    limits = budget.limits if budget is not None else DEFAULT_LIMITS
    data = read_bounded(tree, path, limits.file_bytes, "INPUT_FILE_LIMIT")
    return parse_bounded_json(data.decode("utf-8-sig"), limits, **options)


_CSV_PART = re.compile(rb'[^,"\r\n]+|[,"\r\n]')
_BOM = b"\xef\xbb\xbf"
_SHEET_PREFIX = b"CSV-TEXT-v1:"
_CHUNK_BYTES = 64 * 1024


def count_csv(tree: ArtifactTree, relative: str, budget: ComparisonBudget, *, spreadsheet: bool) -> int:
    """Bound logical RFC CSV rows before a parser allocates their cells."""
    field_limit = budget.limits.field_bytes
    raw_limit = len(_SHEET_PREFIX) + 4 * ((field_limit + 2) // 3) if spreadsheet else field_limit
    width = 1
    count = 0
    field_size = 0
    head = b""
    tail = b""
    quoted = False
    after_quote = False
    pending_lf = False
    started = False

    def add(data: bytes) -> None:
        nonlocal field_size, head, tail
        field_size += len(data)
        require_size(field_size, raw_limit, "INPUT_FIELD_LIMIT")
        if spreadsheet:
            if len(head) < len(_SHEET_PREFIX):
                head += data[:len(_SHEET_PREFIX) - len(head)]
            tail = (tail + data[-2:])[-2:]

    def finish_field() -> None:
        nonlocal field_size, head, tail
        size = field_size
        if spreadsheet and head == _SHEET_PREFIX:
            # Canonical base64 is independently checked by the CSV contract.
            size = (size - len(_SHEET_PREFIX)) // 4 * 3 - len(tail) + len(tail.rstrip(b"="))
        require_size(size, field_limit, "INPUT_FIELD_LIMIT")
        field_size = 0
        head = tail = b""

    with tree.open(relative) as (stream, _):
        prefix = stream.read(len(_BOM))
        if prefix != _BOM:
            stream.seek(0)
        while chunk := stream.read(_CHUNK_BYTES):
            budget.check()
            for match in _CSV_PART.finditer(chunk):
                data = match.group()
                if pending_lf:
                    pending_lf = False
                    if data == b"\n":
                        continue
                started = True
                if after_quote:
                    after_quote = False
                    if data == b'"':
                        add(data)
                        continue
                    quoted = False
                if quoted:
                    if data == b'"':
                        after_quote = True
                    else:
                        add(data)
                elif data == b'"' and not field_size:
                    quoted = True
                elif data == b",":
                    finish_field()
                    width += 1
                    require_size(width, budget.limits.csv_fields, "INPUT_COLUMN_LIMIT")
                elif data in {b"\r", b"\n"}:
                    finish_field()
                    count += 1
                    require_size(count, budget.limits.rows_per_category + 1, "INPUT_ROW_LIMIT")
                    pending_lf = data == b"\r"
                    width = 1
                    started = False
                else:
                    add(data)
    if started:
        finish_field()
        count += 1
    return max(0, count - 1)


class LimitedWriter:
    """A UTF-8 writer that checks aggregate staging bytes before every write."""

    def __init__(
        self, stream: TextIO, budget: ComparisonBudget, limit: int, code: str,
        *, check: Callable[[], None] | None = None,
    ) -> None:
        self.stream = stream
        self.budget = budget
        self.limit = limit
        self.code = code
        self.check = check

    def write(self, value: str) -> int:
        if self.check is not None:
            self.check()
        self.budget.account_output(len(value.encode("utf-8")), self.limit, self.code)
        return self.stream.write(value)
