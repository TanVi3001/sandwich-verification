# Seed 20261055 case evidence: RPC15413917_cfac8b23

## Sampling and independence

The corrected-registry scan used seed `20261055` to sample 100 non-overlapping windows of 500 blocks each (50,000 blocks) from the recorded pre-Merge range. It collected 4,322 Swap logs and emitted one candidate, which passed the source/runtime scope gate. The window audit verified the raw window checksums and counts, all 34 prior scan-manifest checksums, and zero scan-window overlap. The candidate was the only case in its connected component and had inclusion probability 1.0 within that component.

The listed cross-arm audit found no block, pool, signer, or role-transaction overlap with the 30-case pilot, 14 mapped primary cases from seeds 20261043?20261048, or 17 previously selected external cases. This is a post-hoc feasibility record: the corrected-registry scan followed inspection of earlier feasibility outcomes. The overlap audit does not establish independence from every unselected frame row or unpublished dataset, and this case contributes zero confirmatory labeled cases.

## Scope and original replay

At block 15,413,917, the victim used canonical Uniswap V2 DAI/WETH pool `0xa478c2975ab1ea89e8196811f51a7b7ade33eb11` through a one-hop exact-input Router02 call. The source/runtime review and parent-root proofs passed for the router, pair, DAI, and WETH; the observed token transfers have ordinary transfer behavior. The pinned parent state root is `0xa2e08109b0c3aaca8f86b15c690a8f4802d947710bb4d278099036164a442a1b`.

The block bundle contains 196 transactions and passes its checksum gate. The original EVM replay matched all 196 transactions. The comparison checked signed hashes and senders, transaction trie root, header RLP hashes, receipt status, gas and cumulative gas, ordered log address/topics/data, and the victim's DAI output from the matched Transfer log. It found no differences. The report does not validate proof-of-work consensus or the end-of-block state root. Its collector status remains `PARTIAL` because raw transaction bytes were not separately fetched; all 196 transactions in the block response and all corresponding receipts were nevertheless replayed and matched, and the bundle checksum gate passed.

## Remove-suspects branch and victim economics

Only after the original match, the replay removed suspect hashes at original transaction indices 109 and 148 and executed the remaining 194 signed transactions from the verified parent state. The branch completed successfully. The victim is at original index 147; the transaction removed at index 148 is after the victim horizon.

The victim spent 0.1 WETH and received 165.780158938377705681 DAI in the original replay. The remove-suspects branch returned 165.787307021057933064 DAI, a branch output delta of `+0.007148080680227383 DAI` (`+0.0043118%`). The victim's `amountOutMin` was 165.456394232592747568 DAI, so both outputs pass it. Input balance changes, output balance changes, Transfer logs, gas charges, and token runtime hashes reconcile on both branches. These balance reads come from the same proof-backed EVM state, not a second independent client.

Gas used was 105,313 in the original and 115,729 in the counterfactual. At the same effective gas price, the counterfactual consumed an additional 0.000149430192709728 ETH in victim gas. No common-numeraire valuation combines that ETH cost with the DAI output delta; neither quantity establishes realized victim harm or attacker profit.

The nonce audit returned `NOT_PROTOCOL_INVALID` (`dependency=false`). This is a single-case diagnostic, not a nonce-dependency rate estimate.

## Parent proof and pool-event comparator

The pair's slot `0x8` reserve proof was verified against the same parent state root in four read-only RPC calls. The proof yields 7,701,698.564615117800134143 DAI and 4,631.493397742974178595 WETH at the parent state.

The pool-event baseline reproduced both target-pair swaps through the victim, including the original output and Sync reserves. With the same remove-suspects intervention, it returned the exact full-EVM output: `165787307021057933064` raw DAI, with 0 bps method difference and no `amountOutMin` disagreement. This baseline holds observed pair inputs fixed and does not model router execution, token behavior, nonce validity, funding, gas, or whole-block execution. It is proof-backed exploratory evidence only and explicitly excluded from confirmation because the case was selected post hoc.

## Human review and conclusion

Two separate, role-unlabeled reviewer packet folders were prepared under the frozen protocol. Both annotation forms are blank. Reviewer identities are unknown and no human labels have been returned. The custodian mapping stays separate from reviewer folders.

This case is a machine-screened feasibility example. It does not establish sandwich intent, common ownership of the suspect transactions, victim loss, or attacker profit. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet; Phase 4 remains **NO-GO**.

## Artifacts

- [Full replay audit](../data/manifests/RPC15413917_cfac8b23.full-replay-audit.json)
- [Scope sidecar](../data/manifests/RPC15413917_cfac8b23.scope.json)
- [Original and removal run reports](../artifacts/runs/20261029T145251980598Z_evm_original_0c78f2ee/report.json) and [counterfactual report](../artifacts/runs/20261029T150750355985Z_evm_remove_suspects_3b869e7c/report.json)
- [Victim-boundary economics](../data/manifests/pilot-victim-economics-cases-20261029T150933185077Z.jsonl)
- [Nonce audit](../data/manifests/RPC15413917_cfac8b23.nonce-dependency.json)
- [Proof-backed pool-event result](../data/manifests/RPC15413917_cfac8b23.pool-event-v1-proof-backed-exploratory.json)
- [Cross-arm overlap audit](../data/manifests/RPC15413917_cfac8b23.cross-arm-overlap-audit.json)
- [Blank blinded packets](../data/research/holdout-2026-10/review-packets-rpc-seed-20261055-RPC15413917-v1/)
