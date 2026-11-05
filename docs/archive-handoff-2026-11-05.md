# Archive handoff — 2026-11-05

## Research state

The Ethereum work is exploratory and frozen. Two additional cases from already screened windows completed original replay before counterfactual execution:

| Case | Original replay | Remove-suspects branch | Boundary |
|---|---:|---|---|
| `RPC12288721_480ee28a` | 223/223 matched | Completed | Same-window exploratory case |
| `RPC11673776_3cc5e768` | 169/169 matched | Completed | Same-window exploratory case |
| `RPC11774846_04f4da07` | Incomplete | Not run | Partial witness only; no final replay report |

The latest proof-backed pool-event inventory verifies 24 paired exploratory comparisons and 171/171 input digests: 20 exact matches, 4 nonzero differences, 1 difference at or above 100 bps, 2 effect-direction disagreements, and 0 `amountOutMin` disagreements. All 24 are excluded from confirmatory inference. The nine standalone parent-proof manifests are checksummed; three lack a paired comparator. These additions produce no independent holdout cases. Two distinct human reviewers have not supplied labels, and independent token-balance verification remains incomplete. Output deltas therefore do not establish victim loss, attacker profit, or a sandwich label.

Machine-readable source: [`pool-event-proof-backed-inventory-20261105.json`](../data/manifests/pool-event-proof-backed-inventory-20261105.json). Case replay manifests: [`RPC12288721`](../data/manifests/rpc-case-replay-20261102T103259Z-RPC12288721_480ee28a.json) and [`RPC11673776`](../data/manifests/rpc-case-replay-20261102T105037Z-RPC11673776_3cc5e768.json).

## Solana handoff

The Solana proposal assessment and day-two transaction-reading exercise are copied to the separate `NCKH_BlockChain/research/solana/` workspace. The source PDF remains at `E:\BlockChain\Paper\Solana\14 - SolanaMEV.pdf`. The exercise demonstrates reading a supplied public transaction; it is not a Solana MEV candidate or research result. See the [proposal assessment](research/solana-proposal-assessment-2026-11-02.md) and the [Solana workspace README](../../NCKH_BlockChain/research/solana/README.md).

## Push and local cleanup boundary

This repository's Git snapshot can include source code, tracked tests, documentation, research notes, and non-ignored manifests. The `.gitignore` excludes `data/raw/` and `artifacts/runs/`; the local checkout contains about 25.36 GB across those directories. They contain downloaded source/replay bundles, witnesses, and run outputs, and are not part of the GitHub push. They are not copied into the Solana workspace. Removing the local `sandwich-verification/` directory will remove them unless separately preserved first. No content outside that directory is part of the cleanup target.

The repository snapshot preserves the old Ethereum source and tests on GitHub as an archive; the local cleanup removes the old checkout after the user resolves the unsynced local-data boundary. No test suite was run for this archive operation.
