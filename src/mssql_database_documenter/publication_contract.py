"""Positive representation contract for privacy-controlled Git handoffs."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Mapping

from .csv_contract import CSV_REPRESENTATION, encode_cell as safe_csv_cell, read_table, write_table
from .profiling.extrema import TEXT_TYPES
from .publication_review import REVIEW_VERSION


PUBLICATION_CONTRACT_VERSION = "5"
TYPED_PROFILE_VALUE_CONTRACT_VERSION = "typed-profile-v2"
TYPED_PROFILE_PROVENANCE_VERSION = "native-sql-v1"

def is_publication_derivative(manifest: Mapping[str, object]) -> bool:
    """Recognize both current and historical handoffs as derivatives."""
    return (
        any(field in manifest for field in ("publication_status", "publication_contract_version", "csv_representation"))
        or manifest.get("git_export", []) != []
    )


# Declarative representation specification shared by the producer and the
# independent staged verifier.  Each boundary implements its own validation
# against this specification and inspects the bytes available at that boundary.
TYPED_PROFILE_VALUE_SPECS: dict[str, dict[str, object]] = {
    "bit": {
        "family": "bit", "serialization": "BOOLEAN_0_OR_1",
        "semantics": "BIT_AS_TINYINT_NATIVE_ORDER",
    },
    "tinyint": {"family": "integer", "serialization": "EXACT_INTEGER_TEXT", "minimum": 0, "maximum": 255},
    "smallint": {"family": "integer", "serialization": "EXACT_INTEGER_TEXT", "minimum": -32768, "maximum": 32767},
    "int": {"family": "integer", "serialization": "EXACT_INTEGER_TEXT", "minimum": -2147483648, "maximum": 2147483647},
    "bigint": {"family": "integer", "serialization": "EXACT_INTEGER_TEXT", "minimum": -9223372036854775808, "maximum": 9223372036854775807},
    "decimal": {"family": "decimal", "serialization": "EXACT_DECIMAL_TEXT"},
    "numeric": {"family": "decimal", "serialization": "EXACT_DECIMAL_TEXT"},
    "money": {"family": "money", "serialization": "EXACT_DECIMAL_TEXT", "minimum": "-922337203685477.5808", "maximum": "922337203685477.5807", "scale": 4},
    "smallmoney": {"family": "money", "serialization": "EXACT_DECIMAL_TEXT", "minimum": "-214748.3648", "maximum": "214748.3647", "scale": 4},
    "float": {"family": "float", "serialization": "ROUND_TRIPPABLE_FLOAT_TEXT"},
    "real": {"family": "real", "serialization": "ROUND_TRIPPABLE_FLOAT_TEXT"},
    "date": {"family": "date", "serialization": "ISO_8601"},
    "datetime": {"family": "datetime", "serialization": "ISO_8601"},
    "datetime2": {"family": "datetime2", "serialization": "ISO_8601"},
    "smalldatetime": {"family": "smalldatetime", "serialization": "ISO_8601"},
    "datetimeoffset": {"family": "datetimeoffset", "serialization": "ISO_8601"},
    "time": {"family": "time", "serialization": "ISO_8601"},
    **{
        name: {
            "family": "text", "serialization": "BOUNDED_NVARCHAR_4000",
            "semantics": "SQL_COLLATION_NATIVE_ORDER",
        }
        for name in TEXT_TYPES
    },
}

# Only these source representations may cross the publication boundary.  Each
# CSV is projected to the listed columns, so legacy/free-text additions cannot
# silently become publishable.
PUBLICATION_CSV_COLUMNS: dict[str, tuple[str, ...]] = {
    "03_schemas/schema_catalogue.csv": (
        "server_name", "database_name", "schema_id", "schema_name", "owner_name",
    ),
    "04_tables/table_catalogue.csv": (
        "server_name", "database_name", "schema_name", "object_name", "object_id",
        "create_date", "modify_date", "temporal_type_desc", "is_memory_optimized",
        "inferred_category", "classification_confidence",
    ),
    "04_tables/table_size_profile.csv": (
        "server_name", "database_name", "schema_name", "object_name", "row_count",
        "row_count_type", "reserved_kb", "used_kb", "data_kb", "index_kb",
    ),
    "04_tables/table_shape_profile.csv": (
        "server_name", "database_name", "schema_name", "object_name", "estimated_rows",
        "row_count", "row_count_type", "column_count", "nullable_columns",
        "identity_columns", "computed_columns", "identifier_columns", "string_columns",
        "numeric_columns", "date_time_columns", "binary_columns", "other_type_columns",
        "large_object_columns", "exact_count_status",
    ),
    "05_columns/column_catalogue.csv": (
        "server_name", "database_name", "schema_name", "object_name", "object_type",
        "object_id", "column_id", "column_name", "data_type", "system_data_type", "max_length",
        "precision", "scale", "collation_name", "is_nullable", "is_identity",
        "is_computed", "is_persisted", "is_rowguidcol", "is_sparse", "is_hidden",
        "generated_always_type_desc",
    ),
    "06_keys_relationships/primary_keys.csv": (
        "server_name", "database_name", "schema_name", "object_name", "constraint_name",
        "index_type_desc", "key_ordinal", "column_name", "is_descending_key",
    ),
    "06_keys_relationships/foreign_keys.csv": (
        "server_name", "database_name", "source_schema", "source_object",
        "constraint_name", "constraint_column_id", "source_column", "target_schema",
        "target_object", "target_column", "delete_action", "update_action",
        "is_disabled", "is_not_trusted", "is_not_for_replication",
    ),
    "13_data_profiling/sensitivity_classification.csv": (
        "server_name", "database_name", "schema_name", "object_name", "column_name",
        "data_type", "sensitivity_category", "masking_action", "evidence",
        "evidence_class", "confidence",
    ),
    "13_data_profiling/column_profile.csv": (
        "server_name", "database_name", "schema_name", "object_name", "column_name",
        "data_type", "estimated_table_rows", "sensitivity_category", "masking_action",
        "sensitivity_confidence", "sensitivity_evidence", "total_rows", "non_null_count",
        "null_count", "null_percent", "distinct_count", "distinct_percent",
        "minimum_value", "maximum_value", "empty_string_count", "whitespace_string_count",
        "zero_count", "negative_count", "minimum_length", "maximum_length",
        "average_numeric", "standard_deviation_numeric", "true_count", "false_count",
        "candidate_unique", "all_null", "constant_value", "profile_status",
        "read_safety_reason", "extrema_status", "extrema_semantics",
        "extrema_semantics_version", "extrema_base_type",
        "extrema_serialization", "extrema_reason",
        "minimum_value_source_utf16_units", "maximum_value_source_utf16_units",
        "extrema_truncated",
    ),
    "13_data_profiling/low_cardinality_values.csv": (
        "server_name", "database_name", "schema_name", "object_name", "column_name",
        "sensitivity_category", "masking_action", "sensitivity_confidence",
        "sensitivity_evidence", "value", "value_count", "total_rows", "value_percent",
        "value_source_utf16_units", "value_truncated",
    ),
    "14_samples/masking_report.csv": (
        "schema_name", "object_name", "object_type", "column_name", "category",
        "action", "confidence", "evidence",
    ),
    "14_samples/sample_index.csv": (
        "schema_name", "object_name", "object_type", "sample_file", "requested_rows",
        "returned_rows", "ordering_strategy", "status", "eligibility_reason",
        "eligibility_evidence", "projected_column_count",
        "omitted_computed_or_hidden_column_count", "masked_sensitive_column_count",
    ),
}

GENERATED_PUBLICATION_PATHS = frozenset({
    "00_run_metadata/manifest.json",
    "00_run_metadata/checksums.sha256",
    "99_git_handoff/git_export_policy.json",
    "99_git_handoff/safe_to_commit_checklist.md",
    "99_git_handoff/publication_readme.md",
    "99_git_handoff/structure_summary.md",
})


def normalized_path(path: Path | str) -> str:
    return Path(path).as_posix().casefold()


def is_sample_payload(path: Path) -> bool:
    return (
        len(path.parts) == 2
        and path.parts[0].casefold() == "14_samples"
        and path.suffix.casefold() == ".csv"
        and path.name.casefold() not in {"masking_report.csv", "sample_index.csv"}
    )


def project_csv(
    source: Path, destination: Path, columns: tuple[str, ...], *, spreadsheet: bool = True,
) -> tuple[int, tuple[str, ...], tuple[str, ...]]:
    """Project approved fields after validating the complete logical source."""
    source_fields, rows = read_table(source)
    selected = tuple(column for column in columns if column in source_fields)
    if not selected:
        raise ValueError(f"Publication CSV has no recognized columns: {source.name}")
    write_table(destination, selected, rows, spreadsheet=spreadsheet)
    dropped = tuple(field for field in source_fields if field not in selected)
    return len(rows), selected, dropped


def publication_classification_marker(evidence: str) -> str:
    if evidence.upper().startswith("OVERRIDE:"):
        return "OVERRIDE:REVIEWED_NON_SENSITIVE"
    return "CLASSIFICATION_SIGNAL_PRESENT" if evidence else ""


def markdown_escape(value: object) -> str:
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("`", "\\`").replace("\r", " ").replace("\n", " ")


def render_publication_readme(policy: Mapping[str, object]) -> str:
    return (
        "# Privacy-controlled Git handoff\n\n"
        "This directory is a publication-specific derivative, not the canonical local run.\n\n"
        f"- CSV representation: {CSV_REPRESENTATION}\n"
        f"- Publication contract: `{PUBLICATION_CONTRACT_VERSION}`\n"
        f"- Typed profile-value contract: `{TYPED_PROFILE_VALUE_CONTRACT_VERSION}`\n"
        f"- Sample policy: `{markdown_escape(policy.get('sample_policy', ''))}`\n"
        f"- Profile-value policy: `{markdown_escape(policy.get('profile_value_policy', ''))}`\n"
        f"- Exact-value authorization: `{REVIEW_VERSION}`\n"
        f"- Exact profile values retained after review: {int(policy.get('profile_values_retained', 0))}\n"
        f"- Profile values masked: {int(policy.get('profile_values_masked', 0))}\n"
        f"- Profile values withheld: {int(policy.get('profile_values_omitted', 0))}\n"
        f"- Source artifacts copied or transformed: {int(policy.get('source_artifacts_published', 0))}\n"
        f"- Source artifacts omitted: {int(policy.get('source_artifacts_omitted', 0))}\n\n"
        "Publication flow: admit the contained completed source by manifest and checksums; "
        "project only positively contracted fields into an isolated stage; transform profile/sample "
        "values under the selected policies; independently verify the actual staged bytes, inventory, "
        "checksums and deterministic derivatives; then atomically publish the verified stage.\n\n"
        "The canonical source manifest, actual inventory, and SHA-256 records were verified before staging. "
        "Exact extrema and distribution labels require source-bound, field-specific reviewed "
        "authorization, non-sensitive classification and native type evidence. Other values are "
        "masked or withheld. The private authorization record is excluded.\n\n"
        "When `masked_only` is selected, every nonempty sample cell is redacted or receives "
        "an ephemeral export-scoped `PUBMASK` pseudonym regardless of local classification. "
        "The key is not persisted, and tokens do not promise anonymity or cross-export linkage.\n\n"
        "Local reports, local HTML, object documentation, comparison output, regenerated reports, "
        "SQL definitions, free-text properties, errors, and logs are not automatically Git safe and "
        "are excluded unless a future positive representation contract explicitly admits them.\n\n"
        "Schema names, object names, aggregate counts, and deterministic pseudonyms may still disclose "
        "information. Human review is required before public sharing; this export is not a guarantee of "
        "absolute de-identification.\n"
    )


def _read_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    return read_table(path, spreadsheet=True)[1]


def render_structure_summary(staged_root: Path, policy: Mapping[str, object]) -> str:
    tables = _read_rows(staged_root / "04_Tables" / "TABLE_CATALOGUE.csv")
    columns = _read_rows(staged_root / "05_Columns" / "COLUMN_CATALOGUE.csv")
    relationships = _read_rows(staged_root / "06_Keys_Relationships" / "FOREIGN_KEYS.csv")
    lines = [
        "# Published structural summary", "",
        "Generated from contracted structural CSV fields and publication policy totals.", "",
        f"- Profile-value policy: {markdown_escape(policy.get('profile_value_policy', ''))}",
        f"- Exact-value contract: {TYPED_PROFILE_VALUE_CONTRACT_VERSION}",
        f"- Source artifacts omitted: {int(policy.get('source_artifacts_omitted', 0))}",
        f"- Tables: {len(tables)}", f"- Columns: {len(columns)}",
        f"- Declared foreign-key columns: {len(relationships)}", "",
        "## Tables", "", "| Schema | Object |", "|---|---|",
    ]
    for row in tables:
        lines.append(f"| {markdown_escape(row.get('schema_name', ''))} | {markdown_escape(row.get('object_name', ''))} |")
    if not tables:
        lines.append("| _Unavailable or omitted_ | _No contracted table rows_ |")
    lines.extend(("", "Profile extrema, distribution labels, samples, definitions, and free-text derivatives are intentionally not rendered here.", ""))
    return "\n".join(lines)


def expected_export_paths(policy: Mapping[str, object]) -> set[str]:
    paths = set(GENERATED_PUBLICATION_PATHS)
    paths.update(str(path).casefold() for path in policy.get("published_source_artifacts", []) if isinstance(path, str))
    return paths


__all__ = (
    "GENERATED_PUBLICATION_PATHS", "PUBLICATION_CONTRACT_VERSION",
    "PUBLICATION_CSV_COLUMNS", "expected_export_paths", "is_sample_payload",
    "normalized_path", "project_csv", "render_publication_readme",
    "render_structure_summary", "safe_csv_cell",
    "TYPED_PROFILE_PROVENANCE_VERSION", "TYPED_PROFILE_VALUE_CONTRACT_VERSION",
    "TYPED_PROFILE_VALUE_SPECS",
)
