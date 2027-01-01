"""Read-only verification of the v3.1.4 criterion and regression evidence map."""

from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


class TraceabilityError(ValueError):
    """Required traceability evidence is missing or inconsistent."""


def require(condition, message):
    if not condition:
        raise TraceabilityError(message)


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON member")
    return result


def read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_object)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def keyed(rows, description):
    by_id = {}
    for row in rows:
        identifier = row["id"]
        require(identifier not in by_id, f"Duplicate {description} ID {identifier}")
        by_id[identifier] = row
    return by_id


def match_criteria(matrix, ledger):
    expected = keyed(matrix, "matrix")
    actual = keyed(ledger, "ledger")
    require(expected.keys() == actual.keys(), "Matrix and ledger IDs differ")
    for identifier, definition in expected.items():
        row = actual[identifier]
        require(row["prompt"] == definition["prompt"], f"{identifier}: wrong owning prompt")
        require(row["expected"] == definition["criterion"], f"{identifier}: descriptor differs")
        require(row["related_finding_ids"] == definition["finding_ids"], f"{identifier}: finding links differ")
    return [(definition, actual[identifier]) for identifier, definition in expected.items()]


def read_runs(paths):
    collected = {}
    for path in paths:
        data = read_json(path)
        require(data["marker_expression"] == "not live" and data["exit"] == 0, f"{path.name}: offline run did not pass")
        for nodeid, row in data["nodes"].items():
            phases = row["phases"]
            require(not row["xfail"], f"{nodeid}: unexpected xfail or xpass")
            require("failed" not in phases.values(), f"{nodeid}: failed test phase")
            if "skipped" in phases.values():
                require(bool(row.get("skip_reason")), f"{nodeid}: skip has no reason")
                status = "SKIPPED"
            else:
                require(phases == {"setup": "passed", "call": "passed", "teardown": "passed"}, f"{nodeid}: test execution incomplete")
                status = "PASS"
            collected.setdefault(nodeid, []).append({
                "result_file": path.name,
                "status": status,
                "line": row["line"],
                "reason": row.get("skip_reason"),
            })
    return collected


def resolve_test(selector, collected, *, required=True):
    if selector in collected:
        matches = [selector]
    elif "::" not in selector:
        matches = sorted(node for node in collected if node.startswith(selector + "::"))
    else:
        matches = sorted(node for node in collected if node.partition("[")[0] == selector)
        if not matches:
            filename, _, method = selector.partition("::")
            bases = {
                node.partition("[")[0] for node in collected
                if node.startswith(filename + "::") and node.partition("[")[0].endswith("::" + method)
            }
            require(len(bases) <= 1, f"Ambiguous shortened test selector {selector}")
            if bases:
                matches = sorted(node for node in collected if node.partition("[")[0] in bases)
    if required:
        require(bool(matches), f"No executed test matches {selector}")
    return matches


def verify_finding_tests(finding, collected):
    roles = {}
    for field in ("negative_tests", "positive_tests"):
        require(bool(finding[field]), f"{finding['id']}: no {field} mapped")
        roles[field] = []
        for selector in finding[field]:
            matches = resolve_test(selector, collected)
            require(
                all(any(item["status"] == "PASS" for item in collected[node]) for node in matches),
                f"{finding['id']}: {selector} has an unverified case",
            )
            roles[field].append({"selector": selector, "nodes": matches})
    require(set(finding["negative_tests"]).isdisjoint(finding["positive_tests"]), f"{finding['id']}: use distinct controls")
    return roles


def relative_file(root, name):
    path = PurePosixPath(name)
    require(
        not path.is_absolute() and bool(path.parts) and not {"..", "."} & set(path.parts)
        and ":" not in name and "\\" not in name,
        f"Invalid evidence-relative path {name!r}",
    )
    candidate = (root / path).resolve()
    require(candidate.is_relative_to(root.resolve()), f"Evidence path escapes its root: {name}")
    return candidate


def find_input(name, roots):
    for label, root in roots:
        path = relative_file(root, name)
        if path.is_file():
            return {"root": label, "path": name, "sha256": sha256(path.read_bytes())}
    raise TraceabilityError(f"Missing source or evidence file: {name}")


