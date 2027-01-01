"""Explicit comparison export; never invoked by application construction."""

from __future__ import annotations

from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import html
import json
import logging
import os
from pathlib import Path
from typing import Any, Callable, Iterator

from ..agent_evidence import AGENT_EVIDENCE_SCHEMA, AGENT_OBJECT_DOC_MARKER
from ..artifact_access import ArtifactTree
from ..csv_contract import CSV_REPRESENTATION, CSV_REPRESENTATION_FIELD, write_records
from ..path_safety import ensure_contained_directory, new_contained_path
from ..run_admission import PrivateWorkspaceCleanupError, copy_verified, private_workspace, publish_directory
from .budgets import (
    DEFAULT_LIMITS, ComparisonBudget, ComparisonLimits, ComparisonProcessError, LimitedWriter, require_size, wire_size,
)
from .process_limits import comparison_slot


_LOG = logging.getLogger(__name__)


def _escaped(value: object) -> str:
    return html.escape(str(value), quote=True)


def _json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, default=str)


def _compact_category_availability(value: dict[str, Any]) -> dict[str, Any]:
    """Represent category evidence in repeated tabular rows without expansion."""
    compact: dict[str, Any] = {}
    for label, raw in value.items():
        item = dict(raw) if isinstance(raw, dict) else {}
        row_evidence = item.pop("row_evidence", [])
        encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
        checksum = hashlib.sha256()
        for chunk in encoder.iterencode(row_evidence):
            checksum.update(chunk.encode("utf-8"))
        item["row_evidence_count"] = len(row_evidence) if isinstance(row_evidence, (list, tuple)) else 0
        item["row_evidence_sha256"] = checksum.hexdigest()
        item["row_evidence_location"] = "comparison.json category availability_evidence"
        compact[str(label)] = item
    return compact


def _pre(value: object) -> str:
    return f"<pre>{_escaped(_json_text(value))}</pre>"


def _summary_html(title: str, summary: dict[str, Any]) -> str:
    primary = "".join(
        f"<li><strong>{_escaped(status)}</strong>: {int(count)}</li>"
        for status, count in summary.get("primary_status_counts", {}).items()
    ) or "<li>No comparison rows.</li>"
    intervals = "".join(
        f"<li><strong>{_escaped(status)}</strong>: {int(count)}</li>"
        for status, count in summary.get("interval_status_occurrences", {}).items()
    ) or "<li>No interval occurrences.</li>"
    events = "".join(
        f"<li><strong>{_escaped(status)}</strong>: {int(count)}</li>"
        for status, count in summary.get("timeline_event_occurrences", {}).items()
    ) or "<li>No three-run timeline events.</li>"
    return (
        f"<section><h2>{_escaped(title)}</h2>"
        f"<p><strong>Scope:</strong> {_escaped(summary.get('scope', 'UNKNOWN'))}. "
        f"<strong>Rows:</strong> {int(summary.get('row_count', 0))}.</p>"
        f"<p>{_escaped(summary.get('scope_note') or summary.get('counting_note') or '')}</p>"
        "<h3>Primary status counts</h3><ul>" + primary + "</ul>"
        "<h3>Interval status occurrences</h3><ul>" + intervals + "</ul>"
        "<h3>Timeline event occurrences</h3><ul>" + events + "</ul></section>"
    )


def _definition_html(row: dict[str, Any], labels: list[str]) -> str:
    definitions = row.get("definitions") or {}
    diffs = row.get("definition_diffs") or {}
    evidence = row.get("definition_evidence") or {}
    notes = row.get("definition_difference_notes") or {}
    if not definitions and not diffs and not evidence and not notes:
        return "<span>Not applicable</span>"
    parts = ["<details open><summary>Definition sources and interval diffs</summary>"]
    for label in labels:
        if label in definitions:
            source = "NOT AVAILABLE" if definitions[label] is None else definitions[label]
            item = evidence.get(label) or {}
            parts.append(
                f"<p><strong>Run {_escaped(label)} fingerprint evidence:</strong> "
                f"{_escaped(item.get('state', 'UNKNOWN'))}; scheme={_escaped(item.get('scheme', 'UNKNOWN'))}; "
                f"status={_escaped(item.get('definition_status', 'UNKNOWN'))}</p>"
            )
            parts.append(f"<h4>Run {_escaped(label)}</h4><pre>{_escaped(source)}</pre>")
    for interval in ("A_TO_B", "B_TO_C", "A_TO_C"):
        if interval in diffs:
            parts.append(f"<h4>{_escaped(interval.replace('_TO_', '→'))}</h4><pre>{_escaped(diffs[interval])}</pre>")
        if interval in notes:
            note = notes[interval]
            parts.append(
                f"<p><strong>{_escaped(interval)}:</strong> {_escaped(note.get('status', 'UNKNOWN'))}; "
                f"{_escaped(note.get('difference_visibility', 'UNKNOWN'))}. {_escaped(note.get('reason', ''))}</p>"
            )
    parts.append("</details>")
    return "".join(parts)


