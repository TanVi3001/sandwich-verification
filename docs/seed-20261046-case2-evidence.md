# Seed 20261046 — case 2 evidence

Date: 2026-10-29. Status: feasibility evidence only; excluded from confirmatory analysis.

## Case, scope, and replay

- Case: `RPC13056927_bd6e3a7c`, Ethereum block 13,056,927, SUSHI/WETH canonical Uniswap V2 pair.
- Victim: one-hop `swapExactTokensForETH`, 948.677780036064892666 SUSHI input; output recipient is also the sender.
- Scope verified the pair/factory and ordinary-transfer token behavior. Suspect hashes remain hypotheses, not attacker labels.
- Original replay matched all 463/463 transactions. The remove-suspects full-block branch executed all 461 retained transactions validly; the victim succeeded at index 10 in both branches.
- The generic replay report marked output comparison unavailable because its automatic comparator only recognized ERC-20 Transfer output. This case unwraps WETH to native ETH and emits WETH `Withdrawal` instead.

## Native output and victim economics

The victim step in each branch contains exactly one canonical WETH `Withdrawal` from Router02. The original event amount equals the scope-sidecar output; the counterfactual event is from the complete valid EVM branch. Corrected offline victim-boundary replay then reconciled both native balances, SUSHI input spend, Withdrawal output, and gas.

| Measure | Original | Remove-suspects |
|---|---:|---:|
| SUSHI input | 948.677780036064892666 SUSHI | 948.677780036064892666 SUSHI |
| ETH output | 4.009993538846749504 ETH | 4.221045265540569989 ETH |
| Gross output difference | — | +0.211051726693820485 ETH |
| Gas used | 104,257 | 113,237 |
| Gas fee | 0.005461698704302877 ETH | 0.005932132865698657 ETH |
| Fee difference | — | +0.000470434161395780 ETH |
| Same-account net balance difference after gas | — | +0.210581292532424705 ETH |

Both outputs exceed the signed `amountOutMin`. These are victim-specific replay measurements, not attacker profit or a sandwich conclusion. No USD valuation, ownership, or intent is established.

Machine economics: [`pilot-victim-economics-cases-20261029T124231435728Z.jsonl`](../data/manifests/pilot-victim-economics-cases-20261029T124231435728Z.jsonl). Native output audit: [`native-output-comparison`](../data/manifests/rpc-holdout-seed-20261046-RPC13056927_bd6e3a7c-native-output-comparison.json).

## Proof-backed pool-event baseline

The EIP-1186 proof for pair storage slot `0x8` verified against the parent state root (4 read-only RPC calls). The fixed-input pool-event baseline reproduced all observed pair swaps through the victim and the counterfactual output exactly: 4.221045265540569989 ETH, 0 bps difference from the full EVM branch. Its result is `PROOF_BACKED_EXPLORATORY_EXCLUDED` because this feasibility case was inspected before comparison; the model does not execute router, token, gas, nonce, or whole-block behavior.

- Parent proof: [`20261029_RPC13056927_bd6e3a7c_parent_reserves`](../data/raw/20261029_RPC13056927_bd6e3a7c_parent_reserves/).
- Comparator result: [`pool-event-v1-exploratory`](../data/manifests/rpc-holdout-seed-20261046-RPC13056927_bd6e3a7c-pool-event-v1-exploratory.json).

## Review status

Two source-blinded, role-unlabeled packets are prepared for the case, with distinct blind IDs and blank forms. No human labels have been returned; two-person independent review remains outstanding. This candidate is feasibility evidence and is not a confirmatory holdout unit.
Review packets (checksums verified; both forms blank): [eview-packets-rpc-seed-20261046-RPC13056927-v1](../data/research/holdout-2026-10/review-packets-rpc-seed-20261046-RPC13056927-v1/).
