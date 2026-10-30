# Seed 20261126: final unscanned block complement

Before this run, the 100 audited candidate-scan manifests left 14,319 unscanned block positions in the target pre-Merge interval `[12,965,000, 15,537,393]`. The positions were split across 8,455 gaps, with a largest gap of seven blocks. Seed `20261126` sampled every remaining position as an individual block, using the pinned source-reviewed token registry, pool-exclusion manifest v7, and JSON-RPC batches of 20 requests.

All 14,319 windows completed. The run collected 49 canonical Uniswap V2 `Swap` logs, emitted zero structural candidates, and recorded 16,480 RPC request entries. The independent audit passed all checks, verified 22,989 prior in-range windows, and found zero overlap. The candidate pool is empty, so no case entered component filtering, scope gate, bundle collection, replay, or counterfactual comparison.

The audited union of prior and current sampled windows covers all 2,572,394 block numbers in the interval, with zero residual unscanned blocks. This is a coverage accounting result across historical scan manifests; those manifests span different scanner and token-registry snapshots, so it is not a single frozen-registry census of every token at every block. The current run specifically closes the previously unscanned block complement under the current source-reviewed registry and pool exclusions.

Across successful seeds `111–120` and `122–126`, the incremental scans cover 72,069 blocks and 466 Swap logs. These exploratory scans add no independent holdout case or human label. The registered 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two independent human reviewers and their blind annotations are unavailable, so Phase 4 remains **NO-GO**. No sandwich, ownership, intent, victim-loss, or attacker-profit conclusion follows.

## Reproducibility artifacts

- [Run manifest](../data/manifests/rpc-candidate-run-20261030T014410Z_5c127e58.json)
- [Empty candidate pool](../data/manifests/rpc-candidate-pool-20261030T014410Z_5c127e58.jsonl)
- [Candidate strata](../data/manifests/rpc-candidate-strata-20261030T014410Z_5c127e58.csv)
- [Window/checksum/overlap and coverage-union audit](../data/manifests/rpc-candidate-window-overlap-audit-seed126.json)
- Raw single-block logs and completed checkpoint: `data/raw/20261030T013258Z_public_rpc_v2_5c127e58/`
- [Scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261030T014410Z_5c127e58.py)
- Pool exclusions: [manifest v7](../data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json)
