import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import mssql_database_documenter.git_export as git_export_module
from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.publication_review import REVIEW_VERSION, load_publication_review
from mssql_database_documenter.run_admission import snapshot_tree
from mssql_database_documenter.lifecycle import evaluate_lifecycle, full_stage_plan
from mssql_database_documenter.reporting.stages import ReportingStagesMixin


DERIVATIVE_CANARY = "Derivative Canary Person 94731"


def write_csv(path: Path, fieldnames: tuple[str, ...], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def finalize_source_run(run: Path) -> None:
    """Mirror the production manifest/checksum coverage for synthetic evidence."""
    manifest_path = run / "00_Run_Metadata" / "manifest.json"
    checksum_path = run / "00_Run_Metadata" / "checksums.sha256"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"] = sorted({
        path.relative_to(run).as_posix()
        for path in run.rglob("*") if path.is_file()
    } | {
        manifest_path.relative_to(run).as_posix(),
        checksum_path.relative_to(run).as_posix(),
    })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(run).as_posix()}"
        for path in sorted(path for path in run.rglob("*") if path.is_file() and path != checksum_path)
    ]
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def sample_run(base: Path) -> tuple[Path, Path]:
    run = base / "output" / "School" / "run_20260101"
    metadata = run / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    plan = full_stage_plan(SimpleNamespace(
        programmable_logic=True, data_profiles=True, samples=True,
        relationship_validation=True, pipeline_metadata=True,
    ))
    stages = [
        {"prompt": row["prompt"], "stage": row["stage"], "status": row["expected_status"]}
        for row in plan
    ]
    lifecycle = evaluate_lifecycle(
        run_kind="full-discovery", intended_operation="full-discovery",
        resolved_mode="safe-profile", expected_stage_plan=plan, stages=stages,
        phase="SUCCESS", stop_reason="FULL_EXPECTED_STAGE_PLAN_ACCOUNTED",
    )
    (metadata / "manifest.json").write_text(
        json.dumps({
            "database": "School", "run_id": "20260101", "configuration": {},
            "files": [], "stages": stages, "lifecycle": lifecycle,
        }),
        encoding="utf-8",
    )
    sample = run / "14_Samples" / "dbo__Student.csv"
    write_csv(sample, ("StudentId", "StudNm"), [{"StudentId": 7, "StudNm": "Alice Example"}])
    write_csv(
        run / "14_Samples" / "MASKING_REPORT.csv",
        ("schema_name", "object_name", "column_name", "category"),
        [{"schema_name": "dbo", "object_name": "Student", "column_name": "StudNm", "category": "PII"}],
    )
    write_csv(
        run / "14_Samples" / "SAMPLE_INDEX.csv",
        ("schema_name", "object_name", "sample_file"),
        [{"schema_name": "dbo", "object_name": "Student", "sample_file": sample.name}],
    )
    handoff = run / "99_Git_Handoff"
    handoff.mkdir(parents=True)
    (handoff / "SAFE_TO_COMMIT_CHECKLIST.md").write_text("# Safe to Commit Checklist\n", encoding="utf-8")
    finalize_source_run(run)
    return run, sample


def profile_run(base: Path) -> Path:
    run, _ = sample_run(base)
    identities = [
        ("Value1", "Unknown", "NO_SENSITIVITY_SIGNAL", "nvarchar", 0, 0, "Alice Example", "Zara Example"),
        ("Value2", "Unknown", "NO_SENSITIVITY_SIGNAL", "nvarchar", 0, 0, "42 Example Street", "99 Sample Road"),
        ("EmailAddress", "PII", "BUILTIN_COLUMN_NAME", "nvarchar", 0, 0, "a@example.test", "z@example.test"),
        ("PasswordValue", "Credential", "BUILTIN_COLUMN_NAME", "nvarchar", 0, 0, "hunter2", "open-sesame"),
        ("ReviewedName", "Non-sensitive", "OVERRIDE: operator-reviewed label", "nvarchar", 0, 0, "Active", "Inactive"),
        ("SequenceValue", "Unknown", "NO_SENSITIVITY_SIGNAL", "int", 10, 0, "1", "900"),
        ("BinaryValue", "Unknown", "NO_SENSITIVITY_SIGNAL", "varbinary", 0, 0, "0x0102", "0xFEFF"),
    ]
    write_csv(
        run / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv",
        ("schema_name", "object_name", "column_name", "data_type", "sensitivity_category", "masking_action", "evidence", "evidence_class", "confidence"),
        [
            {
                "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": column,
                "data_type": data_type,
                "sensitivity_category": category,
                "masking_action": "REDACT" if category == "Credential" else "PRESERVE",
                "evidence": evidence, "evidence_class": "UNKNOWN", "confidence": "HIGH",
            }
            for column, category, evidence, data_type, _, _, _, _ in identities
        ],
    )
    write_csv(
        run / "05_Columns" / "COLUMN_CATALOGUE.csv",
        ("schema_name", "object_name", "column_name", "data_type", "system_data_type", "precision", "scale"),
        [{
            "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": column,
            "data_type": data_type, "system_data_type": data_type,
            "precision": precision, "scale": scale,
        } for column, _, _, data_type, precision, scale, _, _ in identities],
    )
    write_csv(
        run / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        (
            "schema_name", "object_name", "column_name", "data_type",
            "sensitivity_category", "sensitivity_evidence", "minimum_value",
            "maximum_value", "total_rows", "null_percent", "distinct_count", "profile_status",
            "extrema_status", "extrema_semantics_version", "extrema_base_type",
            "extrema_serialization", "extrema_semantics",
        ),
        [
            {
                "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": column,
                "data_type": data_type, "sensitivity_category": category,
                "sensitivity_evidence": evidence, "minimum_value": minimum,
                "maximum_value": maximum, "total_rows": 10, "null_percent": 0,
                "distinct_count": 2, "profile_status": "PROFILED",
                "extrema_status": "UNSUPPORTED_TYPE" if data_type == "varbinary" else "AVAILABLE",
                "extrema_semantics_version": "native-sql-v1", "extrema_base_type": data_type,
                "extrema_semantics": "NATIVE_SQL_ORDER",
                "extrema_serialization": {
                    "nvarchar": "BOUNDED_NVARCHAR_4000", "int": "EXACT_INTEGER_TEXT",
                    "varbinary": "OMITTED",
                }[data_type],
            }
            for column, category, evidence, data_type, _, _, minimum, maximum in identities
        ],
    )
    write_csv(
        run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
        (
            "schema_name", "object_name", "column_name", "sensitivity_category",
            "sensitivity_evidence", "value", "value_count", "total_rows", "value_percent",
        ),
        [{
            "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": "Value1",
            "sensitivity_category": "Unknown", "sensitivity_evidence": "NO_SENSITIVITY_SIGNAL",
            "value": "Alice Example", "value_count": 4, "total_rows": 10, "value_percent": 40,
        }],
    )
    finalize_source_run(run)
    return run


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def reviewed_cases(cases):
    return [
        {"category": "Non-sensitive", "evidence": "OVERRIDE: reviewed synthetic fixture", **case}
        for case in cases
    ]


