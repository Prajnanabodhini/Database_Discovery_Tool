import csv
import json
from pathlib import Path
import tempfile
import unittest

from mssql_database_documenter.comparison import compare_rows, export_comparison
from mssql_database_documenter.comparison.engine import summarize_rows
from mssql_database_documenter.config import Settings
from mssql_database_documenter.fullrun import SequentialRun
from mssql_database_documenter.lineage.static_sql import (
    DEFINITION_FINGERPRINT_ALGORITHM,
    DEFINITION_FINGERPRINT_ENCODING,
    DEFINITION_FINGERPRINT_LINE_ENDINGS,
    DEFINITION_FINGERPRINT_PROVENANCE,
    DEFINITION_FINGERPRINT_SCHEME,
    definition_fingerprint_evidence,
    static_definition,
)
from mssql_database_documenter.programmable_queries import SQL_AGENT_QUERY
from mssql_database_documenter.publication_contract import PUBLICATION_CSV_COLUMNS


def definition_row(name: str, definition: str | None, **extra: object) -> dict[str, object]:
    return static_definition({"name": name, "definition": definition, **extra})


def compare_definitions(*rows: dict[str, object]) -> list[dict[str, object]]:
    labels = "ABC"[: len(rows)]
    return compare_rows(
        {label: [row] for label, row in zip(labels, rows, strict=True)},
        ("name",),
        ("definition_sha256",),
        definition_field="definition_sanitized",
        unavailable_blank_fields=("definition_sha256",),
        definition_fingerprint_contract=True,
    )


