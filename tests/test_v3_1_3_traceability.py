import ast
import hashlib
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).parents[1]
PACK = ROOT / "Prompts" / "SchoolERP_MSSQL_Documenter_v3_1_3_Remediation_Prompt_Pack"
TRACE = ROOT / "V3_1_3_TEST_TRACEABILITY.md"


def _section(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def _test_nodes(path: Path) -> set[tuple[str, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    result: set[tuple[str, str]] = set()
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name.startswith("test_"):
                    result.add((node.name, child.name))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            result.add(("", node.name))
    return result


class TraceabilityContractTests(unittest.TestCase):
    def test_completed_acceptance_ids_are_exactly_once_and_test_nodes_exist(self) -> None:
        text = TRACE.read_text(encoding="utf-8")
        matrix = json.loads((PACK / "ACCEPTANCE_MATRIX.json").read_text(encoding="utf-8"))
        expected = {item["id"] for item in matrix if int(item["prompt"]) <= 9}
        acceptance = _section(text, "<!-- ACCEPTANCE_TRACE_START -->", "<!-- ACCEPTANCE_TRACE_END -->")
        actual = re.findall(r"^\| `([A-Z]\d{2})` \|", acceptance, flags=re.MULTILINE)
        self.assertEqual(len(actual), len(set(actual)), "duplicate completed acceptance ID")
        self.assertEqual(set(actual), expected)

        references = set(re.findall(r"`(tests/[^`]+::(?:[^`:]+::)?test_[^`]+)`", text))
        self.assertTrue(references)
        for reference in sorted(references):
            parts = reference.split("::")
            path = ROOT / parts[0]
            self.assertTrue(path.is_file(), reference)
            nodes = _test_nodes(path)
            expected_node = (parts[1], parts[2]) if len(parts) == 3 else ("", parts[1])
            self.assertIn(expected_node, nodes, reference)

        source_references = set(re.findall(r"`(src/[^`]+\.py)::([A-Za-z_][A-Za-z0-9_]*)`", text))
        self.assertTrue(source_references)
        for relative, symbol in sorted(source_references):
            path = ROOT / relative
            self.assertTrue(path.is_file(), relative)
            source = path.read_text(encoding="utf-8")
            self.assertRegex(source, rf"\b(?:def|class)\s+{re.escape(symbol)}\b|\b{re.escape(symbol)}\s*=", f"{relative}::{symbol}")

    def test_catalogue_scenarios_are_exactly_once_and_negative_boundaries_named(self) -> None:
        text = TRACE.read_text(encoding="utf-8")
        scenarios = _section(text, "<!-- SCENARIO_TRACE_START -->", "<!-- SCENARIO_TRACE_END -->")
        actual = re.findall(r"^\| `((?:SR|PR|ER|CR|HR)-\d{2})` \|", scenarios, flags=re.MULTILINE)
        expected = {
            *(f"SR-{index:02d}" for index in range(1, 9)),
            *(f"PR-{index:02d}" for index in range(1, 10)),
            *(f"ER-{index:02d}" for index in range(1, 6)),
            *(f"CR-{index:02d}" for index in range(1, 9)),
            *(f"HR-{index:02d}" for index in range(1, 6)),
        }
        self.assertEqual(len(actual), len(set(actual)), "duplicate synthetic scenario ID")
        self.assertEqual(set(actual), expected)
        for phrase in (
            "zero driver calls", "no final target", "no unsafe value",
            "Source hashes before/after unchanged", "hard-blocked",
        ):
            self.assertIn(phrase.casefold(), text.casefold())

    def test_no_new_skip_xfail_and_pack_checksums_unchanged(self) -> None:
        for relative in (
            "tests/test_cross_domain_integration.py",
            "tests/test_cross_source_comparison.py",
            "tests/test_definition_fingerprints.py",
            "tests/test_partial_profile_evidence.py",
            "tests/test_v3_1_3_traceability.py",
        ):
            source = (ROOT / relative).read_text(encoding="utf-8")
            tree = ast.parse(source, filename=relative)
            forbidden: list[str] = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    name = ast.unparse(node.func).casefold()
                    if name in {"pytest.skip", "pytest.xfail", "unittest.skip"} or name.startswith("pytest.mark.skip") or name.startswith("pytest.mark.xfail"):
                        forbidden.append(name)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    for decorator in node.decorator_list:
                        name = ast.unparse(decorator).casefold()
                        if "pytest.mark.skip" in name or "pytest.mark.xfail" in name or "unittest.skip" in name:
                            forbidden.append(name)
            self.assertEqual(forbidden, [], relative)

        expected: dict[str, str] = {}
        for line in (PACK / "PACK_CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines():
            digest, name = line.split("  ", 1)
            expected[name] = digest
        self.assertTrue(expected)
        for name, digest in expected.items():
            path = PACK / name
            self.assertTrue(path.is_file(), name)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
