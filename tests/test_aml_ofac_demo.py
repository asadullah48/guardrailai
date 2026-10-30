import subprocess
import sys
from pathlib import Path


from demos.aml_ofac_demo import build_demo


REPOSITORY_ROOT = Path(__file__).parents[1]


def test_demo_cases_write_expected_synthetic_ledger_entries():
    ledger, results = build_demo()

    assert [result.case_id for result in results] == [
        "clean_transaction",
        "structuring_pattern",
        "near_name_match",
    ]
    assert [result.rule_id for result in results] == [
        "DEMO-PASS-000",
        "DEMO-AML-STRUCTURING-001",
        "DEMO-SCREEN-NAME-001",
    ]
    assert [result.outcome for result in results] == [
        "PASS",
        "AML_FLAG",
        "SCREENING_FLAG",
    ]
    assert ledger.verify_integrity()
    assert len(ledger.blocks) == 4
    for result in results:
        assert result.ledger_entry.metadata["data_classification"] == "SYNTHETIC"
        assert result.ledger_entry.metadata["rule_id"] == result.rule_id


def test_demo_prints_rule_ids_and_ledger_entries_for_all_cases():
    completed = subprocess.run(
        [sys.executable, "demos/aml_ofac_demo.py"],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    assert "SYNTHETIC DATA" in completed.stdout
    assert completed.stdout.count("RULE_ID:") == 3
    assert completed.stdout.count("LEDGER_ENTRY:") == 3
    assert "DEMO-PASS-000" in completed.stdout
    assert "DEMO-AML-STRUCTURING-001" in completed.stdout
    assert "DEMO-SCREEN-NAME-001" in completed.stdout


def test_readme_contains_required_demo_disclaimer():
    readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")

    assert "Synthetic data, demonstration only, not legal or compliance advice." in readme