def _static_html(result: dict[str, Any]) -> Iterator[str]:
    labels = list(result.get("runs", {}))
    run_rows = []
    for label, metadata in result.get("runs", {}).items():
        run_rows.append(
            "<tr>"
            f"<th scope='row'>Run {_escaped(label)}</th>"
            f"<td>{_escaped(metadata.get('database', 'UNKNOWN'))}</td>"
            f"<td>{_escaped(metadata.get('run_id') or metadata.get('label') or '')}</td>"
            f"<td>{_escaped(metadata.get('timestamp_utc', ''))}</td>"
            f"<td>{_escaped(metadata.get('mode', ''))}</td>"
            f"<td>{_escaped(metadata.get('status', ''))}</td>"
            f"<td>{_pre(metadata.get('source_identity', {}))}</td>"
            "</tr>"
        )
    warnings = "".join(f"<li>{_escaped(item)}</li>" for item in result.get("warnings", [])) or "<li>No comparison warnings.</li>"
    yield (
        "<!doctype html>"
        + (AGENT_OBJECT_DOC_MARKER if result.get("sql_agent_evidence_schema") == AGENT_EVIDENCE_SCHEMA else "")
        + "<html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Run comparison export</title>"
        "<style>body{font:14px system-ui;margin:2rem;color:#172033}section{margin:2rem 0}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd5e0;padding:.55rem;vertical-align:top}pre{white-space:pre-wrap;margin:0;max-width:38rem}div{overflow:auto}</style>"
        "</head><body><main><header><h1>Run comparison export</h1>"
        f"<p>{_escaped(result.get('semantic_note', ''))}</p></header>"
        "<section><h2>Run metadata</h2><table><thead><tr><th>Run</th><th>Database</th><th>Run ID</th><th>Timestamp UTC</th><th>Mode</th><th>Status</th><th>Sanitized source identity</th></tr></thead>"
        f"<tbody>{''.join(run_rows)}</tbody></table></section>"
        f"<section><h2>Warnings</h2><ul>{warnings}</ul></section>"
        + _summary_html("Global summary", result.get("summary", {}))
    )
    interval_columns = ["A_TO_B"] + (["B_TO_C", "A_TO_C"] if "C" in labels else [])
    for category, payload in result.get("categories", {}).items():
        headers = ["Identity", "Primary status", "Timeline events", "Availability evidence", "Pair evidence"]
        headers.extend(f"Run {label}" for label in labels)
        headers.extend(name.replace("_TO_", "→") for name in interval_columns)
        headers.extend(
            (
                "Field evidence",
                "Diagnostic fields",
                "Numeric values/deltas",
                "Definition sources/diffs",
            )
        )
        header_html = "".join(f"<th scope='col'>{_escaped(name)}</th>" for name in headers)
        availability = "; ".join(
            f"{label}={item.get('state', 'UNKNOWN')} ({item.get('reason', '')})"
            for label, item in payload.get("availability_evidence", {}).items()
        )
        yield (
            f"<section><h2>{_escaped(category)}</h2>"
            f"<p><strong>Source:</strong> {_escaped(payload.get('path', ''))}. "
            f"<strong>Evidence status:</strong> {_escaped(payload.get('status', 'UNKNOWN'))}. "
            f"<strong>Availability:</strong> {_escaped(availability)}.</p>"
            + _summary_html("Category summary", payload.get("summary", {}))
            + f"<div><table><thead><tr>{header_html}</tr></thead><tbody>"
        )
        for row in payload.get("rows", []):
            cells = [
                _pre(row.get("identity", {})),
                f"<strong>{_escaped(row.get('status', 'UNKNOWN'))}</strong>",
                _pre(row.get("timeline_events", [])),
                _pre(row.get("availability", {})),
                _pre({"context": row.get("pair_context", {}), "decision": row.get("pair_availability", {})}),
            ]
            cells.extend(_pre((row.get("runs") or {}).get(label)) for label in labels)
            cells.extend(
                f"<strong>{_escaped((row.get('intervals') or {}).get(interval, 'NOT APPLICABLE'))}</strong>"
                for interval in interval_columns
            )
            cells.append(_pre(row.get("field_comparisons", {})))
            cells.append(
                _pre(
                    {
                        "values": row.get("diagnostics", {}),
                        "changes": row.get("diagnostic_changes", {}),
                    }
                )
            )
            cells.append(_pre(row.get("numeric_deltas", {})))
            cells.append(_definition_html(row, labels))
            yield "<tr>"
            for cell in cells:
                yield "<td>"
                yield cell
                yield "</td>"
            yield "</tr>"
        if not payload.get("rows"):
            yield f"<tr><td colspan='{len(headers)}'>No comparison rows in this category.</td></tr>"
        yield "</tbody></table></div></section>"
    yield "</main></body></html>\n"


