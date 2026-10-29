# Phase 3 bounded gap and label review — 2026-10-28

Status: **DONE for this bounded review. Phase 3 decision: NO-GO for a novelty claim or a new Phase 4 method.** This is an evidence review, not a systematic literature review and not a sandwich-classification result.

## Question reviewed

Does the reviewed prior work include a reproducible method that removes exactly registered sandwich suspects from an included pre-Merge block, re-executes all retained signed transactions in original relative order from the same parent state, and compares victim output at the victim horizon? Can the nonce-gap case establish a meaningful excluded population for a new method? What label/evaluation rules are needed before making a sandwich claim?

## Bounded search method and limits

Review date: 2026-10-28. The search was limited to targeted web/GitHub/arXiv queries and the technical sources already pinned in the project's [related-work map](related-work.md), [comparison question](comparison-question-2026-10.md), and Phase 2 reproduction reports. Queries included:

- `Ethereum blockchain remove transaction replay block counterfactual victim`
- `Ethereum sandwich attack counterfactual remove front-run back-run transactions replay victim output research paper`
- `remove re-execute victim outputs MEV counterfactual sandwich transactions paper`
- `counterfactual sandwich attack victim output Ethereum replay remove transactions`

The inspection covered the Bend-MEV PRD and repository tree; ZeroMEV technical documentation; SandWatch repository/data description; and nearby replay, sandwich detection, transaction-order-dependence, and block-permutation sources listed in the project map. This did not search every scholarly index, exhaustively snowball citations, inspect every related paper's full artifacts, or establish absence across all literature. The finding below is deliberately bounded.

## Prior-art findings

