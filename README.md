# GuardrailAI

[![Tests](https://github.com/asadullah48/guardrailai/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/asadullah48/guardrailai/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-green.svg)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-teal.svg)](guardrailai/server.py)

**Problem:** Agents need checks that give the same answer every time and leave proof of each decision.

GuardrailAI is a deterministic workflow layer with explicit rule checks, fallback routing and a tamper-evident SHA-256 audit ledger. The current rules and demos are bounded examples, not production compliance coverage.

**Verified locally:** 53 tests passed on 30 Oct 2026.

## Demo video

> **TODO:** Add the demo video after it is recorded.

## Run the synthetic AML and name-screening demo

This one Windows command writes the demo's ledger to the temporary directory and then runs the source-checkout form of `verify-ledger` on that file:

```powershell
cmd.exe /d /c "python demos\aml_ofac_demo.py --ledger-path %TEMP%\guardrailai-synthetic-aml-ledger.json && python -m guardrailai.cli %TEMP%\guardrailai-synthetic-aml-ledger.json"
```

**Synthetic data, demonstration only, not legal or compliance advice.** The names, two-name watchlist, transaction values and demo thresholds are invented. No real sanctions list or real people are used.

Real output captured on 30 Oct 2026:

```text
SYNTHETIC DATA: invented names, watchlist, values, and demo thresholds.
No real sanctions list or real people are used.
CASE: clean_transaction
OUTCOME: PASS
RULE_ID: DEMO-PASS-000
LEDGER_ENTRY: {"agent_name":"SyntheticDemo","block_index":1,"current_block_hash":"bb682de26d44f9e52b7895a504672ae9cc686e8c021792b6598a7021aea8288b","input_hash":"ac87f7394560c0c62a96f1096c5d3dc22bfa40724f78cba0407fdc7f362fcffe","metadata":{"data_classification":"SYNTHETIC","rule_id":"DEMO-PASS-000"},"output_hash":"d9a15ada8502a0db498a1ad8d4ed755dfc3df347f326593926c682a73064f88c","previous_block_hash":"dc281a434ef44a114105280dfa323836dfc0434f25d018d4c1259e78f9043d09","step_name":"SYNTHETIC_AML_OFAC_DEMO","timestamp":1.0,"workflow_id":"synthetic-aml-ofac-demo"}
CASE: structuring_pattern
OUTCOME: AML_FLAG
RULE_ID: DEMO-AML-STRUCTURING-001
LEDGER_ENTRY: {"agent_name":"SyntheticDemo","block_index":2,"current_block_hash":"d4c4b86437b55a384571b4022c3eb87f129daef60dbcd8f60baa869404073c91","input_hash":"bb25cd96cce71d5f8bdb58f79fda1a5354f6e2f54472ce2b39af476880e66bf7","metadata":{"data_classification":"SYNTHETIC","rule_id":"DEMO-AML-STRUCTURING-001"},"output_hash":"277d9ee6b216c3c3824e1d9b4ce73ea0c24a59b0aa25581953d2081525d1e529","previous_block_hash":"bb682de26d44f9e52b7895a504672ae9cc686e8c021792b6598a7021aea8288b","step_name":"SYNTHETIC_AML_OFAC_DEMO","timestamp":2.0,"workflow_id":"synthetic-aml-ofac-demo"}
CASE: near_name_match
OUTCOME: SCREENING_FLAG
RULE_ID: DEMO-SCREEN-NAME-001
LEDGER_ENTRY: {"agent_name":"SyntheticDemo","block_index":3,"current_block_hash":"d1aa443d1dd88f0c78a15b24de61266c90f05d810a68ce93eb0b83df087ccbea","input_hash":"942c68d7744749db1310bc94b9c7bf67f261b4fd85aa81d35fabbe3d0a382470","metadata":{"data_classification":"SYNTHETIC","rule_id":"DEMO-SCREEN-NAME-001"},"output_hash":"ddb34a17a90220776dce6c304e809417642769003994c9c1fcf430b699947db3","previous_block_hash":"d4c4b86437b55a384571b4022c3eb87f129daef60dbcd8f60baa869404073c91","step_name":"SYNTHETIC_AML_OFAC_DEMO","timestamp":3.0,"workflow_id":"synthetic-aml-ofac-demo"}
OK
```

## How the demo works

```mermaid
flowchart LR
    Input["SYNTHETIC_CASES<br/>demos.aml_ofac_demo"] --> Rules["_evaluate(case)<br/>synthetic amount pattern + _screen_name(name)"]
    Rules --> Decision["DemoResult<br/>PASS / AML_FLAG / SCREENING_FLAG"]
    Decision --> Append["AuditLedger.append_entry()"]
    Append --> Ledger["AuditLedger._hash_block()<br/>SHA-256 hash-chained ledger"]
```

The diagram names the functions used by [the demo](demos/aml_ofac_demo.py) and [the ledger](guardrailai/core/audit_ledger.py).

## Engineering highlights

- **Explicit control flow:** `ComplianceAgent`, `ProcessAgent`, and `AuditAgent` have separate responsibilities. Both `BLOCKING` and `CRITICAL` violations route to fallback; warnings remain visible in the response.
- **Reproducible processing:** financial references use a canonical payload digest; escalation references use a workflow ID digest. Regression tests compare separate Python processes with different hash seeds and reordered payload keys.
- **Field-complete audit hashing:** every stored block field except its own digest participates in SHA-256, including genesis contents, timestamps and metadata. Verification also checks workflow identity, sequence and previous links; caller-owned metadata is deep-copied on append.
- **Executable failure paths:** tests cover field mutation, an empty ledger, pre-flight blocking, injected post-flight blocking, fallback responses and API access.

## Workflow

```mermaid
flowchart LR
    Request --> Pre[Pre-flight checks]
    Pre -->|Pass or warning| Process[Deterministic processor]
    Process --> Post[Post-flight checks]
    Pre -->|Blocking or critical| Fallback[Fallback response]
    Post -->|Blocking or critical| Fallback
    Post -->|Pass or warning| Result[Result]
    Fallback --> Audit[Hash-chained audit seal]
    Result --> Audit
```

The processor contains local domain demonstrations. The orchestration boundary is the extension point for an application-owned processor. No model API key is needed to run the current pipeline.

## Implemented policy examples

| Domain | Pre-flight | Post-flight |
|---|---|---|
| Financial | Configured destination denylist; amount threshold | Debt-ratio warning |
| Healthcare | Dashed SSN pattern detection | Configured medication/dosage rule |
| Legal | Liability and indemnity phrase checks | Disclaimer flag warning |

See [rule implementations](guardrailai/guardrails/) and [workflow routing](guardrailai/orchestration/workflow.py).

## Run locally

```powershell
git clone https://github.com/asadullah48/guardrailai.git
cd guardrailai
python -m pip install -e ".[dev]"
python -m pytest tests -v
uvicorn guardrailai.server:app --host 127.0.0.1 --port 8003 --reload
```

Open the [Studio](http://127.0.0.1:8003/) or [OpenAPI docs](http://127.0.0.1:8003/docs).

```python
from guardrailai.core.models import WorkflowExecutionRequest
from guardrailai.orchestration.workflow import DeterministicWorkflowEngine

engine = DeterministicWorkflowEngine()
response = engine.execute_workflow(WorkflowExecutionRequest(
    workflow_id="demo-wire",
    payload={"amount_usd": 4500, "destination_country": "US"},
))
print(response.final_status.value)
print(engine.active_ledgers["demo-wire"].verify_integrity())
```

## Determinism check

The check runs the same synthetic input set in two fresh processes with an injected fixed clock, then hashes canonical JSON (sorted keys, no whitespace). VERIFIED on 28 Oct 2026 at commit `b353237`:

```text
> python scripts/determinism_check.py
RUN 1 SHA-256: 4da4fc7a13122a98e804faa2ea05273b433970ea758bea2a754fdf299ae1d545
RUN 2 SHA-256: 4da4fc7a13122a98e804faa2ea05273b433970ea758bea2a754fdf299ae1d545
MATCH
```

## Verify a saved ledger

Installation registers the `verify-ledger <path>` command. The file must contain a JSON array of audit-block objects in chain order. The command recomputes each block digest and previous-hash link, prints `OK` for a valid chain, or prints `BROKEN <index>` for the first invalid position and exits with status 1.

This output was captured on 29 Oct 2026 from the repository's clearly labelled synthetic fixture:

```text
> python -m guardrailai.cli examples\synthetic-ledger.json
OK
```

After `python -m pip install -e .`, the equivalent installed command is:

```powershell
verify-ledger examples\synthetic-ledger.json
```

Deleting the final block cannot be detected from the chain alone; detecting tail truncation requires an external trusted checkpoint.

## Validation

Run `python -m pytest` to execute the full test suite.

## Author

[Asadullah Shafique](https://asadullahshafique-devunity.vercel.app/) · [GitHub](https://github.com/asadullah48)

## Limits

GuardrailAI is a reference implementation on synthetic data. It is not production compliance software.

### What it does not do yet

- AML/OFAC coverage: `FIN-AML-002` checks whether `amount_usd` is at least 10,000; `FIN-OFAC-001` compares the uppercased destination with four hard-coded country/region strings. There are no customer identity, beneficial-owner, PEP or adverse-media checks, and no CTR/SAR filing integration.
- HIPAA coverage: `HEALTH-HIPAA-001` detects only a dashed SSN pattern in `clinical_notes`. It does not detect names, addresses, dates of birth or undashed SSNs, and does not implement full de-identification.
- Demo coverage: `DEMO-AML-STRUCTURING-001` flags a supplied list of at least three amounts, each below 1,000, with a total of at least 2,700; `DEMO-SCREEN-NAME-001` flags name similarity; `DEMO-PASS-000` marks the remaining cases. These checks run in the separate demo, not the API workflow. There is no stored transaction history or time-window aggregation.
- Data: the demo watchlist contains two invented names. There is no real sanctions list, list download or list-update mechanism.
- Security: API routes have no authentication, access control or tenant isolation. CORS allows all origins, methods and headers. Audit seals are unsigned hashes; there is no signing-key storage, rotation or key-management integration.
- PII handling: ledger inputs and outputs are hashed, but metadata is stored as supplied. There is no encryption or PII-retention policy in the application. The `REDACTION` fallback rejects the request without redacting it; the general processor can echo the payload in the response.
- Status: the repository provides no regulatory certification or evidence of production use. Its examples are not legal or compliance advice.

### Known failure modes

- Name matching uses only `casefold()` and `difflib.SequenceMatcher` with a similarity cutoff of 0.88. Spelling variants below that cutoff are missed. There is no Arabic/Urdu transliteration, alias lookup, token reordering or whitespace normalization; alternate names can be missed, and similar unrelated names can be flagged.
- Storage: API ledgers live in an in-memory dictionary, disappear on restart and are replaced when the same workflow ID runs again. The demo writes a JSON file only with `--ledger-path`; writing that path replaces its contents.
- Concurrency and scale: there are no locks around ledger appends or demo file writes, so multiple writers to one ledger/file are not safe. API workers have separate in-memory ledgers. There is no shared storage, queue, rate limit or ledger eviction; stored workflows can keep growing in memory, and verification scans every block.
- Ledger integrity: the chain detects field edits, internal deletions and reordering when hashes are not recomputed. The latest (head) hash is returned in an unsigned seal but is not saved or anchored in a trusted store outside the ledger. Deleting the final block is not detected. Someone who rewrites the whole file and recomputes every hash and link would pass `verify-ledger`. Tamper-evident, not tamper-proof.
- Determinism: identical results need a fixed clock AND identical inputs, including the workflow ID, domain, task intent, fallback policy and payload. The default clock uses wall time, so timestamps and audit seals can differ between runs.
- Validation and fallback: non-numeric fields passed to `float()` can raise unhandled conversion errors. `HUMAN_ESCALATION` returns a reference and pending flag but creates no external ticket or approval task.

### What I would build next (proposed, not built)

- Add versioned official sanctions data, list updates, alias and transliteration handling, and labelled tests for missed and incorrect matches.
- Add customer and beneficial-owner checks, stored transaction history, time-window rules and reporting integrations; expand PII detection and implement redaction.
- Add durable storage with safe concurrent writes, workflow idempotency and trusted external head-hash checkpoints.
- Add authentication, access control, tenant isolation, restricted CORS, encryption, key management and PII-retention rules.
- Add domain-specific input validation, explicit error responses, real approval tasks, retention limits and measured concurrency/load tests.