class DefinitionFingerprintTests(unittest.TestCase):
    def test_exact_versioned_fingerprint_preserves_literals_identifiers_comments_and_line_endings(self) -> None:
        base = 'CREATE VIEW [Case]]Name] AS\nSELECT N\'A  B\' AS "Quoted""Id"; -- Note'
        variants = (
            base,
            base.replace("A  B", "a  b"),
            base.replace("Case]]Name", "case]]name"),
            base.replace('Quoted""Id', 'quoted""id'),
            base.replace("-- Note", "-- note"),
            base.replace("\n", "\r\n"),
            base.replace("AS\nSELECT", "AS  \nSELECT"),
        )
        digests = [definition_row("v", value)["definition_sha256"] for value in variants]
        self.assertEqual(len(set(digests)), len(variants))
        self.assertEqual(digests[0], definition_row("v", base)["definition_sha256"])
        evidence = definition_fingerprint_evidence(definition_row("v", base))
        self.assertTrue(evidence["comparable"])
        self.assertEqual(evidence["scheme"], DEFINITION_FINGERPRINT_SCHEME)
        self.assertEqual(evidence["algorithm"], DEFINITION_FINGERPRINT_ALGORITHM)
        self.assertEqual(evidence["encoding"], DEFINITION_FINGERPRINT_ENCODING)
        self.assertEqual(evidence["line_endings"], DEFINITION_FINGERPRINT_LINE_ENDINGS)
        self.assertEqual(evidence["provenance"], DEFINITION_FINGERPRINT_PROVENANCE)

    def test_literal_case_and_whitespace_reproducer_is_changed_not_unchanged(self) -> None:
        left = definition_row("p", "SELECT N'A  B' AS [CaseName]")
        right = definition_row("p", "select n'a b' AS [casename]")
        row = compare_definitions(left, right)[0]
        self.assertNotEqual(left["definition_sha256"], right["definition_sha256"])
        self.assertEqual(row["status"], "CHANGED")
        self.assertIn("A_TO_B", row["definition_diffs"])
        note = row["definition_difference_notes"]["A_TO_B"]
        self.assertEqual(note["difference_visibility"], "SANITIZED_DIFF_AVAILABLE")
        self.assertIn("textual change", note["reason"])
        self.assertNotIn("semantic equivalence", note["reason"])

    def test_unavailable_empty_legacy_malformed_and_unsupported_are_distinct(self) -> None:
        unavailable = definition_row("p", None)
        empty = definition_row("p", "")
        self.assertEqual(unavailable["definition_status"], "UNAVAILABLE")
        self.assertEqual(unavailable["definition_sha256"], "")
        self.assertFalse(definition_fingerprint_evidence(unavailable)["comparable"])
        self.assertEqual(empty["definition_status"], "AVAILABLE_EMPTY")
        self.assertRegex(str(empty["definition_sha256"]), r"^[0-9a-f]{64}$")
        self.assertTrue(definition_fingerprint_evidence(empty)["comparable"])

        legacy = {"definition_sha256": "a" * 64, "definition_sanitized": "SELECT 1"}
        malformed = {**definition_row("p", "SELECT 1"), "definition_sha256": "invalid"}
        unsupported = {**definition_row("p", "SELECT 1"), "definition_fingerprint_scheme": "future-v2"}
        self.assertEqual(definition_fingerprint_evidence(legacy)["state"], "LEGACY_UNVERSIONED")
        self.assertEqual(definition_fingerprint_evidence(malformed)["state"], "MALFORMED_DIGEST")
        self.assertEqual(definition_fingerprint_evidence(unsupported)["state"], "UNSUPPORTED_CONTRACT")
        for other in (unavailable, legacy, malformed, unsupported):
            row = compare_definitions(definition_row("p", "SELECT 1"), {"name": "p", **other})[0]
            self.assertEqual(row["status"], "NOT_COMPARABLE")
            self.assertFalse(row["pair_availability"]["A_TO_B"]["comparable"])

    def test_redacted_difference_and_rendering_contradiction_are_truthful(self) -> None:
        left = definition_row("p", "CREATE PROC dbo.p AS SELECT password='PRIVATE_LITERAL_123'")
        right = definition_row("p", "CREATE PROC dbo.p AS SELECT password='PRIVATE_LITERAL_456'")
        self.assertEqual(left["definition_sanitized"], right["definition_sanitized"])
        changed = compare_definitions(left, right)[0]
        self.assertEqual(changed["status"], "CHANGED")
        self.assertNotIn("definition_diffs", changed)
        self.assertEqual(
            changed["definition_difference_notes"]["A_TO_B"]["difference_visibility"],
            "WITHHELD_OR_REDACTED",
        )
        self.assertNotIn("PRIVATE_LITERAL", json.dumps(changed))

        contradictory = dict(left)
        contradictory["definition_sanitized"] = "SELECT a different sanitized rendering"
        row = compare_definitions(left, contradictory)[0]
        self.assertEqual(row["status"], "NOT_COMPARABLE")
        self.assertEqual(
            row["definition_difference_notes"]["A_TO_B"]["difference_visibility"],
            "CONTRADICTORY_SANITIZED_RENDERING",
        )

    def test_three_run_unknown_scheme_emits_no_false_reversion(self) -> None:
        first = definition_row("p", "SELECT 1")
        legacy = {"name": "p", "definition_sha256": "legacy", "definition_sanitized": "SELECT 2"}
        third = definition_row("p", "SELECT 1")
        row = compare_definitions(first, legacy, third)[0]
        self.assertEqual(row["intervals"]["A_TO_B"], "NOT_COMPARABLE")
        self.assertEqual(row["intervals"]["B_TO_C"], "NOT_COMPARABLE")
        self.assertEqual(row["intervals"]["A_TO_C"], "UNCHANGED")
        self.assertEqual(row["timeline_events"], [])
        self.assertNotEqual(row["status"], "REVERTED_TO_A")

    def test_all_four_real_producer_paths_emit_contract_and_do_not_persist_raw_secret(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            run = SequentialRun(
                Settings(databases=("School",), output_root=Path(directory) / "output"),
                "School",
            )
            fixtures = {
                "views": {"schema_name": "dbo", "object_name": "v", "object_id": 1},
                "procedures": {"schema_name": "dbo", "object_name": "p", "object_id": 2},
                "functions": {"schema_name": "dbo", "object_name": "f", "object_id": 3},
                "triggers": {"parent_schema_name": "dbo", "parent_object_name": "T", "object_name": "tr", "object_id": 4},
            }
            secret = "PROMPT07_PRIVATE_LITERAL"

            def fetch(query, **_kwargs):
                if query.name not in fixtures:
                    return []
                return [{**fixtures[query.name], "definition": f"SELECT password='{secret}'"}]

            run.fetch = fetch
            run.prompt05_programmable()
            files = {
                "views": "VIEW_CATALOGUE.csv",
                "procedures": "STORED_PROCEDURE_CATALOGUE.csv",
                "functions": "FUNCTION_CATALOGUE.csv",
                "triggers": "TRIGGER_CATALOGUE.csv",
            }
            for category, filename in files.items():
                with self.subTest(category=category):
                    path = run.artifact(filename)
                    source = path.read_text(encoding="utf-8-sig")
                    self.assertNotIn(secret, source)
                    with path.open(encoding="utf-8-sig", newline="") as handle:
                        persisted = next(csv.DictReader(handle))
                    self.assertEqual(persisted["definition_fingerprint_scheme"], DEFINITION_FINGERPRINT_SCHEME)
                    self.assertEqual(persisted["definition_status"], "AVAILABLE")
                    self.assertTrue(definition_fingerprint_evidence(persisted)["comparable"])

    def test_export_propagates_scheme_reason_counts_and_no_raw_redacted_literal(self) -> None:
        first = definition_row("p", "SELECT password='PRIVATE_A'")
        second = definition_row("p", "SELECT password='PRIVATE_B'")
        third = definition_row("p", "SELECT password='PRIVATE_A'")
        rows = compare_definitions(first, second, third)
        category_summary = summarize_rows(rows, scope="CATEGORY_ALL_ROWS", category="definition_hashes")
        result = {
            "schema_version": 7,
            "definition_fingerprint_schema": DEFINITION_FINGERPRINT_SCHEME,
            "runs": {label: {"database": "School", "run_id": label} for label in "ABC"},
            "summary": summarize_rows(rows, scope="GLOBAL_ALL_CATEGORY_ROWS"),
            "categories": {
                "definition_hashes": {
                    "source": "programmable object catalogues",
                    "rows": rows,
                    "count": len(rows),
                    "summary": category_summary,
                    "availability": {label: True for label in "ABC"},
                    "availability_evidence": {},
                }
            },
            "warnings": [],
        }
        with tempfile.TemporaryDirectory() as directory:
            paths = export_comparison(result, Path(directory))
            contents = {name: path.read_text(encoding="utf-8-sig") for name, path in paths.items()}
            for source in contents.values():
                self.assertNotIn("PRIVATE_A", source)
                self.assertNotIn("PRIVATE_B", source)
            self.assertIn(DEFINITION_FINGERPRINT_SCHEME, contents["json"])
            self.assertIn("WITHHELD_OR_REDACTED", contents["csv"])
            self.assertIn("textual change", contents["html"])
            self.assertEqual(category_summary["row_count"], 1)
            self.assertIn("REVERTED_TO_A", rows[0]["timeline_events"])

    def test_publication_contract_excludes_definitions_and_sql_agent_hash_is_bounded_separately(self) -> None:
        published = set(PUBLICATION_CSV_COLUMNS)
        for path in (
            "08_views/view_catalogue.csv",
            "09_stored_procedures/stored_procedure_catalogue.csv",
            "10_functions/function_catalogue.csv",
            "11_triggers/trigger_catalogue.csv",
        ):
            self.assertNotIn(path, published)
        self.assertIn("HASHBYTES('SHA2_256'", SQL_AGENT_QUERY.sql)
        self.assertIn("js.command", SQL_AGENT_QUERY.sql)
        self.assertNotIn("definition_fingerprint", SQL_AGENT_QUERY.sql)


if __name__ == "__main__":
    unittest.main()
