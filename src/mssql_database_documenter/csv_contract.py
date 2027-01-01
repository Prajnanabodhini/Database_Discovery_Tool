"""Logical CSV records and the versioned, reversible spreadsheet presentation."""

from __future__ import annotations

import base64
import binascii
import csv
from collections.abc import Iterable, Mapping
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import TextIO
import unicodedata


CSV_REPRESENTATION = "spreadsheet-safe-csv-v1"
CSV_REPRESENTATION_FIELD = "spreadsheet_csv_representation"
_TEXT_PREFIX = "CSV-TEXT-v1:"
_SAFE_NEGATIVE = re.compile(r"-(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?", re.ASCII)


class CsvContractError(ValueError):
    """A finite CSV contract error without the offending data."""


def raise_csv_field_limit() -> None:
    limit = sys.maxsize
    while limit > 131_072:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 10


def _text(value: object) -> str:
    return "" if value is None else str(value)


def _header_key(value: str) -> str:
    return unicodedata.normalize("NFKC", value).strip().casefold()


def validate_headers(headers: Iterable[str]) -> tuple[str, ...]:
    fields = tuple(headers)
    if any(not isinstance(field, str) or not _header_key(field) for field in fields):
        raise CsvContractError("CSV_INVALID_HEADER: CSV has invalid headers")
    if len({_header_key(field) for field in fields}) != len(fields):
        raise CsvContractError("CSV_DUPLICATE_HEADER: CSV has duplicate headers")
    return fields


def needs_encoding(text: str) -> bool:
    # Normalize for detection only. Preserve the original bytes in the token.
    normalized = unicodedata.normalize("NFKC", text)
    if normalized.casefold().startswith(_TEXT_PREFIX.casefold()):
        return True
    if not text:
        return False
    if any(unicodedata.category(ch) == "Cc" and ch not in "\r\n\t" for ch in text):
        return True
    index = 0
    while index < len(normalized):
        ch = normalized[index]
        if unicodedata.category(ch) in {"Cc", "Cf"}:
            return True
        if not ch.isspace() and ch != "'":
            break
        index += 1
    candidate = normalized[index:]
    if candidate.casefold().startswith("sep="):
        return True
    if candidate.startswith(("=", "+", "-", "@", "−")):
        # Only the complete original ASCII negative number is exempt.
        return not bool(_SAFE_NEGATIVE.fullmatch(text))
    return False


def encode_cell(value: object) -> str:
    text = _text(value)
    if not needs_encoding(text):
        return text
    payload = base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")
    return _TEXT_PREFIX + payload


def decode_cell(text: str) -> str:
    """Validate and decode a cell only inside a declared presentation."""
    if not text.startswith(_TEXT_PREFIX):
        if needs_encoding(text):
            raise CsvContractError("CSV_UNENCODED_SHEET_TEXT")
        return text
    try:
        encoded = text[len(_TEXT_PREFIX):].encode("ascii")
        value = base64.b64decode(encoded, altchars=b"-_", validate=True).decode("utf-8")
    except (UnicodeError, binascii.Error):
        raise CsvContractError("CSV_INVALID_SHEET_TOKEN") from None
    if encode_cell(value) != text:
        raise CsvContractError("CSV_NONCANONICAL_SHEET_TOKEN")
    return value


def read_records(handle: TextIO, *, spreadsheet: bool = False):
    """Return validated headers and a streaming iterator of logical records."""
    raise_csv_field_limit()
    reader = csv.reader(handle, strict=True)
    attributes = tuple(next(reader, ()))
    fields = validate_headers(attributes)
    if spreadsheet:
        fields = validate_headers(decode_cell(value) for value in fields)

    def records():
        for record in reader:
            if not fields or len(record) != len(fields):
                raise CsvContractError("CSV_ROW_WIDTH: CSV has a row-width mismatch")
            yield tuple(decode_cell(value) for value in record) if spreadsheet else tuple(record)

    return fields, records()


def write_records(handle: TextIO, headers: Iterable[str], records: Iterable[tuple], *, spreadsheet: bool = False) -> None:
    fields = validate_headers(headers)
    stored = validate_headers(encode_cell(field) for field in fields) if spreadsheet else fields
    writer = csv.writer(handle)
    writer.writerow(stored)
    for record in records:
        if not fields or len(record) != len(fields):
            raise CsvContractError("CSV_ROW_WIDTH: CSV has a row-width mismatch")
        writer.writerow(tuple(encode_cell(value) for value in record) if spreadsheet else record)


def read_table(path: Path, *, spreadsheet: bool = False) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        fields, records = read_records(handle, spreadsheet=spreadsheet)
        return fields, [dict(zip(fields, values, strict=True)) for values in records]


def write_table(
    path: Path, headers: Iterable[str], rows: Iterable[Mapping[str, object]], *,
    spreadsheet: bool = False, strict_rows: bool = False,
) -> None:
    fields = validate_headers(headers)
    expected = set(fields)

    def records():
        for row in rows:
            if strict_rows and row.keys() != expected:
                raise CsvContractError("CSV_ROW_WIDTH: CSV row fields do not match its header")
            yield tuple(row.get(field, "") for field in fields)

    path.parent.mkdir(parents=True, exist_ok=True)
    if not (spreadsheet or strict_rows):
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            write_records(handle, fields, records())
        return
    pending = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", dir=path.parent, encoding="utf-8-sig", newline="", delete=False,
        ) as handle:
            pending = Path(handle.name)
            write_records(handle, fields, records(), spreadsheet=spreadsheet)
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
