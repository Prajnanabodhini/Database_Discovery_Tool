"""Offline, source-preserving regeneration of presentation reports."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from html import escape
import hashlib
import json
from pathlib import Path
from typing import Callable, Iterable
import uuid

from .agent_evidence import AGENT_EVIDENCE_SCHEMA, AGENT_OBJECT_DOC_MARKER
from .artifact_access import contained_parts, local_path
from .publication_contract import is_publication_derivative
from .csv_contract import CsvContractError, read_records
from .comparison.loaders import RunSnapshot, admit_run
from .run_admission import FrozenTree, private_workspace, publish_directory
from .inventory import safe_path_component
from .path_safety import (
    new_contained_path,
)
from .redaction import redact_text


_CATALOGUES = (
    ("Tables", ("04_Tables/TABLE_CATALOGUE.csv",)),
    ("Columns", ("05_Columns/COLUMN_CATALOGUE.csv",)),
    ("Views", ("08_Views/VIEW_CATALOGUE.csv", "10_Views/VIEW_CATALOGUE.csv")),
    ("Procedures", ("09_Stored_Procedures/STORED_PROCEDURE_CATALOGUE.csv", "11_Programmable_Objects/STORED_PROCEDURES.csv")),
    ("Functions", ("10_Functions/FUNCTION_CATALOGUE.csv", "11_Programmable_Objects/FUNCTIONS.csv")),
    ("Triggers", ("11_Triggers/TRIGGER_CATALOGUE.csv", "11_Programmable_Objects/TRIGGERS.csv")),
    ("Discovery errors", ("00_Run_Metadata/DISCOVERY_ERRORS.csv",)),
)


def _catalogue_counts(snapshot: RunSnapshot) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for label, candidates in _CATALOGUES:
        relative = next((item for item in candidates if (snapshot.artifact_root / item).is_file()), candidates[0])
        path = snapshot.artifact_root / relative
        if not path.is_file():
            result.append({
                "label": label, "artifact": relative, "rows": "NOT AVAILABLE",
                "contract": "NOT_AVAILABLE",
                "reason": "No current or recognized legacy catalogue artifact is present.",
            })
            continue
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                fields, records = read_records(handle, spreadsheet=snapshot.spreadsheet_csv)
                rows: int | str = sum(1 for _ in records) if fields else 0
        except (CsvContractError, OSError, csv.Error, UnicodeError):
            rows = "UNREADABLE"
        current = relative == candidates[0]
        result.append({
            "label": label, "artifact": relative, "rows": rows,
            "contract": "CURRENT" if current else "LEGACY_FALLBACK",
            "reason": (
                "Current canonical catalogue path selected."
                if current else "Recognized historical path selected read-only; no source file was moved or upgraded."
            ),
        })
    return result


def _redacted(value: object, sensitive_values: tuple[str, ...]) -> str:
    return redact_text(value, sensitive_values=sensitive_values)


def _public_warnings(snapshot: RunSnapshot, sensitive_values: tuple[str, ...]) -> list[str]:
    warnings = snapshot.manifest.get("warnings") or []
    if warnings and not snapshot.current_agent_evidence:
        return ["Historical free-form warnings are private because their source cannot be verified."]
    return [_redacted(item, sensitive_values) for item in warnings]


def _quoted_markdown(value: str) -> str:
    return "\n".join(f"> {line}" if line else ">" for line in value.splitlines())


def _write_reports(
    staging: Path,
    snapshot: RunSnapshot,
    inventory: list[dict[str, object]],
    sensitive_values: tuple[str, ...],
) -> tuple[Path, Path]:
    database = _redacted(snapshot.database, sensitive_values)
    run_id = _redacted(snapshot.run_id, sensitive_values)
    mode = _redacted(snapshot.summary.get("mode") or "UNKNOWN", sensitive_values)
    status = _redacted(snapshot.summary.get("status") or "UNKNOWN", sensitive_values)
    canonical_summary = _redacted(
        snapshot.text("01_Executive_Summary/MSSQL_EXECUTIVE_SUMMARY.md")
        or "Canonical executive summary is not available in this run.",
        sensitive_values,
    )
    coverage = _redacted(
        snapshot.text("00_Run_Metadata/DISCOVERY_COVERAGE.md")
        or "Discovery coverage narrative is not available in this run.",
        sensitive_values,
    )
    warnings = _public_warnings(snapshot, sensitive_values)
    counts = _catalogue_counts(snapshot)

    markdown_lines = [
        AGENT_OBJECT_DOC_MARKER,
        "",
        "# Regenerated report",
        "",
        "> Presentation-only copy generated from an existing canonical run. No MSSQL connection was attempted and the canonical source was not modified.",
        "",
        "## Source run",
        "",
        f"- Database: `{database}`",
        f"- Run ID: `{run_id}`",
        f"- Mode: `{mode}`",
        f"- Status: `{status}`",
        f"- Canonical source files verified: `{len(inventory)}`",
        "",
        "## Catalogue coverage",
        "",
        "| Category | Canonical artifact | Contract | Rows | Reason |",
        "|---|---|---|---:|---|",
    ]
    markdown_lines.extend(
        f"| {_redacted(item['label'], sensitive_values)} | `{_redacted(item['artifact'], sensitive_values)}` | {_redacted(item['contract'], sensitive_values)} | {item['rows']} | {_redacted(item['reason'], sensitive_values)} |"
        for item in counts
    )
    markdown_lines.extend([
        "",
        "## Canonical executive summary",
        "",
        _quoted_markdown(canonical_summary),
        "",
        "## Canonical discovery coverage",
        "",
        _quoted_markdown(coverage),
        "",
        "## Canonical warnings",
        "",
    ])
    markdown_lines.extend(f"- {_redacted(item, sensitive_values)}" for item in warnings)
    if not warnings:
        markdown_lines.append("- No warnings were recorded in the source manifest.")
    markdown_lines.extend([
        "",
        "## Source artifact inventory",
        "",
        "| Canonical artifact | Bytes | SHA-256 |",
        "|---|---:|---|",
    ])
    markdown_lines.extend(
        f"| `{_redacted(item['path'], sensitive_values)}` | {item['bytes']} | `{item['sha256']}` |"
        for item in inventory
    )
    markdown_path = staging / "01_Executive_Summary" / "REGENERATED_REPORT.md"
    markdown_path.parent.mkdir(parents=True)
    markdown_path.write_text("\n".join(markdown_lines) + "\n", encoding="utf-8")

    count_rows = "".join(
        "<tr><td>{}</td><td><code>{}</code></td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            escape(_redacted(item["label"], sensitive_values)),
            escape(_redacted(item["artifact"], sensitive_values)),
            escape(_redacted(item["contract"], sensitive_values)),
            escape(str(item["rows"])),
            escape(_redacted(item["reason"], sensitive_values)),
        )
        for item in counts
    )
    warning_items = "".join(f"<li>{escape(item)}</li>" for item in warnings) or "<li>No warnings were recorded in the source manifest.</li>"
    inventory_rows = "".join(
        "<tr><td><code>{}</code></td><td>{}</td><td><code>{}</code></td></tr>".format(
            escape(_redacted(item["path"], sensitive_values)), item["bytes"], item["sha256"]
        )
        for item in inventory
    )
    html_source = f"""<!doctype html>{AGENT_OBJECT_DOC_MARKER}