def check_anchor(text, anchor):
    if not anchor:
        return True
    if f'id="{anchor}"' in text:
        return True
    headings = (
        re.sub(r"[^\w -]", "", line.lstrip("# ").casefold()).replace(" ", "-")
        for line in text.splitlines() if line.startswith("#")
    )
    return anchor.casefold() in headings


def criterion_inventory(matrix, ledger, project, pack, archive, collected, *, staged_artifacts=None):
    staged = staged_artifacts or {}
    root_sources = (("checkout", project), ("prompt-pack", pack), ("remediation", archive))
    file_cache = {}

    def read_reference(path):
        if path not in file_cache:
            file_cache[path] = staged[path] if path in staged else relative_file(archive, path).read_bytes()
        return file_cache[path]

    rows = []
    for definition, entry in match_criteria(matrix, ledger):
        identifier = definition["id"]
        item = {
            "id": identifier, "prompt": definition["prompt"], "finding_ids": definition["finding_ids"],
            "requirement": definition["criterion"], "ledger_status": entry["status"],
            "required_evidence": definition["evidence_required"],
        }
        if entry["status"] != "PASS":
            item["basis"] = "planned" if entry["status"] == "NOT_RUN" else "unresolved"
            require(not entry.get("evidence_ref") if item["basis"] == "planned" else True, f"{identifier}: planned row claims evidence")
            item["specification"] = find_input(definition["prompt_file"], (("prompt-pack", pack),))
            rows.append(item)
            continue

        require(bool(entry.get("actual") and entry.get("verification_command")), f"{identifier}: PASS lacks observed proof")
        name, _, anchor = entry["evidence_ref"].partition("#")
        require(bool(name), f"{identifier}: PASS lacks an evidence reference")
        record = read_reference(name)
        require(check_anchor(record.decode("utf-8-sig"), anchor), f"{identifier}: missing evidence anchor {anchor}")
        logs = sorted(set(re.findall(r"prompt-\d{2}-evidence/[A-Za-z0-9_.-]+", entry["verification_command"])))
        references = [{"path": name, "anchor": anchor, "sha256": sha256(record)}]
        references.extend({"path": path, "sha256": sha256(read_reference(path))} for path in logs)
        roots = root_sources + (("owning-prompt-evidence", archive / f"prompt-{definition['prompt']}-evidence"),)
        repo_sources = [find_input(path, roots) for path in entry["source_files"]]
        tests, supporting = [], []
        for selector in entry["regression_tests"]:
            matches = resolve_test(selector, collected, required=False)
            if matches:
                tests.append({"selector": selector, "nodes": matches})
            elif selector == "tests (offline selection)" and identifier == "B05":
                path = "prompt-02-evidence/offline-suite.log"
                supporting.append({"path": path, "sha256": sha256(read_reference(path)), "role": "archived selection"})
            else:
                require("::" not in selector, f"{identifier}: no actual node matches {selector}")
                ref = find_input(selector, roots)
                if ref["root"] == "checkout" and selector.endswith(".py"):
                    require(not test_names(relative_file(project, selector).read_bytes()), f"{identifier}: test file without runtime evidence")
                ref["role"] = "supporting fixture" if ref["root"] == "checkout" else "archived probe"
                supporting.append(ref)
        if tests:
            require(
                any(result["status"] == "PASS" for test in tests for node in test["nodes"] for result in collected[node]),
                f"{identifier}: only skipped nodes are mapped",
            )
        item.update({
            "basis": "current-regression-and-original-evidence" if tests else "original-evidence",
            "verified_evidence": references, "verified_source_controls": repo_sources,
            "test_references": tests, "supporting_files": supporting,
        })
        rows.append(item)
    return rows


def test_names(data):
    names = set()
    for node in ast.parse(data).body:
        if isinstance(node, ast.ClassDef):
            names.update(
                f"{node.name}::{item.name}" for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_")
            )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            names.add(node.name)
    return names


def historical_tests(project, collected, replacements, baseline):
    def git(*args):
        return subprocess.check_output([
            "git", "--no-optional-locks", "-C", str(project), *args,
        ])

    files = git("ls-tree", "-r", "--name-only", baseline, "--", "tests").decode().splitlines()
    records = []
    used_replacements = set()
    for filename in files:
        if not filename.endswith(".py"):
            continue
        original = sorted(test_names(git("show", f"{baseline}:{filename}")))
        for test in original:
            selector = f"{filename}::{test}"
            nodes = resolve_test(selector, collected, required=False)
            row = {"historical_test": selector}
            if not nodes:
                require(selector in replacements, f"No current successor for {selector}")
                replacement = replacements[selector]
                used_replacements.add(selector)
                nodes = resolve_test(replacement["test"], collected)
                require(
                    all(any(result["status"] == "PASS" for result in collected[node]) for node in nodes),
                    f"Historical successor did not run: {selector}",
                )
                row["replacement"] = replacement
            row["current_nodes"] = nodes
            records.append(row)
    require(used_replacements == replacements.keys(), "A historical replacement is redundant or misnamed")
    return records


