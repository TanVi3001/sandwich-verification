# Single-case cached witness resume — 2026-10-28

Status: `DONE` for one case's original and remove-suspects replay; `PARTIAL` for the 30-case pilot. The other 29 original replays remain inconclusive. Final sandwich criteria and independent balance observations are not certified.

## Case and selection

The case is `RIS_54e54944d6ca_f11ebe5e`, block **12,969,206**, from the existing deterministic 30-case sample, in the `adjacent` stratum. The victim is a canonical Router02 one-hop `swapExactETHForTokens`, WETH to Super Heavy Booster 4 (`0xd0f57b427971ea60909a28648987141a81f8dc03`), with 0.5 ETH input. Source/runtime and parent-root scope evidence is recorded in the [scope sidecar](../data/manifests/RIS_54e54944d6ca_f11ebe5e.scope.json).

This case had the fewest remaining full-block transactions after its cached attempt: 154 of 170 were executed before the old 1,000-request cap. It was prioritized to check that cache reuse and a larger budget unblock replay. This priority is based on observed cache progress, not a fresh random sample or evidence of an attack.

No configured private archive endpoint or local node at ports 8545/8546 was found. The public MEVblocker and BlastAPI endpoints each returned root-valid account proofs and code for WETH and the output token at the exact pinned parent. These were short historical-capability checks, not provider uptime guarantees. The online run used MEVblocker with BlastAPI fallback. The [probe manifest](../data/manifests/RIS_54e54944d6ca_f11ebe5e.archive-probe-20261028T094656Z.json) records the checks.

## Execution evidence

| Run | Result | Executed/compared transactions | New witness RPC requests |
|---|---|---:|---:|
| Original with cache, cap 5,000 | `ORIGINAL_REPLAY_MATCHED` | 170/170 | 208 |
| Original offline reproduction | `ORIGINAL_REPLAY_MATCHED` | 170/170 | 0 |
| Remove-suspects offline | `COUNTERFACTUAL_REPLAYED` | 168/168 retained | 0 |

The resumed witness preserves every old cache entry and grows from 1,010 to 1,218 entries. The online original took about 117 seconds. It matches signed transaction hashes/senders, full transaction trie root, header hashes, receipt status, gas used, cumulative gas used, and ordered logs. The victim's output is decoded from the matched ERC-20 Transfer receipt log.

The matching original was recorded before creating the scope sidecar and executing the counterfactual. The branch removes exactly:

| Original index | Transaction hash |
|---:|---|
| 0 | `0xda76f32e8b5e704884e8b9d9e15a1cf21f271a020acea44b104d3d45a02fd331` |
| 2 | `0xdaa5541fca70cd7abf69f5e108e2b4904a08e93ba3eca4416239489c9fcaed74` |

The retained hash/index sequence was checked against all original block transactions excluding these two hashes. All 168 retained signed transactions execute in their original order: 167 succeed and one reverts. No nonce, funding, calldata, gas fields, or transaction ordering is repaired.

## Conditional victim output

| Observation | Original | Counterfactual |
|---|---:|---:|
| Victim receipt status | 1 | 1 |
| Victim gas used | 92,526 | 102,942 |
| Output token raw amount | 12639104034209435234002190325 | 13269089077748042865741952580 |

The output delta is **629985043538607631739762255 raw token units**, approximately **+4.9844122%** of original output. This is a log-derived effect of the specified removal intervention. Token/native balances independent of logs, end-of-block state root, PoW/consensus, ownership/intent, complete economics, and final sandwich criteria remain unchecked. The research verdict is `INCONCLUSIVE`.

## Reproduce offline

Run from the repository root with the stored local bundle and witness:

```powershell
uv run sandwich-verification replay-actual data/raw/20261028T033153109052Z_RIS_54e54944d6ca_f11ebe5e_a9a52b4f --offline --witness artifacts/runs/20261028T094712890881Z_evm_original_0e3ea329/state-witness.json --max-rpc-calls 0
uv run sandwich-verification replay-counterfactual data/raw/20261028T033153109052Z_RIS_54e54944d6ca_f11ebe5e_a9a52b4f artifacts/runs/20261028T094712890881Z_evm_original_0e3ea329 --offline --witness artifacts/runs/20261028T094712890881Z_evm_original_0e3ea329/state-witness.json --max-rpc-calls 0
```

The first online resume command and all input/output checksums are in the [resume manifest](../data/manifests/RIS_54e54944d6ca_f11ebe5e.resume-20261028T095235Z.json). The [current 30-case aggregate](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T095235Z.json) and [case snapshot](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T095235Z.jsonl) preserve the remaining 29 case results.

Recorded reports: [online original](../artifacts/runs/20261028T094712890881Z_evm_original_0e3ea329/report.json), [offline original](../artifacts/runs/20261028T094951125609Z_evm_original_eca26133/report.json), and [offline counterfactual](../artifacts/runs/20261028T094951300107Z_evm_remove_suspects_522cd9c4/report.json). Bundles, witnesses, and detailed run reports remain local under ignored data/artifact directories; the small manifest files preserve their hashes and locations.
