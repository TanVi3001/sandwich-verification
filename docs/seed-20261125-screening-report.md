# Seed 20261125: remaining-block single-block scan

Seed `20261125` sampled 5,000 individual blocks from the remaining unscanned portion of the post-London, pre-Merge interval `[12,965,000, 15,537,394)`. It used the pinned source-reviewed token registry, pool-exclusion manifest v7, and 99 prior candidate-run manifests. The run completed all windows, collected 21 canonical Uniswap V2 `Swap` logs, emitted zero structural candidates, and made 5,413 RPC calls.

The independent audit passed every raw/checksum, source/registry, pool-exclusion, and window check. It verified 17,989 prior in-range windows and found zero overlap. Since the candidate pool is empty, there was no case to component-gate, scope-gate, bundle, replay, or compare counterfactually.

An initial request for 2,500 five-block windows could not fit in the remaining gaps: 19,319 unscanned blocks were split across 8,645 gaps, allowing at most 480 disjoint five-block windows. That preflight failed before RPC and produced no data. The retry used one-block windows, which match the candidate rule's unit of analysis. The one-block allocator now samples offsets uniformly without replacement from all remaining blocks, avoiding repeated interval reconstruction while preserving the random-subset distribution.

Across successful seeds `111–120` and `122–125`, sampled coverage is now 57,750 blocks and 417 Swap logs, with no sampled-window overlap. Seeds `121` and the initial five-block seed125 attempt stopped before RPC and contribute no observations. These exploratory block samples do not estimate sandwich prevalence and do not count as completed holdout cases or labels.

The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two independent human reviewers and their blind annotations are unavailable, so Phase 4 remains **NO-GO**. No sandwich, ownership, intent, victim-loss, or attacker-profit conclusion follows from this scan.

## Reproducibility artifacts

- [Run manifest](../data/manifests/rpc-candidate-run-20261030T012718Z_0604dc91.json)
- [Empty candidate pool](../data/manifests/rpc-candidate-pool-20261030T012718Z_0604dc91.jsonl)
- [Candidate strata](../data/manifests/rpc-candidate-strata-20261030T012718Z_0604dc91.csv)
- [Window/checksum/overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed125.json)
- [Pre-RPC allocation attempt](../data/manifests/rpc-candidate-scan-attempt-seed125-window5.json)
- Raw sampled blocks and completed checkpoint: `data/raw/20261030T003401Z_public_rpc_v2_0604dc91/`
- [Scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261030T012718Z_0604dc91.py)
- Pool exclusions: [manifest v7](../data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json)
