import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

from guardrailai.core.audit_ledger import AuditLedger


REPOSITORY_ROOT = Path(__file__).parents[1]


@pytest.fixture
def workspace_ledger_path():
    path = REPOSITORY_ROOT / f".test-verify-ledger-{uuid.uuid4().hex}.json"
    yield path
    path.unlink(missing_ok=True)


def _write_synthetic_ledger(path: Path) -> list[dict]:
    ledger = AuditLedger("synthetic-ledger", clock=lambda: 0.0)
    ledger.append_entry(
        "SYNTHETIC_STEP_1",
        "ProcessAgent",
        {"data_classification": "SYNTHETIC", "value": 1},
        {"status": "SYNTHETIC_OK"},
        {"data_classification": "SYNTHETIC"},
    )
    ledger.append_entry(
        "SYNTHETIC_STEP_2",
        "ComplianceAgent",
        {"data_classification": "SYNTHETIC", "value": 2},
        {"status": "SYNTHETIC_OK"},
        {"data_classification": "SYNTHETIC"},
    )
    ledger.append_entry(
        "SYNTHETIC_STEP_3",
        "AuditAgent",
        {"data_classification": "SYNTHETIC", "value": 3},
        {"status": "SYNTHETIC_OK"},
        {"data_classification": "SYNTHETIC"},
    )
    blocks = [block.model_dump(mode="json") for block in ledger.blocks]
    path.write_text(json.dumps(blocks), encoding="utf-8")
    return blocks


def _run_verify_ledger(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "guardrailai.cli", str(path)],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_verify_ledger_console_command_is_registered():
    pyproject = (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert 'verify-ledger = "guardrailai.cli:main"' in pyproject


def test_verify_ledger_accepts_valid_chain(workspace_ledger_path: Path):
    _write_synthetic_ledger(workspace_ledger_path)

    completed = _run_verify_ledger(workspace_ledger_path)

    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() == "OK"


@pytest.mark.parametrize(
    ("tamper", "expected_index"),
    [
        ("edit", 2),
        ("delete", 2),
        ("swap", 1),
    ],
)
def test_verify_ledger_reports_first_broken_entry(
    workspace_ledger_path: Path, tamper: str, expected_index: int
):
    blocks = _write_synthetic_ledger(workspace_ledger_path)
    if tamper == "edit":
        blocks[2]["output_hash"] = "f" * 64
    elif tamper == "delete":
        del blocks[2]
    else:
        blocks[1], blocks[2] = blocks[2], blocks[1]
    workspace_ledger_path.write_text(json.dumps(blocks), encoding="utf-8")

    completed = _run_verify_ledger(workspace_ledger_path)

    assert completed.returncode == 1, completed.stderr
    assert completed.stdout.strip() == f"BROKEN {expected_index}"
