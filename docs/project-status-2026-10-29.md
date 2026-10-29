# Project completion status — 2026-10-30

## Decision

The software and feasibility workflow are substantially implemented. The research project is **not ready to claim a validated research gap, estimate detector precision, make a population nonce-dependency claim, or submit results as a confirmed sandwich study**. Phase 2 is complete only within the documented pilot/baseline-reproduction scope. Phase 3's bounded prior-work review is complete, but its decision is **NO-GO for a novelty claim**. Phase 4 remains **NO-GO**.

## Work completed

- Reproducible repository, EVM replay backend, candidate screening, scope gates, checksum manifests, and artifact/report structure are in place.
- The 30-case pilot's original replays and documented baseline reproductions were audited; results and limits are recorded in the [Phase 2/3 decision](research-gap-decision-2026-10.md).
- The bounded major-venue and adjacent-work review is recorded in the [Phase 3 report](phase3-major-venues-review-20261029.md). Existing work is close enough that the project cannot claim general novelty for replaying/removing transactions.
- Machine feasibility runs include original and remove-suspects replays, parent-state reserve proofs, victim-boundary balance/gas reconciliation, and exploratory pool-event comparisons. Case55's complete artifact chain is summarized in the [case evidence](seed-20261055-case-evidence.md) and [full audit](../data/manifests/RPC15413917_cfac8b23.full-replay-audit.json). External shard case5 now also has a verified parent reserve proof and proof-backed exploratory comparator; details and its completion audit are linked in the [case evidence](seed-20261029-external-case5-evidence.md).
- Seven proof-backed pool-event comparisons are summarized in the [exploratory aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-20261029.json): six exact matches, one 46.46 bps difference, one effect-direction disagreement, no material-threshold crossings, and zero confirmatory effective cases. This is feasibility evidence, not a statistical sample.
- Public-RPC scan windows are checkpointed and checksum-audited. The expanded-registry series now covers seeds 20261096-20261100: 145,000 additional blocks, 2,582 Swap logs, and zero emitted candidates. Audits for seeds 96-100 report no internal or cross-scan window overlap. See the [seed96-97 report](seed-20261096-screening-report.md) and [seeds98-100 report](seed-20261098-100-screening-report.md), plus the reusable [audit script](../scripts/audit_rpc_candidate_windows.py). These post-hoc scans add no case and do not satisfy holdout targets.
- A bounded [independent candidate-source review](independent-candidate-source-review-20261030.md) found no additional source ready for admission. Candidate datasets found were synthetic, detector-derived, overlapping an existing case, or lacked a reproducible full-block candidate bundle. This is a bounded search outcome, not proof that no compatible source exists.
- Blinded packet structure and frozen annotation protocol exist. The prepared forms are blank; they are not reviewer results.
- A linked [working feasibility manuscript](paper-draft-feasibility.md) consolidates the evidence and is explicit that confirmatory claims are not supported.

## Gates still open

| Gate | Current state | What closes it |
|---|---|---|
| Primary holdout | 0 completed, independently human-labeled confirmatory cases toward 385 | Recruit independent cases under the registered sampling frame, deduplicate by block/signer/pool/transaction component, run scope/original gates, then obtain two independent labels per case |
| External arm | 0 completed, independently human-labeled confirmatory cases toward 291 | Collect an eligible source-independent arm under the frozen strata and the same replay/label process |
| Double-blind adjudication | 0 returned human labels | Two different qualified reviewers must fill separate blind packets; machine-generated labels cannot substitute |
| Comparator precision plan | 0 of 169 effective confirmatory cases | Enroll method-comparable cases prospectively, with the same intervention, horizon, and frozen outcome definitions |
| Research-gap decision | Bounded literature review complete; no demonstrated recurring limitation with independent ground truth | Complete the powered holdout, report uncertainty and exclusions, and show a reproducible consequential limitation under aligned conditions |
| Final sandwich/economics claims | No validated sandwich, ownership, intent, common-numeraire victim-loss, or attacker-profit conclusion | Preregister linkage/economics criteria and independently verify asset flow, costs, ownership evidence, and valuations |

## Reviewer availability

No reviewer identities were provided and no annotations were returned. The repository has blank, separate reviewer packets and a frozen [labeling protocol](labeling-protocol-2026-10.md); for example, the [seed55 packet pair](../data/research/holdout-2026-10/review-packets-rpc-seed-20261055-RPC15413917-v1/) is staged with separate blind IDs. The project cannot complete a human double-label gate by itself. Do not fill the forms with generated labels or treat the current case-level nonce audit as a population estimate. Until two different human reviewers are recruited, this gate must remain open.

## Interpretation and next gate

The automated case results answer a narrow counterfactual replay question. They do not prove attack roles, common ownership, intent, realized victim harm, or attacker profit. A replay that matches the historical block is necessary for this analysis, but it is not a scientific ground-truth label.

The next research gate is to arrange an independent labeling operation and complete the preregistered holdout collection. More post-hoc RPC scanning can add feasibility coverage but cannot close the reviewer or sampling-independence gates. If independent reviewers cannot be recruited, report the work as an engineering/measurement feasibility study and do not claim Phase 4 or a validated research gap.
