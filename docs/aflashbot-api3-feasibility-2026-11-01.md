# A Flashbot API3 feasibility replay — 2026-11-01

## Disposition

This post-hoc external-source case passed the source/runtime review, bounded local identity audit, canonical scope gate, full-block original replay, and gated `remove-suspects-v1` counterfactual. It remains exploratory feasibility only. It is not part of the random holdout, does not count toward sample-size or comparator targets, and does not establish a sandwich label, victim loss, attacker profit, common ownership, or intent.

The A Flashbot source uses detector heuristics related to prior published work. Its role assignments remain hypotheses. The case was selected after inspecting candidate and token frequencies; it is not a probability sample.

## Candidate and independence checks

- Source: A Flashbot in the Pan (ACM IMC 2022), pinned commit `c94ac4b70c5e2cc0683dee31062cb0468810898a`.
- Source row: `sandwich_results.json` line `211,399`, SHA-256 `124c8bc0726cfa8f0c4df00dd7c4a6ac63d98b6fdcd53b2c5a5caf962e7630e1`.
- Deterministic candidate key SHA-256: `0c5b751c591fb4a07551092941b9a7d50da12ee9ef29cf32e0ae980f20e0fd2d`.
- Block `11,548,270`, pair `0x4dd26482738be6c06c31467a19dcda9ad781e8c4`, path WETH → API3. Source role indices are 0, 49, and 56; each source transaction has a successful individual receipt and one Swap from the candidate pair.
- The updated prefilter excluded identities from prior local manifests before nomination. A separate case audit scanned 822 local manifests and found zero exact block/pool/signer/transaction hits and zero overlap with recorded block windows. This is bounded to local records and does not establish source-level label independence, latent ownership, or absence from unavailable datasets.
- The screen found 46 eligible API3 nominations, all in this one pool-connected component. The deterministic example is a feasibility case only; the rows are not 46 independent observations.

## Token scope evidence

Sourcify v2 reports `match` and `runtimeMatch=match` for API3. Reviewed `Api3Token` inherits OpenZeppelin ERC20 without overriding `transfer`, `transferFrom`, `_transfer`, or `_beforeTokenTransfer`. The inherited transfer path moves the exact amount and emits `Transfer`; DAO-gated minting and caller-authorized burning are separate operations. No fee, pause, blacklist, or conditional ordinary-transfer hook was found. Expected runtime code hash: `0x56112270fbacead5b802fd6851819f743230fa3140464d8bfdf1b79cf6a9d284`.

The discovery screen was generated under registry `2026-11-01.2`, where API3 was still unregistered. API3 was then added in [`2026-11-01.3`](../data/manifests/token-scope-registry-2026-11-01.3.json) for this exploratory scope/replay only. This does not retroactively alter the pre-existing confirmatory frame.

The parent-state witness confirms canonical Router02, canonical Uniswap V2 factory/pair relation, the reviewed pair runtime, and parent-root code hashes for WETH and API3. The victim is a successful one-hop exact-input `swapExactETHForTokens`; its API3 Transfer equals the pair Swap output.

## Replay and counterfactual

The full-block original replay matched all **245/245** transactions and receipts. It compared signed transaction hashes/senders, transaction trie root, header hashes, receipt status, gas used, cumulative gas, ordered logs, and victim output decoded from the matched Transfer log. The victim succeeded and used 112,364 gas. Consensus, end-of-block state root, and independent token/native balance checks were not performed. The bundle is marked `PARTIAL` because raw transaction bytes were not requested; the 245 transaction objects and receipts suffice for the recorded full-block replay comparison.

Only after the original match, the remove-suspects branch removed source candidates at indices 0 and 56 and kept the other 243 signed transactions in their original order. The full resolved branch completed, and the victim succeeded using 112,364 gas.

| Measurement | Original | Remove-suspects branch |
|---|---:|---:|
| Victim status | success | success |
| Victim gas used | 112,364 | 112,364 |
| API3 output from replayed Transfer log | 4,534.340148166844515829 | 4,534.289089947645731857 |

The branch output difference is **−0.051058219198783972 API3** (18 decimals), about **−0.0011260%** relative to original. This is the conditional output change for the exact removal intervention. Token balances were not independently reconciled. No economic valuation, realized loss/profit, ownership, intent, or sandwich label is established. Verdict remains `INCONCLUSIVE` / `INSUFFICIENT_EVIDENCE`.

