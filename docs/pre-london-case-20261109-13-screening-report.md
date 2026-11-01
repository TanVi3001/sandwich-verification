# Pre-London candidate screening: seeds 20261109-20261113

## Result

Five post-hoc exploratory scans sampled **450,000 additional block positions** from the pre-London interval `[10,000,835, 12,965,000)`. They collected **5,318 Uniswap V2 Swap logs** using **22,909 public read-only JSON-RPC calls** and emitted **zero structural candidates**. All five independent window audits passed; each found zero overlap with every earlier scan window it checked. Scope was disabled, so no case advanced to scope, replay, proof, or economics.

| Seed | Windows x blocks | Sampled blocks | Swap logs | Candidates | RPC calls | Prior windows audited | Audit |
|---|---:|---:|---:|---:|---:|---:|---|
| 20261109 | 2,000 x 50 | 100,000 | 1,175 | 0 | 3,403 | 55,500 | Pass; overlap 0 |
| 20261110 | 1,900 x 50 | 95,000 | 1,091 | 0 | 3,202 | 57,500 | Pass; overlap 0 |
| 20261111 | 100 x 50 | 5,000 | 56 | 0 | 501 | 59,400 | Pass; overlap 0 |
| 20261112 | 5,000 x 25 | 125,000 | 1,493 | 0 | 7,801 | 59,500 | Pass; overlap 0 |
| 20261113 | 5,000 x 25 | 125,000 | 1,503 | 0 | 8,002 | 64,500 | Pass; overlap 0 |
| **Total** |  | **450,000** | **5,318** | **0** | **22,909** |  |  |

The first three runs kept 50-block windows. The remaining non-overlapping 50-block capacity had fallen to 17 windows, so seeds 20261112-20261113 used 25-block windows as a separately recorded exploratory tranche. Candidate generation groups swap events by block and pair; a candidate is evaluated within one complete block, so no cross-block candidate is assembled at a window boundary. Window sizes and scans remain explicit in each manifest and are not pooled as a confirmatory sample.

## Cumulative coverage and limits

The audited union now covers **2,420,000 of 2,964,165** pre-London block positions; **544,165** remain unscanned. The union contains 69,500 recorded windows. This coverage is not a prevalence estimate: the registry is limited to reviewed tokens/pairs, and the structural outer-bracket rule is only candidate generation. All five runs are post-hoc; they add no holdout case, independent label, replay result, comparator observation, or evidence of attack intent, ownership, victim loss, or attacker profit.

The frozen targets remain 385 primary cases, 291 external-source cases, and 169 effective comparator cases. No independent human annotations have been returned from two reviewers. Phase 3 novelty and Phase 4 remain **NO-GO**.

## Reproduction and audit

The [machine-readable summary](../data/manifests/rpc-prelondon-seeds20261109-13-summary.json), [final audit](../data/manifests/rpc-prelondon-seeds20261109-13-final-audit.json), and [bundle index](../data/manifests/rpc-candidate-prelondon-seeds20261109-13-evidence-bundle-index.json) record per-run hashes and totals. The [evidence bundle](../data/manifests/rpc-candidate-prelondon-seeds20261109-13-evidence-bundle.tar.gz) contains all five raw checkpoints, scan and audit outputs, the 116 prior scan manifests needed for independence checks, the scanner snapshots, reviewed token registry, and pool exclusion manifest. Bundle SHA-256: `1af6c0f5f7538519980c6c868892528cd95b0bd2eceeb6a5ec6cb6ce6e5ce035`.

Restore from the repository root with:

```powershell
tar -xzf data/manifests/rpc-candidate-prelondon-seeds20261109-13-evidence-bundle.tar.gz -C .
```

Rerun each audit with `uv run python scripts/audit_rpc_candidate_windows.py --run-manifest <manifest> --output <audit.json>`; the committed final audit additionally verifies the bundle member checksums and cumulative coverage.
