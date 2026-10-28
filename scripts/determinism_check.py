"""Check guardrail pipeline output determinism across fresh processes."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT))

from guardrailai.core.models import WorkflowDomain, WorkflowExecutionRequest
from guardrailai.orchestration.workflow import DeterministicWorkflowEngine


FIXED_TIMESTAMP = 0.0
INPUTS = (
    WorkflowExecutionRequest(
        workflow_id="determinism-financial-synthetic",
        domain=WorkflowDomain.FINANCIAL,
        task_intent="SYNTHETIC_PAYMENT_ROUTING",
        payload={
            "amount_usd": 4500,
            "data_classification": "SYNTHETIC",
            "destination_country": "US",
        },
    ),
    WorkflowExecutionRequest(
        workflow_id="determinism-legal-synthetic",
        domain=WorkflowDomain.LEGAL,
        task_intent="SYNTHETIC_CONTRACT_REVIEW",
        payload={
            "contract_text": "Synthetic clause: unlimited liability.",
            "data_classification": "SYNTHETIC",
        },
    ),
)


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def run_pipeline() -> list[dict]:
    engine = DeterministicWorkflowEngine(clock=lambda: FIXED_TIMESTAMP)
    return [engine.execute_workflow(request).model_dump(mode="json") for request in INPUTS]


def run_fresh_process() -> object:
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--worker"],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(completed.stdout)


def sha256(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def main() -> int:
    first_hash = sha256(run_fresh_process())
    second_hash = sha256(run_fresh_process())
    matches = first_hash == second_hash

    print(f"RUN 1 SHA-256: {first_hash}")
    print(f"RUN 2 SHA-256: {second_hash}")
    print("MATCH" if matches else "MISMATCH")
    return 0 if matches else 1


if __name__ == "__main__":
    if "--worker" in sys.argv:
        print(canonical_json(run_pipeline()))
        raise SystemExit(0)
    raise SystemExit(main())