## Proof-backed pool-event v1 comparison

An EIP-1186 proof verified canonical pair storage slot 8 against the same parent state root. Initial reserves were 633,870,813,544,101,656,086,680 API3 and 1,762,693,935,056,986,023,207 WETH. The pool-event v1 baseline reproduced both observed target-pair swaps through the victim, including their outputs and Sync reserves.

Under its fixed-input intervention, pool-event v1 predicts **4,556.941153186739318786 API3** at the victim; the full-EVM removal branch produced **4,534.289089947645731857 API3**. Their absolute method difference is **49.9567 bps** of original output, below the 100 bps materiality threshold. The effect directions disagree: full EVM is −0.051058219198783972 API3; pool-event v1 is +22.601005019894802957 API3. Both branches clear `amountOutMin`, so there is no minimum-output status disagreement. The comparison is explicitly excluded from confirmatory analysis because this post-hoc case was already examined. The pool model holds observed target-pair inputs fixed and does not model router execution, token behavior, nonce validity, gas, or whole-block execution; its disagreement is not a loss or sandwich finding.

## Artifacts and reruns

- Discovery screen and deterministic candidates: `data/manifests/aflashbot-unregistered-token-residual-screen-20261101.json`; recreate with `uv run python scripts/screen_aflashbot_unregistered_tokens.py`.
- Source/runtime archive: `data/manifests/token-source-runtime-review-20261101T123045Z.json` and `data/research/token-sources/sourcify-candidate-0b38210e-20261101T123045Z/`.
- Candidate, scope input/result, and independence audit: `data/manifests/aflashbot-api3-feasibility-20261101.jsonl`, `data/manifests/aflashbot-api3-scope-input-20261101.jsonl`, `data/manifests/aflashbot-api3-scope-20261101.jsonl`, and `data/manifests/aflashbot-api3-independence-audit-20261101.json`.
- Original result: `data/manifests/rpc-case-replay-20261101T124614Z-AF_IMC22_API3_11548270_1d2a5d32.json`.
- Counterfactual result: `data/manifests/rpc-case-counterfactual-20261101T124630Z-AF_IMC22_API3_11548270_1d2a5d32.json`.
- Parent reserve proof: `data/raw/20261101T125012Z_AF_IMC22_API3_11548270_1d2a5d32_parent_reserves/parent-reserves.json` (raw proof checksum `a4cbd9a47d73e441312f196193a4da69bd57f092e24dde187b933df7223196de`). Pool-event comparison: `data/manifests/aflashbot-api3-pool-event-comparison-20261101.json`.
- Bundle is under ignored `data/raw/20261101T123537890405Z_AF_IMC22_API3_11548270_1d2a5d32_df97be7d/`; EVM reports are under `artifacts/runs/20261101T123546370845Z_evm_original_34dffae8/` and `artifacts/runs/20261101T124618274648Z_evm_remove_suspects_7b60c1bf/`.
- Replay the original before any removal branch with `uv run python scripts/replay_scoped_rpc_candidate.py --pool data/manifests/aflashbot-api3-feasibility-20261101.jsonl --scope data/manifests/aflashbot-api3-scope-20261101.jsonl --case-id AF_IMC22_API3_11548270_1d2a5d32 --max-transactions 1000 --max-rpc-calls 5000 --no-counterfactual`.
- The reserve proof was created with `uv run python scripts/prove_v2_parent_reserves.py --case data/manifests/aflashbot-api3-pool-event-case-20261101.json --scope data/manifests/AF_IMC22_API3_11548270_1d2a5d32.scope.json --witness data/raw/AF_IMC22_API3_11548270_1d2a5d32.witness.json`; then `scripts/compare_pool_event_baseline.py` consumed the matched original report, the removal output sidecar, amountOutMin, and that proof. The saved comparison JSON contains all input hashes.

## Research gate status

This exploratory case adds zero to the 385 primary, 291 external, or 169 effective-comparator targets and does not contribute to nonce-dependency or precision/power estimates. No blind annotations were generated or returned. Two distinct human reviewers remain an unresolved external requirement; Phase 4 remains **NO-GO**.
