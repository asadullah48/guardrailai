# GuardrailAI 60-90 Second Demo Script

Keep `SYNTHETIC DATA ONLY` visible in the terminal. Use a large terminal font and run one script before recording:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\demo.ps1
```

or:

```bash
bash scripts/demo.sh
```

| Time | Shot | Say |
|---|---|---|
| 0-8 sec | Show the repository name and the `SYNTHETIC DATA ONLY` heading. | "This demo uses invented names, an invented watchlist, and synthetic transaction values." |
| 8-24 sec | Run the demo and let the three case results appear. | "The fixed examples show a pass, a synthetic structuring flag, and a synthetic name-match flag." |
| 24-34 sec | Pause on the printed rule IDs and ledger entries. | "Each decision writes one entry into the SHA-256 hash-chained ledger." |
| 34-43 sec | Show `Verify original ledger` and `OK`. | "The verifier recomputes the original chain and prints OK." |
| 43-55 sec | Show the copy-and-tamper heading. | "The script copies the ledger and changes entry two in the copy only." |
| 55-66 sec | Show `BROKEN 2`. | "The verifier reports the index of the first broken entry." |
| 66-76 sec | Show the final original-ledger check and `OK`. | "The original ledger still passes because it was never modified." |
| 76-84 sec | Hold on the final terminal output. | "This is synthetic demonstration data, not legal or compliance advice." |
