import os
from pathlib import Path
import re
import subprocess
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def test_video_demo_outcomes_and_cleanup(tmp_path):
    env = os.environ.copy()
    env.update(TEMP=str(tmp_path), TMP=str(tmp_path), TMPDIR=str(tmp_path))
    completed = subprocess.run(
        [sys.executable, str(REPOSITORY_ROOT / "scripts/video_demo.py"), "--pause", "0"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    output = completed.stdout
    steps = re.split(r"=== \d\. .*? ===\n", output)[1:]
    assert len(steps) == 6
    assert "Fresh temporary folder created (empty)." in steps[0]
    for case, outcome, rule in (
        ("clean_transaction", "PASS", "DEMO-PASS-000"),
        ("structuring_pattern", "AML_FLAG", "DEMO-AML-STRUCTURING-001"),
        ("near_name_match", "SCREENING_FLAG", "DEMO-SCREEN-NAME-001"),
    ):
        assert f"CASE: {case}\nOUTCOME: {outcome}\nRULE_ID: {rule}" in steps[1]
    assert steps[2].strip() == "OK"
    assert "BROKEN 2\nExpected failure confirmed: BROKEN 2, exit code 1." in steps[3]
    assert "Original ledger unchanged; verification: OK." in steps[3]
    hashes = re.findall(r"RUN [12] SHA-256: ([0-9a-f]{64})", steps[4])
    assert len(hashes) == 2 and hashes[0] == hashes[1]
    assert "\nMATCH\n" in steps[4]
    assert steps[5].strip() == (
        "Synthetic data. Demonstration only. Not legal or compliance advice."
    )
    assert max(map(len, output.splitlines())) <= 96
    assert list(tmp_path.iterdir()) == []