def export_comparison(
    result: dict[str, Any], output_root: Path, *, fixed_names: bool = False,
    limits: ComparisonLimits = DEFAULT_LIMITS, check: Callable[[], None] | None = None,
) -> dict[str, Path]:
    budget = ComparisonBudget(limits)
    def ensure_active() -> None:
        budget.check()
        if check is not None:
            check()
    try:
        with comparison_slot(), ExitStack() as cleanup:
            staging = cleanup.enter_context(private_workspace(
                "documenter-comparison-export-", retry_sharing_violations=True,
            ))
            ensure_active()
            wire_size(result, limits.result_bytes)
            for payload in result["categories"].values():
                budget.account_result_rows(len(payload["rows"]))
            stem = "DATABASE_COMPARISON" if fixed_names else "comparison"
            paths = _write_comparison(result, staging, stem, budget, ensure_active)
            ensure_active()

            def before_publish() -> None:
                # The destination already holds a private copy. Remove the source staging
                # and check the deadline/authorization before making that copy final.
                cleanup.close()
                ensure_active()

            if fixed_names:
                destination = ensure_contained_directory(output_root)
                _publish_fixed(paths, destination, limits, ensure_active, before_publish=before_publish)
            else:
                stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
                destination = new_contained_path(output_root, ("comparisons", f"compare_{stamp}"))
                publish_directory(
                    staging, destination, before_publish=before_publish, retry_sharing_violations=True,
                )
            return {name: destination / path.name for name, path in paths.items()}
    except PrivateWorkspaceCleanupError as error:
        failure = ComparisonProcessError(error.code, str(error))
        if error.code in getattr(error, "__notes__", ()):
            failure.add_note(error.code)
        raise failure from None


def _publish_fixed(
    paths: dict[str, Path], destination: Path, limits: ComparisonLimits, check: Callable[[], None],
    *, before_publish: Callable[[], None],
) -> None:
    """Commit the legacy flat-file layout after all outputs and backups are ready."""
    tree = ArtifactTree(destination)
    committed = False
    try:
        with private_workspace(
            ".documenter-comparison-fixed-", parent_path=destination, retry_sharing_violations=True,
        ) as private:
            previous = {}
            staged = {}
            for path in paths.values():
                candidate = private / f"new-{path.name}"
                with candidate.open("xb") as handle:
                    copy_verified(ArtifactTree(path.parent), path.name, handle, remaining=limits.export_bytes, check=check)
                staged[path.name] = candidate
            remaining = limits.export_bytes
            for path in paths.values():
                try:
                    size = tree.metadata(path.name).st_size
                except FileNotFoundError:
                    continue
                require_size(size, remaining, "EXPORT_BYTES_LIMIT")
                backup = private / path.name
                with backup.open("xb") as handle:
                    copy_verified(tree, path.name, handle, remaining=remaining, check=check)
                remaining -= size
                previous[path.name] = backup
            with tree._directory(()) as (directory, descriptor):
                def target(name: str):
                    return directory / name if descriptor is None else name

                before_publish()
                installed = []
                try:
                    for name, source in staged.items():
                        os.replace(source, target(name), dst_dir_fd=descriptor)
                        installed.append(name)
                except OSError:
                    for name in reversed(installed):
                        if name in previous:
                            os.replace(previous[name], target(name), dst_dir_fd=descriptor)
                        else:
                            os.unlink(target(name), dir_fd=descriptor)
                    raise

            committed = True
    except PrivateWorkspaceCleanupError as error:
        if not committed:
            raise
        # Complete replacements are already final. The private rollback backup can
        # survive a sharing violation without changing the outcome of the export.
        _LOG.warning("%s: committed comparison export retained a private rollback workspace.", error.code)


