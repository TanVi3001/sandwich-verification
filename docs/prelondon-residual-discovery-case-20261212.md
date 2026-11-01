# Pre-London residual discovery case ? RPC11551933_03b07b34

## Sampling and leakage gates

The frozen seed-20261212 discovery scan sampled 10,000 individual block positions without replacement from the 124,165 positions not covered by the prior recorded window union. It used no exploratory pool-exclusion filter and ran with `--no-scope`. The scan emitted 1,442 raw nominations: 20 adjacent, 1,249 with background same-pool swaps, and 173 ambiguous/revert cases.

Canonical role identity lookup matched 1,441/1,442 rows. The direct-overlap audit compared the frame against 82 archived selection files and recorded 3,398 overlap records. All rows formed three connected components of sizes 1,429, 9, and 4. Two components were tainted and excluded; one component of size 9 remained eligible. Seeded selection chose this case with conditional within-component inclusion probability 1/9. Only after leakage clearance did the scope gate run.

## Scope and original replay

`RPC11551933_03b07b34` passed the scope gate as a canonical Uniswap V2 Router02 one-hop exact-input candidate over DAI/CASH. Parent-root factory/pair, pair runtime, token runtime/source, and proof checks passed. The full resolved block prefix contained 141 transactions. Original replay matched all 141 transaction/receipt observations, including status, gas, ordered logs, and victim output decoded from the matched receipt; transaction-trie-root and parent state-root checks passed.

The verdict remains `INCONCLUSIVE`. The replay report explicitly leaves consensus validation, end-of-block state root, balances/economics, ownership, intent, and sandwich classification unchecked.

## Removal branch and nonce dependency

Only after original match, `remove-suspects-v1` removed role-hypothesis transactions at original indices 0 and 46 and preserved the order/fields of retained transactions. The branch became protocol-invalid at retained/original index 45: a transaction from the same sender carried nonce 1713 while parent nonce was 1712; the removed transaction at index 0 had nonce 1712. Only 44 transactions executed before this nonce gap. The victim was not successfully executed on both branches, so there is no paired victim output and no valid full-block counterfactual.

## Comparator and interpretation

No pool-event v1 paired comparator was run because the removal branch did not reach a successful victim horizon. No victim economics or attacker/victim net balance result is inferred. The case is exploratory discovery evidence only; it contributes zero to confirmatory or powered holdout counts and has no human label.

## Reproducibility artifacts

The linked [machine-readable case summary](../data/manifests/prelondon-residual-discovery-20261212-summary.json) records SHA-256 and byte length for the frozen design, scan, direct identity audit, selection, scope, replay, nonce audit, and refreshed coverage union. The [post-scan coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed12.json.gz) covers 2,850,000/2,964,165 block positions, with 114,165 remaining. Key artifacts: [scan manifest](../data/manifests/rpc-candidate-run-20261101T130355Z_2248e970.json), [identity summary](../data/manifests/rpc-holdout-prelondon-discovery-20261212-identity-summary.json), [component summary](../data/manifests/rpc-holdout-prelondon-discovery-20261212-summary.json), [scope run](../data/manifests/rpc-candidate-run-20261101T130815Z_2248e970.json), and [replay result](../data/manifests/rpc-case-replay-20261101T132526Z-RPC11551933_03b07b34.json).
