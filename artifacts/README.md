# Run artifacts

`runs/` contains immutable execution evidence in new timestamped directories:
byte-exact `case.json`, `report.json`, and `manifest.json`. The manifest records
input/report checksums, effective configuration, source hashes, Git state,
Python version and elapsed-time scope. Local historical runs were preserved
during the repository migration; their recorded paths/versions remain historical.

`reports/` is for generated aggregate reports. Both run and aggregate payloads
are ignored by Git to keep the repository small. Small checked validation
summaries are versioned under `docs/`.

Commands:

```powershell
uv run sandwich-verification summarize artifacts/runs/<run-a> artifacts/runs/<run-b>
uv run sandwich-verification compare artifacts/runs/<reference> artifacts/runs/<candidate>
```

Comparison verifies input/report hashes and requires the same input bytes,
case ID, backend kind, and intervention. Equality is engineering agreement,
not proof of a correct detector, causal ground truth or a sound algorithm.
