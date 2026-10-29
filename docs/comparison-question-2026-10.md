# Locked comparison question — `remove-suspects-v1`

Status: **question and estimand locked; no runnable published-method baseline identified in the bounded review**. A close removal/re-execution concept exists in the Bend-MEV product specification, but its public repository did not expose a runnable implementation at review time. This memo fixes what the current 30-case pilot answers and separates it from future method comparisons. It does not authorize a novelty claim.

## Research question

For each scope-verified, original-replay-matched pre-Merge Uniswap V2 case in the fixed pilot, what happens to (a) protocol validity through the registered full-block horizon and (b) the victim's status, gas, and state-derived token/native balance changes through the victim horizon when exactly the registered front/back suspect transaction hashes are removed and every other signed transaction is executed in its original relative order from the same parent state and block context?

This is a conditional intervention measurement. It does **not** estimate what would have happened in a world with no attacker, prove that the removed transactions belong to an attacker, or classify victim loss. The suspect hashes are analyst-supplied case inputs.

## Comparison conditions

| Role | Definition | Interpretation |
|---|---|---|
| `actual-v1` | Matched original full-block EVM replay using the pinned block transactions, parent-state witness, and block context. | Internal reference for the observed canonical execution; not a published-method baseline. |
| `remove-suspects-v1` | Remove exactly the registered two suspect hashes. Keep every other signed transaction, signed field, and relative order unchanged. Start at the same parent state/context. Do not repair nonce, funding, calldata, or order. | The project's intervention under study. A protocol-invalid branch remains an observed outcome. |
| External published-method baseline | None selected for this estimand. | Do not label a different intervention as a same-condition baseline. |

The existing pilot answers this question descriptively for its curated sample: 30/30 original replays matched; 29/30 remove-suspects branches are protocol-valid through the full-block horizon; all 30 victim horizons have state-derived balance observations, with the nonce-gap branch reported only through its successful victim. Report the two horizons and denominators separately. Token outputs across different assets are not added or averaged as one economic value.

## Reviewed methods and compatibility

| Source | Published operation | Relation to this question |
|---|---|---|
| [Remeasuring (2024)](https://arxiv.org/abs/2405.17944v2) | Structural sandwich detection and profitability analysis. The current partial reproduction checks Algorithm 4 structure only. | Does not remove suspects and replay the retained signed block transactions. Not a same-intervention replay baseline. |
| [Quantifying Blockchain Extractable Value (IEEE S&P 2022)](https://arxiv.org/abs/2101.05511) | Includes generalized replay that clones/replaces an unconfirmed transaction to front-run it. | Transaction replacement/front-running is distinct from deleting two included suspect transactions and preserving the remaining order. Relevant prior work, not the same estimand. |
| [Lechner, TU Wien (2024)](https://repositum.tuwien.at/handle/20.500.12708/202784) | Compares a transaction pair in normal and reverse order using transaction state changes; its method accounts for state changes of intervening transactions. | Order-dependency experiment, not remove-suspects replay. Assigned to separate `reorder-v1` work. |
| [The Origins of MEV (arXiv preprint, 2026)](https://arxiv.org/abs/2604.27979) | Attributes atomic-arbitrage opportunity creation by replaying an arbitrage transaction at alternative points in history. Evaluation is on Polygon atomic arbitrage. | Related counterfactual state replay, but different event, outcome, intervention, and chain sample. Not a direct baseline for victim impact after suspect removal. |
| [Permuting Transactions in Ethereum Blocks (arXiv, 2025)](https://arxiv.org/abs/2509.25415) | Permutes block transaction sequences and measures protocol violations, execution errors, and gas differences. | Useful context for order validity; it does not measure this project's remove-suspects victim outcome or reproduce a single front/victim pair treatment. |

The review therefore found several close counterfactual/reordering methods, but no runnable published method among these that uses this exact remove-suspects treatment and victim-horizon outcome. This is a bounded literature finding, not proof that no such work exists. The open-source [Bend-MEV PRD](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine) describes removing suspected transactions, re-executing the remaining block from pre-block state, and comparing victim output. The public [repository tree](https://github.com/SophonPrime/bend-mev) showed only documentation and project overview files at review time, so the PRD establishes prior concept, not a peer-reviewed or verified runnable baseline. Do not claim that the general removal/replay idea itself is novel.

## Locked outcomes and reporting rules

1. **Gate 0 — eligibility:** canonical Uniswap V2, one-hop exact-input victim, reviewed ordinary-transfer token, exact parent-state scope evidence, and matched original replay. Excluded or missing evidence stays in the denominator ledger with its reason.
2. **Primary validity outcome:** fraction protocol-valid through the full-block horizon, with `PROTOCOL_INVALID`, `MISSING_STATE`, execution revert, and complete branch reported separately. A revert is an EVM result, not block invalidity.
3. **Victim-horizon outcomes:** victim success/revert, gas used, input/output asset balance changes, native balance/gas reconciliation, and output versus `amountOutMin`. Report per case and per pilot stratum.
4. **Output contrast:** show raw within-case difference only when token and horizon match. Do not aggregate unlike tokens into a portfolio value or call a positive output difference “victim loss avoided.”
5. **Conclusion limit:** no sandwich label, actor linkage, intent, attacker profit, or victim-loss estimate without independent evidence and preregistered attribution and valuation criteria.

## Phase decision

This locks the project's own intervention question and a transparent comparison to `actual-v1`. Phase 2 is now **DONE for the documented pilot and related-baseline reproduction scope**: the pinned Lechner/T-RACE `overall` checker was run on all 30 selected pairs and audited. It reverses transaction order, so it remains a separate question from `remove-suspects-v1`; no same-intervention result or baseline failure is claimed. Phase 3 remains **NO-GO** for a novelty claim or new method until a reproducible limitation under aligned conditions, independent labels, and a testable improvement are established. See the [Lechner/T-RACE report](lechner-tod-pilot-20261028.md) and [research-gap decision](research-gap-decision-2026-10.md).
