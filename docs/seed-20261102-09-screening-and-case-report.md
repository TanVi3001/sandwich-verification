# Seeds 20261102-20261109 and case RPC13588008_c59a833e

## Screening

Eight successful seeded scans sampled **123,500 blocks** in **2,285 non-overlapping windows**, collecting **2,182 Swap logs**. They produced **12 structural candidates**: 10 from seed 102 and 2 from seed 109; seeds 103-108 produced none. Seed 103's initial 500-window request failed in the offline allocator before any RPC call; it was retried at 100 x 100 blocks. Each scan has a saved run manifest and window-overlap audit.

Cross-seed grouping linked all seed-102 candidates to seed-101 components. Seed 109's two candidates formed a new component of size 2 with no pilot overlap. One was selected for scope review with within-component case probability **1/2**: `RPC13588008_c59a833e`.

## Scope and replay

The selected case passed scope: canonical Uniswap V2 pair `0x8878df9e1a7c87dcbf6d3999d997f262c05d8c70`, one-hop exact-input Router02 transaction, ordinary LRC/WETH runtime, and parent code proofs. Full-block collection captured **67 transactions and receipts**; bundle integrity passed across **79 checksum-covered files**.

Corrected offline original replay matched **67/67** transactions, including status, gas, cumulative gas, and ordered logs; it reused the saved witness with **0 new RPC calls**. The generic ERC-20 output extractor returned no unique token output for this native-ETH victim, so native output is reported separately from the scoped Router02/WETH Withdrawal decoder. The counterfactual removed only the nominated transactions at indices 0 and 2, executed **65/65** retained transactions, and reached the successful victim. Nonce audit: `NOT_PROTOCOL_INVALID`.

The separately scoped native-ETH output decoder matches the pair Swap output to the WETH Transfer to Router02 and subsequent Router Withdrawal: **3.338429605325976410 ETH** original versus **3.397789919960400884 ETH** after removal, a gross branch delta of **+0.059360314634424474 ETH** (**1.7780909485%**).

## Economics and comparator

Victim-boundary balance observations are complete for both branches. The same **5,000 LRC** input spend, output balance changes, runtime hashes, gas, and `amountOutMin` reconcile. Victim gas was 100,170 gas / 0.01063599193153287 ETH originally and 108,503 gas / 0.011520784990986433 ETH in the removal branch. Since sender and recipient are the same, net ETH balance change was 3.32779361339444354 ETH versus 3.386269134969414451 ETH. This is specific to the intervention; it does not establish total loss, intent, ownership, or attacker profit.

The parent reserve slot-8 proof verifies against the same state root. Pool-event v1 reproduces the full-EVM victim output (**0 bps difference**); both branches pass `amountOutMin`, with no effect-direction disagreement. This proof-backed result is **excluded from confirmation** because it belongs to feasibility screening. Including it, the descriptive aggregate now contains eight proof-backed cases: seven exact method matches and one 46.46 bps difference; zero are confirmatory.

## Status

This case is machine-feasibility complete and exploratory, contributing zero confirmatory labels. Holdout targets remain unmet. Two independent human reviewers are unavailable, so blinded labeling remains pending and Phase 4 stays **NO-GO**. Do not label this a confirmed sandwich or interpret the intervention delta as realized harm/profit.

See the [full replay audit](../data/manifests/RPC13588008_c59a833e.full-replay-audit.json), [scope evidence](../data/manifests/RPC13588008_c59a833e.scope.json), [nonce audit](../data/manifests/RPC13588008_c59a833e.nonce-dependency-v2.json), [scoped output](../data/manifests/RPC13588008_c59a833e.scoped-output.json), [parent reserve proof](../data/manifests/RPC13588008_c59a833e.parent-reserves.json), [pool-event comparison](../data/manifests/RPC13588008_c59a833e.pool-event-v1-proof-backed-exploratory.json), and [victim economics](../data/manifests/RPC13588008_c59a833e.victim-economics.json).
