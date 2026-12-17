from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
TRACEABILITY = ROOT / "V3_1_2_TEST_TRACEABILITY.md"


def required_acceptance_ids() -> set[str]:
    return {
        *(f"S{number:02d}" for number in range(1, 11)),
        *(f"P{number:02d}" for number in range(1, 16)),
        *(f"C{number:02d}" for number in range(1, 10)),
        *(f"D{number:02d}" for number in range(1, 7)),
        *(f"L{number:02d}" for number in range(1, 6)),
        *(f"R{number:02d}" for number in range(1, 9)),
        *(f"X{number:02d}" for number in range(1, 7)),
        *(f"T{number:02d}" for number in range(1, 6)),
    }


def test_every_acceptance_id_links_to_existing_test_and_source() -> None:
    text = TRACEABILITY.read_text(encoding="utf-8")
    rows = {
        match.group("id"): match.group(0)
        for match in re.finditer(
            r"^\| (?P<id>[SPCDLRXT]\d{2}) \|.*$", text, re.MULTILINE
        )
    }
    assert set(rows) == required_acceptance_ids()

    for acceptance_id, row in rows.items():
        test_refs = re.findall(r"`(tests/[^`]+\.py)::(test_[A-Za-z0-9_]+)`", row)
        assert test_refs, f"{acceptance_id} has no executable test reference"
        for relative, method in test_refs:
            test_path = ROOT / relative
            assert test_path.is_file(), f"{acceptance_id}: missing {relative}"
            source = test_path.read_text(encoding="utf-8")
            assert re.search(rf"^\s*def {re.escape(method)}\(", source, re.MULTILINE), (
                f"{acceptance_id}: missing {relative}::{method}"
            )

        file_refs = re.findall(r"`((?:src/|tests/)[^`]+\.py|[^`]+\.md)`", row)
        assert file_refs, f"{acceptance_id} has no implementation/contract source"
        for relative in file_refs:
            assert (ROOT / relative).is_file(), f"{acceptance_id}: missing {relative}"


def test_prompt11_tests_have_no_skip_or_xfail_directives() -> None:
    prompt11_files = (
        ROOT / "tests" / "test_remediation_traceability.py",
        ROOT / "tests" / "test_read_safety.py",
        ROOT / "tests" / "test_cli_report_semantics.py",
    )
    forbidden = (
        "pytest.mark." + "skip",
        "pytest.mark." + "xfail",
        "unittest." + "skip",
    )
    for path in prompt11_files:
        source = path.read_text(encoding="utf-8")
        assert not any(marker in source for marker in forbidden), path.name
