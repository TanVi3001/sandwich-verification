# Seed 20261057 screening report

Seed `20261057` sampled 40 disjoint 500-block windows (20,000 blocks) and found one scope-verified adjacent DAI/WETH candidate, `RPC14336626_bb130565`. The 40 raw window checksums/counts and all 36 prior scan-manifest checksums passed. The scan audit verified no internal or cross-scan window overlap across 3,191 previous windows.

The frame audit found no block, pool, signer, or transaction overlap with the mapped pilot. A cross-seed component audit then compared the candidate with seed-55 case `RPC15413917_cfac8b23`. Both use pool `0xa478c2975ab1ea89e8196811f51a7b7ade33eb11`, so they form a connected component of size two. The new candidate has conditional within-component inclusion probability 1/2 and is not an independent replay unit; its full block was not collected and no original replay or counterfactual was run. The pool is added to the immutable v5 exclusion manifest for subsequent scans.

The seed-57 candidate is a scope-screening result only. It does not add an independent case, human label, or confirmatory sample unit.

## Artifacts

- [Scanner manifest](../data/manifests/rpc-candidate-run-20261029T151500Z_761c4c22.json)
- [Window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed57.json)
- [Pilot leakage frame](../data/manifests/rpc-holdout-seed-20261057-v1.json)
- [Cross-seed pool-component audit](../data/manifests/RPC14336626_bb130565.cross-arm-overlap-audit.json)
- [Updated pool exclusions for future scans](../data/manifests/rpc-pilot-primary-external-pool-exclusions-20261029-v5.json)