def write_publication_review(run: Path, path: Path, *, fields=None) -> Path:
    def sha(name):
        return hashlib.sha256((run / "00_Run_Metadata" / name).read_bytes()).hexdigest()

    rows = read_csv_rows(run / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
    document = {
        "schema_version": REVIEW_VERSION,
        "source_manifest_sha256": sha("manifest.json"),
        "source_checksums_sha256": sha("checksums.sha256"),
        "columns": [
            {
                **{name: row[name] for name in ("schema_name", "object_name", "column_name")},
                "fields": list(fields[row["column_name"]]) if fields is not None else ["minimum_value", "maximum_value", "value"],
            }
            for row in rows if fields is None or row["column_name"] in fields
        ],
    }
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def audit_reviewed_export(exported: Path, source: Path, review_path: Path):
    with snapshot_tree(source) as frozen:
        review = load_publication_review(
            review_path, frozen.root, output_root=review_path.parent / "output",
            git_export_root=review_path.parent / "git",
        )
        return audit_run_evidence(
            exported, require_git_export_policy=True, publication_source=frozen, publication_review=review,
        )


def typed_profile_run(base: Path, cases: list[dict[str, object]]) -> Path:
    """Build native-profile-shaped typed evidence with trusted source inventories."""
    run = profile_run(base)
    classifications = []
    columns = []
    profiles = []
    distributions = []
    for case in cases:
        declared = str(case.get("declared_type") or case["base_type"])
        base_type = str(case["base_type"])
        category = str(case.get("category") or "Unknown")
        evidence = str(case.get("evidence") or "NO_SENSITIVITY_SIGNAL")
        identity = {
            "schema_name": "dbo", "object_name": "TypedFixture",
            "column_name": str(case["column_name"]),
        }
        classifications.append({
            **identity, "data_type": declared, "sensitivity_category": category,
            "masking_action": "REDACT" if category == "Credential" else "PRESERVE",
            "evidence": evidence, "evidence_class": "SYNTHETIC", "confidence": "HIGH",
        })
        columns.append({
            **identity, "data_type": declared, "system_data_type": base_type,
            "precision": case.get("precision", 0), "scale": case.get("scale", 0),
        })
        text_type = base_type in {"char", "varchar", "nchar", "nvarchar"}
        profiles.append({
            **identity, "data_type": declared, "sensitivity_category": category,
            "sensitivity_evidence": evidence,
            "minimum_value": case.get("minimum_value", ""),
            "maximum_value": case.get("maximum_value", ""),
            "total_rows": 10, "null_percent": case.get("null_percent", 0),
            "distinct_count": 2, "profile_status": case.get("profile_status", "PROFILED"),
            "extrema_status": case.get("extrema_status", "AVAILABLE"),
            "extrema_semantics": case.get(
                "extrema_semantics",
                "BIT_AS_TINYINT_NATIVE_ORDER" if base_type == "bit" else
                "SQL_COLLATION_NATIVE_ORDER" if text_type else "NATIVE_SQL_ORDER",
            ),
            "extrema_truncated": case.get("extrema_truncated", False),
            **{
                f"{field}_source_utf16_units": case.get(f"{field}_source_utf16_units",
                    len(str(case.get(field, "")).encode("utf-16-le")) // 2 if text_type else "")
                for field in ("minimum_value", "maximum_value")
            },
            "extrema_semantics_version": case.get("semantics", "native-sql-v1"),
            "extrema_base_type": case.get("profile_base_type", base_type),
            "extrema_serialization": case.get("serialization", "EXACT_INTEGER_TEXT"),
        })
        if "distribution_value" in case:
            distributions.append({
                **identity, "sensitivity_category": category,
                "sensitivity_evidence": evidence, "value": case["distribution_value"],
                "value_count": 4, "total_rows": 10, "value_percent": 40,
                "value_source_utf16_units": (
                    len(str(case["distribution_value"]).encode("utf-16-le")) // 2 if text_type else ""
                ),
                "value_truncated": case.get("value_truncated", False),
            })
    write_csv(
        run / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv",
        ("schema_name", "object_name", "column_name", "data_type", "sensitivity_category", "masking_action", "evidence", "evidence_class", "confidence"),
        classifications,
    )
    write_csv(
        run / "05_Columns" / "COLUMN_CATALOGUE.csv",
        ("schema_name", "object_name", "column_name", "data_type", "system_data_type", "precision", "scale"),
        columns,
    )
    write_csv(
        run / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        ("schema_name", "object_name", "column_name", "data_type", "sensitivity_category", "sensitivity_evidence", "minimum_value", "maximum_value", "total_rows", "null_percent", "distinct_count", "profile_status", "extrema_status", "extrema_semantics", "extrema_semantics_version", "extrema_base_type", "extrema_serialization", "extrema_truncated", "minimum_value_source_utf16_units", "maximum_value_source_utf16_units"),
        profiles,
    )
    write_csv(
        run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
        ("schema_name", "object_name", "column_name", "sensitivity_category", "sensitivity_evidence", "value", "value_count", "total_rows", "value_percent", "value_source_utf16_units", "value_truncated"),
        distributions,
    )
    finalize_source_run(run)
    return run


def refresh_staged_checksums(exported: Path) -> None:
    checksum_path = exported / "00_Run_Metadata" / "checksums.sha256"
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(exported).as_posix()}"
        for path in sorted(path for path in exported.rglob("*") if path.is_file() and path != checksum_path)
    ]
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def mode_placeholder_run(base: Path, *, with_row: bool = False) -> Path:
    """Mirror the header-only profile/sample placeholders in real metadata+logic runs."""
    run, _ = sample_run(base)
    rows = ([{"status": "SKIPPED_BY_MODE", "explanation": "Synthetic regression"}]
            if with_row else [])
    for relative in (
        "13_Data_Profiling/COLUMN_PROFILE.csv",
        "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv",
        "14_Samples/MASKING_REPORT.csv",
        "14_Samples/SAMPLE_INDEX.csv",
    ):
        write_csv(run / relative, ("status", "explanation"), rows)
    finalize_source_run(run)
    return run


