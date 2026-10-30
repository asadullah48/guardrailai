import os
import subprocess
from pathlib import Path

import pytest


REPOSITORY_ROOT = Path(__file__).parents[1]

if os.name == "nt":
    DEMO_COMMANDS = [
        pytest.param(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                "scripts/demo.ps1",
            ],
            id="powershell",
        )
    ]
else:
    DEMO_COMMANDS = [pytest.param(["bash", "scripts/demo.sh"], id="bash")]


@pytest.mark.parametrize(
    "command",
    DEMO_COMMANDS,
)
def test_demo_script_detects_tampered_copy_and_preserves_original(command):
    env = os.environ.copy()
    env["DEMO_PAUSE_SECONDS"] = "0"

    completed = subprocess.run(
        command,
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    assert "SYNTHETIC DATA" in completed.stdout
    assert "Verify original ledger" in completed.stdout
    assert "Verify tampered copy" in completed.stdout
    assert "BROKEN 2" in completed.stdout
    assert "Original ledger remains valid" in completed.stdout
    assert completed.stdout.count("OK") >= 2
