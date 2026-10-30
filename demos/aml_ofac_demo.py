"""SYNTHETIC AML and name-screening demonstration.

The names, watchlist, transaction values, and demo thresholds in this file are
invented. This module does not load or represent a real sanctions list.
"""

import argparse
from dataclasses import dataclass
from difflib import SequenceMatcher
import itertools
import json
from pathlib import Path
import sys
from typing import Sequence


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from guardrailai.core.audit_ledger import AuditLedger
from guardrailai.core.models import AuditBlock


SYNTHETIC_WATCHLIST = ("Zorvex Quillan", "Mira Vanthex")
SYNTHETIC_NAME_MATCH_CUTOFF = 0.88
SYNTHETIC_SINGLE_AMOUNT_LIMIT = 1_000.0
SYNTHETIC_AGGREGATE_LIMIT = 2_700.0

SYNTHETIC_CASES = (
    {
        "case_id": "clean_transaction",
        "sender_name": "Aven Larks",
        "recent_amounts": [350.0],
    },
    {
        "case_id": "structuring_pattern",
        "sender_name": "Pellen Norix",
        "recent_amounts": [940.0, 960.0, 980.0],
    },
    {
        "case_id": "near_name_match",
        "sender_name": "Zorvex Quilan",
        "recent_amounts": [425.0],
    },
)


@dataclass(frozen=True)
class DemoResult:
    case_id: str
    outcome: str
    rule_id: str
    ledger_entry: AuditBlock


def _screen_name(name: str) -> bool:
    normalized_name = name.casefold()
    return any(
        SequenceMatcher(None, normalized_name, candidate.casefold()).ratio()
        >= SYNTHETIC_NAME_MATCH_CUTOFF
        for candidate in SYNTHETIC_WATCHLIST
    )


def _evaluate(case: dict) -> tuple[str, str]:
    amounts = case["recent_amounts"]
    synthetic_structuring_pattern = (
        len(amounts) >= 3
        and all(amount < SYNTHETIC_SINGLE_AMOUNT_LIMIT for amount in amounts)
        and sum(amounts) >= SYNTHETIC_AGGREGATE_LIMIT
    )
    if synthetic_structuring_pattern:
        return "AML_FLAG", "DEMO-AML-STRUCTURING-001"
    if _screen_name(case["sender_name"]):
        return "SCREENING_FLAG", "DEMO-SCREEN-NAME-001"
    return "PASS", "DEMO-PASS-000"


def build_demo() -> tuple[AuditLedger, list[DemoResult]]:
    ticks = itertools.count()
    ledger = AuditLedger(
        "synthetic-aml-ofac-demo", clock=lambda: float(next(ticks))
    )
    results = []
    for case in SYNTHETIC_CASES:
        outcome, rule_id = _evaluate(case)
        entry = ledger.append_entry(
            "SYNTHETIC_AML_OFAC_DEMO",
            "SyntheticDemo",
            case,
            {"outcome": outcome, "rule_id": rule_id},
            {
                "data_classification": "SYNTHETIC",
                "rule_id": rule_id,
            },
        )
        results.append(
            DemoResult(
                case_id=case["case_id"],
                outcome=outcome,
                rule_id=rule_id,
                ledger_entry=entry,
            )
        )
    return ledger, results


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger-path", type=Path)
    args = parser.parse_args(argv)

    print("SYNTHETIC DATA: invented names, watchlist, values, and demo thresholds.")
    print("No real sanctions list or real people are used.")
    ledger, results = build_demo()
    for result in results:
        print(f"CASE: {result.case_id}")
        print(f"OUTCOME: {result.outcome}")
        print(f"RULE_ID: {result.rule_id}")
        entry_json = json.dumps(
            result.ledger_entry.model_dump(mode="json"),
            sort_keys=True,
            separators=(",", ":"),
        )
        print(f"LEDGER_ENTRY: {entry_json}")
    if args.ledger_path is not None:
        serialized_ledger = [
            block.model_dump(mode="json") for block in ledger.blocks
        ]
        args.ledger_path.write_text(
            json.dumps(serialized_ledger, indent=2), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
