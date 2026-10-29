# Seed 20261046 — case 3 evidence

Date: 2026-10-29. Status: feasibility evidence only; excluded from confirmatory analysis.

## Case and scope

- Case: `RPC14249223_d78e18b9`, Ethereum block 14,249,223, LINK/WETH canonical Uniswap V2 pair.
- The victim is a one-hop exact-input `swapExactETHForTokens` transaction at index 78, with 71.5 ETH input. The two suspect hypotheses are at indices 77 and 79.
- The parent-root scope gate verified the canonical factory/pair, source/runtime ordinary-transfer behavior, and matching parent-state code proofs. This does not identify an attacker or establish intent.
- This case shares a connected component with `RPC15098161_c92e22f2` through the same LINK/WETH pair. It is therefore not an independent holdout unit.
- Scope evidence: [`RPC14249223_d78e18b9.scope.json`](../data/manifests/RPC14249223_d78e18b9.scope.json); component audit: [`combined seed audit`](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2-audit.jsonl).

## Original and remove-suspects replay

- Original replay matched all 263/263 transactions. At the victim step, status was 1, gas used was 109,018, and the five ordered logs matched the canonical receipt.
- The full-block `remove-suspects-v1` branch executed all 261 retained signed transactions and remained protocol-valid. This means the branch completed; it does not mean the victim succeeded.
- The victim reverted in that branch with `UniswapV2Router: INSUFFICIENT_OUTPUT_AMOUNT` at original index 78. No output was emitted, so there is no paired output delta and no valid pool-event-versus-EVM output comparison for this case.

## Victim-boundary economics

Offline replay against the saved parent-root witness produced complete before/after balance observations for both executions. Original input, output, Transfer log, native balance, and gas reconcile. In the removal branch, the victim's 71.5 ETH value and LINK output were rolled back; its gas fee remains.

| Measure | Original | Remove-suspects victim step |
|---|---:|---:|
| Victim status | success | reverted |
| ETH input | 71.5 ETH | 71.5 ETH value rolled back |
| LINK balance change | +12,797,581,046,228,358,572,937 raw | 0 |
| Gas used | 109,018 | 31,477 |
| Gas fee | 0.007385703136865690 ETH | 0.002132489842403285 ETH |
| `amountOutMin` | 12,797,581,046,228,358,572,937 raw | not satisfied; transaction reverted |

The original observed output is at the exact minimum-output threshold. The remove-suspects observation is a failed victim execution, not a comparable output quote. No USD valuation, ownership, attacker profit, or victim-loss conclusion follows from these figures.

The pair's slot-8 reserve proof was also verified against the pinned parent root (4 read-only RPC calls): `473085.202381383613127357 LINK` and `2581.764195556620368878 WETH`. The proof is recorded in the [parent-reserve manifest](../data/manifests/RPC14249223_d78e18b9.parent-reserves.json). The pool-event comparator was not run because the EVM victim reverted, leaving no paired output observation to compare.

Machine result: [`economics case row`](../data/manifests/pilot-victim-economics-cases-20261029T131259589905Z.jsonl), [`economics aggregate`](../data/manifests/pilot-victim-economics-aggregate-20261029T131259589905Z.json). The economics implementation now treats reverted `value` as rolled back and reconciles the sender's gas-only balance change; see the code change in [`replay_victim_economics.py`](../scripts/replay_victim_economics.py).

## Provenance and limits

- Bundle: [`20261029T123717523431Z_RPC14249223_d78e18b9_c12a0667`](../data/raw/20261029T123717523431Z_RPC14249223_d78e18b9_c12a0667/).
- Original report: [`report.json`](../artifacts/runs/20261029T123729410676Z_evm_original_b52b9fe7/report.json).
- Remove-suspects report: [`report.json`](../artifacts/runs/20261029T130421139376Z_evm_remove_suspects_abf5aa4e/report.json).
- The victim-boundary offline runs are `20261029T131021338801Z_evm_original_0f193baf` and `20261029T131028530461Z_evm_remove_suspects_5e4222f8`.
- Two separate source-blinded reviewer packets with blank forms are prepared in [`review-packets-rpc-seed-20261046-case3-v1`](../data/research/holdout-2026-10/review-packets-rpc-seed-20261046-case3-v1/). They are unassigned because no reviewer identities are available; no labels are recorded.
- The report's verdict remains `INCONCLUSIVE`. Replay completion does not establish a sandwich label, intent, common ownership, or economic harm.
- No reviewer labels are available. This case is exploratory and does not count as an independent completed holdout observation.
