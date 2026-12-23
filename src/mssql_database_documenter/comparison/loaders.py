"""Load completed or partial real runs without maintaining an external registry DB."""

from __future__ import annotations

from dataclasses import dataclass
import csv
import json
from pathlib import Path
from typing import Any

from .normalizers import read_csv_rows
from .normalizers import exact_identity_key
from .source_identity import coerce_source_identity
from .availability import (
    CATEGORY_CONTRACTS, COLUMN_PROFILE_FIELDS, COLUMN_PROFILE_KEYS,
    EvidenceAvailability, LEGACY_SCHEMA_VERSIONS, SCHEMA_VERSION,
    infer_availability, coerce_availability,
)
from ..lifecycle import LIFECYCLE_SCHEMA_VERSION, stage_id, unknown_legacy_lifecycle


@dataclass(frozen=True, slots=True)
class RunSnapshot:
    label: str
    root: Path
    origin: str
    manifest: dict[str, Any]
    summary: dict[str, Any]

    @property
    def database(self) -> str:
        return str(self.summary.get("database") or self.manifest.get("database") or self.root.parent.name)

    @property
    def run_id(self) -> str:
        return str(self.summary.get("run_id") or self.manifest.get("run_id") or self.root.name.removeprefix("run_"))

    def csv(self, relative_path: str) -> list[dict[str, str]]:
        return read_csv_rows(self.root / relative_path)

    def csv_headers(self, relative_path: str) -> tuple[str, ...]:
        path = self.root / relative_path
        if not path.is_file():
            return ()
        try:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                return tuple(csv.DictReader(handle).fieldnames or ())
        except (OSError, csv.Error, UnicodeError):
            return ()

    def exists(self, relative_path: str) -> bool:
        return (self.root / relative_path).is_file()

    def json(self, relative_path: str) -> Any:
        path = self.root / relative_path
        if not path.is_file():
            return None
        return json.loads(path.read_text(encoding="utf-8-sig"))

    def text(self, relative_path: str) -> str | None:
        path = self.root / relative_path
        return path.read_text(encoding="utf-8-sig", errors="replace") if path.is_file() else None

    def source_identity(self) -> dict[str, Any]:
        """Return sanitized v1 source identity or explicit conservative legacy state."""
        summary_value = self.summary.get("source_identity")
        summary_identity = (
            coerce_source_identity(summary_value, database_name=self.database)
            if isinstance(summary_value, dict) else None
        )
        contract_identity = None
        contract_path = self.root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json"
        if contract_path.is_file():
            try:
                document = json.loads(contract_path.read_text(encoding="utf-8-sig"))
                if isinstance(document, dict) and isinstance(document.get("source_identity"), dict):
                    contract_identity = coerce_source_identity(document["source_identity"], database_name=self.database)
            except (OSError, UnicodeError, json.JSONDecodeError, TypeError):
                pass
        if summary_identity and contract_identity:
            comparison_fields = (
                "state", "source_identity_sha256", "instance_identity_sha256",
                "database_name", "database_collation",
            )
            summary_coverage = summary_identity.get("coverage_evidence") or {}
            contract_coverage = contract_identity.get("coverage_evidence") or {}
            if (
                any(summary_identity.get(field) != contract_identity.get(field) for field in comparison_fields)
                or summary_coverage.get("fingerprint_sha256") != contract_coverage.get("fingerprint_sha256")
            ):
                unknown = coerce_source_identity(None, database_name=self.database)
                unknown["provenance"] = "conflicting-persisted-source-identity"
                return unknown
        if summary_identity:
            return summary_identity
        if contract_identity:
            return contract_identity
        return coerce_source_identity(None, database_name=self.database)

    def evidence_availability(self, category: str) -> EvidenceAvailability:
        """Load the positive category contract, or infer legacy evidence conservatively."""
        contract_path = self.root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json"
        if contract_path.is_file():
            try:
                document = json.loads(contract_path.read_text(encoding="utf-8-sig"))
                if not isinstance(document, dict):
                    raise ValueError("availability document is not an object")
                schema_version = str(document.get("schema_version") or "")
                if schema_version == SCHEMA_VERSION:
                    entry = (document.get("categories") or {}).get(category)
                    if isinstance(entry, dict):
                        decision = coerce_availability(entry)
                        paths, _stage = CATEGORY_CONTRACTS[category]
                        actual_present = [(self.root / path).is_file() for path in paths]
                        if decision.state == "AVAILABLE_COMPLETE" and not all(actual_present):
                            return EvidenceAvailability(
                                "FAILED", "Persisted complete availability contradicts missing contracted artifacts.",
                                "contract-integrity-check", any(actual_present), False, False,
                            )
                        if decision.artifact_present != any(actual_present):
                            return EvidenceAvailability(
                                "FAILED", "Persisted artifact-presence evidence contradicts the run tree.",
                                "contract-integrity-check", any(actual_present), False, False,
                            )
                        if category == "column_profiles":
                            actual_rows = self.csv(paths[0]) if actual_present[0] else []
                            actual_identities = [
                                tuple(exact_identity_key(row.get(key)) for key in COLUMN_PROFILE_KEYS)
                                for row in actual_rows
                            ]
                            evidence_identities: list[tuple[str, ...]] = []
                            valid_row_evidence = True
                            for item in decision.row_evidence:
                                identity = item.get("identity")
                                fields = item.get("fields")
                                if not isinstance(identity, dict) or not isinstance(fields, dict):
                                    valid_row_evidence = False
                                    break
                                evidence_identities.append(tuple(
                                    exact_identity_key(identity.get(key))
                                    for key in COLUMN_PROFILE_KEYS
                                ))
                                if not all(
                                    isinstance(fields.get(name), dict)
                                    and isinstance(fields[name].get("state"), str)
                                    for name in COLUMN_PROFILE_FIELDS
                                ):
                                    valid_row_evidence = False
                                    break
                            if (
                                not valid_row_evidence
                                or len(evidence_identities) != len(set(evidence_identities))
                                or set(evidence_identities) != set(actual_identities)
                                or len(actual_identities) != len(set(actual_identities))
                            ):
                                return EvidenceAvailability(
                                    "FAILED", "Persisted row/field evidence contradicts the column-profile artifact.",
                                    "contract-integrity-check", any(actual_present), False, False,
                                )
                            recomputed = infer_availability(
                                self.root, category, self.manifest, self.summary,
                                visibility_scope=decision.visibility_scope,
                                producer_context=True,
                                mode_context=decision.query_context,
                            )
                            if (
                                recomputed.row_evidence != decision.row_evidence
                                or recomputed.identity_coverage != decision.identity_coverage
                                or recomputed.state != decision.state
                                or recomputed.absence_supported != decision.absence_supported
                                or recomputed.observed_supported != decision.observed_supported
                            ):
                                return EvidenceAvailability(
                                    "FAILED", "Persisted row/field evidence does not match recomputed artifact evidence.",
                                    "contract-integrity-check", any(actual_present), False, False,
                                )
                        return EvidenceAvailability(
                            decision.state, decision.reason, "persisted-contract", decision.artifact_present,
                            decision.absence_supported, decision.observed_supported, decision.visibility_scope,
                            decision.identity_coverage, decision.row_evidence, decision.query_context,
                        )
                    return EvidenceAvailability(
                        "FAILED", "Persisted availability contract is missing the requested category.",
                        "contract-integrity-check", False,
                    )
                if schema_version and schema_version not in LEGACY_SCHEMA_VERSIONS:
                    return EvidenceAvailability(
                        "UNKNOWN_LEGACY", "Availability contract version is unsupported; no evidence was upgraded.",
                        "unsupported-contract-version", False,
                    )
            except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError):
                return EvidenceAvailability(
                    "FAILED", "Persisted availability contract is unreadable or malformed.",
                    "contract-integrity-check", False,
                )
        return infer_availability(
            self.root, category, self.manifest, self.summary,
            mode_context={
                "mode": self.summary.get("mode", "UNKNOWN"),
                **(self.summary.get("profile_settings") if isinstance(self.summary.get("profile_settings"), dict) else {}),
            },
        )


