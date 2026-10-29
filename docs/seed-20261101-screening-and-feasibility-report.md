# Seed 20261101 screening and feasibility report

## Search and audit

This is a post-hoc feasibility continuation, not a confirmatory holdout. It fills an uncovered interval in the post-London, pre-Merge search range: blocks 12,965,000 through 13,171,666. The seeded scanner sampled 500 disjoint windows of 100 blocks each (50,000 sampled blocks) and collected 1,192 canonical-pair Swap logs. It emitted 11 structural candidates.

The window audit passed all checksum, within-run disjointness, cross-scan overlap, exclusion-list, registry, strata, and source-snapshot checks. It verified 73 prior scan manifests covering 129 earlier windows intersecting this search interval and found zero overlapping windows. The scanner audit and candidate-pool audit are linked below.

The intermediate [`172251Z` reprocessing manifest](../data/manifests/rpc-candidate-run-20261029T172251Z_b70e4cd6.json) has incorrect restored sampling metadata and is retained only as a superseded attempt. The authoritative scoped run is [`172544Z`](../data/manifests/rpc-candidate-run-20261029T172544Z_ccf4ccbe.json); it restores the original seed, sampled range, and prior-manifest exclusions from the saved scan checkpoint and passes the overlap audit.

Leakage removal and component sampling mapped all 11 candidates. One candidate was excluded for pilot-signer overlap. The remaining 10 candidates formed three connected components of sizes 8, 1, and 1. One case was selected from each component using seed 20261101. This frame is explicitly marked `FEASIBILITY_FRAME_ONLY_NOT_CONFIRMATORY`; the selected cases do not count toward the primary or external holdout targets.

| Case | Block | Stratum | Component size | Scope gate | Full-block receipts | Original replay | Remove-suspects branch |
|---|---:|---|---:|---|---:|---|---|
| `RPC12993417_0be89a58` | 12,993,417 | `background_same_pool_swap` | 1 | Verified | 244/244 | Matched 244/244 | Full block invalid at a later nonce gap; victim prefix valid |
| `RPC12996087_215240f9` | 12,996,087 | `adjacent` | 1 | Verified | 302/302 | Matched 302/302 | Full block valid; proof-backed comparator matched |
| `RPC13124205_09fe49b9` | 13,124,205 | `disagreement_revert_ambiguous` | 8 | Verified | 66/66 | Matched 66/66 | Invalid at a nonce gap before the victim; no victim comparison |

All three collected bundles passed `check-bundle`. The ingestion manifests retain the original status `PARTIAL` because collection itself does not certify scope or replay; the table separately records that every block transaction has a receipt and that the subsequent scope/replay gates were evaluated. Raw RPC bundles and replay checkpoints remain in ignored `data/raw/` and `artifacts/runs/`; tracked manifests preserve paths and checksums.

The original selected-case input snapshots are preserved unchanged and still contain the intake-time field `scope_verified: false`. Treat the verified scope sidecars and the completion manifest as the final gate results; the intake snapshots are provenance, not current status. The machine-readable [completion manifest](../data/manifests/rpc-seed101-completion-20261030.json) links each case to its bundle, original/counterfactual runs, parent proof, economics, and comparator outcome.

Across the three matched original replays, comparisons cover the signed transaction hashes/senders, full transaction-trie root, header RLP hashes, receipt status, gas used, cumulative gas, ordered logs, and decoded victim output where supported. The replay does not perform block finalization or verify a post-block state root; this remains an explicit backend limitation.

## Case 1: matched prefix, nonce gap after victim, and bounded economics

For `RPC12993417_0be89a58`, the parent-root witness verified and the original replay matched all 244 transactions with no receipt differences. The victim succeeded at index 5, used 104,281 gas, and transferred 3.735755999727208770 ETH to the Router02 caller. The signed minimum output was 3.735596260893503329 ETH. Input-token spend, output transfer, output minimum, and sender native-balance change all reconciled at the victim boundary in both the original and victim-prefix replay. These balance reads came from the same proof-backed EVM state, not a second client.

