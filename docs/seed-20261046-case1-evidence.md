# Seed 20261046 — case 1 evidence

Date: 2026-10-29. Status: feasibility evidence only; excluded from confirmatory analysis.

## Case and scope

- Case: `RPC13026211_18474157`, Ethereum block 13,026,211, COMP/WETH canonical Uniswap V2 pair.
- Frozen victim: `0x1847415721b7210d15df4c7e2a5379b62379555461cf9919300c67d548ed0b65`, one-hop `swapExactETHForTokens`, 4.5 ETH input.
- The parent-state scope review verified canonical factory/pair identity, the victim's one-hop exact-input route, and ordinary transfer behavior for COMP and WETH. This is a candidate triple; suspect membership does not establish attacker identity or intent.
- Scope evidence: [`RPC13026211_18474157.scope.json`](../data/manifests/RPC13026211_18474157.scope.json).

## Original and remove-suspects replay

- Original replay: `ORIGINAL_REPLAY_MATCHED`, 339/339 transactions. Hashes, transaction trie root, headers, receipt status, gas, cumulative gas, ordered logs, and the victim's output Transfer amount matched. The report still has `INSUFFICIENT_EVIDENCE` for a sandwich verdict; consensus and end-of-block state-root validation are outside this comparison.
- Remove-suspects branch: `COUNTERFACTUAL_REPLAYED`, 337/337 retained transactions valid through the full block; the victim succeeded.
- At the victim boundary, the original output was 31.094439374631062769 COMP and the remove-suspects output was 31.249911571469813947 COMP, a difference of +0.155472196838751178 COMP. This is an intervention-specific execution delta, not a loss finding or sandwich label.

## Independent victim-boundary economics

Offline replay against the saved witness produced complete balance observations for both branches. Input spend, output balance change, output Transfer log, sender's ETH balance change, and gas reconcile on each side.

| Measure | Original | Remove-suspects |
|---|---:|---:|
| ETH input | 4.5 ETH | 4.5 ETH |
| COMP received | 31.094439374631062769 COMP | 31.249911571469813947 COMP |
| Gas used | 97,384 | 107,800 |
| Victim gas fee | 0.00340844 ETH | 0.003773 ETH |
| Amount-out minimum | 31.094439374596829798 COMP | 31.094439374596829798 COMP |

The output delta is not converted to a common numeraire. Token prices, actor ownership, and attacker profit are not established here. Machine output: [`pilot-victim-economics-cases-20261029T122302260369Z.jsonl`](../data/manifests/pilot-victim-economics-cases-20261029T122302260369Z.jsonl) and [`pilot-victim-economics-aggregate-20261029T122302260369Z.json`](../data/manifests/pilot-victim-economics-aggregate-20261029T122302260369Z.json).

## Parent proof and baseline gate

An EIP-1186 proof for pair storage slot `0x8` verified against the pinned parent state root (4 read-only RPC calls). Reserves at parent: `7665.455507962861115006 COMP` and `1096.030730515088488556 WETH`. Proof bundle: [`20261029_RPC13026211_18474157_parent_reserves`](../data/raw/20261029_RPC13026211_18474157_parent_reserves/).

The pool-event baseline was attempted with those proof-backed reserves and the complete original EVM replay. It failed the original-event reproduction gate: predicted output `19102362452591789715` raw COMP versus observed `19102362449999998976` raw COMP. The comparator therefore produced no model-vs-EVM result; the failed gate is recorded in [`pool-event-v1-gate-audit`](../data/manifests/rpc-holdout-seed-20261046-RPC13026211_18474157-pool-event-v1-gate-audit.json). No tolerance was added to force a match.

## Provenance

- Bundle: [`20261029T114445228802Z_RPC13026211_18474157_89bb6c1e`](../data/raw/20261029T114445228802Z_RPC13026211_18474157_89bb6c1e/).
- Original report: [`report.json`](../artifacts/runs/20261029T114500389364Z_evm_original_d8f4613d/report.json).
- Remove-suspects report: [`report.json`](../artifacts/runs/20261029T121003683554Z_evm_remove_suspects_a80d79d3/report.json).
- Proof and economics artifacts are append-only and checksummed in their own manifests. Candidate was screened after a feasibility search and is not an independent confirmatory unit.
- No human labels are available. Two-person blind review remains outstanding; this report does not classify the case as a sandwich.
Review packets (checksums verified; both forms blank): [eview-packets-rpc-seed-20261046-v1](../data/research/holdout-2026-10/review-packets-rpc-seed-20261046-v1/).
