import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from pydantic import ValidationError

from guardrailai.core.audit_ledger import AuditLedger
from guardrailai.core.models import AuditBlock


def verify_ledger(path: Path) -> int:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if not isinstance(payload, list):
        print("ERROR: ledger must be a JSON array", file=sys.stderr)
        return 2

    blocks = []
    for index, value in enumerate(payload):
        try:
            blocks.append(AuditBlock.model_validate(value))
        except ValidationError:
            print(f"BROKEN {index}")
            return 1

    workflow_id = blocks[0].workflow_id if blocks else ""
    broken_index = AuditLedger.first_broken_index(blocks, workflow_id)
    if broken_index is not None:
        print(f"BROKEN {broken_index}")
        return 1

    print("OK")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="verify-ledger")
    parser.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    return verify_ledger(args.path)


if __name__ == "__main__":
    raise SystemExit(main())