| Source | Relation to exact intervention and victim horizon | Status in this review |
|---|---|---|
| [Bend-MEV PRD](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine) | Explicitly proposes removing suspected MEV transactions, replaying the remainder from pre-block state, and comparing victim outputs. This is a close conceptual match to the high-level operation. | Product specification, not a peer-reviewed experimental method. At review time the [public repository tree](https://github.com/SophonPrime/bend-mev) showed one commit and only a `docs` folder, README, license, and ignore file; no runnable simulator, dataset, or verified result was available. Treat as prior concept, not as an implemented baseline. Its existence narrows the novelty claim: do not claim the removal/replay idea itself is new. |
| [ZeroMEV technical description](https://github.com/zeromev/zeromev.github.io/blob/main/technical.md) | Classifies and quantifies sandwiches, with methods modified from `mev-inspect-py` and separate profit calculation. No matching remove-suspects replay was identified. | Potential external candidate/weak-label source only. Its documented method is not independent gold truth and not a same-intervention baseline. A stable API endpoint/schema was not pinned in this review. |
| [SandWatch repository and dataset description](https://github.com/fduwch/SandWatch) | Supplies detector code/data links, but no matching victim-horizon remove-suspects experiment was identified. | Candidate/weak-label source only. The repo describes labeled graphs and mempool logs and says benchmark comparison data is derived from EigenPhi; this does not establish independent ground truth. |
| [Remeasuring the Arbitrage and Sandwich Attacks of MEV](https://arxiv.org/abs/2405.17944v2) | Structural sandwich detection and profitability analysis; current project reproduction covers only selected-triple structural predicates. | Related detection/profit method, not a replay-after-removal baseline. |
| [Quantifying Blockchain Extractable Value](https://arxiv.org/abs/2101.05511) | Generalized replay clones/replaces an unconfirmed victim transaction to study front-running. | Related counterfactual replay, different intervention and estimand. |
| [Lechner/T-RACE](https://repositum.tuwien.at/handle/20.500.12708/202784) | Reverses an ordered transaction pair and measures state dependence. Current fixed pilot run reports `TOD` on 30/30 selected pairs. | Reordering experiment, not removal; not a direct comparator. |
| [Permuting Transactions in Ethereum Blocks](https://arxiv.org/abs/2509.25415) | Studies broader block permutations and protocol/execution effects. | Related validity context, not exact suspect removal or victim-output treatment. |
| [Geth-based real-time sandwich detection (2024)](https://link.springer.com/article/10.1007/s10791-024-09445-6) | Defines and detects transaction triples from block patterns. | Detection system, not same-intervention replay comparison. |

### Bounded conclusion

No *runnable, reproducible published-method baseline* matching both the exact remove-suspects intervention and victim-horizon outcome was identified in this review. A similar removal/replay concept is present in the Bend-MEV PRD, so the contribution cannot be framed as inventing that general idea. This is not an exhaustive absence claim, and there is no evidence that the reviewed methods fail under the project's exact condition.

## Independent labels and frozen criteria

The review found candidate labels, not a verified independent gold-label corpus. ZeroMEV documents dependence on methods modified from `mev-inspect-py`; SandWatch documents benchmark data derived from EigenPhi. These sources may widen candidate discovery and provide weak-reference sensitivity checks, but they must not be the positive/negative truth set for reported precision/recall.

The future label and evaluation criteria are now frozen in [Independent labeling and evaluation protocol v1](labeling-protocol-2026-10.md). It requires blinded double adjudication, separates structure/account linkage/asset flow/net economics/victim effect, distinguishes `UNKNOWN` from a negative, prices full actor flows in a common block-time numeraire with cost and uncertainty accounting, and reserves `SANDWICH_CONFIRMED` for cases satisfying every required axis. The existing pilot was already inspected, so it is excluded from confirmatory evaluation. No new labels were fabricated during this review.

## Nonce-gap case adjudication

Case `RIS_cbc566ae5cb2_f9382bce` is block 11,603,106. The hash-pinned source bundle confirms:

- removed suspect at original index 11: sender `0x3c30d6de682a10a849796dcf1ea32b206049581f`, signed nonce `0x2f7f` = 12,159;
- first retained transaction rejected at original index 107: same sender, signed nonce `0x2f80` = 12,160;
- the parent nonce is 12,159, and the transaction consuming that nonce was removed.

Thus the first post-victim gap is directly caused by the registered removal. The branch successfully executes the victim at index 99, then cannot execute the complete original-order retained sequence. Under the frozen treatment this is an expected `PROTOCOL_INVALID` outcome, not a replay-engine failure. The victim output comparison remains measurable through index 99; its prefix-only delta is `-15,925,496,876,274,060,721` raw units (`-0.0340476%` relative to original). That is not a full-block valid counterfactual, not an economic loss finding, and is excluded from the 29 complete-branch aggregate. Evidence and checksums are in the [case follow-up](pilot-case-nonce-gap-followup.md) and [sidecar](../data/manifests/RIS_cbc566ae5cb2_f9382bce-partial-victim-prefix-20261028.json).

### Is nonce-gap a research group?

Not on current evidence. The case belongs in a protocol-validity outcome stratum for `remove-suspects-v1`, but it is not excluded from victim-horizon measurement because the gap occurs after the victim. It is one observation in a curated sample of 30, not an estimate of population incidence and not evidence of a recurring excluded subgroup. Repairing its nonce or removing dependent transactions would define a different treatment. A separately named dependency-closure intervention could be studied later, but the current case cannot justify it as a method contribution.

## Decision and next step

**Phase 3 review: DONE. Phase 3 gap decision: NO-GO. Phase 4 method/novelty work: do not start from the present evidence.** The project can currently be positioned as replay and conditional-measurement engineering with fully disclosed estimand and limitations. The bound review found a conceptually similar product specification, no direct runnable baseline, no independently adjudicated labels, and no demonstrated repeated nonce-gap group.

Next pipeline gate: run a pre-registered independent holdout study using the frozen label protocol. First perform a power/precision calculation, then assemble a time- and pool/actor-separated candidate set, pin the external candidate snapshots and primary chain evidence, and obtain blinded double labels before comparing project outputs. In parallel within that same pre-registered sample, count nonce-dependency failures by stratum and report confidence intervals. Reopen Phase 4 only if that evidence shows a reproducible limitation or a meaningful, recurring group and a testable intervention that addresses it. Until then, preserve all case verdicts as `INCONCLUSIVE`.
