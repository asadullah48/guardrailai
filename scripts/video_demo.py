"""Run the existing synthetic demos with compact output for a screen recording."""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def show(text: str) -> None:
    for line in text.splitlines():
        print(textwrap.fill(line, width=96), flush=True)


def run_command(arguments: list[str], expected_code: int = 0) -> str:
    completed = subprocess.run(
        [sys.executable, *arguments],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != expected_code:
        raise RuntimeError(
            f"Command returned {completed.returncode}; expected {expected_code}.\n"
            f"{completed.stdout}{completed.stderr}"
        )
    return completed.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pause", type=float, default=0, metavar="SECONDS")
    args = parser.parse_args(argv)
    if not math.isfinite(args.pause) or args.pause < 0:
        parser.error("--pause must be a finite, non-negative number")

    def step(number: int, title: str) -> None:
        if number > 1:
            time.sleep(args.pause)
        show(f"\n=== {number}. {title} ===")

    step(1, "Create fresh temporary folder")
    with tempfile.TemporaryDirectory(prefix="guardrailai-video-") as directory:
        folder = Path(directory)
        original = folder / "original.json"
        copy = folder / "tampered.json"
        show("Fresh temporary folder created (empty). Removed automatically after this run.")

        step(2, "Run synthetic AML/OFAC demo")
        output = run_command([
            "demos/aml_ofac_demo.py", "--ledger-path", str(original),
        ])
        # Keep the existing command's outcomes; omit its very wide JSON lines.
        for line in output.splitlines():
            if not line.startswith("LEDGER_ENTRY:"):
                show(line)
        show("Ledger saved as original.json. Full ledger JSON omitted from screen output.")
        original_bytes = original.read_bytes()

        step(3, "Verify original ledger")
        output = run_command(["-m", "guardrailai.cli", str(original)])
        show(output)
        if output.strip() != "OK":
            raise RuntimeError("Original ledger did not verify as OK")

        step(4, "Tamper with COPY only; verify expected failure")
        shutil.copyfile(original, copy)
        blocks = json.loads(copy.read_text(encoding="utf-8"))
        blocks[2]["step_name"] = "TAMPERED_COPY_ONLY"
        copy.write_text(json.dumps(blocks, indent=2), encoding="utf-8")
        show("Changed step_name in entry 2 of tampered.json; hashes left unchanged.")
        output = run_command(["-m", "guardrailai.cli", str(copy)], expected_code=1)
        show(output)
        if output.strip() != "BROKEN 2":
            raise RuntimeError("Tampered copy did not fail at index 2")
        show("Expected failure confirmed: BROKEN 2, exit code 1.")
        if original.read_bytes() != original_bytes:
            raise RuntimeError("Original ledger changed")
        output = run_command(["-m", "guardrailai.cli", str(original)])
        if output.strip() != "OK":
            raise RuntimeError("Original ledger no longer verifies")
        show("Original ledger unchanged; verification: OK.")

        step(5, "Run determinism check")
        output = run_command(["scripts/determinism_check.py"])
        show(output)
        if output.splitlines()[-1:] != ["MATCH"]:
            raise RuntimeError("Determinism check did not report MATCH")
        show("Fixed clock and identical synthetic inputs; two fresh Python processes.")

        step(6, "Scope")
        show("Synthetic data. Demonstration only. Not legal or compliance advice.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