Removing the suspect transactions produced a valid EVM prefix through the victim and then a nonce gap at original index 6. The parent proof showed sender nonce 2030; the removed transaction at index 4 used nonce 2030, while the retained transaction at index 6 was signed with nonce 2031. At the victim horizon, gross output was 3.922376073938178496 ETH, a change of +0.186620074210969726 ETH (+4.99551%). The sender's native-balance change, including gas, was +3.722961485522064994 ETH in the original and +3.908479043410335264 ETH in the victim-prefix branch, a difference of +0.185517557888270270 ETH. The extra victim gas fee was 0.001102516322699456 ETH. Both outputs remained above `amountOutMin`.

The slot-8 parent reserve proof was verified against this case's pinned parent state root. The pool-event baseline reproduced both observed target-pair swaps through the victim and matched the EVM victim-prefix output exactly (0 bps method difference). It is recorded as proof-backed exploratory evidence and excluded from confirmatory analysis. The later nonce gap means the full-block removal branch is invalid; the measured output and balance changes are limited to the successful prefix through the victim and do not establish sandwich activity, intent, ownership, or total harm.

## Case 2: full-block removal and proof-backed comparator

For `RPC12996087_215240f9`, the original replay matched 302/302 transactions. The victim at index 1 spent 5,508,160,937,501,149,140,075 raw units of token `0xe41d2489571d322189246dafa5ebde1f4699f498` and received 1.571207496028007269 ETH, exactly its signed `amountOutMin`. The removal branch completed all 300 retained transactions. At the victim boundary it received 1.653902627397902389 ETH, a gross output change of +0.082695131369895120 ETH (+5.26316%).

Input-token spend, native output balance, and gas reconcile in both branches. Victim gas increased by 0.000281232 ETH, leaving a +0.082413899369895120 ETH difference in the sender's native balance change at the victim boundary. Both branches succeeded and cleared `amountOutMin`. The slot-8 reserve proof matches the parent state root, and pool-event v1 reproduces both target-pair swaps and matches the EVM output exactly (0 bps method difference). This comparison is exploratory and excluded from confirmatory analysis; the measured effect is specific to this intervention and case.

## Case 3: matched original and nonce-dependent removal

For `RPC13124205_09fe49b9`, the parent-root witness verified and the original replay matched all 66 transactions with no receipt differences. The comparison covered signed transaction hashes and senders, transaction-trie root, header RLP hashes, receipt status, gas used, cumulative gas, ordered logs, and victim output decoded from the matched ERC-20 transfer log. The victim succeeded at index 46, used 108,236 gas, and emitted 299,338,726,024,002,241 raw units of token `0x6810e776880c02933d47db1b9fc05908e5386b96`. The output also matched a token `balanceOf` observation at the victim boundary within the same proof-backed replay, not an independent client. Block finalization and post-block state-root comparison are not part of this replay.

The victim-boundary balance replay reconciled the original branch: it spent 38,219,579,348,740,938 wei of ETH, received the logged token amount, paid 9,252,532,101,905,952 wei in gas, and remained above `amountOutMin`. No common-numeraire valuation is available for the ETH input/gas and token output. The removal branch failed before the victim, so there is no counterfactual victim balance or economic delta.

The exact `remove-suspects-v1` intervention removed the two nominated transactions at indices 5 and 62 while retaining the other transactions. It became protocol-invalid at original index 6, before the victim. The retained transaction at index 6 was signed by `0x2e3381202988d535e8185e7089f633f7c9998e83` with nonce 141739. Its parent-state account proof showed nonce 141738, and the removed suspect at index 5 from the same sender carried nonce 141738. Removing that transaction therefore leaves a nonce gap. The branch executed five retained transactions and did not reach the victim. The nonce audit confirms `NONCE_GAP_CAUSED_BY_REMOVAL`; there is no comparable victim output or branch economics for this case.

A slot-8 EIP-1186 proof for the canonical pair was independently verified against the same parent state root. Reserves are recorded in the linked proof manifest. A pool-event comparator was not run: this case has no valid full-block removal outcome to compare. The parent reserve proof alone does not make that baseline comparison supported.

## Research status and limits

