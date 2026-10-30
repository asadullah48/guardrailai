#!/usr/bin/env bash
set -euo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repository_root"

pause_seconds="${DEMO_PAUSE_SECONDS:-1}"
temp_directory="${TMPDIR:-/tmp}"
original_ledger="$temp_directory/guardrailai-synthetic-aml-ledger.json"
tampered_ledger="$temp_directory/guardrailai-synthetic-aml-ledger-tampered.json"

show_heading() {
    printf '\n=== %s ===\n' "$1"
    sleep "$pause_seconds"
}

show_heading "1. Clear old demo output"
rm -f -- "$original_ledger" "$tampered_ledger"
printf '%s\n' "SYNTHETIC DATA ONLY - demonstration only, not legal or compliance advice."
printf '%s\n' "Old temporary ledger files cleared."

show_heading "2. Run the synthetic AML and name-screening demo"
python demos/aml_ofac_demo.py --ledger-path "$original_ledger"

show_heading "3. Verify original ledger"
python -m guardrailai.cli "$original_ledger"

show_heading "4. Copy the ledger, then tamper with entry 2"
cp -- "$original_ledger" "$tampered_ledger"
python -c "import json, pathlib, sys; path = pathlib.Path(sys.argv[1]); ledger = json.loads(path.read_text(encoding='utf-8')); ledger[2]['output_hash'] = 'f' * 64; path.write_text(json.dumps(ledger, indent=2), encoding='utf-8')" "$tampered_ledger"
printf '%s\n' "Changed output_hash in entry 2 of the COPY only."

show_heading "5. Verify tampered copy (expected failure)"
set +e
tamper_output="$(python -m guardrailai.cli "$tampered_ledger" 2>&1)"
tamper_exit_code=$?
set -e
printf '%s\n' "$tamper_output"
if [[ $tamper_exit_code -ne 1 || "$tamper_output" != "BROKEN 2" ]]; then
    printf '%s\n' "Tampered copy was not reported as BROKEN 2 with exit code 1." >&2
    exit 1
fi
printf '%s\n' "Expected tamper detection confirmed."

show_heading "6. Original ledger remains valid"
python -m guardrailai.cli "$original_ledger"

printf '\n%s\n' "Demo complete. The original ledger was never modified."