def _write_comparison(
    result: dict[str, Any], destination: Path, stem: str, budget: ComparisonBudget, check: Callable[[], None],
) -> dict[str, Path]:
    json_path = destination / f"{stem}.json"
    csv_path = destination / f"{stem}.csv"
    html_path = destination / f"{stem}.html"
    def sink(handle):
        return LimitedWriter(handle, budget, budget.limits.export_bytes, "EXPORT_BYTES_LIMIT", check=check)

    with json_path.open("w", encoding="utf-8", newline="") as handle:
        output = sink(handle)
        json.dump({**result, CSV_REPRESENTATION_FIELD: CSV_REPRESENTATION}, output, indent=2, default=str)
        output.write("\n")
    current = result.get("sql_agent_evidence_schema") == AGENT_EVIDENCE_SCHEMA
    fields = ((AGENT_EVIDENCE_SCHEMA,) if current else ()) + (
        CSV_REPRESENTATION_FIELD,
        "category",
        "status",
        "category_availability",
        "row_availability",
        "pair_availability",
        "pair_context",
        "identity",
        "timeline_events",
        "intervals",
        "runs",
        "field_comparisons",
        "diagnostics",
        "diagnostic_changes",
        "numeric_deltas",
        "definitions",
        "definition_diffs",
        "definition_evidence",
        "definition_difference_notes",
    )

    def records():
        for category, payload in result["categories"].items():
            category_availability = json.dumps(
                _compact_category_availability(payload.get("availability_evidence", {})),
                sort_keys=True,
            )
            for row in payload["rows"]:
                check()
                yield {
                    CSV_REPRESENTATION_FIELD: CSV_REPRESENTATION,
                    **({AGENT_EVIDENCE_SCHEMA: "verified projection"} if current else {}),
                    "category": category,
                    "status": row["status"],
                    "category_availability": category_availability,
                    "row_availability": json.dumps(row.get("availability", {}), sort_keys=True),
                    "pair_availability": json.dumps(row.get("pair_availability", {}), sort_keys=True),
                    "pair_context": json.dumps(row.get("pair_context", {}), sort_keys=True),
                    "identity": json.dumps(row["identity"], sort_keys=True),
                    "timeline_events": json.dumps(row.get("timeline_events", []), sort_keys=True),
                    "intervals": json.dumps(row["intervals"], sort_keys=True),
                    "runs": json.dumps(row["runs"], sort_keys=True),
                    "field_comparisons": json.dumps(row.get("field_comparisons", {}), sort_keys=True),
                    "diagnostics": json.dumps(row.get("diagnostics", {}), sort_keys=True),
                    "diagnostic_changes": json.dumps(row.get("diagnostic_changes", {}), sort_keys=True),
                    "numeric_deltas": json.dumps(row.get("numeric_deltas", {}), sort_keys=True),
                    "definitions": json.dumps(row.get("definitions", {}), sort_keys=True),
                    "definition_diffs": json.dumps(row.get("definition_diffs", {}), sort_keys=True),
                    "definition_evidence": json.dumps(row.get("definition_evidence", {}), sort_keys=True),
                    "definition_difference_notes": json.dumps(row.get("definition_difference_notes", {}), sort_keys=True),
                }

    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        budget.account_output(3, budget.limits.export_bytes, "EXPORT_BYTES_LIMIT")
        write_records(sink(handle), fields, (tuple(row[key] for key in fields) for row in records()), spreadsheet=True)
    with html_path.open("w", encoding="utf-8", newline="") as handle:
        output = sink(handle)
        for chunk in _static_html(result):
            output.write(chunk)
    return {"json": json_path, "csv": csv_path, "html": html_path}
