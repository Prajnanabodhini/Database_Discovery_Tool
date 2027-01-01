"""Load completed or partial real runs without maintaining an external registry DB."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
from decimal import Decimal
import csv
from pathlib import Path
from typing import Any

from .budgets import (
    count_csv, current_budget, read_bounded, read_evidence_json,
)
from .normalizers import read_csv_rows
from .normalizers import exact_identity_key
from .source_identity import build_source_identity, coerce_source_identity
from .coverage import CONNECTION_CAPABILITIES, IDENTITY_COLUMNS, matching_scope
from .availability import (
    CATEGORY_CONTRACTS, COLUMN_PROFILE_FIELDS, COLUMN_PROFILE_KEYS,
    EvidenceAvailability, LEGACY_SCHEMA_VERSIONS, SCHEMA_VERSION,
    infer_availability, coerce_availability, qualify_absence, rejected_evidence,
)
from ..agent_evidence import AGENT_CSVS, AGENT_EVIDENCE_SCHEMA, MIXED_CSVS, public_agent_row
from ..artifact_access import ArtifactAccessError, ArtifactTree, is_artifact_file, local_path, relative_parts
from ..csv_contract import CSV_REPRESENTATION, CsvContractError, read_records
from ..run_admission import snapshot_tree, verify_run_inventory
from ..lifecycle import LIFECYCLE_SCHEMA_VERSION, stage_id, unknown_legacy_lifecycle


@dataclass(frozen=True, slots=True)
class RunSnapshot:
    label: str
    root: Path
    origin: str
    manifest: dict[str, Any]
    summary: dict[str, Any]
    _read_root: Path | None = None
    _source_identity: dict[str, Any] | None = None

    @property
    def artifact_root(self) -> Path:
        return self._read_root or self.root

    @property
    def database(self) -> str:
        return str(self.summary.get("database") or self.manifest.get("database") or self.root.parent.name)

    @property
    def run_id(self) -> str:
        return str(self.summary.get("run_id") or self.manifest.get("run_id") or self.root.name.removeprefix("run_"))

    @property
    def current_agent_evidence(self) -> bool:
        evidence = self.manifest.get("sql_agent_evidence")
        return isinstance(evidence, dict) and evidence.get("schema_version") == AGENT_EVIDENCE_SCHEMA

    @property
    def spreadsheet_csv(self) -> bool:
        return (
            self.manifest.get("publication_status") == "COMPLETED"
            and self.manifest.get("csv_representation") == CSV_REPRESENTATION
            and self.summary.get("artifact_integrity") == "VERIFIED"
        )

    def csv(self, relative_path: str) -> list[dict[str, str]]:
        path = self.artifact_root.joinpath(*relative_parts(relative_path))
        name = path.name.casefold()
        current = self.current_agent_evidence
        if name in AGENT_CSVS and not current:
            return []
        if "csv_representation" in self.manifest and not self.spreadsheet_csv:
            raise ArtifactAccessError("Spreadsheet CSV requires verified publication provenance")
        rows = read_csv_rows(path, spreadsheet=self.spreadsheet_csv)
        if name in AGENT_CSVS or name in MIXED_CSVS:
            return [row for row in rows if public_agent_row(name, row, current=current)]
        return rows

    def csv_headers(self, relative_path: str) -> tuple[str, ...]:
        if relative_parts(relative_path)[-1].casefold() in AGENT_CSVS and not self.current_agent_evidence:
            return ()
        if "csv_representation" in self.manifest and not self.spreadsheet_csv:
            raise ArtifactAccessError("Spreadsheet CSV requires verified publication provenance")
        try:
            with ArtifactTree(self.artifact_root).text(relative_path, newline="") as handle:
                return read_records(handle, spreadsheet=self.spreadsheet_csv)[0]
        except (OSError, csv.Error, UnicodeError, CsvContractError):
            return ()

    def exists(self, relative_path: str) -> bool:
        return is_artifact_file(self.artifact_root.joinpath(*relative_parts(relative_path)))

    def json(self, relative_path: str, *, exact_numbers: bool = False) -> Any:
        try:
            return read_evidence_json(
                ArtifactTree(self.artifact_root), relative_path,
                parse_float=Decimal if exact_numbers else None,
            )
        except FileNotFoundError:
            return None

    def text(self, relative_path: str) -> str | None:
        name = relative_parts(relative_path)[-1].casefold()
        if name in AGENT_CSVS or name in MIXED_CSVS:
            raise ArtifactAccessError("Use the catalogue reader for Agent-associated evidence")
        try:
            tree = ArtifactTree(self.artifact_root)
            budget = current_budget()
            if budget is not None:
                budget.check()
                return read_bounded(tree, relative_path, budget.limits.field_bytes, "INPUT_FIELD_LIMIT").decode("utf-8-sig")
            return tree.read(relative_path).decode("utf-8-sig")
        except FileNotFoundError:
            return None

    def source_identity(self) -> dict[str, Any]:
        """Return sanitized v1 source identity or explicit conservative legacy state."""
        if self._source_identity is not None:
            return self._source_identity
        summary_value = self.summary.get("source_identity")
        summary_identity = (
            coerce_source_identity(summary_value, database_name=self.database)
            if isinstance(summary_value, dict) else None
        )
        contract_identity = None
        contract_path = self.artifact_root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json"
        if is_artifact_file(contract_path):
            try:
                document = self.json("00_Run_Metadata/EVIDENCE_AVAILABILITY.json")
                if isinstance(document, dict) and isinstance(document.get("source_identity"), dict):
                    contract_identity = coerce_source_identity(document["source_identity"], database_name=self.database)
            except (OSError, UnicodeError, ValueError, TypeError):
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
            ):
                unknown = coerce_source_identity(None, database_name=self.database)
                unknown["provenance"] = "conflicting-persisted-source-identity"
                return unknown
            if (
                summary_coverage != contract_coverage
                or summary_identity["principal_evidence"] != contract_identity["principal_evidence"]
            ):
                unknown_coverage = coerce_source_identity(None, database_name=self.database)["coverage_evidence"]
                return {
                    **summary_identity, "coverage_evidence": unknown_coverage,
                    "coverage_validation": "PERSISTED_SCOPE_CONFLICT", "verified_catalogue_scope": False,
                }
        identity = summary_identity or contract_identity or coerce_source_identity(None, database_name=self.database)
        queried, reason = self._verify_catalogue_identity(identity, both_recorded=bool(summary_identity and contract_identity))
        if reason == "CAPABILITY_SOURCE_IDENTITY_CONFLICT":
            identity = coerce_source_identity(None, database_name=self.database)
            identity["provenance"] = "conflicting-captured-source-identity"
        return {**identity, "coverage_validation": reason, "verified_catalogue_scope": queried}

    def _verify_catalogue_identity(self, identity: dict[str, Any], *, both_recorded: bool) -> tuple[bool, str]:
        document = self.manifest.get("catalogue_query_evidence")
        if self.summary.get("artifact_integrity") != "VERIFIED" or not both_recorded or not isinstance(document, dict):
            return False, "VERIFIED_CURRENT_SOURCE_EVIDENCE_REQUIRED"
        if not matching_scope(document, identity):
            return False, "QUERY_SCOPE_DECLARATION_UNPROVED"
        stages = self.manifest.get("stages") or []
        if not isinstance(stages, list) or [
            row.get("status") for row in stages
            if isinstance(row, dict) and row.get("stage") == "connection"
        ] != ["PASS"]:
            return False, "CONNECTION_OBSERVATION_UNPROVED"
        try:
            records = self.json(CONNECTION_CAPABILITIES)
        except (OSError, ValueError, TypeError, RecursionError):
            return False, "CAPABILITY_ARTIFACT_UNREADABLE"
        if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
            return False, "CAPABILITY_ARTIFACT_UNREADABLE"
        inputs: list[dict[str, Any]] = []
        for query in ("connection_identity", "database_capabilities"):
            entries = [entry.get("rows") for entry in records if entry.get("query") == query]
            if len(entries) != 1 or not isinstance(entries[0], list) or len(entries[0]) != 1 or not isinstance(entries[0][0], dict):
                return False, "CAPABILITY_OBSERVATION_AMBIGUOUS"
            inputs.append(entries[0][0])
        actual_identity, actual_capability = inputs
        if not IDENTITY_COLUMNS.issubset(actual_identity):
            return False, "CAPABILITY_SCOPE_UNPROVED"
        if actual_identity.get("database_name") != self.database or actual_capability.get("database_name") != self.database:
            return False, "CAPABILITY_SOURCE_IDENTITY_CONFLICT"
        actual = coerce_source_identity(build_source_identity(actual_identity, actual_capability, database_name=self.database))
        if any(actual[key] != identity[key] for key in (
            "state", "database_name", "source_identity_sha256", "instance_identity_sha256", "database_collation",
        )):
            return False, "CAPABILITY_SOURCE_IDENTITY_CONFLICT"
        if any(actual[key] != identity[key] for key in ("principal_evidence", "coverage_evidence")):
            return False, "CAPABILITY_SCOPE_CONFLICT"
        return True, "CAPABILITY_OBSERVATION_VERIFIED"

    def evidence_availability(self, category: str) -> EvidenceAvailability:
        identity = self.source_identity()
        return qualify_absence(
            self._base_evidence_availability(category), self.artifact_root, category,
            manifest=self.manifest, identity=identity, verified=identity.get("verified_catalogue_scope") is True,
            require_recorded=True,
        )

    def _base_evidence_availability(self, category: str) -> EvidenceAvailability:
        """Load field and observation evidence before checking absence scope."""
        mode_policy = self.summary.get("resolved_mode_policy")
        profile_settings = self.summary.get("profile_settings")
        mode_context = {
            "mode": self.summary.get("mode", "UNKNOWN"),
            **(profile_settings if isinstance(profile_settings, dict) else {}),
        }
        configuration = self.manifest.get("configuration")
        manifest_policy = configuration.get("resolved_mode_policy") if isinstance(configuration, dict) else None
        authoritative_keys = ("profile_row_threshold", "low_cardinality_limit", "exact_counts")
        source_mode_conflict = (
            isinstance(configuration, dict) and configuration.get("discovery_mode")
            and mode_context["mode"] not in {"UNKNOWN", configuration["discovery_mode"]}
        )
        for policy in (mode_policy, manifest_policy):
            if isinstance(policy, dict):
                mode_context.update({key: policy[key] for key in authoritative_keys if key in policy})
        if category == "column_profiles" and (
            source_mode_conflict or isinstance(mode_policy, dict) and isinstance(manifest_policy, dict)
            and any(key in mode_policy and key in manifest_policy and mode_policy[key] != manifest_policy[key] for key in authoritative_keys)
        ):
            return EvidenceAvailability(
                "FAILED", "Profile run context conflicts with the manifest.",
                "contract-integrity-check", self.exists(CATEGORY_CONTRACTS[category][0][0]),
            )
        if category == "sql_agent_jobs" and not self.current_agent_evidence:
            present = self.exists(CATEGORY_CONTRACTS[category][0][0])
            return EvidenceAvailability(
                "UNKNOWN_LEGACY", "Historical SQL Agent representations are private.",
                "legacy-agent-privacy", present, False, False,
            )
        contract_path = self.artifact_root / "00_Run_Metadata" / "EVIDENCE_AVAILABILITY.json"
        if is_artifact_file(contract_path):
            try:
                document = self.json("00_Run_Metadata/EVIDENCE_AVAILABILITY.json")
                if not isinstance(document, dict):
                    raise ValueError("availability document is not an object")
                schema_version = str(document.get("schema_version") or "")
                if schema_version == SCHEMA_VERSION:
                    entry = (document.get("categories") or {}).get(category)
                    if isinstance(entry, dict):
                        decision = coerce_availability(entry)
                        paths, _stage = CATEGORY_CONTRACTS[category]
                        if any(type(entry.get(flag)) is not bool for flag in ("artifact_present", "observed_supported", "absence_supported")):
                            return rejected_evidence(
                                replace(decision, artifact_present=any(self.exists(path) for path in paths)),
                                "Persisted evidence flags are missing or invalid.", provenance="contract-integrity-check",
                            )
                        actual_present = [self.exists(path) for path in paths]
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
                        if decision.state in {"FAILED", "INACCESSIBLE", "SKIPPED_BY_MODE", "UNSUPPORTED"}:
                            return replace(decision, observed_supported=False, absence_supported=False)
                        if category == "sql_agent_jobs" and decision.observed_supported:
                            if self.manifest["sql_agent_evidence"].get("status") != "COLLECTED":
                                return rejected_evidence(decision, "SQL Agent evidence was not collected.", provenance="contract-integrity-check")
                        if category != "sql_agent_jobs":
                            recomputed = infer_availability(
                                self.artifact_root, category, self.manifest, self.summary,
                                visibility_scope=decision.visibility_scope, producer_context=True,
                                mode_context=mode_context,
                            )
                            if (
                                recomputed.state in {"FAILED", "INACCESSIBLE", "SKIPPED_BY_MODE", "UNSUPPORTED"}
                                or decision.absence_supported and not recomputed.absence_supported
                                or decision.observed_supported and not recomputed.observed_supported
                            ):
                                return rejected_evidence(
                                    decision, "Persisted availability contradicts artifact, stage, or error evidence.",
                                    provenance="contract-integrity-check",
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
                            if (
                                recomputed.row_evidence != decision.row_evidence
                                or recomputed.identity_coverage != decision.identity_coverage
                                or recomputed.observed_supported != decision.observed_supported
                            ):
                                return EvidenceAvailability(
                                    "FAILED", "Persisted row/field evidence does not match recomputed artifact evidence.",
                                    "contract-integrity-check", any(actual_present), False, False,
                                )
                        return EvidenceAvailability(
                            decision.state, decision.reason, "persisted-contract", decision.artifact_present,
                            decision.absence_supported, decision.observed_supported, decision.visibility_scope,
                            decision.identity_coverage, decision.row_evidence, decision.query_context, decision.absence_evidence,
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
            except (OSError, UnicodeError, ValueError, TypeError, AttributeError, csv.Error):
                return EvidenceAvailability(
                    "FAILED", "Persisted availability contract is unreadable or malformed.",
                    "contract-integrity-check", False,
                )
        return infer_availability(
            self.artifact_root, category, self.manifest, self.summary,
            mode_context=mode_context,
        )


def _find_manifest(root: Path) -> Path:
    candidates = (root / "00_Run_Metadata" / "manifest.json", root / "manifest.json")
    present = [path for path in candidates if is_artifact_file(path)]
    if len(present) > 1:
        raise ArtifactAccessError("Run manifest is ambiguous")
    if not present:
        raise ValueError("Run has no manifest.json")
    return present[0]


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
    root = local_path(path)
    guard = ArtifactTree(root)
    manifest_path = _find_manifest(root)
    try:
        manifest = read_evidence_json(guard, manifest_path.relative_to(root), always=True)
        try:
            persisted = read_evidence_json(guard, "00_Run_Metadata/run_summary.json", always=True)
        except FileNotFoundError:
            persisted = {}
        if not isinstance(manifest, dict) or not isinstance(persisted, dict):
            raise ValueError
        if manifest.get("configuration") is not None and not isinstance(manifest["configuration"], dict):
            raise ValueError
        if manifest.get("stages") is not None and not isinstance(manifest["stages"], list):
            raise ValueError
        lifecycle = manifest.get("lifecycle") or persisted.get("lifecycle")
        baseline = _derive_summary(root, manifest, lifecycle if isinstance(lifecycle, dict) else None)
        total = int(persisted.get("warning_error_count", baseline["warning_error_count"]) or 0)
        errors = int(persisted.get("error_count", baseline["error_count"]) or 0)
    except ArtifactAccessError:
        raise
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, RecursionError, OverflowError):
        raise ArtifactAccessError("Run control document is unreadable or invalid") from None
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
    summary.setdefault("error_count", errors)
    summary.setdefault("warning_count", max(0, total - errors))
    summary.setdefault("coverage", summary.get("completion_coverage", "UNKNOWN"))
    summary.setdefault("profile_settings", baseline["profile_settings"])
    summary["artifact_integrity"] = "METADATA_ONLY"
    return RunSnapshot(label or root.name, root, origin, manifest, summary)


@contextmanager
def admit_run(run: RunSnapshot | str | Path, *, require_proof: bool = False, workspace: Path | None = None):
    """Reacquire the source and use only verified bytes during the operation."""
    source = run.root if isinstance(run, RunSnapshot) else local_path(run)
    label = run.label if isinstance(run, RunSnapshot) else source.name
    origin = run.origin if isinstance(run, RunSnapshot) else "output"
    budget = current_budget()
    with snapshot_tree(
        source, workspace=workspace,
        admit_file=budget.admit_file if budget is not None else None,
        check=budget.check if budget is not None else None,
    ) as frozen:
        def read_manifest(root: Path, path: str):
            return read_evidence_json(ArtifactTree(root), path)
        integrity = verify_run_inventory(
            frozen, require_proof=require_proof, read_manifest=read_manifest if budget is not None else None,
        )
        snapshot = load_run(frozen.root, label=label, origin=origin)
        snapshot.summary["artifact_integrity"] = integrity
        if "csv_representation" in snapshot.manifest and not snapshot.spreadsheet_csv:
            raise ArtifactAccessError("Spreadsheet CSV requires verified publication provenance")
        if budget is not None:
            tree = ArtifactTree(frozen.root)
            for relative in frozen.files:
                if relative.casefold().endswith(".csv"):
                    budget.account_input_rows(count_csv(tree, relative, budget, spreadsheet=snapshot.spreadsheet_csv))
        identity = snapshot.source_identity()
        yield replace(snapshot, root=source, _read_root=frozen.root, _source_identity=identity), frozen
