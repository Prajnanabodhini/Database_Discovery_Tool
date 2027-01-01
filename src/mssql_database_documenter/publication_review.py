"""Private, run-bound authorization for exact Git publication fields."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from typing import Mapping

from .artifact_access import ArtifactAccessError, ArtifactTree, local_path


REVIEW_VERSION = "reviewed-publication-fields-v1"
PROFILE_VALUE_FIELDS = {
    "column_profile.csv": ("minimum_value", "maximum_value"),
    "low_cardinality_values.csv": ("value",),
}
IDENTITY_FIELDS = ("schema_name", "object_name", "column_name")
CONTROL = Path("00_Run_Metadata")
MAX_REVIEW_BYTES = 1024 * 1024
ALLOWED_FIELDS = frozenset(field for fields in PROFILE_VALUE_FIELDS.values() for field in fields)


class PublicationReviewError(ValueError):
    """A safe error for unavailable or invalid authorization evidence."""


@dataclass(frozen=True)
class PublicationReview:
    path: Path
    digest: str
    manifest_sha256: str
    checksums_sha256: str
    grants: frozenset[tuple[str, str, str, str]]

    def allows(self, row: Mapping[str, str], field: str) -> bool:
        return (*exact_identity(row), field) in self.grants

    def matches_source(self, frozen_root: Path) -> bool:
        return (
            _sha256(frozen_root / CONTROL / "manifest.json") == self.manifest_sha256
            and _sha256(frozen_root / CONTROL / "checksums.sha256") == self.checksums_sha256
        )

    def verify_unchanged(self) -> None:
        if hashlib.sha256(_read_review(self.path)).hexdigest() != self.digest:
            raise PublicationReviewError("Publication review changed during export")


def exact_identity(row: Mapping[str, str]) -> tuple[str, str, str]:
    return row.get("schema_name", ""), row.get("object_name", ""), row.get("column_name", "")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_review(path: Path) -> bytes:
    try:
        with ArtifactTree(path.parent).open(path.name) as (stream, info):
            if info.st_size > MAX_REVIEW_BYTES:
                raise PublicationReviewError("Publication review exceeds its size limit")
            return stream.read(MAX_REVIEW_BYTES + 1)
    except (ArtifactAccessError, OSError) as exc:
        raise PublicationReviewError("Publication review cannot be read safely") from exc


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise PublicationReviewError("Publication review contains duplicate keys")
        result[key] = value
    return result


def load_publication_review(
    path: Path, frozen_root: Path, *, output_root: Path, git_export_root: Path,
) -> PublicationReview:
    path = local_path(path)
    if any(path.is_relative_to(local_path(root)) for root in (output_root, git_export_root)):
        raise PublicationReviewError("Publication review must be outside the evidence roots")
    data = _read_review(path)
    try:
        document = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_object)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise PublicationReviewError("Publication review is not valid JSON") from None
    if (
        not isinstance(document, dict)
        or set(document) != {"schema_version", "source_manifest_sha256", "source_checksums_sha256", "columns"}
        or document["schema_version"] != REVIEW_VERSION
        or not isinstance(document["columns"], list)
        or not document["columns"]
    ):
        raise PublicationReviewError("Publication review has an invalid schema")

    grants = set()
    occupied = set()
    for entry in document["columns"]:
        if not isinstance(entry, dict) or set(entry) != {*IDENTITY_FIELDS, "fields"}:
            raise PublicationReviewError("Publication review has an invalid column entry")
        identity = exact_identity(entry)
        fields = entry["fields"]
        if (
            any(not isinstance(name, str) or not name.strip() or "\0" in name for name in identity)
            or not isinstance(fields, list) or not fields
            or any(not isinstance(field, str) or field not in ALLOWED_FIELDS for field in fields)
            or len(fields) != len(set(fields))
        ):
            raise PublicationReviewError("Publication review has an invalid column or value field")
        key = tuple(name.casefold() for name in identity)
        if key in occupied:
            raise PublicationReviewError("Publication review has duplicate column entries")
        occupied.add(key)
        grants.update((*identity, field) for field in fields)

    review = PublicationReview(
        path, hashlib.sha256(data).hexdigest(), document["source_manifest_sha256"],
        document["source_checksums_sha256"], frozenset(grants),
    )
    if not review.matches_source(frozen_root):
        raise PublicationReviewError("Publication review does not match the verified source inventory")
    return review


def has_exact_text_proof(value: str, row: Mapping[str, str], field: str) -> bool:
    """Require positive untruncated producer metadata for bounded SQL text."""
    marker = "value_truncated" if field == "value" else "extrema_truncated"
    return (
        row.get(marker, "").casefold() == "false"
        and row.get(f"{field}_source_utf16_units") == str(len(value.encode("utf-16-le")) // 2)
        and len(value.encode("utf-16-le")) <= 8000
    )

