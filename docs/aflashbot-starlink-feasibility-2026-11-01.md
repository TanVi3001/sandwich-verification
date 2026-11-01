# A Flashbot StarLink feasibility replay — 2026-11-01

## Disposition

One post-hoc feasibility case from the pinned A Flashbot in the Pan artifact passed the current scope gate, matched a full-block original replay, and completed the project's `remove-suspects-v1` counterfactual. A subsequent manifest-wide independence audit found that the front-transaction signer overlaps prior case `RPC14098872_fdf474cb`; therefore this candidate **fails the signer-independence gate**. The replay is retained as a feasibility/engineering result only. It is not admitted to either random holdout, does not count toward sample-size targets, and does not establish a sandwich label, victim loss, common ownership, intent, or attacker profit.

This case became discoverable only after an exploratory expansion of the token source/runtime registry. The earlier aggregate-only audit correctly reported zero eligible cases under its then-frozen registry and pool filters. The result below is a separate post-hoc feasibility branch and does not revise that audit's denominators.

## Candidate source and leakage audit

- Source: A Flashbot in the Pan (ACM IMC 2022), repository commit `c94ac4b70c5e2cc0683dee31062cb0468810898a`; source artifact SHA-256 is recorded in `data/manifests/aflashbot-imc22-source-audit-20261101.json`.
- Source labels and front/victim/back roles are detector hypotheses. The paper reports detector heuristics related to prior work; this is not an independent ground-truth label source.
- The expanded-token preprocessing found 37 unique StarLink one-hop nominations satisfying the external block-window and pilot/pool prefilters. All 37 map to the same StarLink/WETH pair, so they form one pool-connected component. One case was chosen by the recorded deterministic minimum-SHA256 rule; it is a feasibility demonstration, not a random holdout observation.
- The selected victim is source JSONL line `648,092`; that raw line hashes to `8eb72a7b4c039b23a41e5bf359023db5c3415a98d762fbee0f140424aff778ce`. Its selection-key digest is `04cbdea0513f57ffa23209b8adc40fb60538a9552c439fc8b1c8e8dedcc3a833`.
- The manifest-level audit scanned 976 prior selection/scan manifests and 1,455,733 recorded block windows. It found no block-window overlap, no overlap with the exploratory pool exclusion set, and no exact block/pool/transaction collision. It did find one unique prior case with the same front signer: `RPC14098872_fdf474cb`. The four raw hits are duplicate records of that same case across frame/audit files. This signer collision disqualifies the candidate from independence. The audit is bounded to local manifests and does not infer latent ownership.
- Candidate: block `12,739,371`, block hash `0xc4fc6ea525676b817c86683bd123d27b98e0d5c54b20a6c17eaa6aeb88819d0c`, pair `0xa5e9c917b4b821e4e0a5bbefce078ab6540d6b5e`, path WETH → StarLink.
- The three source-role hashes occupy transaction indices 0, 1, and 2. Each individual receipt is successful and contains one Swap from this pair. The victim at index 1 calls canonical Router02 `swapExactETHForTokens`, is exact-input, and uses a one-hop path.

## Scope evidence

StarLink source is archived from Sourcify v2 with `exact_match` and `runtimeMatch=exact_match`. The reviewed source is OpenZeppelin ERC20-derived: ordinary `transfer` and `transferFrom` move the exact amount and emit `Transfer`; the transfer hook is empty. Runtime comparison accounts only for Sourcify's verified immutable reference, and the expected code hash is `0x576a27e817960897670108ca686de7a699ac2138544f4e8f6cce8819d9719230`.

At the candidate's parent state, EIP-1186 proof-backed calls verified canonical Router02 → canonical factory, the factory's pair lookup, pair factory/tokens, the reviewed Uniswap V2 pair runtime hash, and both token runtime hashes. The successful victim receipt's StarLink Transfer amount equals the output in the pair Swap event. The pinned parent state root is `0x8eed873fbf656848dafa3f2e1a826c139cfda660ab92f13bfac4c27f91921f80`.

## Replay and intervention

The full block bundle contains all 375 transactions and receipts. `ORIGINAL_REPLAY_MATCHED` compared all 375: transaction hashes/senders, transaction trie root, header RLP hashes, receipt status, gas used, cumulative gas, ordered logs, and victim output decoded from the matched Transfer log. No differences were reported. The EVM executed the full resolved prefix; block finalization, consensus, end-of-block state root, and independent historical token/native balance checks were not performed. The collector marks the bundle `PARTIAL` because raw transaction bytes were not requested; the transaction objects and checksum-covered receipts were nevertheless sufficient for the recorded full-block replay comparison.

Only after that match, `remove-suspects-v1` removed exactly the source-nominated transactions at indices 0 and 2 and kept the remaining 373 transactions in original order and with original signed fields. No nonce repair, account funding, calldata edits, or reordering occurred. The counterfactual full resolved prefix completed and the victim succeeded.

