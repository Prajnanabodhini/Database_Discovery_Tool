import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.lifecycle import (
    evaluate_lifecycle,
    full_stage_plan,
    inventory_stage_plan,
)
from mssql_database_documenter.mode_policy import resolve_mode_policy


def accounted_rows(plan, *, through: str | None = None):
    return [
        {
            "prompt": row["prompt"],
            "stage": row["stage"],
            "status": row["expected_status"],
        }
        for row in plan
        if through is None or str(row["prompt"]) <= through
    ]


class RunLifecycleTests(unittest.TestCase):
    def test_observed_passes_do_not_make_an_incomplete_full_plan_complete(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = SequentialRun(
                Settings(
                    databases=("School",),
                    output_root=Path(directory) / "output",
                ),
                "School",
            )
            run.status = [{"prompt": "02", "stage": "security", "status": "PASS"}]
            run.operation_phase = "SUCCESS"

            run._snapshot_integrity()

            summary = json.loads(
                run.artifact("run_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(summary["status"], "FAILED")
            self.assertEqual(summary["completion_coverage"], "1/20")
            self.assertEqual(summary["terminal_state"], "PARTIAL_FAILURE")
            self.assertEqual(summary["operation_status"], "FAILED")

    def test_all_modes_require_exact_unique_plan_with_policy_consistent_skips(self) -> None:
        for mode in ("metadata", "metadata+logic", "safe-profile", "full-readonly"):
            with self.subTest(mode=mode):
                policy = resolve_mode_policy(Settings(discovery_mode=mode))
                plan = full_stage_plan(policy)
                lifecycle = evaluate_lifecycle(
                    run_kind="full-discovery", intended_operation="full-discovery",
                    resolved_mode=mode, expected_stage_plan=plan,
                    stages=accounted_rows(plan), phase="SUCCESS",
                )
                self.assertEqual(lifecycle["terminal_state"], "COMPLETE")
                self.assertEqual(lifecycle["completion_coverage"], "20/20")

    def test_missing_duplicate_and_invalid_mode_skip_never_complete(self) -> None:
        plan = full_stage_plan(resolve_mode_policy(Settings(discovery_mode="metadata+logic")))
        valid = accounted_rows(plan)
        cases = {
            "missing": valid[:-1],
            "duplicate": valid + [dict(valid[0])],
            "invalid-skip": [
                ({**row, "status": "SKIPPED_BY_MODE"} if row["prompt"] == "03" else row)
                for row in valid
            ],
        }
        for name, rows in cases.items():
            with self.subTest(case=name):
                lifecycle = evaluate_lifecycle(
                    run_kind="full-discovery", intended_operation="full-discovery",
                    resolved_mode="metadata+logic", expected_stage_plan=plan,
                    stages=rows, phase="SUCCESS",
                )
                self.assertEqual(lifecycle["terminal_state"], "PARTIAL_FAILURE")
                self.assertEqual(lifecycle["operation_status"], "FAILED")

    def test_each_supported_staged_stop_is_successful_but_intentionally_partial(self) -> None:
        operations = {
            "programmable-objects": "05", "profile": "09", "relationships": "10",
            "pipelines": "11", "lineage": "12",
        }
        plan = full_stage_plan(resolve_mode_policy(Settings(discovery_mode="safe-profile")))
        for operation, stop_after in operations.items():
            with self.subTest(operation=operation):
                lifecycle = evaluate_lifecycle(
                    run_kind="staged-discovery", intended_operation=operation,
                    resolved_mode="safe-profile", expected_stage_plan=plan,
                    stages=accounted_rows(plan, through=stop_after), phase="SUCCESS",
                    stop_after=stop_after, stop_reason="REQUESTED_STAGE_BOUNDARY_REACHED",
                )
                self.assertEqual(lifecycle["operation_status"], "SUCCESS")
                self.assertEqual(lifecycle["terminal_state"], "INTENTIONAL_PARTIAL")
                self.assertEqual(lifecycle["discovery_completeness"], "PARTIAL")

    def test_actual_sequential_stops_persist_partial_lifecycle_artifacts(self) -> None:
        stops = ("05", "09", "10", "11", "12")
        method_names = (
            "prompt02_safety", "prompt03_connection", "prompt04_metadata",
            "prompt05_programmable", "prompt06_size_shape", "prompt07_profile",
            "prompt08_samples", "prompt09_sensitivity", "prompt10_relationships",
            "prompt11_lineage", "_pipelines", "prompt12_external",
        )
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for stop_after in stops:
                with self.subTest(stop_after=stop_after):
                    run = SequentialRun(
                        Settings(
                            databases=("School",), discovery_mode="safe-profile",
                            output_root=base / stop_after,
                        ),
                        "School", stop_after=stop_after,
                    )
                    for name in method_names:
                        setattr(run, name, MagicMock())
                    connection = MagicMock()
                    with patch("mssql_database_documenter.fullrun.connect") as connect:
                        connect.return_value.__enter__.return_value = connection
                        root = run.run()
                    summary = json.loads(
                        (root / "00_Run_Metadata" / "run_summary.json").read_text(encoding="utf-8")
                    )
                    lifecycle = json.loads(
                        (root / "00_Run_Metadata" / "RUN_LIFECYCLE.json").read_text(encoding="utf-8")
                    )
                    self.assertEqual(summary["terminal_state"], "INTENTIONAL_PARTIAL")
                    self.assertEqual(summary["operation_status"], "SUCCESS")
                    self.assertEqual(summary["discovery_completeness"], "PARTIAL")
                    self.assertEqual(lifecycle["stop_reason"], "REQUESTED_STAGE_BOUNDARY_REACHED")

    def test_warnings_failure_and_cancellation_do_not_mask_coverage(self) -> None:
        plan = full_stage_plan(resolve_mode_policy(Settings(discovery_mode="safe-profile")))
        staged = evaluate_lifecycle(
            run_kind="staged-discovery", intended_operation="profile",
            resolved_mode="safe-profile", expected_stage_plan=plan,
            stages=accounted_rows(plan, through="09"), phase="SUCCESS", warning_count=2,
            stop_after="09",
        )
        self.assertEqual(staged["operation_status"], "SUCCESS_WITH_WARNINGS")
        self.assertEqual(staged["terminal_state"], "INTENTIONAL_PARTIAL")

        failed_rows = accounted_rows(plan, through="04") + [
            {"prompt": "05", "stage": "programmable_objects", "status": "FAILED"}
        ]
        failed = evaluate_lifecycle(
            run_kind="full-discovery", intended_operation="full-discovery",
            resolved_mode="safe-profile", expected_stage_plan=plan,
            stages=failed_rows, phase="FAILED",
        )
        self.assertEqual(failed["terminal_state"], "PARTIAL_FAILURE")
        self.assertEqual(failed["operation_status"], "FAILED")

        cancelled = evaluate_lifecycle(
            run_kind="full-discovery", intended_operation="full-discovery",
            resolved_mode="safe-profile", expected_stage_plan=plan,
            stages=accounted_rows(plan, through="04"), phase="CANCELLED",
        )
        self.assertEqual(cancelled["terminal_state"], "CANCELLED")
        self.assertEqual(cancelled["discovery_completeness"], "PARTIAL")

    def test_direct_inventory_has_an_independent_two_stage_completion_contract(self) -> None:
        plan = inventory_stage_plan()
        for warnings, expected in ((0, "COMPLETE"), (2, "COMPLETE_WITH_WARNINGS")):
            with self.subTest(warnings=warnings):
                lifecycle = evaluate_lifecycle(
                    run_kind="direct-inventory", intended_operation="metadata-inventory",
                    resolved_mode="metadata", expected_stage_plan=plan,
                    stages=accounted_rows(plan), phase="SUCCESS", warning_count=warnings,
                )
                self.assertEqual(lifecycle["terminal_state"], expected)
                self.assertEqual(lifecycle["completion_coverage"], "2/2")

    def test_recoverable_finalization_error_cannot_leave_a_green_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = SequentialRun(
                Settings(databases=("School",), output_root=Path(directory) / "output"),
                "School",
            )
            run.status = accounted_rows(run.expected_stage_plan)
            run.operation_phase = "SUCCESS"
            original_snapshot = run._snapshot_integrity
            calls = 0

            def fail_once():
                nonlocal calls
                calls += 1
                if calls == 1:
                    raise OSError("synthetic finalization failure")
                return original_snapshot()

            with patch.object(run, "_snapshot_integrity", side_effect=fail_once):
                with self.assertRaises(OSError):
                    run.finalize()

            summary = json.loads(
                run.artifact("run_summary.json").read_text(encoding="utf-8")
            )
            self.assertEqual(summary["terminal_state"], "PARTIAL_FAILURE")
            self.assertEqual(summary["operation_status"], "FAILED")
            self.assertEqual(summary["stop_reason"], "FINALIZATION_FAILURE")
            manifest = json.loads(
                run.artifact("manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["terminal_state"], "PARTIAL_FAILURE")
            self.assertTrue(run.artifact("checksums.sha256").is_file())


if __name__ == "__main__":
    unittest.main()
