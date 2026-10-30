$ErrorActionPreference = "Stop"

$repositoryRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repositoryRoot

$pauseSeconds = 1
if ($env:DEMO_PAUSE_SECONDS) {
    $pauseSeconds = [double]$env:DEMO_PAUSE_SECONDS
}

$tempDirectory = [System.IO.Path]::GetTempPath()
$originalLedger = Join-Path $tempDirectory "guardrailai-synthetic-aml-ledger.json"
$tamperedLedger = Join-Path $tempDirectory "guardrailai-synthetic-aml-ledger-tampered.json"

function Show-Heading([string]$text) {
    Write-Host ""
    Write-Host "=== $text ===" -ForegroundColor Cyan
    Start-Sleep -Seconds $pauseSeconds
}

function Require-ExitCode([int]$expected, [string]$step) {
    if ($LASTEXITCODE -ne $expected) {
        throw "$step returned exit code $LASTEXITCODE; expected $expected."
    }
}

Show-Heading "1. Clear old demo output"
Remove-Item -LiteralPath $originalLedger, $tamperedLedger -Force -ErrorAction SilentlyContinue
Write-Host "SYNTHETIC DATA ONLY - demonstration only, not legal or compliance advice."
Write-Host "Old temporary ledger files cleared."

Show-Heading "2. Run the synthetic AML and name-screening demo"
& python demos\aml_ofac_demo.py --ledger-path $originalLedger
Require-ExitCode 0 "Synthetic demo"

Show-Heading "3. Verify original ledger"
& python -m guardrailai.cli $originalLedger
Require-ExitCode 0 "Original ledger verification"

Show-Heading "4. Copy the ledger, then tamper with entry 2"
Copy-Item -LiteralPath $originalLedger -Destination $tamperedLedger -Force
& python -c "import json, pathlib, sys; path = pathlib.Path(sys.argv[1]); ledger = json.loads(path.read_text(encoding='utf-8')); ledger[2]['output_hash'] = 'f' * 64; path.write_text(json.dumps(ledger, indent=2), encoding='utf-8')" $tamperedLedger
Require-ExitCode 0 "Tampered-copy creation"
Write-Host "Changed output_hash in entry 2 of the COPY only."

Show-Heading "5. Verify tampered copy (expected failure)"
$tamperOutput = @(& python -m guardrailai.cli $tamperedLedger 2>&1)
$tamperExitCode = $LASTEXITCODE
$tamperOutput | ForEach-Object { Write-Host $_ }
if ($tamperExitCode -ne 1 -or ($tamperOutput -join "`n") -notmatch "(?m)^BROKEN 2$") {
    throw "Tampered copy was not reported as BROKEN 2 with exit code 1."
}
Write-Host "Expected tamper detection confirmed."

Show-Heading "6. Original ledger remains valid"
& python -m guardrailai.cli $originalLedger
Require-ExitCode 0 "Final original-ledger verification"

Write-Host ""
Write-Host "Demo complete. The original ledger was never modified." -ForegroundColor Green