def inventory(project, pack, archive, ledger, exact_runs, *, staged_artifacts=None):
    matrix = read_json(pack / "ACCEPTANCE_MATRIX.json")
    legacy = read_json(project / "Prompts/SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack/ACCEPTANCE_MATRIX.json")
    require(len(keyed(matrix, "v3.1.4")) == 243, "The current pack must contain 243 criteria")
    require(len(keyed(legacy, "v3.1.3")) == 156, "The historical pack must contain 156 criteria")
    collected = read_runs(exact_runs)
    catalog = read_json(project / "tests/v314_finding_trace.json")
    definitions = keyed(catalog["findings"], "finding")
    known = {identifier for criterion in matrix for identifier in criterion["finding_ids"]} - {"D-01"}
    require(definitions.keys() == known, "Technical findings in the catalogue differ from the acceptance matrix")
    daybreak = keyed(read_json(pack / "DAYBREAK_FINDINGS_REGISTER.json")["findings"], "Daybreak")
    trace = []
    for identifier, finding in definitions.items():
        ids = [
            row["id"] for row in matrix
            if identifier in row["finding_ids"] and row["prompt"] == finding["owner_prompt"]
        ]
        require(bool(ids), f"{identifier}: no acceptance IDs for owning prompt")
        controls = verify_finding_tests(finding, collected)
        implementation = [find_input(path, (("checkout", project),)) for path in finding["implementation"]]
        source_file, _, source_symbol = finding["audited_source"].partition("::")
        baseline = ledger["candidate_sha"]
        historical_source = subprocess.check_output([
            "git", "--no-optional-locks", "-C", str(project), "show", f"{baseline}:{source_file}",
        ])
        require(
            re.search(r"\b(?:def|class)\s+" + re.escape(source_symbol) + r"\b|^" + re.escape(source_symbol) + r"\s*(?::.*)?\s*=", historical_source.decode("utf-8"), re.M) is not None,
            f"{identifier}: missing audited source anchor",
        )
        row = {
            **finding, "owning_acceptance_ids": ids, **controls,
            "implementation": implementation, "audited_blob_sha256": sha256(historical_source),
            "candidate_disposition": "OFFLINE_CONTROLS_PASSED",
        }
        if identifier in daybreak:
            external = daybreak[identifier]
            require(finding["owner_prompt"] in external["owner_prompts"], f"{identifier}: Daybreak owner differs")
            row.update({
                "scanner_reference": external["canonical"], "scanner_status_at_audit": external["status"],
                "scanner_severity": external["severity"], "remediation_priority": external["priority"],
            })
        trace.append(row)

    criteria = criterion_inventory(matrix, ledger["criteria"], project, pack, archive, collected, staged_artifacts=staged_artifacts)
    historical = historical_tests(project, collected, catalog["historical_test_replacements"], ledger["candidate_sha"])
    return {
        "schema_version": "v3.1.4-test-traceability-v1",
        "accepted_baseline_sha": ledger["candidate_sha"],
        "working_tree_manifest_sha256": ledger["working_tree_manifest_sha256"],
        "criteria": criteria, "finding_trace": trace, "test_outcomes": collected,
        "historical_acceptance_ids": [row["id"] for row in legacy], "historical_tests": historical,
        "summary": {
            "criteria": dict(Counter(row["ledger_status"] for row in criteria)),
            "criteria_with_executed_test_refs": sum(bool(row.get("test_references")) for row in criteria),
            "historical_test_definitions": len(historical),
            "historical_replacements": sum("replacement" in row for row in historical),
            "technical_findings": len(trace),
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--pack", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    result = inventory(
        args.project, args.pack, args.archive, read_json(args.archive / "acceptance-ledger.json"), args.run,
    )
    with args.output.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(json.dumps(result["summary"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
