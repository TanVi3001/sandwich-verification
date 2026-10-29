# Seed 20261056 screening report

## Scan

Seed `20261056` sampled 40 disjoint 500-block windows (20,000 blocks) in `[13,171,667, 15,500,000)`. The corrected registry and v4 pool-exclusion manifest were used. The run collected 1,407 Swap logs; 13 blocks contained at least three swaps for one pair, but the full candidate rule emitted zero candidate rows. Therefore there was no case to scope-gate or replay.

## Reproducibility audit

The audit checked all 40 raw window checksums and log counts, all 35 prior scan-manifest checksums covering 3,151 windows, and internal plus cross-scan window overlap. The current windows were internally disjoint and had zero overlap with prior windows. Candidate pool, strata, empty scope-results file, and pool-exclusion manifest checksums all match. All recorded checks passed.

This adds reproducible search coverage only. It adds no case, scope, replay, economics, comparator, or human-label unit. Because this scan continues the feasibility search after prior outcomes were inspected, it is not confirmatory and cannot support prevalence or detector-recall estimates.

## Artifacts

- [Scanner manifest](../data/manifests/rpc-candidate-run-20261029T151236Z_761c4c22.json)
- [Window and checksum audit](../data/manifests/rpc-candidate-window-overlap-audit-seed56.json)
- [Raw-window manifest](../data/raw/20261029T151203Z_public_rpc_v2_761c4c22/manifest.json)