These results add three scope-passed cases and one verified nonce-dependency example to feasibility work. They do not estimate nonce-dependency prevalence, detector precision, or victim harm. They do not establish attacker identity, common ownership, intent, sandwich classification, or profit.

The registered targets remain 385 primary cases, 291 external-candidate cases, and 169 effective comparable cases for the pool-event comparison protocol. No two-person human annotations have been received, and reviewer identities are not available. Phase 4 remains **NO-GO**; the project cannot claim a fully evaluated research result without the independent holdout and blinded human labels.

## Reproducibility artifacts

- Seeded candidate scan: [`run manifest`](../data/manifests/rpc-candidate-run-20261029T172130Z_b70e4cd6.json), [`scope-complete run manifest`](../data/manifests/rpc-candidate-run-20261029T172544Z_ccf4ccbe.json), [`candidate pool`](../data/manifests/rpc-candidate-pool-20261029T172544Z_ccf4ccbe.jsonl), and [`window-overlap audit`](../data/manifests/rpc-candidate-window-overlap-audit-seed101-scoped.json).
- Leakage/component frame: [`selection summary`](../data/manifests/rpc-holdout-feasibility-seed20261101-final.json), [`selected case list`](../data/manifests/rpc-holdout-feasibility-seed20261101-final.jsonl), and [`case-input manifest`](../data/manifests/rpc-seed101-case-inputs-v1.json).
- Verified scope sidecars: [`case 1`](../data/manifests/RPC12993417_0be89a58.scope.json), [`case 2`](../data/manifests/RPC12996087_215240f9.scope.json), and [`case 3`](../data/manifests/RPC13124205_09fe49b9.scope.json).
- Case 3 nonce and reserve evidence: [`nonce-dependency report`](../data/manifests/RPC13124205_09fe49b9.nonce-dependency.json) and [`parent-reserves proof manifest`](../data/manifests/RPC13124205_09fe49b9.parent-reserves.json).
- Case 1 victim-boundary evidence: [`nonce-gap and output audit`](../data/manifests/RPC12993417_0be89a58.nonce-dependency.json), [`scoped output`](../data/manifests/RPC12993417_0be89a58.scoped-output.json), [`pool-event comparison`](../data/manifests/RPC12993417_0be89a58.pool-event-v1-proof-backed-exploratory.json), and [`parent reserves`](../data/manifests/RPC12993417_0be89a58.parent-reserves.json).
- Case 2 full-block evidence: [`scoped output`](../data/manifests/RPC12996087_215240f9.scoped-output.json), [`pool-event comparison`](../data/manifests/RPC12996087_215240f9.pool-event-v1-proof-backed-exploratory.json), and [`parent reserves`](../data/manifests/RPC12996087_215240f9.parent-reserves.json).
- Reconciled token balances and gas for all three selected cases: [`snapshot v3`](../data/manifests/rpc-seed101-economics-case-snapshot-v3.jsonl), [`case results`](../data/manifests/pilot-victim-economics-cases-20261029T175917528433Z.jsonl), [`CSV summary`](../data/manifests/pilot-victim-economics-summary-20261029T175917528433Z.csv), and [`aggregate`](../data/manifests/pilot-victim-economics-aggregate-20261029T175917528433Z.json).
- Two separate blinded packet folders are prepared for each case: [`reviewer-a`](../data/research/holdout-2026-10/review-packets-rpc-seed101-feasibility-v1/reviewer-a/) and [`reviewer-b`](../data/research/holdout-2026-10/review-packets-rpc-seed101-feasibility-v1/reviewer-b/). Their annotation templates are blank; the custodian key is separate. These packets have not been sent to or completed by human reviewers.
- The identity mapping and full custodian checksum index are kept local and ignored by Git. A sanitized [`packet file checksum index`](../data/research/holdout-2026-10/review-packets-rpc-seed101-feasibility-v1/packet-checksums-public.json) is safe to use to verify the blinded packet files.

The working archive endpoint was the public, read-only BlastAPI Ethereum endpoint. Two alternative public endpoints were rejected for this historical state because they returned a proof-window or historical-state error. No credentials are stored in the repository.