| Measurement | Original | Remove-suspects branch |
|---|---:|---:|
| Victim status | success | success |
| Victim gas used | 92,596 | 103,012 |
| StarLink output decoded from replayed Transfer log | 50,219,473,287.970676273460878419 | 52,705,034,033.914402153133343389 |

The branch output difference is **+2,485,560,745.943725879672464970 StarLink**, approximately **+4.9494%** relative to the original output. This is an intervention-specific output delta based on replayed logs. Token balances were not independently reconciled, and the token has 18 decimals; the large human-readable amount reflects the token's unit scale. No common-numeraire valuation, attacker net profit, ownership, intent, or sandwich label is established. The project verdict remains `INCONCLUSIVE` with `INSUFFICIENT_EVIDENCE`.

## Proof-backed pool-event v1 comparison

An EIP-1186 slot-8 proof verified the pair's initial reserves against the same parent state root. Pool-event v1 reproduced both observed target-pair swaps through the victim, including their outputs and Sync reserves. Under its fixed-input removal, it predicted the same victim output as full EVM: **52,705,034,033.914402153133343389 StarLink**, a 0 bps method difference. There was no effect-direction or `amountOutMin` status disagreement. This exact match supports only this case's narrow pool-event calculation. The result is excluded from confirmatory analysis because the candidate fails signer independence; it does not validate the baseline generally or restore holdout eligibility.

## Reproduction artifacts

- Token source/runtime review: `data/manifests/token-source-runtime-review-20261101T120315Z.json` and `data/research/token-sources/sourcify-candidate-8e6cd950-20261101T120315Z/`.
- Registry version used for exploratory scope: [`2026-11-01.2`](../data/manifests/token-scope-registry-2026-11-01.2.json). The current registry later advanced to `.3`; do not treat either addition as a retroactive amendment to the frozen confirmatory frame.
- Candidate input: `data/manifests/aflashbot-starlink-feasibility-20261101.jsonl`.
- Bounded independence audit: `data/manifests/aflashbot-starlink-independence-audit-20261101.json`; regenerate with `uv run python scripts/audit_aflashbot_starlink_independence.py`.
- Scope input/result: `data/manifests/aflashbot-starlink-scope-input-20261101.jsonl`, `data/manifests/aflashbot-starlink-scope-20261101.jsonl`, and `data/manifests/AF_IMC22_STARLINK_12739371_896f7fc6.scope.json`.
- Replay result and run record: `data/manifests/rpc-case-replay-20261101T122159Z-AF_IMC22_STARLINK_12739371_896f7fc6.json` and matching `rpc-case-replay-run-...json`.
- Counterfactual result: `data/manifests/rpc-case-counterfactual-20261101T122248Z-AF_IMC22_STARLINK_12739371_896f7fc6.json`.
- Parent reserve proof: `data/raw/20261101T125136Z_AF_IMC22_STARLINK_12739371_896f7fc6_parent_reserves/parent-reserves.json` (raw proof SHA-256 `371c591846e779a122c781f239ac3dc4de21bebdf4e94ae7f55ac13201b7641b`). Pool-event comparison: `data/manifests/aflashbot-starlink-pool-event-comparison-20261101.json`.
- Full bundle is under ignored `data/raw/20261101T120916041908Z_AF_IMC22_STARLINK_12739371_896f7fc6_1c818bd6/`; EVM reports are under `artifacts/runs/20261101T120927609480Z_evm_original_b96e7f75/` and `artifacts/runs/20261101T122230061653Z_evm_remove_suspects_b34d2e1a/`.
- Re-run the scope-qualified original from the collected source with `uv run python scripts/replay_scoped_rpc_candidate.py --pool data/manifests/aflashbot-starlink-feasibility-20261101.jsonl --scope data/manifests/aflashbot-starlink-scope-20261101.jsonl --case-id AF_IMC22_STARLINK_12739371_896f7fc6 --max-transactions 1000 --max-rpc-calls 5000 --no-counterfactual`.
- Recreate the pinned case/scope inputs with `uv run python scripts/register_aflashbot_starlink_candidate.py`. The recorded source line and selection key above identify the chosen source nomination; the 37-candidate pool calculation is post-hoc feasibility preprocessing. Re-run the removal branch from the matched original checkpoint with `uv run python scripts/replay_scoped_rpc_counterfactual.py --result data/manifests/rpc-case-replay-20261101T122159Z-AF_IMC22_STARLINK_12739371_896f7fc6.json --max-rpc-calls 5000`.

## Research gates

No blind reviewer annotations were generated or received. Two distinct human reviewers remain an external dependency. The case does not count toward the 385 primary / 291 external targets, the 169 effective comparator target, nonce-dependency estimates, or precision/power analysis. Phase 4 remains **NO-GO**.