<html lang="en"><head><meta charset="utf-8"><title>Regenerated report - {escape(database)}</title></head>
<body><main>
<header><p>Offline presentation artifact</p><h1>Regenerated report</h1>
<p>This presentation-only copy was generated from an existing canonical run. No MSSQL connection was attempted and the canonical source was not modified.</p></header>
<section><h2>Source run</h2><dl>
<dt>Database</dt><dd>{escape(database)}</dd><dt>Run ID</dt><dd>{escape(run_id)}</dd>
<dt>Mode</dt><dd>{escape(mode)}</dd><dt>Status</dt><dd>{escape(status)}</dd>
<dt>Canonical source files verified</dt><dd>{len(inventory)}</dd></dl></section>
<section><h2>Catalogue coverage</h2><table><thead><tr><th>Category</th><th>Canonical artifact</th><th>Contract</th><th>Rows</th><th>Reason</th></tr></thead><tbody>{count_rows}</tbody></table></section>
<section><h2>Canonical executive summary</h2><pre>{escape(canonical_summary)}</pre></section>
<section><h2>Canonical discovery coverage</h2><pre>{escape(coverage)}</pre></section>
<section><h2>Canonical warnings</h2><ul>{warning_items}</ul></section>
<section><h2>Source artifact inventory</h2><table><thead><tr><th>Canonical artifact</th><th>Bytes</th><th>SHA-256</th></tr></thead><tbody>{inventory_rows}</tbody></table></section>
</main></body></html>
"""
    html_path = staging / "21_HTML_Report" / "REGENERATED_REPORT.html"
    html_path.parent.mkdir(parents=True)
    html_path.write_text(html_source, encoding="utf-8")
    return markdown_path, html_path


def regenerate_reports(
    snapshot: RunSnapshot,
    output_root: Path | str,
    *,
    sensitive_values: Iterable[str] = (),
    cancel_requested: Callable[[], bool] | None = None,
) -> dict[str, Path]:
    """Regenerate presentation artifacts from one guarded run, offline."""
    output = local_path(output_root)
    parts = contained_parts(output, snapshot.root)
    if not parts:
        raise ValueError("Select one contained canonical source run")
    if parts[0].casefold() == "report_regenerations":
        raise ValueError("A regenerated presentation cannot be used as canonical source")
    with admit_run(snapshot) as (admitted, frozen):
        if admitted.origin == "git_export" or is_publication_derivative(admitted.manifest):
            raise ValueError("A publication derivative is not a canonical source run")
        return _regenerate_snapshot(
            admitted, frozen, output, Path(*parts), sensitive_values, cancel_requested,
        )


def _regenerate_snapshot(
    snapshot: RunSnapshot, frozen: FrozenTree, output: Path, source_relative: Path,
    sensitive_values: Iterable[str], cancel_requested: Callable[[], bool] | None,
) -> dict[str, Path]:
    if cancel_requested is not None and cancel_requested():
        raise ValueError("Artifact operation was cancelled")
    secrets = tuple(str(item) for item in sensitive_values if item)
    before = [
        {"path": item["path"], "bytes": item["size"], "sha256": item["sha256"]}
        for item in frozen.file_inventory()
    ]
    database_component = safe_path_component(_redacted(snapshot.database, secrets))
    run_component = safe_path_component(_redacted(snapshot.run_id, secrets))
    base_components = ("report_regenerations", database_component, run_component)
    regeneration_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f") + "_" + uuid.uuid4().hex[:8]
    with private_workspace("documenter-report-") as staging:
        markdown_staging, html_staging = _write_reports(staging, snapshot, before, secrets)
        if cancel_requested is not None and cancel_requested():
            raise ValueError("Artifact operation was cancelled")

        manifest_staging = staging / "00_Run_Metadata" / "REPORT_REGENERATION_MANIFEST.json"
        manifest_staging.parent.mkdir(parents=True)
        manifest = {
            "sql_agent_evidence_schema": AGENT_EVIDENCE_SCHEMA,
            "schema_version": 1,
            "regeneration_id": regeneration_id,
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "database": _redacted(snapshot.database, secrets),
            "source_run_id": _redacted(snapshot.run_id, secrets),
            "source_mode": _redacted(snapshot.summary.get("mode") or "UNKNOWN", secrets),
            "source_status": _redacted(snapshot.summary.get("status") or "UNKNOWN", secrets),
            "source_artifact_integrity": snapshot.summary["artifact_integrity"],
            "source_run_relative": _redacted(source_relative.as_posix(), secrets),
            "source_file_count": len(before),
            "source_artifacts": [
                {**item, "path": _redacted(item["path"], secrets)} for item in before
            ],
            "database_connection_attempted": False,
            "canonical_source_mutated": False,
            "outputs": [
                markdown_staging.relative_to(staging).as_posix(),
                html_staging.relative_to(staging).as_posix(),
            ],
            "source_warnings": _public_warnings(snapshot, secrets),
        }
        manifest_staging.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        checksums_staging = staging / "00_Run_Metadata" / "checksums.sha256"
        checksum_lines = []
        for path in sorted(staging.rglob("*"), key=lambda item: item.as_posix().casefold()):
            if path.is_file() and path != checksums_staging:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                checksum_lines.append(f"{digest}  {path.relative_to(staging).as_posix()}")
        checksums_staging.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

        def verify_before_publish() -> None:
            frozen.verify_unchanged()
            if cancel_requested is not None and cancel_requested():
                raise ValueError("Artifact operation was cancelled")

        if cancel_requested is not None and cancel_requested():
            raise ValueError("Artifact operation was cancelled")
        destination = new_contained_path(output, (*base_components, f"regen_{regeneration_id}"))
        publish_directory(staging, destination, before_publish=verify_before_publish)
        return {
            "destination": destination,
            "html": destination / html_staging.relative_to(staging),
            "markdown": destination / markdown_staging.relative_to(staging),
            "manifest": destination / manifest_staging.relative_to(staging),
            "checksums": destination / checksums_staging.relative_to(staging),
        }
