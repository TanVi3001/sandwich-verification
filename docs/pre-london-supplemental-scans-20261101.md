# Pre-London supplemental scans — 2026-11-01

## Scope and method

These are exploratory, source-level scans over the pre-London Uniswap V2 interval `[10000835,12965000)`. All four used the reviewed token registry, excluded the frozen pilot pool list, sampled windows without overlap against all prior scan manifests, and ran with `--no-scope`. The structural scan rule nominates possible cases; it does not establish attack roles, common ownership, intent, or ground truth.

The scanner's width-greater-than-one sampler was optimized and checked for exact ordered-output parity with the committed implementation across 12 seed/width combinations. The implementation note is in [scanner sampling update](scanner-sampling-update-20261101.md).

## Run results

| Run | Windows | Blocks | V2 Swap logs | Candidates | RPC calls | Excluded prior manifests | Audit |
|---|---:|---:|---:|---:|---:|---:|---|
| `20261101T054029Z_2248e970` (seed `20261114`) | 15,000 x 10 | 150,000 | 1,701 | 0 | 16,901 | 117 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed20261114.json) |
| `20261101T055000Z_2248e970` (seed `20261115`) | 10,000 x 10 | 100,000 | 1,129 | 0 | 10,942 | 118 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed20261115.json) |
| `20261101T055631Z_2248e970` (seed `20261116`) | 2,500 x 10 | 25,000 | 283 | 0 | 2,921 | 119 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed20261116.json) |
| `20261101T060140Z_2248e970` (seed `20261117`) | 5,000 x 5 | 25,000 | 297 | 0 | 5,641 | 120 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed20261117.json) |

The first run reuses RNG seed `20261114` from an earlier scan, but its recorded exclusion set and window design differ. Its run ID, window list, raw data, manifest, and audit are separate; the earlier 150 x 25-block report remains intact.

All four independent audits passed every checksum, current-window disjointness, prior-manifest checksum, and cross-scan overlap check. They checked 69,500 / 84,500 / 94,500 / 97,000 prior windows across 117 / 118 / 119 / 120 manifests respectively, and found zero cross-scan overlaps. Raw log files matched their recorded checksums and counts.

Across the resulting scan union, the audit reports **2,720,000 of 2,964,165 pre-London block positions covered (91.8%)**, with **244,165 block positions across 68,255 gaps remaining**. The coverage is exploratory, not a prevalence estimate. An attempted 17,000-window allocation for seed `20261115` was rejected before any RPC call; based on the then-saved block intervals, at most 14,658 non-overlapping width-10 windows fit. The successful 10,000-window allocation is the only seed-20261115 scan included above.

## Disposition

None of the four runs emitted a candidate. Scope gating, original replay, and counterfactual replay therefore did not run. No case, label, or observation toward the preregistered 385-primary / 291-external holdout targets was added. Phase 4 remains **NO-GO**; two distinct blinded human reviews remain a required external gate.

The independent-source review also pinned the ZeroMEV public API interface but found its tested public endpoint returned HTTP 530 from this environment. No API rows were imported. See the [ZeroMEV source audit](external-candidate-source-audit-20261101.md).

## Run artifacts

- [Seed 20261114 run manifest](../data/manifests/rpc-candidate-run-20261101T054029Z_2248e970.json), [candidate pool](../data/manifests/rpc-candidate-pool-20261101T054029Z_2248e970.jsonl), and [strata](../data/manifests/rpc-candidate-strata-20261101T054029Z_2248e970.csv).
- [Seed 20261115 run manifest](../data/manifests/rpc-candidate-run-20261101T055000Z_2248e970.json), [candidate pool](../data/manifests/rpc-candidate-pool-20261101T055000Z_2248e970.jsonl), and [strata](../data/manifests/rpc-candidate-strata-20261101T055000Z_2248e970.csv).
- [Seed 20261116 run manifest](../data/manifests/rpc-candidate-run-20261101T055631Z_2248e970.json), [candidate pool](../data/manifests/rpc-candidate-pool-20261101T055631Z_2248e970.jsonl), and [strata](../data/manifests/rpc-candidate-strata-20261101T055631Z_2248e970.csv).
- [Seed 20261117 run manifest](../data/manifests/rpc-candidate-run-20261101T060140Z_2248e970.json), [candidate pool](../data/manifests/rpc-candidate-pool-20261101T060140Z_2248e970.jsonl), and [strata](../data/manifests/rpc-candidate-strata-20261101T060140Z_2248e970.csv).
- Raw scans are stored locally under `data/raw/` and packaged with their prior exclusion manifests in the [evidence bundle](../data/manifests/rpc-candidate-prelondon-supplemental-scans-20261101.tar.gz); the [bundle index](../data/manifests/rpc-candidate-prelondon-supplemental-scans-20261101-index.json) records checksums and restore information.
