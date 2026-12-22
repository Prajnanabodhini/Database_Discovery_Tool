import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from mssql_database_documenter.evidence_safety import audit_run_evidence
from mssql_database_documenter.git_export import create_git_export


def write_csv(path: Path, fieldnames: tuple[str, ...], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_profile_run(root: Path, value: str) -> Path:
    run = root / "output" / "School" / "run_1"
    metadata = run / "00_Run_Metadata"
    metadata.mkdir(parents=True)
    lifecycle = {
        "schema_version": "run-lifecycle-v1", "run_kind": "full-discovery",
        "intended_operation": "full-discovery", "terminal_state": "COMPLETE",
        "legacy_status": "COMPLETED", "operation_status": "SUCCESS",
        "discovery_completeness": "COMPLETE", "completion_coverage": "20/20",
        "failed_stage_ids": [], "completed_stage_count": 20,
        "accounted_stage_count": 20, "expected_stage_count": 20,
    }
    manifest_path = metadata / "manifest.json"
    manifest_path.write_text(
        json.dumps({"database": "School", "run_id": "1", "lifecycle": lifecycle, "files": []}),
        encoding="utf-8",
    )
    identity = {"schema_name": "dbo", "object_name": "Person", "column_name": "EmailAddress"}
    write_csv(
        run / "13_Data_Profiling" / "SENSITIVITY_CLASSIFICATION.csv",
        ("schema_name", "object_name", "column_name", "data_type", "sensitivity_category", "masking_action", "evidence"),
        [{**identity, "data_type": "nvarchar", "sensitivity_category": "PII", "masking_action": "PSEUDONYMIZE", "evidence": "BUILTIN_COLUMN_NAME"}],
    )
    write_csv(
        run / "05_Columns" / "COLUMN_CATALOGUE.csv",
        ("schema_name", "object_name", "column_name", "data_type", "system_data_type", "precision", "scale"),
        [{**identity, "data_type": "nvarchar", "system_data_type": "nvarchar", "precision": 0, "scale": 0}],
    )
    write_csv(
        run / "13_Data_Profiling" / "COLUMN_PROFILE.csv",
        ("schema_name", "object_name", "column_name", "data_type", "sensitivity_category", "minimum_value", "maximum_value", "profile_status", "extrema_status", "extrema_semantics_version", "extrema_base_type", "extrema_serialization"),
        [{**identity, "data_type": "nvarchar", "sensitivity_category": "PII", "minimum_value": value, "maximum_value": value, "profile_status": "PROFILED", "extrema_status": "AVAILABLE", "extrema_semantics_version": "native-sql-v1", "extrema_base_type": "nvarchar", "extrema_serialization": "BOUNDED_NVARCHAR_4000"}],
    )
    write_csv(
        run / "13_Data_Profiling" / "LOW_CARDINALITY_VALUES.csv",
        ("schema_name", "object_name", "column_name", "sensitivity_category", "value"),
        [{**identity, "sensitivity_category": "PII", "value": value}],
    )
    checksum_path = metadata / "checksums.sha256"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"] = sorted({
        path.relative_to(run).as_posix() for path in run.rglob("*") if path.is_file()
    } | {manifest_path.relative_to(run).as_posix(), checksum_path.relative_to(run).as_posix()})
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    checksum_path.write_text("\n".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(run).as_posix()}"
        for path in sorted(path for path in run.rglob("*") if path.is_file() and path != checksum_path)
    ) + "\n", encoding="utf-8")
    return run


class EvidenceSafetyTests(unittest.TestCase):
    def test_raw_sensitive_profile_values_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = write_profile_run(Path(directory), "person@example.test")
            audit = audit_run_evidence(run)
            self.assertFalse(audit.passed)
            self.assertFalse(audit.checks["profile_values_masked"])
            self.assertGreaterEqual(len(audit.violations), 3)

    def test_masked_sensitive_profile_values_pass(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = write_profile_run(Path(directory), "[MASKED:0123456789abcdef]")
            audit = audit_run_evidence(run)
            self.assertTrue(audit.passed, audit.violations)
            self.assertEqual(audit.sensitive_values_checked, 3)

    def test_staged_audit_requires_git_profile_policy_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = write_profile_run(Path(directory), "[MASKED:0123456789abcdef]")
            audit = audit_run_evidence(run, require_git_export_policy=True)
            self.assertFalse(audit.passed)
            self.assertIn(
                "Git export profile-value policy record is required",
                audit.violations,
            )

    def test_final_catalogue_classification_catches_earlier_unknown_profile(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = write_profile_run(Path(directory), "Alice Example")
            profile = run / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            rows = list(csv.DictReader(profile.open("r", encoding="utf-8-sig", newline="")))
            rows[0]["sensitivity_category"] = "Unknown"
            write_csv(profile, tuple(rows[0]), rows)
            audit = audit_run_evidence(run)
            self.assertFalse(audit.passed)
            self.assertFalse(audit.checks["profile_values_masked"])

    def test_git_export_sanitizes_raw_profile_value_without_mutating_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            run = write_profile_run(base, "person@example.test")
            source = run / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            before = source.read_bytes()
            exported = create_git_export(
                run, output_root=base / "output", git_export_root=base / "git_export",
            )
            self.assertEqual(source.read_bytes(), before)
            exported_text = (
                exported / "13_Data_Profiling" / "COLUMN_PROFILE.csv"
            ).read_text(encoding="utf-8-sig")
            self.assertNotIn("person@example.test", exported_text)
            self.assertTrue(audit_run_evidence(exported).passed)


if __name__ == "__main__":
    unittest.main()
