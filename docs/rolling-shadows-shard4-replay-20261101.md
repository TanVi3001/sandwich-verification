# Rolling in the Shadows shard 4: source, scope, and replay audit (2026-11-01)

## Scope and limitations

This is an exploratory extension of the same Rolling in the Shadows source and detector family already used in the project. It is a new pinned shard, not an independent source or confirmatory holdout. No label, precision estimate, or claim about attacker identity or intent follows from these detector candidates.

Pinned input: source commit `79d31e0a07b702b5eabb849ac5d513863cad8bb3`, shard `mev_sandwich_results_4.json`, 17,077,292 bytes, SHA-256 `f78848fe7245d1240d7f4d024f989b6fbd5b55007f1419ae5a94ea188b634cce`.

## Screening and scope gate

The shard contained 2,227 source rows. After exclusions against pilot/prior cases and frozen block/signer/pool/transaction identities, 12 rows remained. They formed 10 connected components; seed `20261104` selected 7 components across strata (4 adjacent, 2 background same-pool swap, 1 disagreement/revert ambiguous). The scope gate classified 5 as `SCOPE_VERIFIED`, 1 as `SCOPE_UNVERIFIED`, and 1 as `REJECTED`.

The five verified candidates are:

| Case | Block | Stratum | Scope |
|---|---:|---|---|
| `RIS_1a156b4af47b_1ddda83a` | 12,551,995 | adjacent | verified |
| `RIS_30f5ab0aba70_d34ccde0` | 11,590,890 | background same-pool swap | verified |
| `RIS_a4fc21bf53ca_7a1750ab` | 12,298,907 | adjacent | verified |
| `RIS_7f8c7ce61bbe_9ad4977c` | 11,755,259 | adjacent | verified |
| `RIS_a586e5fbd0cf_be3af463` | 12,058,781 | adjacent | verified |

The unverified case `RIS_379967a9941f_f9b21735` lacks required scope evidence. `RIS_8cf44c010595_2d5ac028` was rejected by the frozen token scope. Neither advanced to collection or replay.

An expanded Sourcify source/runtime review registered nine additional ordinary-transfer token paths; three other reviewed paths were conservatively excluded (pausable token, unresolved beacon implementation, or privileged balance-setting behavior). This registry expansion enabled the five verified scope candidates; it does not establish universal behavior beyond the observed transfer paths.

## Original and remove-suspects replay

The complete block was collected through public read-only RPC. Original replay runs only proceeded to `remove-suspects-v1` after the full resolved block prefix matched. Compared original observations include signed transaction hashes/senders, transaction trie root, header hashes, receipt status, gas, ordered logs, and victim output decoded from the matching Transfer log. These checks do not establish PoW consensus, end-state root, victim-boundary balance reconciliation (reported separately below), common ownership, intent, or sandwich classification.

| Case | Full prefix | Original | Counterfactual | Victim output delta in remove branch | Delta / actual output |
|---|---:|---|---|---:|---:|
| `RIS_1a156b4af47b_1ddda83a` | 187 tx | matched, 187/187 | replayed, full block | +655,462,659,079,498,616,590 raw `onG` units | 9.9707% |
| `RIS_30f5ab0aba70_d34ccde0` | 201 tx | matched, 201/201 | replayed, full block | +204 raw `CHI` units | 6.0000% |
| `RIS_a4fc21bf53ca_7a1750ab` | 195 tx | matched, 195/195 | replayed, full block | +5,354,881,240,813,172,740 raw `Forth` units | 3.1919% |
| `RIS_7f8c7ce61bbe_9ad4977c` | 196 tx | matched, 196/196 | replayed, full block | +875,323,090,619,244,764,231 raw `Leverj Gluon` units | 3.1895% |
| `RIS_a586e5fbd0cf_be3af463` | 168 tx | matched, 168/168 | replayed, full block | +125,245,359,661,233,867,426 raw `DexKit` units | 8.1077% |

For each matched original, the replay report retains `INSUFFICIENT_EVIDENCE` as its overall reason because final scope/economic conclusions are outside this replay check. The counterfactual reports first compare routed-token Transfer outputs; the separate proof-backed balance analysis below reconciles those output amounts at the victim boundary. These amounts are not estimates of net loss, attacker profit, or evidence that the candidates are true sandwiches.


## Victim-boundary economics, nonce dependency, and comparator

The five cases were replayed again offline through the victim transaction using the original and counterfactual proof witnesses. Percentages in the table are output-token deltas relative to original output. All ten observations (five per branch) were complete. In every case, the recipient output-token balance change matched the replayed Transfer output; sender input-token movement matched the signed exact-input amount; native balance changes reconciled with value and victim gas. Each original and counterfactual branch reports `BALANCES_AND_GAS_RECONCILED`. The observed recipient output deltas are therefore state-derived for this proof-backed execution, not merely log-derived. They still do not establish net economic loss: cross-token valuation, attacker costs/ownership, and common numeraire are unavailable.

All five full removal branches were protocol-valid; the nonce audit classified each as `NOT_PROTOCOL_INVALID` (`dependency=false`). This says only that removing these suspect transactions did not create a nonce gap in the tested full-block execution.

A parent-root EIP-1186 proof of canonical V2 reserve slot `0x8` was verified for each pair. The pool-event fixed-input comparator reproduced every observed target-pair output and reserve recurrence through the victim, then matched the full-EVM remove-suspects victim output in all five cases (absolute difference `0` bps; no `amountOutMin` disagreement). These are proof-backed feasibility results, but explicitly `PROOF_BACKED_EXPLORATORY_EXCLUDED`: outcomes were already inspected and the cases come from the same source family. The comparator omits router/token/nonce/gas and whole-block execution, so agreement here is not a general validation result.

Machine-readable aggregate and per-case hashes: [replay summary](../data/manifests/rolling-shadows-shard4-replay-summary-20261101.json). Victim-boundary outputs: [economics aggregate](../data/manifests/pilot-victim-economics-aggregate-20261101T163625948308Z.json), [case JSONL](../data/manifests/pilot-victim-economics-cases-20261101T163625948308Z.jsonl), and [summary CSV](../data/manifests/pilot-victim-economics-summary-20261101T163625948308Z.csv). Nonce and comparator records are named per case in `data/manifests/` with suffixes `nonce-dependency-shard4-20261101.json` and `pool-event-comparison-shard4-20261101.json`. Reserve proofs and complete replay witnesses remain in ignored `data/raw/`.

## Reproduction artifacts

- Candidate pool, scope rows, selection, and summary: `data/manifests/holdout-external-shard4-20261101-screen2-20261101T153438Z-*`.
- Raw shard and RPC bundle/witness data are retained under ignored `data/raw/` and are not committed.
- All five original and counterfactual result paths, hashes, and run reports are indexed in the machine-readable [replay summary](../data/manifests/rolling-shadows-shard4-replay-summary-20261101.json).

The project holdout targets (385 primary and 291 external) and two independent human reviewers remain unmet. No human labels were generated or inferred. This shard must not be counted toward an independent-source validation claim.