def _find_manifest(root: Path) -> Path:
    candidates = (root / "00_Run_Metadata" / "manifest.json", root / "manifest.json")
    return next((path for path in candidates if path.is_file()), candidates[0])


def _derive_summary(
    root: Path,
    manifest: dict[str, Any],
    lifecycle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    stages = manifest.get("stages") or []
    errors = int(manifest.get("errors") or len(manifest.get("warnings") or []))
    statuses = [str(item.get("status") or "") for item in stages if isinstance(item, dict)]
    configuration = manifest.get("configuration") or {}
    resolved_policy = manifest.get("resolved_mode_policy") or configuration.get("resolved_mode_policy") or {}
    if not isinstance(lifecycle, dict) or lifecycle.get("schema_version") != LIFECYCLE_SCHEMA_VERSION:
        lifecycle = unknown_legacy_lifecycle(
            resolved_mode=str(configuration.get("discovery_mode") or "UNKNOWN"),
            observed_stage_ids=(
                stage_id(item.get("prompt"), item.get("stage"))
                for item in stages if isinstance(item, dict)
            ),
        )
    status = str(lifecycle.get("legacy_status") or "UNKNOWN_LEGACY")
    failed_stage_count = len(lifecycle.get("failed_stage_ids") or [])
    expected_stage_count = int(lifecycle.get("expected_stage_count") or 0)
    return {
        "run_id": manifest.get("run_id") or root.name.removeprefix("run_"),
        "database": manifest.get("database") or root.parent.name,
        "server_alias": configuration.get("server", "[SANITIZED]"),
        "timestamp_utc": manifest.get("timestamp_utc", ""),
        "mode": configuration.get("discovery_mode", "UNKNOWN"),
        "status": status,
        "tool_version": manifest.get("tool_version", "UNKNOWN"),
        "sql_server_version": ((manifest.get("sql_server_capabilities") or [{}])[0]).get("product_version", "UNKNOWN"),
        "sample_rows": configuration.get("sample_row_limit", configuration.get("profile_sample_rows", "UNKNOWN")),
        "exact_row_counts": configuration.get("profile_exact_row_counts", "UNKNOWN"),
        "mask_sensitive_data": configuration.get("profile_mask_sensitive_data", "UNKNOWN"),
        "profile_settings": {
            "sample_rows": configuration.get("sample_row_limit", configuration.get("profile_sample_rows", "UNKNOWN")),
            "include_sample_data": configuration.get("profile_include_sample_data", "UNKNOWN"),
            "sample_tables": configuration.get("sample_tables", configuration.get("profile_include_sample_data", "UNKNOWN")),
            "sample_views": configuration.get("sample_views", configuration.get("profile_include_sample_data", "UNKNOWN")),
            "sample_large_tables": configuration.get("sample_large_tables", "UNKNOWN"),
            "mask_sensitive_data": configuration.get("profile_mask_sensitive_data", "UNKNOWN"),
            "exact_row_counts": configuration.get("profile_exact_row_counts", "UNKNOWN"),
            "exact_row_count_threshold": configuration.get("profile_exact_row_count_threshold", "UNKNOWN"),
            "large_table_threshold": configuration.get("profile_large_table_threshold", "UNKNOWN"),
        },
        "resolved_mode_policy": resolved_policy,
        "lifecycle": lifecycle,
        "run_kind": lifecycle.get("run_kind"),
        "intended_operation": lifecycle.get("intended_operation"),
        "terminal_state": lifecycle.get("terminal_state"),
        "operation_status": lifecycle.get("operation_status"),
        "discovery_completeness": lifecycle.get("discovery_completeness"),
        "stop_reason": lifecycle.get("stop_reason"),
        "completed_stage_count": lifecycle.get("completed_stage_count", 0),
        "accounted_stage_count": lifecycle.get("accounted_stage_count", 0),
        "expected_stage_count": expected_stage_count,
        "completion_coverage": lifecycle.get("completion_coverage", "UNKNOWN"),
        "error_count": failed_stage_count,
        "warning_count": max(0, errors - failed_stage_count),
        "warning_error_count": errors,
        "legacy_derived_summary": True,
    }


def load_run(path: Path | str, *, label: str | None = None, origin: str = "output") -> RunSnapshot:
    root = Path(path).resolve()
    manifest_path = _find_manifest(root)
    if not manifest_path.is_file():
        raise ValueError(f"Run has no manifest.json: {root}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    summary_path = root / "00_Run_Metadata" / "run_summary.json"
    persisted = json.loads(summary_path.read_text(encoding="utf-8-sig")) if summary_path.is_file() else {}
    lifecycle = manifest.get("lifecycle") or persisted.get("lifecycle")
    baseline = _derive_summary(root, manifest, lifecycle if isinstance(lifecycle, dict) else None)
    summary = {**baseline, **persisted}
    # Lifecycle v1 is authoritative. Legacy green labels are not proof of a
    # complete expected plan and are deliberately interpreted as unknown.
    summary.update({
        key: baseline[key]
        for key in (
            "status", "lifecycle", "run_kind", "intended_operation",
            "terminal_state", "operation_status", "discovery_completeness",
            "stop_reason", "completed_stage_count", "accounted_stage_count",
            "expected_stage_count", "completion_coverage",
        )
    })
    total = int(summary.get("warning_error_count") or 0)
    summary.setdefault("error_count", baseline["error_count"])
    summary.setdefault("warning_count", max(0, total - int(summary.get("error_count") or 0)))
    summary.setdefault("coverage", summary.get("completion_coverage", "UNKNOWN"))
    summary.setdefault("profile_settings", baseline["profile_settings"])
    return RunSnapshot(label or root.name, root, origin, manifest, summary)
