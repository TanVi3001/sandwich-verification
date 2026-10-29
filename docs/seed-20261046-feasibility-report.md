# Seed 20261046 — replay and evidence report

Date: 2026-10-29. This is feasibility evidence. Seed membership and replay results do not supply human ground truth.

## Summary

The combined audit for seeds `20261043`–`20261048` maps 14 candidates into five connected components. Seed `20261048` adds no new component. Among the four scope-passed cases in seed `20261046`, only COMP/WETH `RPC13026211_18474157` adds a new component after cross-seed linkage. The other three share a pool component with previously screened cases. The full frame and linkage evidence are in the [combined seed audit](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2-audit.jsonl) and [summary](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2.json).

## Case outcomes

| Case | Original replay | Remove-suspects branch | Victim/economics result | Baseline status | Independent new unit? |
|---|---|---|---|---|---|
| `RPC13026211_18474157` COMP/WETH | Matched 339/339 | 337 retained transactions valid; victim succeeded | Both victim-boundary balances and gas reconcile; output delta is +0.155472196838751178 COMP | Parent reserve proof verified; pool-event baseline failed original-event reproduction, so no comparison | Yes, one new connected component |
| `RPC13056927_bd6e3a7c` SUSHI/WETH | Matched 463/463 | 461 retained transactions valid; victim succeeded | Native ETH output was reconciled through WETH `Withdrawal`; gross delta +0.211051726693820485 ETH, net same-account balance difference after gas +0.210581292532424705 ETH | Proof-backed exploratory pool-event result matched the EVM victim output exactly | No; shared pool component with `RPC13065141_6558fa76` |
| `RPC14249223_d78e18b9` LINK/WETH | Matched 263/263 | 261 retained transactions valid through the full prefix; victim reverted | Original output/gas reconcile; removal-branch input and output rolled back and gas-only balance change reconciles. No output delta. | Parent slot-8 proof verified; comparator not run because the victim reverted | No; shared pool component with `RPC15098161_c92e22f2` |
| `RPC14856486_ab75600d` CRV/WETH | Matched 195/195 | 193 retained transactions valid; victim succeeded | Input/output balances and gas reconcile; gross ETH output delta +0.025172937921363030 ETH, net same-account native delta +0.024764630721363030 ETH | Proof-backed exploratory pool-event recurrence reproduced the original and removal output exactly | No; belongs to an eight-case connected component |

The case-specific evidence is in [case 1](seed-20261046-case1-evidence.md), [case 2](seed-20261046-case2-evidence.md), [case 3](seed-20261046-case3-evidence.md), and [case 4](seed-20261046-case4-evidence.md). Replay reports, immutable bundles, and checksum manifests are linked from those records.

### Case 4 replay completion and scope

Case 4 passed scope and now has a matched `195/195` original replay. Only after that gate passed, the full `remove-suspects-v1` branch completed with 193 retained transactions and a successful victim. A verified parent slot-8 proof supports the pool-event baseline, whose recurrence reproduced the original target-pair swaps and matched the full-EVM removal output. Both victim-boundary balance/gas records reconcile. It remains non-independent because it is linked to an existing eight-case component; the case and comparator are explicitly exploratory. Full details are in [case 4 evidence](seed-20261046-case4-evidence.md).

The replay uses the pinned complete block/receipt bundle and periodically saved witness. PublicNode and BlockReq rejected the parent proof request at block 14,856,485 with `distance to target block exceeds maximum proof window`; they were not used for this case. The proof was verified from the BlastAPI mainnet endpoint against the exact parent state root.

## Engineering corrections

- `replay_victim_economics.py` now treats a reverted transaction's `value` and ERC-20 input as rolled back, checks the gas-only native balance delta, and reports `REVERTED_GAS_ONLY_RECONCILED` when those balances reconcile.
- It no longer labels an output horizon when the counterfactual victim has no output to compare.
- EVM replay now atomically saves the verified parent-state witness after every 100 new RPC responses, so an interrupted run can reuse prior proofs. The case 4 original replay, removal branch, parent reserve proof, victim-boundary economics, and exploratory comparator are now complete. The witness writer was fixed to finalize a checkpoint atomically after periodic saves; case 4 validated this path.

These changes were exercised through the case 3 offline economics replay, the case 3 reserve-proof command, and the case 4 live original-replay attempt. The test suite was not run.

## Review and research status

Two separate blank source-blinded packets are prepared for case 3 in [`review-packets-rpc-seed-20261046-case3-v1`](../data/research/holdout-2026-10/review-packets-rpc-seed-20261046-case3-v1/). No reviewer identities are known and no human labels have been returned. Replay and feasibility work cannot substitute for two independent annotators.

The registered targets remain 385 completed primary cases and 291 completed external cases; the separate comparator plan requires 169 effective independent comparable cases. This batch contributes only one new independent component and zero human-labeled units; the completed case 4 is linked to a prior component. Phase 4 stays **NO-GO**. No result here establishes a sandwich label, common ownership, attacker profit, or victim loss in a common numeraire.
