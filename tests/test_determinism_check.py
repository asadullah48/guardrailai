import re
import subprocess
import sys
from pathlib import Path


def test_determinism_check_matches_across_fresh_processes():
    script = Path(__file__).parents[1] / "scripts" / "determinism_check.py"

    completed = subprocess.run(
        [sys.executable, str(script)],
        cwd=script.parents[1],
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    lines = completed.stdout.strip().splitlines()
    assert len(lines) == 3
    assert re.fullmatch(r"RUN 1 SHA-256: [0-9a-f]{64}", lines[0])
    assert re.fullmatch(r"RUN 2 SHA-256: [0-9a-f]{64}", lines[1])
    assert lines[0].removeprefix("RUN 1 SHA-256: ") == lines[1].removeprefix(
        "RUN 2 SHA-256: "
    )
    assert lines[2] == "MATCH"
