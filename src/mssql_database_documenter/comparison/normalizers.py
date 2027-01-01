"""Input normalization that preserves canonical evidence values."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
import math
import re

from ..artifact_access import ArtifactTree, is_artifact_file
from ..csv_contract import raise_csv_field_limit, read_records
from ..publication_contract import TYPED_PROFILE_VALUE_SPECS
from typing import Any
import unicodedata


def read_csv_rows(path: Path, *, spreadsheet: bool = False) -> list[dict[str, str]]:
    if not is_artifact_file(path):
        return []
    with ArtifactTree(path.parent).text(path.name, newline="") as handle:
        fields, rows = read_records(handle, spreadsheet=spreadsheet)
        return [dict(zip(fields, row, strict=True)) for row in rows]


def stable_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def stable_key(value: Any) -> str:
    """Normalize identity text without altering canonical source evidence."""
    return unicodedata.normalize("NFKC", stable_text(value)).strip().casefold()


def exact_identity_key(value: Any) -> str:
    """Trim identity transport padding while preserving case and distinct Unicode text."""
    return unicodedata.normalize("NFC", stable_text(value)).strip()


_NUMBER = re.compile(r"[+-]?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]{1,3})?", re.ASCII)
_JSON_SAFE_INTEGER = 2**53 - 1


def number(value: Any) -> Decimal | None:
    """Parse finite SQL/JSON numeric text without guessing separators or zero."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if len(text) > 128 or not _NUMBER.fullmatch(text):
        return None
    try:
        result = Decimal(text)
    except InvalidOperation:
        return None
    return result if result.is_finite() and -400 <= result.adjusted() <= 400 else None


def valid_native_extremum(value: str, row: dict[str, Any]) -> bool:
    if row.get("extrema_status") != "AVAILABLE" or row.get("extrema_semantics_version") != "native-sql-v1":
        return False
    specification = TYPED_PROFILE_VALUE_SPECS.get(str(row.get("extrema_base_type", "")).casefold())
    if not specification or (
        row.get("extrema_semantics") != specification.get("semantics", "NATIVE_SQL_ORDER")
        or row.get("extrema_serialization") != specification["serialization"]
        or str(row.get("extrema_truncated", False)).casefold() not in {"false", "0"}
    ):
        return False
    family = specification["family"]
    try:
        if family == "text":
            return len(value.encode("utf-16-le")) <= 8000
        if family == "date":
            return date.fromisoformat(value).isoformat() == value
        if family == "time":
            return time.fromisoformat(value).isoformat() == value and time.fromisoformat(value).tzinfo is None
        if family in {"datetime", "datetime2", "smalldatetime", "datetimeoffset"}:
            parsed = datetime.fromisoformat(value)
            offset = parsed.utcoffset()
            if parsed.isoformat() != value:
                return False
            if family == "datetimeoffset":
                return offset is not None and abs(offset) <= timedelta(hours=14)
            if offset is not None:
                return False
            if family == "datetime":
                return parsed.date() >= date(1753, 1, 1)
            if family == "smalldatetime":
                return date(1900, 1, 1) <= parsed.date() <= date(2079, 6, 6) and not (parsed.second or parsed.microsecond)
            return True
    except (ValueError, UnicodeError):
        return False
    if family == "bit":
        return value in {"0", "1"}
    parsed = number(value)
    if parsed is None or value != value.strip():
        return False
    if family == "integer":
        return re.fullmatch(r"0|-?[1-9][0-9]*", value) is not None and specification["minimum"] <= parsed <= specification["maximum"]
    if family in {"decimal", "money"}:
        if not re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value):
            return False
        if family == "money":
            return (
                Decimal(str(specification["minimum"])) <= parsed <= Decimal(str(specification["maximum"]))
                and parsed.as_tuple().exponent >= -specification["scale"]
            )
        return len(parsed.as_tuple().digits) <= 38 and parsed.as_tuple().exponent >= -38
    if family in {"float", "real"}:
        converted = float(parsed)
        return math.isfinite(converted) and repr(converted) == value and (
            family == "float" or abs(converted) <= 3.4028235e38
        )
    return False


def json_number(value: Decimal | None) -> int | float | str | None:
    """Represent exact values losslessly across JSON and JavaScript."""
    if value is None:
        return None
    if value == value.to_integral_value():
        return int(value) if value.copy_abs() <= _JSON_SAFE_INTEGER else str(int(value))
    approximate = float(value)
    if math.isfinite(approximate) and Decimal(str(approximate)) == value:
        return approximate
    return format(value, "f")


def numeric_change(left: Decimal, right: Decimal) -> tuple[int | float | str, int | float | str | None]:
    # Bounded input lexemes and exponents fit this context even at opposite
    # ends of the accepted range. Percent changes retain 34 significant digits.
    with localcontext() as context:
        context.prec = 1024
        difference = right - left
        context.prec = 34
        percent = difference * 100 / left if left else None
    return json_number(difference), json_number(percent)
