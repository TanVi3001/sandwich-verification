# Seed 20261048 candidate screening

Date: 2026-10-29. Status: feasibility frame only; not a confirmatory sample.

## Discovery and scope

Seed `20261048` scanned 100 non-overlapping 1,000-block windows in `[12,965,000, 15,537,394)`, using 100-block `eth_getLogs` chunks and public read-only Ethereum JSON-RPC. It used 2,279 RPC calls and found five candidates: two `background_same_pool_swap` and three `disagreement_revert_ambiguous`. All five passed the frozen source/runtime scope gate. The run manifest records the exact windows, host, chunk sizes, input hashes, and scope results: [`rpc-candidate-run-20261029T124731Z_b4d493b1.json`](../data/manifests/rpc-candidate-run-20261029T124731Z_b4d493b1.json).

A preceding seed `20261047` was intentionally stopped at its checkpoint after 12 of 100 planned windows because its 10-block log chunk setting was much slower. The 12 completed windows produced zero candidates. Its full 100-window plan is retained as an excluded range for later scans; the checkpoint and partial-screen manifest are [`checkpoint.json`](../data/raw/20261029T121906Z_public_rpc_v2_b4d493b1/checkpoint.json) and [`rpc-scan-partial-seed-20261047-v1.json`](../data/manifests/rpc-scan-partial-seed-20261047-v1.json).

## Leakage and component audit

The combined frame joins candidates from seeds `20261043` through `20261048` (14 rows). It found no pilot overlap on block, pool, signer, or transaction hash and no overlap among the scanned block windows. Those 14 rows form five connected components of sizes `8, 2, 2, 1, 1`; one representative per component is selected and all five representatives are scope-verified. The machine-readable summary, selection, and row audit are [`summary`](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2.json), [`selection`](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2.jsonl), and [`candidate audit`](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2-audit.jsonl).

Seed `20261048` adds no new independent component relative to seeds `20261043`–`20261046`. Its candidate `RPC13065141_6558fa76` is connected to already-replayed case `RPC13056927_bd6e3a7c` through the same pool component, so the two cannot count as independent cases. The other seed-48 candidates join existing components and were not selected as additional representatives.

## Filter correction

The seed-48 scanner used `rpc-pilot-and-prior-pool-exclusions-20261029-v1.json`. A builder typo read `pool` from strata CSV files whose column is `pair`, so that filter contained the ten pilot pools but did not add prior scanner pools. This is recorded in [`v1 correction`](../data/manifests/rpc-pilot-and-prior-pool-exclusions-20261029-v1-correction.json). The post-scan combined frame performed the required cross-seed component audit. Future scans use [`v2 pool exclusions`](../data/manifests/rpc-pilot-and-prior-pool-exclusions-20261029-v2.json), which has 18 unique pools. The v1 correction does not change the scanner's in-memory filter or its checksummed manifest.

All these candidates were discovered and examined during feasibility work. They do not count toward the 385 primary / 291 external labeled targets; double-blind human labels remain unavailable.