"""Dual-root file browser and manifested run registry with containment checks."""

from __future__ import annotations

from contextlib import contextmanager
import csv
import hashlib
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
from typing import Any

from ..agent_evidence import (
    AGENT_CSV_HEADERS, AGENT_EVIDENCE_SCHEMA, AGENT_OBJECT_DOC_MARKER, LEGACY_OBJECT_SECTIONS,
    MIXED_CSVS, public_agent_row,
)
from ..artifact_access import ArtifactAccessError, ArtifactTree, local_path, reject_json_constant, relative_parts, unique_json_object
from ..comparison.budgets import ComparisonProcessError
from ..comparison.loaders import RunSnapshot, admit_run, load_run
from ..csv_contract import (
    CSV_REPRESENTATION, CSV_REPRESENTATION_FIELD, CsvContractError, read_records, write_records,
)
from ..run_admission import private_workspace, snapshot_file


PathSecurityError = ArtifactAccessError


def _git_csv_is_versioned(tree: ArtifactTree, parts: tuple[str, ...], stream) -> bool:
    if len(parts) < 5 or parts[0].casefold() != "mssql":
        return False
    control = Path(*parts[:3]) / "00_Run_Metadata"
    try:
        manifest = json.loads(
            tree.read(control / "manifest.json").decode("utf-8-sig"),
            object_pairs_hook=unique_json_object, parse_constant=reject_json_constant,
        )
    except FileNotFoundError:
        return False
    except (ValueError, UnicodeError, RecursionError):
        raise PathSecurityError("CSV manifest is unreadable") from None
    if not isinstance(manifest, dict) or "csv_representation" not in manifest:
        return False
    if manifest.get("publication_status") != "COMPLETED" or manifest["csv_representation"] != CSV_REPRESENTATION:
        raise PathSecurityError("CSV representation is unsupported")
    relative = Path(*parts[3:]).as_posix()
    try:
        matches = [
            line.partition("  ")[0] for line in tree.read(control / "checksums.sha256").decode("utf-8-sig").splitlines()
            if line.partition("  ")[2] == relative
        ]
    except (OSError, UnicodeError):
        raise PathSecurityError("CSV representation has no readable checksum evidence") from None
    actual = hashlib.file_digest(stream, "sha256").hexdigest()
    stream.seek(0)
    files = manifest.get("files")
    if matches != [actual] or not isinstance(files, list) or relative not in files:
        raise PathSecurityError("CSV representation checksum does not match")
    return True


@dataclass(frozen=True, slots=True)
class RootSpec:
    key: str
    label: str
    path: Path
    sanitized: bool = False


