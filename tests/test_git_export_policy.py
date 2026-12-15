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

from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import GitExportError, create_git_export
from mssql_database_documenter.lifecycle import evaluate_lifecycle, full_stage_plan
from mssql_database_documenter.reporting.stages import ReportingStagesMixin


DERIVATIVE_CANARY = "Derivative Canary Person 94731"


def write_csv(path: Path, fieldnames: tuple[str, ...], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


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
    return run, sample


def profile_run(base: Path) -> Path:
    run, _ = sample_run(base)
    identities = [
        ("Value1", "Unknown", "NO_SENSITIVITY_SIGNAL", "nvarchar", "Alice Example", "Zara Example"),
        ("Value2", "Unknown", "NO_SENSITIVITY_SIGNAL", "nvarchar", "42 Example Street", "99 Sample Road"),
        ("EmailAddress", "PII", "BUILTIN_COLUMN_NAME", "nvarchar", "a@example.test", "z@example.test"),
        ("PasswordValue", "Credential", "BUILTIN_COLUMN_NAME", "nvarchar", "hunter2", "open-sesame"),
        ("ReviewedName", "Non-sensitive", "OVERRIDE: operator-reviewed label", "nvarchar", "Active", "Inactive"),
        ("SequenceValue", "Unknown", "NO_SENSITIVITY_SIGNAL", "int", "1", "900"),
        ("BinaryValue", "Unknown", "NO_SENSITIVITY_SIGNAL", "varbinary", "0x0102", "0xFEFF"),
    ]
    write_csv(
        run / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv",
        ("schema_name", "object_name", "column_name", "sensitivity_category", "masking_action", "evidence"),
        [
            {
                "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": column,
                "sensitivity_category": category,
                "masking_action": "REDACT" if category == "Credential" else "PRESERVE",
                "evidence": evidence,
            }
            for column, category, evidence, _, _, _ in identities
        ],
    )
    write_csv(
        run / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        (
            "schema_name", "object_name", "column_name", "data_type",
            "sensitivity_category", "sensitivity_evidence", "minimum_value",
            "maximum_value", "total_rows", "null_percent", "distinct_count", "profile_status",
        ),
        [
            {
                "schema_name": "dbo", "object_name": "ProfileFixture", "column_name": column,
                "data_type": data_type, "sensitivity_category": category,
                "sensitivity_evidence": evidence, "minimum_value": minimum,
                "maximum_value": maximum, "total_rows": 10, "null_percent": 0,
                "distinct_count": 2, "profile_status": "PROFILED",
            }
            for column, category, evidence, data_type, minimum, maximum in identities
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
    return run


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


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
    return run, tuple(values)


class GitExportSamplePolicyTests(unittest.TestCase):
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
                run, output_root=base / "output", git_export_root=base / "git_export",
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
            self.assertEqual(rows["ReviewedName"]["minimum_value"], "Active")
            self.assertEqual(rows["ReviewedName"]["maximum_value"], "Inactive")
            self.assertEqual(rows["SequenceValue"]["minimum_value"], "1")
            self.assertEqual(rows["SequenceValue"]["maximum_value"], "900")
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
                git_export_root=base / "git_export",
            )
            policy = json.loads(
                (exported / "99_Git_Handoff" / "GIT_EXPORT_POLICY.json").read_text(encoding="utf-8")
            )
            manifest = json.loads(
                (exported / "00_Run_Metadata" / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(policy["profile_value_policy"], "mask_unknown_text")
            self.assertEqual(policy["profile_values_masked"], 11)
            self.assertEqual(policy["profile_values_omitted"], 0)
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
                git_export_root=base / "git_export",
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
            "short": "A,B\r\nx\r\n",
            "wide": "A\r\nx,y\r\n",
        }
        for label, payload in malformed.items():
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                run, sample = sample_run(base)
                sample.write_text(payload, encoding="utf-8")
                with self.assertRaises(GitExportError):
                    create_git_export(
                        run, output_root=base / "output", git_export_root=base / "git",
                        sample_policy="masked_only",
                    )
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


if __name__ == "__main__":
    unittest.main()