def derivative_report_run(base: Path) -> Path:
    """Create manifested synthetic evidence and its real object-document derivative."""
    run = profile_run(base)
    profiles = read_csv_rows(run / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
    profiles[0]["minimum_value"] = DERIVATIVE_CANARY
    profiles[0]["maximum_value"] = DERIVATIVE_CANARY
    write_csv(run / "13_Data_Profiling" / "COLUMN_PROFILE.csv", tuple(profiles[0]), profiles)
    low = read_csv_rows(run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")
    low[0]["value"] = DERIVATIVE_CANARY
    write_csv(run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv", tuple(low[0]), low)
    sample = run / "14_Samples" / "dbo__Student.csv"
    write_csv(sample, ("StudentId", "StudNm"), [{"StudentId": 7, "StudNm": DERIVATIVE_CANARY}])
    reporter = SimpleNamespace(
        root=run,
        data={
            "tables": [{"schema_name": "dbo", "object_name": "ProfileFixture", "object_id": 1}],
            "columns": [{
                "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": "Value1",
                "column_id": 1, "data_type": "nvarchar", "is_nullable": True,
            }],
            "table_shape": [{"schema_name": "dbo", "object_name": "ProfileFixture", "column_count": 1}],
            "table_sizes": [{"schema_name": "dbo", "object_name": "ProfileFixture", "row_count": 10}],
            "column_profile": profiles,
            "sample_rows": {"dbo.ProfileFixture": [{"Value1": DERIVATIVE_CANARY}]},
            "primary_keys": [], "foreign_keys": [], "inferred_relationships": [],
            "indexes": [], "constraints": [], "all_dependencies": [], "lineage": [],
            "pipelines": [], "risks": [], "views": [], "procedures": [],
            "functions": [], "triggers": [], "parameters": [],
        },
    )
    ReportingStagesMixin._object_docs(reporter)
    legacy = run / "20_Object_Documentation" / "LEGACY_VALUE_REPORT.md"
    legacy.write_text(f"# Legacy\n\n{DERIVATIVE_CANARY}\n", encoding="utf-8")
    legacy_html = run / "21_HTML_Report" / "LEGACY_VALUE_REPORT.html"
    legacy_html.parent.mkdir(parents=True, exist_ok=True)
    legacy_html.write_text(
        f"<!doctype html><title>Legacy</title><p>{DERIVATIVE_CANARY}</p>\n",
        encoding="utf-8",
    )
    legacy_json = run / "00_Run_Metadata" / "LEGACY_VALUE_REPORT.json"
    legacy_json.write_text(
        json.dumps({"legacy_profile_value": DERIVATIVE_CANARY}),
        encoding="utf-8",
    )
    finalize_source_run(run)
    return run


def masked_only_edge_run(base: Path) -> tuple[Path, tuple[str, ...]]:
    run, sample = sample_run(base)
    values = {
        "UnknownText": "Ordinary unknown text",
        "Reviewed": "Reviewed safe label",
        "NumericId": 12345,
        "DateValue": "2026-12-13",
        "ZeroValue": 0,
        "FalseValue": False,
        "UnicodeValue": "नमस्ते-世界",
        "MissingCategory": "missing category value",
        "InvalidCategory": "invalid category value",
        "ShortValue": "x",
        "EmptyValue": "",
        "NullValue": None,
        "BinaryValue": "0xDEADBEEF",
        "CredentialValue": "synthetic-password",
        "AlreadyMasked": "[MASKED:0123456789abcdef]",
        "AlreadyRedacted": "[REDACTED]",
        "RepeatA": "same low entropy value",
        "RepeatB": "same low entropy value",
        "UnexpectedColumn": "unexpected value",
    }
    write_csv(sample, tuple(values), [values])
    category_by_column = {
        "UnknownText": "Unknown", "Reviewed": "Non-sensitive",
        "NumericId": "Non-sensitive", "DateValue": "Unknown",
        "ZeroValue": "Unknown", "FalseValue": "Unknown", "UnicodeValue": "Unknown",
        "InvalidCategory": "NOT_A_CATEGORY", "ShortValue": "Unknown",
        "EmptyValue": "Unknown", "NullValue": "Unknown", "BinaryValue": "Unknown",
        "CredentialValue": "Credential", "AlreadyMasked": "PII",
        "AlreadyRedacted": "Unknown", "RepeatA": "Unknown", "RepeatB": "Unknown",
    }
    write_csv(
        run / "14_Samples" / "MASKING_REPORT.csv",
        ("schema_name", "object_name", "column_name", "category"),
        [{"schema_name": "dbo", "object_name": "Student", "column_name": column, "category": category}
         for column, category in category_by_column.items()],
    )
    data_types = {column: "nvarchar" for column in values if column != "UnexpectedColumn"}
    data_types.update({"NumericId": "int", "ZeroValue": "int", "FalseValue": "bit", "DateValue": "date", "BinaryValue": "varbinary"})
    write_csv(
        run / "05_Columns" / "COLUMN_CATALOGUE.csv",
        ("schema_name", "object_name", "column_name", "data_type"),
        [{"schema_name": "dbo", "object_name": "Student", "column_name": column, "data_type": data_type}
         for column, data_type in data_types.items()],
    )
    finalize_source_run(run)
    return run, tuple(values)


class GitExportSamplePolicyTests(unittest.TestCase):
    def test_i08_fx03_cross_domain_publication_matrix_preserves_sources_and_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)

            accepted_base = base / "accepted"
            accepted = typed_profile_run(
                accepted_base, reviewed_cases(TypedPublicationContractTests.valid_cases()[:4]),
            )
            review = write_publication_review(accepted, accepted_base / "review.json")
            accepted_before = {
                path.relative_to(accepted).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in accepted.rglob("*") if path.is_file()
            }
            published = create_git_export(
                accepted, output_root=accepted_base / "output",
                git_export_root=accepted_base / "git",
                profile_value_policy="mask_unknown_text", value_review_file=review,
            )
            accepted_after = {
                path.relative_to(accepted).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in accepted.rglob("*") if path.is_file()
            }
            self.assertEqual(accepted_after, accepted_before)
            accepted_rows = {
                row["column_name"]: row
                for row in read_csv_rows(published / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
            }
            self.assertEqual(accepted_rows["BitFalse"]["minimum_value"], "0")
            self.assertEqual(accepted_rows["IntNegative"]["minimum_value"], "-1")
            self.assertTrue(audit_reviewed_export(published, accepted, review).passed)

            malformed_base = base / "malformed"
            canary = "I08 Typed Admission Canary 99173"
            malformed = typed_profile_run(malformed_base, [{
                "column_name": "InvalidInt", "base_type": "int", "precision": 10,
                "minimum_value": canary, "maximum_value": canary,
                "distribution_value": canary, "serialization": "EXACT_INTEGER_TEXT",
            }])
            malformed_before = {
                path.relative_to(malformed).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in malformed.rglob("*") if path.is_file()
            }
            safe_projection = create_git_export(
                malformed, output_root=malformed_base / "output",
                git_export_root=malformed_base / "git",
            )
            emitted = b"\n".join(path.read_bytes() for path in safe_projection.rglob("*") if path.is_file())
            self.assertNotIn(canary.encode(), emitted)
            self.assertTrue(audit_run_evidence(safe_projection, require_git_export_policy=True).passed)
            self.assertEqual(
                malformed_before,
                {
                    path.relative_to(malformed).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in malformed.rglob("*") if path.is_file()
                },
            )

            rejected_base = base / "rejected"
            rejected = typed_profile_run(
                rejected_base, TypedPublicationContractTests.valid_cases()[:1],
            )
            profile = rejected / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            profile.write_text(profile.read_text(encoding="utf-8-sig") + "\n", encoding="utf-8-sig")
            with self.assertRaisesRegex(GitExportError, "checksum|integrity|manifest"):
                create_git_export(
                    rejected, output_root=rejected_base / "output",
                    git_export_root=rejected_base / "git",
                )
            self.assertFalse((rejected_base / "git").exists())

            aggregate_base = base / "aggregate"
            aggregate_source = profile_run(aggregate_base)
            aggregate_before = {
                path.relative_to(aggregate_source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in aggregate_source.rglob("*") if path.is_file()
            }
            aggregate = create_git_export(
                aggregate_source, output_root=aggregate_base / "output",
                git_export_root=aggregate_base / "git",
                profile_value_policy="aggregate_only",
            )
            aggregate_text = "\n".join(
                path.read_text(encoding="utf-8-sig", errors="replace")
                for path in aggregate.rglob("*") if path.is_file()
            )
            for raw in ("Alice Example", "Zara Example", "42 Example Street", "99 Sample Road"):
                self.assertNotIn(raw, aggregate_text)
            self.assertEqual(
                aggregate_before,
                {
                    path.relative_to(aggregate_source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in aggregate_source.rglob("*") if path.is_file()
                },
            )

            masked_base = base / "masked"
            masked_source, _columns = masked_only_edge_run(masked_base)
            masked = create_git_export(
                masked_source, output_root=masked_base / "output",
                git_export_root=masked_base / "git", sample_policy="masked_only",
            )
            for row in read_csv_rows(masked / "14_Samples" / "dbo__Student.csv"):
                for value in row.values():
                    self.assertTrue(
                        not value
                        or value == "[REDACTED]"
                        or value == "[BINARY_REDACTED]"
                        or value.startswith("[PUBMASK:"),
                        value,
                    )
            self.assertTrue(audit_run_evidence(masked, require_git_export_policy=True).passed)

    def test_partial_run_is_rejected_before_publication_destination_creation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, _ = sample_run(base)
            manifest_path = run / "00_Run_Metadata" / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["lifecycle"]["terminal_state"] = "INTENTIONAL_PARTIAL"
            manifest["lifecycle"]["legacy_status"] = "PARTIAL"
            manifest["lifecycle"]["discovery_completeness"] = "PARTIAL"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            with self.assertRaisesRegex(GitExportError, "not complete"):
                create_git_export(
                    run, output_root=base / "output", git_export_root=base / "git_export",
                )

            self.assertFalse((base / "git_export").exists())

    def test_default_excludes_payload_but_retains_control_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, _ = sample_run(base)
            exported = create_git_export(run, output_root=base / "output", git_export_root=base / "git_export")
            self.assertFalse((exported / "14_Samples" / "dbo__Student.csv").exists())
            self.assertTrue((exported / "14_Samples" / "MASKING_REPORT.csv").is_file())
            self.assertTrue((exported / "14_Samples" / "SAMPLE_INDEX.csv").is_file())
            policy = json.loads((exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8"))
            self.assertEqual(policy["sample_policy"], "exclude")
            self.assertFalse(policy["raw_sample_payloads_included"])
            manifest = json.loads((exported / "00_Run_Metadata" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["git_export"]["sample_policy"], "exclude")

    def test_real_shape_empty_mode_placeholders_are_truthfully_omitted(self) -> None:
        placeholder_paths = (
            "13_Data_Profiling/COLUMN_PROFILE.csv",
            "13_Data_Profiling/LOW_CARDINALITY_VALUES.csv",
            "14_Samples/MASKING_REPORT.csv",
            "14_Samples/SAMPLE_INDEX.csv",
        )
        for profile_policy in ("mask_unknown_text", "aggregate_only"):
            with self.subTest(profile_policy=profile_policy), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run = mode_placeholder_run(base)
                before = {
                    path.relative_to(run).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in run.rglob("*") if path.is_file()
                }
                exported = create_git_export(
                    run,
                    output_root=base / "output",
                    git_export_root=base / "git_export",
                    profile_value_policy=profile_policy,
                )
                after = {
                    path.relative_to(run).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in run.rglob("*") if path.is_file()
                }
                self.assertEqual(before, after)
                self.assertTrue(audit_run_evidence(exported, require_git_export_policy=True).passed)
                policy = json.loads(
                    (exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8")
                )
                omissions = {item["path"]: item["reason"] for item in policy["omitted_artifacts"]}
                for relative in placeholder_paths:
                    self.assertFalse((exported / relative).exists())
                    self.assertEqual(
                        omissions[relative],
                        "EMPTY_MODE_PLACEHOLDER_OMITTED_BY_CONTRACT",
                    )

    def test_nonempty_mode_placeholder_is_not_silently_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = mode_placeholder_run(base, with_row=True)
            with self.assertRaisesRegex(GitExportError, "Contracted publication CSV is invalid"):
                create_git_export(
                    run,
                    output_root=base / "output",
                    git_export_root=base / "git_export",
                )
            self.assertFalse((base / "git_export").exists())

    def test_published_export_remains_readable_after_subprocess_exit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = mode_placeholder_run(base)
            repository = Path(__file__).resolve().parents[1]
            environment = os.environ.copy()
            environment["PYTHONPATH"] = os.pathsep.join(filter(None, (
                str(repository / "src"), environment.get("PYTHONPATH", ""),
            )))
            script = (
                "from pathlib import Path; "
                "from mssql_database_documenter.git_export import create_git_export; "
                "import sys; "
                "create_git_export(Path(sys.argv[1]), output_root=Path(sys.argv[2]), "
                "git_export_root=Path(sys.argv[3]))"
            )
            completed = subprocess.run(
                [sys.executable, "-c", script, str(run), str(base / "output"), str(base / "git_export")],
                cwd=repository,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            exported = base / "git_export" / "MSSQL" / "School" / "run_20260101"
            self.assertTrue((exported / "00_Run_Metadata" / "manifest.json").is_file())
            self.assertTrue(audit_run_evidence(exported, require_git_export_policy=True).passed)
            self.assertFalse(any(path.name.startswith(".run_") for path in exported.parent.iterdir()))

    def test_masked_only_sanitizes_copy_without_mutating_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, source = sample_run(base)
            before = hashlib.sha256(source.read_bytes()).hexdigest()
            exported = create_git_export(
                run,
                output_root=base / "output",
                git_export_root=base / "git_export",
                sample_policy="masked_only",
            )
            after = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertEqual(before, after)
            with (exported / "14_Samples" / source.name).open("r", encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertRegex(row["StudentId"], r"^\[PUBMASK:[0-9a-f]{16}\]$")
            self.assertRegex(row["StudNm"], r"^\[PUBMASK:[0-9a-f]{16}\]$")
            exported_text = "\n".join(
                path.read_text(encoding="utf-8-sig", errors="replace")
                for path in exported.rglob("*")
                if path.is_file()
            )
            self.assertNotIn("Alice Example", exported_text)
            checksums = exported / "00_Run_Metadata" / "checksums.sha256"
            for line in checksums.read_text(encoding="utf-8").splitlines():
                digest, relative = line.split("  ", 1)
                self.assertEqual(digest, hashlib.sha256((exported / relative).read_bytes()).hexdigest())

    def test_raw_policy_is_rejected_without_partial_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, _ = sample_run(base)
            with self.assertRaises(GitExportError):
                create_git_export(
                    run,
                    output_root=base / "output",
                    git_export_root=base / "git_export",
                    sample_policy="raw",
                )
            self.assertFalse((base / "git_export").exists())

    # Preserve the historical traceability link for the explicit masking policy.
    def test_default_profile_policy_masks_unknown_sensitive_and_binary_values(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = profile_run(base)
            source_paths = (
                run / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
                run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
            )
            before = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths}
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_export", profile_value_policy="mask_unknown_text",
            )
            after = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths}
            self.assertEqual(before, after)

            rows = {
                row["column_name"]: row
                for row in read_csv_rows(exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
            }
            for column in ("Value1", "Value2", "EmailAddress"):
                self.assertRegex(rows[column]["minimum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
                self.assertRegex(rows[column]["maximum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
            self.assertEqual(rows["PasswordValue"]["minimum_value"], "[REDACTED]")
            self.assertEqual(rows["PasswordValue"]["maximum_value"], "[REDACTED]")
            self.assertEqual(rows["BinaryValue"]["minimum_value"], "[BINARY_REDACTED]")
            self.assertEqual(rows["BinaryValue"]["maximum_value"], "[BINARY_REDACTED]")
            for column in ("ReviewedName", "SequenceValue"):
                self.assertRegex(rows[column]["minimum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
                self.assertRegex(rows[column]["maximum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
            low = read_csv_rows(exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")[0]
            self.assertRegex(low["value"], r"^\[MASKED:[0-9a-f]{16}\]$")

            exported_text = "\n".join(
                path.read_text(encoding="utf-8-sig", errors="replace")
                for path in exported.rglob("*") if path.is_file()
            )
            for raw in (
                "Alice Example", "42 Example Street", "a@example.test",
                "hunter2", "0x0102",
            ):
                self.assertNotIn(raw, exported_text)
            self.assertTrue(audit_run_evidence(exported).passed)

    def test_aggregate_only_removes_payloads_and_retains_aggregate_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = profile_run(base)
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_export",
                profile_value_policy="aggregate_only",
            )
            profiles = read_csv_rows(exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
            low = read_csv_rows(exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")
            self.assertTrue(all(not row["minimum_value"] and not row["maximum_value"] for row in profiles))
            self.assertTrue(all(not row["value"] for row in low))
            self.assertEqual(profiles[0]["total_rows"], "10")
            self.assertEqual(profiles[0]["distinct_count"], "2")
            self.assertEqual(low[0]["value_count"], "4")
            policy = json.loads(
                (exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8")
            )
            self.assertEqual(policy["profile_value_policy"], "aggregate_only")
            self.assertEqual(policy["profile_values_masked"], 0)
            self.assertEqual(policy["profile_values_omitted"], 15)
            self.assertTrue(policy["profile_value_fields_withheld"])
            self.assertEqual(len(policy["withheld_profile_fields"]), 3)
            self.assertFalse(policy["source_evidence_mutated"])
            self.assertTrue(audit_run_evidence(exported).passed)

    def test_profile_policy_manifest_counters_and_checksums_are_accurate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            exported = create_git_export(
                profile_run(base), output_root=base / "output",
                git_export_root=base / "git_export", profile_value_policy="mask_unknown_text",
            )
            policy = json.loads(
                (exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8")
            )
            manifest = json.loads(
                (exported / "00_Run_Metadata" / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(policy["profile_value_policy"], "mask_unknown_text")
            self.assertEqual(policy["profile_values_masked"], 15)
            self.assertEqual(policy["profile_values_omitted"], 0)
            self.assertEqual(
                policy["artifact_transformation_count"],
                len(policy["published_source_artifacts"]),
            )
            self.assertEqual(
                sum(item.get("profile_values_masked", 0) for item in policy["artifact_transformations"]),
                policy["profile_values_masked"],
            )
            self.assertTrue(policy["staged_actual_bytes_independently_verified"])
            self.assertTrue(policy["staged_inventory_checksums_and_derivatives_verified"])
            self.assertEqual(policy["source_scope"], {"database": "School", "run_id": "20260101"})
            self.assertEqual(manifest["git_export"], policy)
            self.assertEqual(
                manifest["configuration"]["git_export_profile_value_policy"], "mask_unknown_text",
            )
            checksums = exported / "00_Run_Metadata" / "checksums.sha256"
            for line in checksums.read_text(encoding="utf-8").splitlines():
                digest, relative = line.split("  ", 1)
                self.assertEqual(digest, hashlib.sha256((exported / relative).read_bytes()).hexdigest())

    def test_independent_audit_rejects_raw_unknown_text_despite_policy_claim(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            exported = create_git_export(
                profile_run(base), output_root=base / "output",
                git_export_root=base / "git_export", profile_value_policy="mask_unknown_text",
            )
            profile = exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            rows = read_csv_rows(profile)
            rows[0]["minimum_value"] = "Alice Example"
            write_csv(profile, tuple(rows[0]), rows)
            audit = audit_run_evidence(exported)
            self.assertFalse(audit.passed)
            self.assertFalse(audit.checks["profile_values_masked"])

    def test_raw_profile_value_policy_is_rejected_without_partial_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = profile_run(base)
            with self.assertRaises(GitExportError):
                create_git_export(
                    run, output_root=base / "output", git_export_root=base / "git_export",
                    profile_value_policy="raw",
                )
            self.assertFalse((base / "git_export").exists())

    def test_actual_report_derivative_canary_is_removed_for_policy_matrix(self) -> None:
        for sample_policy in ("exclude", "masked_only"):
            for profile_policy in ("mask_unknown_text", "aggregate_only"):
                with self.subTest(sample=sample_policy, profile=profile_policy), tempfile.TemporaryDirectory() as directory:
                    base = Path(directory)
                    run = derivative_report_run(base)
                    source_canary_suffixes = {
                        path.suffix.casefold()
                        for path in run.rglob("*")
                        if path.is_file()
                        and DERIVATIVE_CANARY in path.read_text(
                            encoding="utf-8-sig", errors="replace"
                        )
                    }
                    self.assertTrue(
                        {".csv", ".md", ".html", ".json"}.issubset(
                            source_canary_suffixes
                        )
                    )
                    before = {
                        path.relative_to(run).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in run.rglob("*") if path.is_file()
                    }
                    exported = create_git_export(
                        run, output_root=base / "output", git_export_root=base / "git_export",
                        sample_policy=sample_policy, profile_value_policy=profile_policy,
                    )
                    after = {
                        path.relative_to(run).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                        for path in run.rglob("*") if path.is_file()
                    }
                    self.assertEqual(before, after)
                    exported_text = "\n".join(
                        path.read_text(encoding="utf-8-sig", errors="replace")
                        for path in exported.rglob("*") if path.is_file()
                    )
                    self.assertNotIn(DERIVATIVE_CANARY, exported_text)
                    self.assertFalse((exported / "20_Object_Documentation").exists())
                    profiles = read_csv_rows(exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
                    self.assertEqual(profiles[0]["total_rows"], "10")
                    if profile_policy == "aggregate_only":
                        self.assertFalse(profiles[0]["minimum_value"])
                        self.assertFalse(profiles[0]["maximum_value"])
                    else:
                        self.assertRegex(profiles[0]["minimum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
                        self.assertEqual(profiles[0]["minimum_value"], profiles[0]["maximum_value"])
                        low = read_csv_rows(exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")
                        self.assertEqual(profiles[0]["minimum_value"], low[0]["value"])
                    sample_path = exported / "14_Samples" / "dbo__Student.csv"
                    self.assertEqual(sample_path.exists(), sample_policy == "masked_only")
                    if sample_path.exists():
                        self.assertTrue(all(
                            not value or value.startswith("[PUBMASK:")
                            for row in read_csv_rows(sample_path) for value in row.values()
                        ))
                    policy = json.loads((exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8"))
                    omitted = {item["path"]: item["reason"] for item in policy["omitted_artifacts"]}
                    self.assertIn("20_Object_Documentation/LEGACY_VALUE_REPORT.md", omitted)
                    self.assertIn("21_HTML_Report/LEGACY_VALUE_REPORT.html", omitted)
                    self.assertIn("00_Run_Metadata/LEGACY_VALUE_REPORT.json", omitted)
                    self.assertTrue(policy["human_review_required_before_public_sharing"])
                    self.assertTrue(audit_run_evidence(exported, require_git_export_policy=True).passed)

    def test_independent_verifier_rejects_tampered_derivative_and_unexpected_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            exported = create_git_export(
                derivative_report_run(base), output_root=base / "output",
                git_export_root=base / "git_export",
            )
            readme = exported / "99_Git_Handoff" / "PUBLICATION_README.md"
            readme.write_text(readme.read_text(encoding="utf-8") + DERIVATIVE_CANARY, encoding="utf-8")
            unexpected = exported / "20_Object_Documentation" / "raw.md"
            unexpected.parent.mkdir(parents=True)
            unexpected.write_text(DERIVATIVE_CANARY, encoding="utf-8")
            audit = audit_run_evidence(exported, require_git_export_policy=True)
            self.assertFalse(audit.passed)
            self.assertTrue(any("unexpected publication artifact" in item for item in audit.violations))
            self.assertTrue(any("Publication README" in item for item in audit.violations))

    def test_failed_publication_audit_leaves_no_final_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = derivative_report_run(base)
            failed = SimpleNamespace(passed=False, violations=("synthetic audit failure",))
            with patch("mssql_database_documenter.git_export.audit_run_evidence", return_value=failed):
                with self.assertRaises(GitExportError):
                    create_git_export(
                        run, output_root=base / "output", git_export_root=base / "git_export",
                    )
            self.assertFalse((base / "git_export" / "MSSQL" / "School" / "run_20260101").exists())

    def test_copy_failure_leaves_no_publishable_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = derivative_report_run(base)
            with patch("mssql_database_documenter.git_export.shutil.copytree", side_effect=OSError("synthetic copy failure")):
                with self.assertRaises(OSError):
                    create_git_export(
                        run, output_root=base / "output", git_export_root=base / "git_export",
                    )
            target = base / "git_export" / "MSSQL" / "School" / "run_20260101"
            self.assertFalse(target.exists())
            self.assertFalse(any(target.parent.glob(".publishing-*")))

    def test_metadata_only_export_preserves_structure_and_records_dropped_legacy_fields(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = base / "output" / "School" / "run_metadata"
            (run / "00_Run_Metadata").mkdir(parents=True)
            plan = full_stage_plan(SimpleNamespace(
                programmable_logic=False, data_profiles=False, samples=False,
                relationship_validation=False, pipeline_metadata=False,
            ))
            stages = [
                {"prompt": row["prompt"], "stage": row["stage"], "status": row["expected_status"]}
                for row in plan
            ]
            lifecycle = evaluate_lifecycle(
                run_kind="full-discovery", intended_operation="full-discovery",
                resolved_mode="metadata", expected_stage_plan=plan, stages=stages,
                phase="SUCCESS",
            )
            (run / "00_Run_Metadata" / "manifest.json").write_text(
                json.dumps({
                    "database": "School", "run_id": "metadata", "files": [],
                    "stages": stages, "lifecycle": lifecycle,
                }), encoding="utf-8",
            )
            write_csv(
                run / "04_Tables" / "TABLE_CATALOGUE.csv",
                ("schema_name", "object_name", "object_id", "legacy_free_text"),
                [{"schema_name": "dbo", "object_name": "Student", "object_id": 1, "legacy_free_text": DERIVATIVE_CANARY}],
            )
            finalize_source_run(run)
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_export",
            )
            rows = read_csv_rows(exported / "04_Tables" / "TABLE_CATALOGUE.csv")
            self.assertEqual(rows[0]["object_name"], "Student")
            self.assertNotIn("legacy_free_text", rows[0])
            summary = (exported / "99_Git_Handoff" / "STRUCTURE_SUMMARY.md").read_text(encoding="utf-8")
            self.assertIn("Student", summary)
            self.assertNotIn(DERIVATIVE_CANARY, summary)
            policy = json.loads((exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8"))
            self.assertTrue(any(item["field"] == "legacy_free_text" for item in policy["omitted_fields"]))
            self.assertTrue(audit_run_evidence(exported, require_git_export_policy=True).passed)

    def test_masked_only_transforms_every_edge_case_with_export_scoped_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, columns = masked_only_edge_run(base)
            source_hash = hashlib.sha256((run / "14_Samples" / "dbo__Student.csv").read_bytes()).hexdigest()
            first = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_one",
                sample_policy="masked_only",
            )
            second = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_two",
                sample_policy="masked_only",
            )
            self.assertEqual(source_hash, hashlib.sha256((run / "14_Samples" / "dbo__Student.csv").read_bytes()).hexdigest())
            first_row = read_csv_rows(first / "14_Samples" / "dbo__Student.csv")[0]
            second_row = read_csv_rows(second / "14_Samples" / "dbo__Student.csv")[0]
            self.assertEqual(tuple(first_row), columns)
            for column, value in first_row.items():
                if column in {"EmptyValue", "NullValue"}:
                    self.assertEqual(value, "")
                elif column == "CredentialValue":
                    self.assertEqual(value, "[REDACTED]")
                elif column == "BinaryValue":
                    self.assertEqual(value, "[BINARY_REDACTED]")
                else:
                    self.assertRegex(value, r"^\[PUBMASK:[0-9a-f]{16}\]$")
            self.assertEqual(first_row["RepeatA"], first_row["RepeatB"])
            self.assertNotEqual(first_row["RepeatA"], second_row["RepeatA"])
            self.assertNotEqual(first_row["AlreadyMasked"], "[MASKED:0123456789abcdef]")
            self.assertNotEqual(first_row["AlreadyRedacted"], "[REDACTED]")
            exported_text = "\n".join(
                path.read_text(encoding="utf-8-sig", errors="replace")
                for path in first.rglob("*") if path.is_file()
            )
            for raw in (
                "Ordinary unknown text", "Reviewed safe label", "missing category value",
                "invalid category value", "नमस्ते-世界", "synthetic-password",
                "same low entropy value", "unexpected value", "0xDEADBEEF",
            ):
                self.assertNotIn(raw, exported_text)
            policy = json.loads((first / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8"))
            counts = policy["sample_transformation_counts"]
            self.assertEqual(counts, {
                "files": 1, "cells_seen": 19, "blank_cells_preserved": 2,
                "nonempty_cells_transformed": 17, "cells_pseudonymized": 15,
                "credential_cells_redacted": 1, "binary_cells_redacted": 1,
                "missing_or_invalid_classification_cells": 3,
                "unexpected_column_cells": 1, "already_masked_cells_rewrapped": 2,
            })
            self.assertEqual(policy["sample_publication_strategy"], "EPHEMERAL_EXPORT_SCOPED_HMAC_SHA256")
            self.assertFalse(policy["sample_pseudonymization_secret_persisted"])
            self.assertFalse(policy["sample_cross_run_linkage_promised"])
            self.assertTrue(policy["masked_only_contract_approved"])
            self.assertTrue(audit_run_evidence(first, require_git_export_policy=True).passed)

    def test_masked_only_rejects_duplicate_headers_and_row_width_mismatches(self) -> None:
        malformed = {
            "duplicate": "A,A\r\nx,y\r\n",
            "casefold": "A,a\r\nx,y\r\n",
            "short": "A,B\r\nx\r\n",
            "wide": "A\r\nx,y\r\n",
        }
        for label, payload in malformed.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run, sample = sample_run(base)
                sample.write_text(payload, encoding="utf-8")
                finalize_source_run(run)
                with self.assertRaises(GitExportError):
                    create_git_export(
                        run, output_root=base / "output", git_export_root=base / "git",
                        sample_policy="masked_only",
                    )
                self.assertFalse((base / "git").exists())

    def test_contracted_source_csv_rejects_casefold_headers_and_width_mismatch(self) -> None:
        malformed = {
            "casefold": "schema_name,Schema_Name,object_name\r\ndbo,dbo,T\r\n",
            "short": "schema_name,object_name\r\ndbo\r\n",
            "wide": "schema_name,object_name\r\ndbo,T,extra\r\n",
        }
        for label, payload in malformed.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run, _ = sample_run(base)
                catalogue = run / "04_Tables" / "TABLE_CATALOGUE.csv"
                catalogue.parent.mkdir(parents=True, exist_ok=True)
                catalogue.write_text(payload, encoding="utf-8")
                finalize_source_run(run)
                with self.assertRaisesRegex(GitExportError, "Contracted publication CSV is invalid"):
                    create_git_export(run, output_root=base / "output", git_export_root=base / "git")
                self.assertFalse((base / "git").exists())

    def test_independent_verifier_rejects_raw_and_local_mask_tokens_in_samples(self) -> None:
        for tampered in ("raw sample canary", "[MASKED:0123456789abcdef]"):
            with self.subTest(value=tampered), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run, _ = masked_only_edge_run(base)
                exported = create_git_export(
                    run, output_root=base / "output", git_export_root=base / "git",
                    sample_policy="masked_only",
                )
                sample = exported / "14_Samples" / "dbo__Student.csv"
                rows = read_csv_rows(sample)
                rows[0]["UnknownText"] = tampered
                write_csv(sample, tuple(rows[0]), rows)
                audit = audit_run_evidence(exported, require_git_export_policy=True)
                self.assertFalse(audit.passed)
                self.assertTrue(any("export-scoped pseudonym" in item for item in audit.violations))

    def test_independent_verifier_rejects_invalid_sample_policy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run, _ = sample_run(base)
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git",
            )
            policy_path = exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json"
            policy = json.loads(policy_path.read_text(encoding="utf-8"))
            policy["sample_policy"] = "raw"
            policy_path.write_text(json.dumps(policy), encoding="utf-8")
            audit = audit_run_evidence(exported, require_git_export_policy=True)
            self.assertFalse(audit.passed)
            self.assertFalse(audit.checks["git_sample_policy_valid"])

    def test_independent_verifier_rejects_malformed_staged_sample_csv(self) -> None:
        malformed = {
            "duplicate": "A,A\r\n[PUBMASK:0123456789abcdef],[PUBMASK:fedcba9876543210]\r\n",
            "width": "A,B\r\n[PUBMASK:0123456789abcdef]\r\n",
        }
        for label, payload in malformed.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run, _ = masked_only_edge_run(base)
                exported = create_git_export(
                    run, output_root=base / "output", git_export_root=base / "git",
                    sample_policy="masked_only",
                )
                sample = exported / "14_Samples" / "dbo__Student.csv"
                sample.write_text(payload, encoding="utf-8")
                audit = audit_run_evidence(exported, require_git_export_policy=True)
                self.assertFalse(audit.passed)
                self.assertFalse(audit.checks["sample_values_masked"])


class TypedPublicationContractTests(unittest.TestCase):
    @staticmethod
    def valid_cases() -> list[dict[str, object]]:
        return [
            {"column_name": "BitFalse", "base_type": "bit", "precision": 1, "minimum_value": "0", "maximum_value": "1", "serialization": "BOOLEAN_0_OR_1", "distribution_value": "0"},
            {"column_name": "SmallBoundary", "base_type": "smallint", "precision": 5, "minimum_value": "-32768", "maximum_value": "32767", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "TinyZero", "base_type": "tinyint", "precision": 3, "minimum_value": "0", "maximum_value": "255", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "IntNegative", "base_type": "int", "precision": 10, "minimum_value": "-1", "maximum_value": "2147483647", "serialization": "EXACT_INTEGER_TEXT", "distribution_value": "-1"},
            {"column_name": "AliasInt", "declared_type": "dbo.synthetic_int", "base_type": "int", "precision": 10, "minimum_value": "-2", "maximum_value": "2", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "BigInt", "base_type": "bigint", "precision": 19, "minimum_value": "-9223372036854775808", "maximum_value": "9223372036854775807", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "DecimalExact", "base_type": "decimal", "precision": 6, "scale": 2, "minimum_value": "-123.45", "maximum_value": "0.00", "serialization": "EXACT_DECIMAL_TEXT"},
            {"column_name": "NumericExact", "base_type": "numeric", "precision": 5, "scale": 3, "minimum_value": "0.125", "maximum_value": "99.999", "serialization": "EXACT_DECIMAL_TEXT"},
            {"column_name": "SmallMoneyExact", "base_type": "smallmoney", "precision": 10, "scale": 4, "minimum_value": "-214748.3648", "maximum_value": "214748.3647", "serialization": "EXACT_DECIMAL_TEXT"},
            {"column_name": "MoneyExact", "base_type": "money", "precision": 19, "scale": 4, "minimum_value": "-1.0000", "maximum_value": "2.5000", "serialization": "EXACT_DECIMAL_TEXT"},
            {"column_name": "FloatFinite", "base_type": "float", "precision": 53, "minimum_value": "-1.5", "maximum_value": "1e+20", "serialization": "ROUND_TRIPPABLE_FLOAT_TEXT"},
            {"column_name": "RealFinite", "base_type": "real", "precision": 24, "minimum_value": "0.0", "maximum_value": "3.4028235e+38", "serialization": "ROUND_TRIPPABLE_FLOAT_TEXT"},
            {"column_name": "LeapDate", "base_type": "date", "minimum_value": "2024-02-29", "maximum_value": "9999-12-31", "serialization": "ISO_8601"},
            {"column_name": "PreciseTime", "base_type": "time", "scale": 6, "minimum_value": "00:00:00", "maximum_value": "23:59:59.123456", "serialization": "ISO_8601"},
            {"column_name": "DateTime", "base_type": "datetime", "scale": 3, "minimum_value": "1753-01-01T00:00:00", "maximum_value": "9999-12-31T23:59:59", "serialization": "ISO_8601"},
            {"column_name": "DateTime2", "base_type": "datetime2", "scale": 6, "minimum_value": "0001-01-01T00:00:00", "maximum_value": "2026-12-17T12:34:56.123456", "serialization": "ISO_8601"},
            {"column_name": "SmallDateTime", "base_type": "smalldatetime", "minimum_value": "1900-01-01T00:00:00", "maximum_value": "2079-06-06T23:59:00", "serialization": "ISO_8601"},
            {"column_name": "DateTimeOffset", "base_type": "datetimeoffset", "scale": 6, "minimum_value": "2026-12-17T12:34:56.123456+05:30", "maximum_value": "2026-12-17T12:34:56-14:00", "serialization": "ISO_8601"},
            {"column_name": "NullDate", "base_type": "date", "minimum_value": "", "maximum_value": "", "null_percent": 100, "extrema_status": "NO_NON_NULL_VALUES", "serialization": "ISO_8601"},
            {"column_name": "SensitiveNumber", "base_type": "int", "precision": 10, "minimum_value": "123", "maximum_value": "456", "category": "PII", "evidence": "BUILTIN_COLUMN_NAME", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "CredentialNumber", "base_type": "int", "precision": 10, "minimum_value": "123", "maximum_value": "456", "category": "Credential", "evidence": "BUILTIN_COLUMN_NAME", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "BinaryValue", "base_type": "varbinary", "minimum_value": "0x01", "maximum_value": "0x02", "extrema_status": "UNSUPPORTED_TYPE", "serialization": "OMITTED"},
            {"column_name": "FixedLatin", "base_type": "char", "minimum_value": "a ", "maximum_value": "z ", "serialization": "BOUNDED_NVARCHAR_4000"},
            {"column_name": "FixedUnicode", "base_type": "nchar", "minimum_value": "A ", "maximum_value": "\u03a9 ", "serialization": "BOUNDED_NVARCHAR_4000"},
            {"column_name": "VariableLatin", "base_type": "varchar", "minimum_value": "alpha", "maximum_value": "zebra", "distribution_value": "alpha", "serialization": "BOUNDED_NVARCHAR_4000"},
            {"column_name": "ReviewedUnicode", "base_type": "nvarchar", "minimum_value": "नमस्ते-世界", "maximum_value": "Ω", "category": "Non-sensitive", "evidence": "OVERRIDE: reviewed safe label", "serialization": "BOUNDED_NVARCHAR_4000"},
        ]

    def test_valid_native_typed_matrix_preserves_exact_values_and_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, reviewed_cases(self.valid_cases()))
            review = write_publication_review(run, base / "review.json")
            before = {path.relative_to(run): hashlib.sha256(path.read_bytes()).hexdigest() for path in run.rglob("*") if path.is_file()}
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git",
                profile_value_policy="mask_unknown_text", value_review_file=review,
            )
            after = {path.relative_to(run): hashlib.sha256(path.read_bytes()).hexdigest() for path in run.rglob("*") if path.is_file()}
            self.assertEqual(before, after)
            rows = {row["column_name"]: row for row in read_csv_rows(exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv")}
            for case in reviewed_cases(self.valid_cases()):
                if case["category"] == "Non-sensitive" and case["base_type"] != "varbinary":
                    with self.subTest(column=case["column_name"]):
                        self.assertEqual(rows[case["column_name"]]["minimum_value"], case["minimum_value"])
                        self.assertEqual(rows[case["column_name"]]["maximum_value"], case["maximum_value"])
            self.assertEqual(rows["IntNegative"]["minimum_value"], "-1")
            self.assertEqual(rows["AliasInt"]["minimum_value"], "-2")
            self.assertEqual(rows["DecimalExact"]["maximum_value"], "0.00")
            self.assertEqual(rows["FloatFinite"]["maximum_value"], "1e+20")
            self.assertEqual(rows["PreciseTime"]["maximum_value"], "23:59:59.123456")
            self.assertEqual(rows["DateTimeOffset"]["minimum_value"], "2026-12-17T12:34:56.123456+05:30")
            self.assertEqual(rows["NullDate"]["minimum_value"], "")
            self.assertEqual(rows["NullDate"]["maximum_value"], "")
            self.assertRegex(rows["SensitiveNumber"]["minimum_value"], r"^\[MASKED:[0-9a-f]{16}\]$")
            self.assertEqual(rows["CredentialNumber"]["minimum_value"], "[REDACTED]")
            self.assertEqual(rows["BinaryValue"]["minimum_value"], "[BINARY_REDACTED]")
            self.assertEqual(rows["ReviewedUnicode"]["minimum_value"], "नमस्ते-世界")
            low = read_csv_rows(exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")
            self.assertEqual({row["column_name"]: row["value"] for row in low}["IntNegative"], "-1")
            self.assertTrue(audit_reviewed_export(exported, run, review).passed)

    def test_distribution_allows_multiple_values_for_one_proven_column(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, reviewed_cases([{
                "column_name": "RepeatedDistributionIdentity",
                "base_type": "int",
                "precision": 10,
                "minimum_value": "-1",
                "maximum_value": "0",
                "serialization": "EXACT_INTEGER_TEXT",
                "distribution_value": "-1",
            }]))
            path = run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv"
            rows = read_csv_rows(path)
            rows.append({**rows[0], "value": "0", "value_count": "6", "value_percent": "60"})
            write_csv(path, tuple(rows[0]), rows)
            finalize_source_run(run)
            review = write_publication_review(run, base / "review.json", fields={"RepeatedDistributionIdentity": ("value",)})

            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git",
                profile_value_policy="mask_unknown_text", value_review_file=review,
            )

            published = read_csv_rows(
                exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv"
            )
            self.assertEqual([row["value"] for row in published], ["-1", "0"])
            self.assertTrue(
                audit_reviewed_export(exported, run, review).passed
            )

    def test_malformed_typed_extrema_and_distribution_are_masked_without_canary(self) -> None:
        canary = "Synthetic Typed Canary Person 7319"
        cases = [
            {"column_name": "IntText", "base_type": "int", "precision": 10, "minimum_value": canary, "maximum_value": canary, "distribution_value": canary, "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "DateText", "base_type": "date", "minimum_value": canary, "maximum_value": "2026-02-30", "serialization": "ISO_8601"},
            {"column_name": "IntOverflow", "base_type": "int", "precision": 10, "minimum_value": "2147483648", "maximum_value": "-2147483649", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "DecimalScale", "base_type": "decimal", "precision": 5, "scale": 2, "minimum_value": "1234.56", "maximum_value": "1.234", "serialization": "EXACT_DECIMAL_TEXT"},
            {"column_name": "InvalidBit", "base_type": "bit", "precision": 1, "minimum_value": "2", "maximum_value": "-1", "serialization": "BOOLEAN_0_OR_1"},
            {"column_name": "InvalidTime", "base_type": "time", "scale": 3, "minimum_value": "24:01:00", "maximum_value": "12:00:00.0001", "serialization": "ISO_8601"},
            {"column_name": "BoundedText", "base_type": "nvarchar", "minimum_value": "alpha", "maximum_value": "zebra", "extrema_truncated": True, "serialization": "BOUNDED_NVARCHAR_4000"},
            {"column_name": "FloatTokens", "base_type": "float", "precision": 53, "minimum_value": "NaN", "maximum_value": "Infinity", "distribution_value": "1e+", "serialization": "ROUND_TRIPPABLE_FLOAT_TEXT"},
            {"column_name": "BadOffset", "base_type": "datetimeoffset", "scale": 6, "minimum_value": "2026-12-17T12:00:00+15:00", "maximum_value": "2026-12-17T12:00:00.1234567+05:30", "serialization": "ISO_8601"},
            {"column_name": "Formula", "base_type": "int", "precision": 10, "minimum_value": "=1", "maximum_value": "\x01-1", "distribution_value": "\u00a0@SUM(1,1)", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "Oversized", "base_type": "bigint", "precision": 19, "minimum_value": "1" * 129, "maximum_value": "18446744073709551616", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "ConflictingProof", "base_type": "int", "profile_base_type": "date", "precision": 10, "minimum_value": "7", "maximum_value": "8", "serialization": "EXACT_INTEGER_TEXT"},
            {"column_name": "UnprovedReviewed", "base_type": "nvarchar", "minimum_value": "approved-looking raw label", "maximum_value": "still unproved", "category": "Non-sensitive", "evidence": "NOT_AN_OVERRIDE", "serialization": "BOUNDED_NVARCHAR_4000"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, reviewed_cases(cases))
            review = write_publication_review(run, base / "review.json")
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git",
                profile_value_policy="mask_unknown_text", value_review_file=review,
            )
            emitted = b"\n".join(path.read_bytes() for path in exported.rglob("*") if path.is_file())
            self.assertNotIn(canary.encode(), emitted)
            rows = read_csv_rows(exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv")
            for row in rows:
                for field in ("minimum_value", "maximum_value"):
                    self.assertRegex(row[field], r"^(?:\[MASKED:[0-9a-f]{16}\]|\[REDACTED\])$")
            low = read_csv_rows(exported / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv")
            self.assertTrue(all(
                row["value"].startswith("[MASKED:") or row["value"] == "[REDACTED]"
                for row in low
            ))
            self.assertTrue(audit_run_evidence(exported, require_git_export_policy=True).passed)

    def test_independent_verifier_rejects_semantic_tamper_after_digests_recomputed(self) -> None:
        canary = "Synthetic Recomputed Digest Canary 441"
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            exported = create_git_export(
                typed_profile_run(base, self.valid_cases()),
                output_root=base / "output", git_export_root=base / "git", profile_value_policy="mask_unknown_text",
            )
            profile = exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            rows = read_csv_rows(profile)
            next(row for row in rows if row["column_name"] == "IntNegative")["maximum_value"] = canary
            write_csv(profile, tuple(rows[0]), rows)
            refresh_staged_checksums(exported)
            audit = audit_run_evidence(exported, require_git_export_policy=True)
            self.assertFalse(audit.passed)
            self.assertTrue(any("unauthorized typed profile value" in item for item in audit.violations))
            self.assertNotIn(canary, "\n".join(audit.violations))

    def test_missing_conflicting_and_ambiguous_authoritative_evidence_fails_closed(self) -> None:
        mutations = ("missing classification", "conflicting classification", "duplicate identity")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run = typed_profile_run(base, self.valid_cases()[:1])
                classification = run / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv"
                rows = read_csv_rows(classification)
                if mutation == "missing classification":
                    rows = []
                elif mutation == "conflicting classification":
                    rows[0]["data_type"] = "date"
                else:
                    rows.append(dict(rows[0]))
                write_csv(classification, tuple(read_csv_rows(classification)[0]), rows)
                finalize_source_run(run)
                with self.assertRaises(GitExportError):
                    create_git_export(run, output_root=base / "output", git_export_root=base / "git")
                self.assertFalse((base / "git").exists())

    def test_source_manifest_and_checksum_admission_rejects_stale_or_ambiguous_evidence(self) -> None:
        for mutation in ("changed file", "extra file", "duplicate manifest", "bad digest", "duplicate checksum", "missing checksum", "lifecycle conflict"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run = typed_profile_run(base, self.valid_cases()[:1])
                manifest_path = run / "00_Run_Metadata" / "manifest.json"
                checksum_path = run / "00_Run_Metadata" / "checksums.sha256"
                if mutation == "changed file":
                    profile = run / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
                    profile.write_text(profile.read_text(encoding="utf-8-sig") + "\n", encoding="utf-8-sig")
                elif mutation == "extra file":
                    (run / "unexpected.txt").write_text("synthetic", encoding="utf-8")
                elif mutation == "duplicate manifest":
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                    manifest["files"].append(manifest["files"][0].swapcase())
                    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                elif mutation == "bad digest":
                    lines = checksum_path.read_text(encoding="utf-8").splitlines()
                    lines[0] = "g" * 64 + lines[0][64:]
                    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
                elif mutation == "duplicate checksum":
                    lines = checksum_path.read_text(encoding="utf-8").splitlines()
                    checksum_path.write_text("\n".join(lines + [lines[0]]) + "\n", encoding="utf-8")
                elif mutation == "missing checksum":
                    checksum_path.unlink()
                else:
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                    manifest["terminal_state"] = "FAILED"
                    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                with self.assertRaises(GitExportError):
                    create_git_export(run, output_root=base / "output", git_export_root=base / "git")
                self.assertFalse((base / "git").exists())

    def test_source_mutation_during_staging_and_existing_destination_are_safe(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, self.valid_cases()[:1])
            manifest_path = run / "00_Run_Metadata" / "manifest.json"
            real_project = git_export_module.project_csv
            mutated = False

            def mutate_then_project(source: Path, destination: Path, columns: tuple[str, ...], *, spreadsheet: bool):
                nonlocal mutated
                if not mutated:
                    manifest_path.write_text(manifest_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
                    mutated = True
                return real_project(source, destination, columns, spreadsheet=spreadsheet)

            with patch("mssql_database_documenter.git_export.project_csv", side_effect=mutate_then_project):
                with self.assertRaisesRegex(GitExportError, "changed while"):
                    create_git_export(run, output_root=base / "output", git_export_root=base / "git")
            self.assertFalse((base / "git" / "MSSQL" / "School" / "run_20260101").exists())

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, self.valid_cases()[:1])
            target = base / "git" / "MSSQL" / "School" / "run_20260101"
            target.mkdir(parents=True)
            sentinel = target / "sentinel.txt"
            sentinel.write_text("preserve", encoding="utf-8")
            with self.assertRaises((OSError, GitExportError)):
                create_git_export(run, output_root=base / "output", git_export_root=base / "git")
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve")

    def test_source_reparse_marker_is_rejected_before_staging(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = typed_profile_run(base, self.valid_cases()[:1])
            with patch(
                "mssql_database_documenter.git_export.is_reparse_point",
                side_effect=lambda path: path.name == "COLUMN_PROFILE.csv",
            ):
                with self.assertRaisesRegex(GitExportError, "reparse point"):
                    create_git_export(run, output_root=base / "output", git_export_root=base / "git")
            self.assertFalse((base / "git").exists())

    def test_independent_verifier_rejects_recomputed_policy_transformation_counter(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            exported = create_git_export(
                typed_profile_run(base, self.valid_cases()[:1]),
                output_root=base / "output", git_export_root=base / "git",
            )
            policy_path = exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json"
            manifest_path = exported / "00_Run_Metadata" / "manifest.json"
            policy = json.loads(policy_path.read_text(encoding="utf-8"))
            policy["artifact_transformations"][0]["row_count"] += 1
            policy_path.write_text(json.dumps(policy, indent=2) + "\n", encoding="utf-8")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["git_export"] = policy
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            refresh_staged_checksums(exported)
            audit = audit_run_evidence(exported, require_git_export_policy=True)
            self.assertFalse(audit.passed)
            self.assertTrue(any("transformation" in item for item in audit.violations))


if __name__ == "__main__":
    unittest.main()