class FileBrowser:
    def __init__(self, output_root: Path, git_export_root: Path) -> None:
        self.roots = {
            "output": RootSpec("output", "Output", local_path(output_root), False),
            "git_export": RootSpec("git_export", "Git Export", local_path(git_export_root), True),
        }

    def root(self, key: str) -> RootSpec:
        try:
            return self.roots[key]
        except KeyError as exc:
            raise PathSecurityError("Unknown file root") from exc

    def resolve(self, key: str, relative: str = "", *, must_exist: bool = True) -> Path:
        spec = self.root(key)
        parts = relative_parts(relative)
        try:
            ArtifactTree(spec.path).metadata(Path(*parts))
        except FileNotFoundError:
            if must_exist:
                raise
        return spec.path.joinpath(*parts)

    def metadata(self, key: str, relative: str):
        return ArtifactTree(self.root(key).path).metadata(relative)

    @contextmanager
    def file(self, key: str, relative: str, *, spreadsheet: bool = False):
        path_parts = relative_parts(relative)
        parts = tuple(part.casefold() for part in path_parts)
        if not parts:
            raise PathSecurityError("Select a file")
        name = parts[-1]
        tree = ArtifactTree(self.root(key).path)
        with snapshot_file(tree, relative) as (stream, size):
            comparison_csv = False
            derivative = (
                (name.startswith("database_comparison.") or name in {"comparison.csv", "comparison.html", "comparison.json"} and "comparisons" in parts)
                or name in {"regenerated_report.md", "regenerated_report.html", "report_regeneration_manifest.json"} and "report_regenerations" in parts
            )
            if derivative:
                prefix = stream.read(256).decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
                stream.seek(0)
                if name.endswith(".json"):
                    current = prefix.lstrip().startswith('{\n  "sql_agent_evidence_schema": "' + AGENT_EVIDENCE_SCHEMA + '"')
                elif name.endswith(".csv"):
                    current = prefix.startswith(AGENT_EVIDENCE_SCHEMA + ",")
                    comparison_csv = prefix.startswith(f"{AGENT_EVIDENCE_SCHEMA},{CSV_REPRESENTATION_FIELD},")
                else:
                    current = prefix.removeprefix("<!doctype html>").startswith(AGENT_OBJECT_DOC_MARKER)
                if not current:
                    raise PathSecurityError("Historical comparison or report derivatives are private")
            if name == "manifest.json":
                try:
                    document = json.load(stream)
                except (ValueError, UnicodeError):
                    raise PathSecurityError("Run manifest is unreadable") from None
                stream.seek(0)
                evidence = document.get("sql_agent_evidence") if isinstance(document, dict) else None
                current = isinstance(evidence, dict) and evidence.get("schema_version") == AGENT_EVIDENCE_SCHEMA
                if isinstance(document, dict) and document.get("warnings") and not current:
                    document["warnings"] = ["Historical free-form warnings are private."]
                    payload = json.dumps(document, ensure_ascii=False, indent=2).encode("utf-8")
                    with io.BytesIO(payload) as projected:
                        yield projected, len(payload)
                    return
            if name.endswith(".md") and "20_object_documentation" in parts:
                first = stream.readline(128).decode("utf-8-sig", errors="replace").rstrip()
                stream.seek(0)
                if first != AGENT_OBJECT_DOC_MARKER:
                    text = stream.read().decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
                    stop = min((text.find(section) for section in LEGACY_OBJECT_SECTIONS if section in text), default=-1)
                    if stop >= 0:
                        payload = (text[:stop].rstrip() + "\n\nHistorical Agent-associated report sections are private.\n").encode("utf-8")
                        with io.BytesIO(payload) as projected:
                            yield projected, len(payload)
                        return
                    stream.seek(0)
            if not name.endswith(".csv"):
                yield stream, size
                return
            encoded = comparison_csv or (key == "git_export" and _git_csv_is_versioned(tree, path_parts, stream))
            with private_workspace("documenter-csv-presentation-") as workspace:
                with tempfile.TemporaryFile("w+b", dir=workspace) as projected:
                    source = io.TextIOWrapper(stream, encoding="utf-8-sig", newline="")
                    target = io.TextIOWrapper(projected, encoding="utf-8-sig", newline="")
                    try:
                        headers, rows = read_records(source, spreadsheet=encoded)
                        if comparison_csv and headers[1:2] != (CSV_REPRESENTATION_FIELD,):
                            raise CsvContractError("CSV_REPRESENTATION_MISMATCH")
                        if name in AGENT_CSV_HEADERS and headers != AGENT_CSV_HEADERS[name]:
                            raise PathSecurityError("Historical or unrecognized SQL Agent evidence is private")

                        def filtered():
                            for values in rows:
                                if comparison_csv and values[1] != CSV_REPRESENTATION:
                                    raise CsvContractError("CSV_REPRESENTATION_MISMATCH")
                                if name not in AGENT_CSV_HEADERS and name not in MIXED_CSVS or public_agent_row(
                                    name, dict(zip(headers, values, strict=True)), current=True,
                                ):
                                    yield values

                        write_records(target, headers, filtered(), spreadsheet=spreadsheet)
                        target.flush()
                    except (CsvContractError, csv.Error, UnicodeError):
                        raise PathSecurityError("CSV evidence does not match its declared representation") from None
                    finally:
                        source.detach()
                        target.detach()
                    length = projected.tell()
                    projected.seek(0)
                    yield projected, length

    def list_directory(self, key: str, relative: str = "", *, search: str = "", extension: str = "") -> dict[str, Any]:
        spec = self.root(key)
        tree = ArtifactTree(spec.path)
        parts = relative_parts(relative)
        try:
            tree.metadata()
        except FileNotFoundError:
            return {"root": key, "label": spec.label, "sanitized": spec.sanitized, "exists": False, "relative": "", "entries": [], "message": "No Git exports generated yet." if key == "git_export" else "No output runs generated yet."}
        entries = []
        for name in tree.names(Path(*parts)):
            if relative_parts(name) != (name,):
                continue
            child = "/".join((*parts, name))
            try:
                info = tree.metadata(child)
            except (ArtifactAccessError, FileNotFoundError):
                continue
            path = Path(name)
            is_dir = stat.S_ISDIR(info.st_mode)
            if search and search.casefold() not in name.casefold(): continue
            if extension and not is_dir and path.suffix.casefold() != extension.casefold(): continue
            entries.append({"name": name, "relative": child, "is_dir": is_dir, "size": info.st_size, "modified": info.st_mtime, "modified_utc": datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat(), "extension": path.suffix.casefold() if not is_dir else "", "type": "Directory" if is_dir else (path.suffix.casefold().removeprefix(".").upper() or "File")})
        entries.sort(key=lambda item: (not item["is_dir"], item["name"].casefold()))
        breadcrumbs = []
        cumulative: list[str] = []
        for part in PurePosixPath(relative).parts:
            cumulative.append(part); breadcrumbs.append({"name": part, "relative": "/".join(cumulative)})
        parts = PurePosixPath(relative).parts
        database = parts[0] if key == "output" and len(parts) >= 1 else parts[1] if key == "git_export" and len(parts) >= 2 and parts[0].casefold() == "mssql" else ""
        run_id = parts[1] if key == "output" and len(parts) >= 2 else parts[2] if key == "git_export" and len(parts) >= 3 and parts[0].casefold() == "mssql" else ""
        return {"root": key, "label": spec.label, "sanitized": spec.sanitized, "exists": True, "relative": PurePosixPath(relative).as_posix() if relative else "", "breadcrumbs": breadcrumbs, "entries": entries, "database": database, "run": run_id}

    def scan_runs(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for key, base in (("output", ""), ("git_export", "MSSQL")):
            spec = self.root(key)
            tree = ArtifactTree(spec.path)
            try:
                databases = tree.names(base)
            except (ArtifactAccessError, FileNotFoundError):
                continue
            for database in sorted(databases, reverse=True):
                prefix = "/".join(part for part in (base, database) if part)
                try:
                    if relative_parts(database) != (database,) or not stat.S_ISDIR(tree.metadata(prefix).st_mode):
                        continue
                    run_names = tree.names(prefix)
                except (ArtifactAccessError, FileNotFoundError):
                    continue
                for name in sorted(run_names, reverse=True):
                    if not name.startswith("run_"):
                        continue
                    relative = f"{prefix}/{name}"
                    try:
                        if relative_parts(name) != (name,):
                            continue
                        snapshot = load_run(spec.path / relative, label=name, origin=key)
                    except (ValueError, OSError, TypeError, ComparisonProcessError):
                        continue
                    records.append({"ref": f"{key}:{relative}", "root": key, "relative": relative, "path": relative, "sanitized": spec.sanitized, **snapshot.summary})
        return records

    def resolve_run_ref(self, reference: str) -> RunSnapshot:
        key, separator, relative = reference.partition(":")
        if not separator or not relative:
            raise PathSecurityError("Invalid run reference")
        return RunSnapshot(reference, self.resolve(key, relative), key, {}, {})

    def load_ref(self, reference: str) -> RunSnapshot:
        with admit_run(self.resolve_run_ref(reference)) as (snapshot, frozen):
            frozen.verify_unchanged()
            return replace(snapshot, _read_root=None)
