# Case 4 evidence ? RPC14856486_ab75600d

This is post-hoc feasibility evidence from the 2026-10-29 seed-20261046 continuation. The candidate passed the reviewed source/runtime scope gate for canonical Uniswap V2 CRV/WETH, a one-hop exact-input Router02 victim, and ordinary observed token transfers. It is linked to an existing eight-case connected component, so it adds **zero** independent holdout units and is excluded from confirmatory analysis.

## Replay and intervention

- Canonical block `14,856,486`, block hash `0x9f0aeb1805762880d1924a92dc90cd75590a0b238728bb70adc24764a9f2f57a`; parent state root `0xfcabae22b27735a7dd6012b0c0e7b087cabc9361fc9bfdeaff832b1064d2e24e`.
- Original EVM replay matched all `195/195` transaction observations. Report: [`original report`](../artifacts/runs/20261029T133439484961Z_evm_original_24cb9959/report.json); bundle manifest: [`bundle`](../data/raw/20261029T130503680635Z_RPC14856486_ab75600d_20d0307d/manifest.json).
- After the original match, the `remove-suspects-v1` branch removed the two frozen suspect hashes and executed all `193` retained transactions validly. The victim remained successful. Report: [`counterfactual report`](../artifacts/runs/20261029T133605198429Z_evm_remove_suspects_02305b64/report.json).
- Parent pair slot-8 reserves were verified against the pinned parent root: `301.319505841199330484 WETH` and `435010.627317399560244528 CRV`. See [proof sidecar](../data/manifests/RPC14856486_ab75600d.parent-reserves.json) and [raw proof](../data/raw/20261029T133659Z_RPC14856486_ab75600d_parent_reserves/eth_getProof.json).

## Victim-boundary result

The victim spends `3,500 CRV` in both branches. The original output is `2.372669959104276332 ETH`; the valid removal branch returns `2.397842897025639362 ETH`, a gross output difference of `+0.025172937921363030 ETH`. Both amounts are independently represented by exactly one canonical WETH `Withdrawal` in the corresponding successful victim step, and both exceed the signed `amountOutMin` of `2.372665546606870149 ETH`.

Input balance, output balance, native balance, and gas reconcile at the victim boundary in both branches. Original gas is `105,357` (`0.0041299944 ETH`); removal-branch gas is `115,773` (`0.0045383016 ETH`), an additional `0.0004083072 ETH`. Because the sender is also the recipient, the same-account native balance-change difference is `+0.024764630721363030 ETH` after gas. This is transaction-boundary accounting, not a common-numeraire victim-loss estimate; no attacker profit, common ownership, intent, or sandwich label follows from it.

Machine records: [native output comparison](../data/manifests/rpc-holdout-seed-20261046-RPC14856486_ab75600d-native-output-comparison.json), [victim economics row](../data/manifests/pilot-victim-economics-cases-20261029T133941941954Z.jsonl), and [pool-event comparison](../data/manifests/rpc-holdout-seed-20261046-RPC14856486_ab75600d-pool-event-v1-exploratory.json). The proof-backed pool-event recurrence reproduced all original target-pair swaps through the victim (`2/2`) and predicted the same removed-branch output as full EVM (`0 bps` difference). It is explicitly exploratory and excluded from confirmation because the case was selected post hoc and overlaps an existing component.
