# Seed 20261124: component-safe public RPC screening

Seed `20261124` sampled 2,500 disjoint five-block windows (12,500 blocks) across the post-London, pre-Merge interval `[12,965,000, 15,537,394)`. It used the pinned source-reviewed token registry and pool exclusion manifest v7, with public Ethereum execution-layer RPC endpoints. The scan completed all windows, collected 33 canonical Uniswap V2 `Swap` logs, emitted zero structural candidates, and made 2,980 RPC calls.

The independent artifact audit passed every checksum, source/registry, raw-count, and window check. It verified 15,489 prior in-range windows and found zero cross-scan overlaps. As the candidate pool is empty, there was no case to component-gate, scope-gate, bundle, replay, or compare counterfactually.

Across successful seeds `111–120`, `122–124`, sampled coverage is now 52,750 blocks and 396 Swap logs, with no sampled-window overlap. Seed `121` stopped before making RPC calls and contributes no observations. This random structural scan is exploratory; it does not estimate sandwich prevalence and adds no holdout case, human label, or confirmatory evidence.

The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two independent human reviewers and their blind annotations are unavailable, so Phase 4 remains **NO-GO**. No sandwich, ownership, intent, victim-loss, or attacker-profit conclusion follows from this scan.

## Reproducibility artifacts

- [Run manifest](../data/manifests/rpc-candidate-run-20261030T002729Z_5cefbd71.json)
- [Empty candidate pool](../data/manifests/rpc-candidate-pool-20261030T002729Z_5cefbd71.jsonl)
- [Candidate strata](../data/manifests/rpc-candidate-strata-20261030T002729Z_5cefbd71.csv)
- [Window/checksum/overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed124.json)
- Raw five-block windows and completed checkpoint: `data/raw/20261030T000242Z_public_rpc_v2_5cefbd71/`
- Pool exclusions: [manifest v7](../data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json)
