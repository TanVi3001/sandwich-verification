# External shard 2 case 5 evidence — 2026-10-29

## Result

`RIS_9b868e474b7b_f181e339` passed the source/runtime scope gate, matched its original full-block EVM replay for all **181/181** transactions, and then completed a valid remove-suspects counterfactual with all **179 retained transactions**. Victim-boundary input/output balances and gas reconcile on both branches. This is a feasibility case from a corrected-registry re-screen; it is **not confirmatory** and does not establish a sandwich label, ownership, intent, attacker profit, or common-numeraire victim loss.

## Scope and source evidence

- Ethereum mainnet block `11,577,854`; block hash `0x79f697e4bfe48ff8f9ef6a0b6c9bd191cf20c83027fa4466453042216e10130a`.
- Parent hash `0x341992b1f9c6eacd0ff6e5e3ff75e20fddc2ad07968430342357dfea97d337df`; parent state root `0x2c38be9d2f3d3e56ba41d25fcfb4c682f3b25117e692497f21c66c407c7f032c`.
- Pair `0x0379da7a5895d13037b6937b109fa8607a659adf` is verified through the canonical Uniswap V2 factory. The observed victim path is one-hop CASH → DAI via Router02 `swapExactTokensForTokens`.
- Parent-root runtime hashes match the archived source/runtime review: CASH `0x80f8ddaaf73108edd75629600a339c4241f79ad42422114290d317886605a78a`; DAI `0x4e36f96ee1667a663dfaac57c4d185a0e369a3a217e0079d49620f34f85d1ac7`. The reviewed transfer paths move the requested amount and emit `Transfer`; neither has a fee, pause, or blacklist branch. DAI’s canonical address is listed by [Etherscan](https://etherscan.io/token/0x6b175474e89094c44da98b954eedeac495271d0f) and its runtime is an exact match in [Sourcify](https://repo.sourcify.dev/1/0x6B1754740E89094C44Da98B954EedeAC495271d0F).
- Gate details and the witness checksum are in [`RIS_9b868e474b7b_f181e339.scope.json`](../data/manifests/RIS_9b868e474b7b_f181e339.scope.json); original selection and parent-root code proofs are recorded in the [scope result](../data/manifests/holdout-external-shard2-registry-v4-20261029-20261029T141225Z-scope.jsonl).

## Replay

Original replay used the stored parent witness and completed after 1,092 additional proof/code RPC calls. The checker matched signed transaction hashes/senders, transaction trie root, header RLP hashes, receipt status, `gasUsed`, cumulative gas, and ordered log address/topics/data for all 181 block transactions. The victim’s DAI `Transfer` amount also matched the receipt log. The original report is [`39405eaf`](../artifacts/runs/20261029T142755289167Z_evm_original_f91974df/report.json).

Only after that match, the counterfactual removed the two source-suspected transactions at indices 32 and 35, retaining all other transactions in order. It executed all 179 retained transactions validly; the victim succeeded. The branch report is [`7463edbd`](../artifacts/runs/20261029T143815010888Z_evm_remove_suspects_784c8b38/report.json). The intervention removes named transactions and does not repair later signed nonces.

Proof of parent state is checked, but PoW/consensus and end-of-block state-root reconstruction are outside this replay. The run did not test victim token balances independently of the replay state; that separate victim-horizon balance check follows below.

## Victim-boundary balances and economics

The victim is transaction index 34, a successful 100 CASH exact-input swap. The same recipient receives the output in both branches.

| Measure | Original block | Remove-suspects branch |
|---|---:|---:|
| DAI output, from `Transfer` log and balance change | 34,286.737001509303788924 DAI | 34,264.854828883201943484 DAI |
| Input balance spent | 100 CASH | 100 CASH |
| `amountOutMin` | 33,421.498920861823718515 DAI | 33,421.498920861823718515 DAI |
| Gas used | 98,936 | 98,936 |
| Gas fee | 0.01187232 ETH | 0.01187232 ETH |
| Balance/gas reconciliation | Pass | Pass |

The branch output difference is **−21.882172626101845440 DAI** for this intervention and horizon. Both outputs remain above `amountOutMin`; the victim’s token balance change matches the replayed transfer log, the input debit matches the signed exact-input amount, and the native balance change matches gas. Full observations and raw values are in the [economics case record](../data/manifests/pilot-victim-economics-cases-20261029T144003881509Z.jsonl) and its [aggregate](../data/manifests/pilot-victim-economics-aggregate-20261029T144003881509Z.json).

This paired token-output difference is not by itself a realized loss estimate: the source’s suspect roles do not establish a common owner or intent, and there is no common-numeraire valuation, attacker cost ledger, or attacker-profit calculation.

## Proof-backed pool-event comparator

After confirming the matched original and complete valid removal branch, the parent reserve word at storage slot `0x8` was fetched in four read-only RPC calls and verified against parent state root `0x2c38be9d2f3d3e56ba41d25fcfb4c682f3b25117e692497f21c66c407c7f032c`. The witnessed pair code hash matched the scope sidecar. The proof-backed reserve record is [`parent-reserves.json`](../data/raw/20261029T155538Z_RIS_9b868e474b7b_f181e339_parent_reserves/parent-reserves.json).

The pool-event v1 recurrence reproduced the original pair events and actual victim output, but its remove-suspects output differed from full EVM:

| Measure | Output |
|---|---:|
| Original victim output | 34,286.737001509303788924 DAI |
| Full-EVM remove-suspects output | 34,264.854828883201943484 DAI |
| Proof-backed pool-event output | 34,424.143888487678430071 DAI |
| Pool-event minus full EVM | +159.289059604476486587 DAI (46.4579 bps of actual output) |

The two models disagree on the sign of the intervention effect: full EVM is `−21.882172626101845440 DAI` versus actual, while pool-event v1 is `+137.406886978374641147 DAI`. The difference is below the preregistered 100 bps materiality threshold, and both models agree that `amountOutMin` passes. This is a single feasibility observation, not evidence that either method is generally wrong. The baseline holds observed pair inputs fixed and omits router execution, token behavior, nonces, gas, and whole-block state. It is excluded from confirmation because candidate-source lineage overlaps the pilot source and selection followed outcome inspection.

The scoped EVM output is recorded in [`scoped-output.json`](../data/manifests/RIS_9b868e474b7b_f181e339.scoped-output.json); the proof-backed comparator is [`pool-event-v1-proof-backed-exploratory.json`](../data/manifests/RIS_9b868e474b7b_f181e339.pool-event-v1-proof-backed-exploratory.json). The reusable output decoder is [`derive_scoped_victim_output.py`](../scripts/derive_scoped_victim_output.py).

## Independence and sampling limits

The corrected-registry selection has component inclusion probability 1.0 and case inclusion probability 1/30 within a connected component containing 1,433 source rows and 30 eligible candidates. The [overlap audit](../data/manifests/RIS_9b868e474b7b_f181e339.cross-arm-overlap-audit.json) finds no shared block, pool, signer, or role transaction against the 30 pilot cases, the 14 mapped primary seed cases from 20261043–20261048, or the two earlier shard-2 selections.

The DAI address typo was discovered after prior feasibility outcomes had been inspected. This re-screen is therefore post-hoc and stays out of the confirmatory count, even though this selected case is distinct from the listed pilot and prior selected cases. Earlier RPC scans that recorded the misspelled DAI address do not establish coverage of canonical DAI pools.

## Blinded review

Two separate role-unlabeled annotation packets with blank forms were prepared under the frozen protocol in [`review-packets-RIS_9b868e474b7b_f181e339-v1`](../data/research/holdout-2026-10/review-packets-RIS_9b868e474b7b_f181e339-v1/). The reviewer folders use unrelated blind IDs. The custodian key and packet checksums must stay out of reviewer distributions. No reviewer identities or returned annotations are available; this case has **zero human labels**.

## Machine audit

[`RIS_9b868e474b7b_f181e339.full-replay-audit.json`](../data/manifests/RIS_9b868e474b7b_f181e339.full-replay-audit.json) pins the source, scope, bundle, original and counterfactual reports, witness checksums, economics, leakage audit, and packet checksums. The separate [pool-event completion audit](../data/manifests/RIS_9b868e474b7b_f181e339.pool-event-completion-audit.json) verifies the proof, paired output, original-event recurrence, and exploratory exclusion. Earlier incomplete replay attempts are preserved; the audit references the terminal matched run.
