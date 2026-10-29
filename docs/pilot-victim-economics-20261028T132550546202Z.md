# Victim-boundary balances and economics — 2026-10-28

Status: **30/30 victim horizons measured and reconciled**. The full-block remove-suspects counterfactual remains valid in **29/30** cases; one case is reported only through the victim because a later transaction hits a nonce gap. No case receives a sandwich label, and these measurements do not establish victim harm or attacker profit.

## Method

For each case, the saved full-block bundle and proof witness were replayed from the verified parent state root through the signed victim transaction. The replay recorded ERC-20 `balanceOf` observations immediately before and after the victim and native ETH balances at the same boundary. The original prefix was checked against the matching full original replay. The remove-suspects prefix was checked against the saved counterfactual replay. The branch replay uses its own saved counterfactual witness; using the original witness alone can omit proofs needed on the changed execution path.

The batch was offline and used zero new witness RPC calls. It did not change signed transactions, repair nonces, or synthesize balance values. Native input spend was derived from the sender's ETH balance delta after subtracting the victim gas fee. Native output was derived from the recipient's ETH delta, adding back gas when sender and recipient are the same account. ERC-20 input/output flows came from boundary `balanceOf` deltas.

## Results

| Check | Original | Remove-suspects victim horizon |
|---|---:|---:|
| Complete boundary observations | 30/30 | 30/30 |
| Output balance delta equals scoped replay log | 30/30 | 30/30 |
| Input balance spend equals signed input amount | 30/30 | 30/30 |
| Native sender balance delta reconciles with value and gas | 30/30 | 30/30 |
| Output meets Router `amountOutMin` | 30/30 | 30/30 |
| ERC-20 input code hash matches the parent-root scope evidence | 8/8 applicable | 8/8 applicable |
| ERC-20 output code hash matches the parent-root scope evidence | 23/23 applicable | 23/23 applicable |

`COMPLETE` means every requested balance was readable in the replayed EVM state. The ERC-20 checks apply only where the input or output asset is an ERC-20; native ETH has no token runtime hash. `amountOutMin` passing shows the transaction met its own minimum-output constraint. It does not show that the received amount was fair or that the victim was unharmed.

All 30 actual and counterfactual victim executions succeeded. In 29 cases, the victim's gross output amount was higher in the remove-suspects branch; in the remaining case it was lower by 0.034048%. Across cases, the unweighted median per-case output change was +1.902636%, ranging from -0.034048% to +39.811801%. Each comparison is within that case's output asset; raw amounts across different tokens are not added together.

Victim gas fees sum to 0.4006090122416 ETH in the original observations and 0.4443068730416 ETH at the counterfactual victim horizons, a sample difference of 0.0436978608 ETH. Per case, counterfactual victim gas fee was higher in 27 cases and unchanged in three. The fee summary includes the one prefix-only case and describes victim execution costs in this selected sample, not attacker revenue or net loss.

## Full-branch exception

`RIS_cbc566ae5cb2_f9382bce` has a successful victim at transaction index 99 in the remove-suspects prefix. Its full-block branch is protocol-invalid later at index 107 because the retained transaction has nonce 12160 while the account's next expected nonce is 12159. The transaction consuming nonce 12159 was removed by the specified intervention. No nonce repair was made. The prefix balance and output measurements are recorded, but this case is excluded from the full-block-valid count, which remains 29/30.

## Conclusion-criteria review

The current [intervention specification](intervention-spec.md) requires front/victim/back structure, evidence linking the relevant transactions to one actor, an asset round trip, and positive net benefit after costs before assigning a sandwich label. The new measurements address victim-boundary flows and victim gas only. They do not establish common ownership, the full suspect asset round trip, or valued net benefit. One case also lacks a protocol-valid full-block counterfactual. The criteria are not yet preregistered as an executable decision rule, so the evidence does not meet a final-label gate.

| Evidence gate | Current result |
|---|---|
| Original transaction execution through victim | Matched against the saved full original prefix in 30/30 cases |
| Remove-suspects execution through victim | Balance and economics reconcile in 30/30; full-block branch valid in 29/30 |
| Victim gross output and gas | Measured per case; token-unit output differences are not common-value loss |
| Actor linkage and complete suspect asset round trip | Not established |
| Positive net benefit after all costs in a common numeraire | Not established |
| Preregistered executable final criterion | Not yet defined |
| Research label | `INCONCLUSIVE` |

## What this supports and what it does not

These results support that, within the saved proof-backed EVM replay, the victim-boundary asset flows reconcile with the scoped logs, signed inputs, native value/gas accounting, and Router minimum output. The balance reads are state-derived EVM observations from the same replay engine and witness; they are not a second client's independent state query.

The pilot has no common price numeraire for valuing different token amounts, no complete victim portfolio accounting, and no verified ownership mapping or full attacker asset-flow accounting. It therefore cannot establish net victim loss, attacker profit, intent, or a sandwich classification. The research verdict remains **INCONCLUSIVE**; no final label is assigned.

## Reproduction and artifacts

Resume the offline batch from its immutable checkpoint with:

```powershell
uv run python scripts/replay_victim_economics.py --resume data/raw/victim-economics-cf-witness-20261028T1318Z
```

The final corrected-witness run completed with zero witness RPC calls. Its per-case economics exactly match the first completed batch across all 30 cases; the rerun additionally verifies every counterfactual against its own saved branch witness. Its inputs are the 30-case snapshot [`rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl`](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl), SHA-256 `51262bed4361efd2cc90cbb9737f7331914b7706fab209c81e3d514ed49f141f`.

- [Per-case observations and economics](../data/manifests/pilot-victim-economics-cases-20261028T132550546202Z.jsonl) — SHA-256 `1f27fc49305745e4bd48610c92970ccfeefea14b36991a72f6ac866b658c7f5e`
- [Summary CSV](../data/manifests/pilot-victim-economics-summary-20261028T132550546202Z.csv) — SHA-256 `40ac9747634c0db29ab1aecb9139606b5a4591ecdc5b93daf3ef9df8f9d43874`
- [Aggregate and limitations](../data/manifests/pilot-victim-economics-aggregate-20261028T132550546202Z.json) ? SHA-256 `17b58381adeef0e274ff83d6e303a275c613f4bbcf6fd83f8d2ff4ca9b7346d0`
- [Checkpoint plan and per-case replay reports](../data/raw/victim-economics-cf-witness-20261028T1318Z/plan.json)

