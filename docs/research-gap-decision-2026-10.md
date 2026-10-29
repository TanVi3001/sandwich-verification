# Research gap decision — 2026-10-28

**Supplemental literature check and paired-comparison protocol 2026-10-29:** The expanded major-venue review is in [phase3-major-venues-review-20261029.md](phase3-major-venues-review-20261029.md). It found no exact peer-reviewed match to the locked full-retained-transaction/victim-horizon protocol in the bounded screening, but several strong neighboring methods and a direct conceptual match in the Bend-MEV PRD. Novelty for replay/removal itself remains unsupported. A prospective internal [pool-event comparison protocol](pool-only-comparison-protocol-20261029.md) now defines a narrow full-EVM-vs-pool-state question and an exact planning case of 169 effective cases under a 5%-vs-10% material-disagreement scenario. The sole feasibility case now has a proof-backed, exactly matched pool-event result; it is still excluded from confirmation because it was examined before the protocol froze. The Phase 3 and Phase 4 decisions remain **NO-GO** pending independent holdout evidence and labels.

**Holdout update:** seed `20261034` added a checkpointed 100,000-block scan and one scope-passed candidate, but the candidate shared a signer with the pilot and was excluded before original replay. Eight later scans added 99,000 blocks and no candidates. A public BlastAPI endpoint supplied a valid parent proof for the existing independent case; its pool-event comparison matched full-EVM removal, but the case remains exploratory because its result was seen before protocol v1 froze. The [holdout audit](holdout-feasibility-audit-20261029.md) records proofs, scans, and remaining label/data gates.

## Decision

**Phase 2: DONE for the documented 30-case pilot and related-baseline reproduction scope. Phase 3: NO-GO for claiming novelty or starting a new Phase 4 method.**

**Completion-package update (2026-10-29):** The corrected-registry external shard case5 now has a parent-reserve proof and proof-backed exploratory pool-event comparison, after its original and removal replay gates passed. Across seven proof-backed exploratory comparisons, six match full-EVM output exactly and one differs by 46.4579 bps with a sign disagreement; none crosses 100 bps and the set has zero confirmatory effective cases. Seeds 90–95 added 24,000 sampled blocks and 115 Swap logs with no candidates. These results add feasibility evidence only and do not change the Phase 3/4 decision. See the [comparison aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-20261029.json), [case5 report](seed-20261029-external-case5-evidence.md), [scan report](seed-20261080-95-screening-report.md), and [working feasibility manuscript](paper-draft-feasibility.md).

The Phase 2 report now contains a pinned published method, exact reproduction commands, 30 per-case outcomes, source/input/output checksums, and a second-pass audit. The related method's intervention differs from the project's `remove-suspects-v1` intervention; that is documented as a separate question. No same-intervention published replay baseline was identified in the bounded review, so the report does not claim a direct method comparison or a baseline failure.

## Phase 2 evidence

- The fixed pilot contains 30 cases in three strata. Scope sidecars and original replays were verified for all 30; the project replay result remains 29 complete protocol-valid full-block remove-suspects branches and one nonce-gap branch. Victim-boundary balances/economics were measured for all 30.
- Remeasuring Algorithm 4's selected-triple structural predicates were reproduced on all 30 pilot-selected triples. Its profitability stage and independent detector performance were not reproduced.
- Lechner/T-RACE and `tod_checker` source revisions are pinned. The adapted `overall` run returned `TOD` on all 30 selected front/victim pairs (10/10 per stratum). The artifact audit passed all 30 case links, the 30 ordered block traces, 270 pair trace calls, 300 captured traces and 240 output files.
- T-RACE reverses a transaction pair and compares state changes. The project removes selected suspect transactions and retains the original order of all remaining signed transactions. They measure different interventions. The result is not evidence that either method is wrong under the other's question.
- The provider needed a narrow compatibility adapter for storage override formatting and sender-fee affordability data. Its raw traces and hashes are retained. Nine code-hash-only fields were all-zero placeholders without code bytes; no nonzero code hash lacked bytecode. These provider-specific limits are disclosed in the reproduction report.

See the [Lechner/T-RACE reproduction report](lechner-tod-pilot-20261028.md), its [manifest](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.json), [audit](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas-audit.json), [Remeasuring structural reproduction](baseline-reproduction-20261028.md), [30-case replay report](pilot-batch-20261028T120700493441Z.md), and [victim-boundary economics report](pilot-victim-economics-20261028T132550546202Z.md).

## Why Phase 3 remains NO-GO

- The 30-case sample was curated and has no independent ground-truth labels; its selected triples cannot provide precision/recall or prevalence.
- The 30/30 T-RACE `TOD` result measures order dependence of the selected pair, not sandwich structure, ownership, intent, or profit. T-RACE's attacker-gain/victim-loss property was true in only 1/30 pair outputs and is not an independent project verdict.
- The Remeasuring structural reproduction does not include its profitability stage. Complete attacker asset-flow, ownership linkage, common-numeraire net economics, and independent-client validation are still absent.
- The one protocol-invalid remove-suspects branch is an intervention-dependent nonce-gap outcome, not a replay-engine failure.
- No reproducible failure of prior work under an aligned intervention and outcome has been established, and no falsifiable improvement with an independent holdout is ready.

## Next evidence gate

Keep `remove-suspects-v1`, Lechner pair reversal, and the specified but not yet implemented `reorder-v1` experiment as separate questions and datasets. Before reopening a Phase 4 method claim:

1. Continue a bounded review for a published method using the same remove-suspects intervention and victim-horizon outcome. Record scope and search limits; do not state exhaustive absence.
2. If no direct method is found, define the scientific contribution around the measured replay/intervention question without treating Lechner or Remeasuring as same-condition baselines.
3. Preregister actor linkage, asset-flow, cost, economic valuation, and conclusion criteria; obtain independent labels or a held-out evaluation set before making a classifier or sandwich-verdict claim.

All current project research verdicts remain `INCONCLUSIVE`. Phase 2 completion does not itself authorize a novelty claim or change the verdicts.

## Phase 3 bounded review closeout — 2026-10-28

Status: **bounded source review DONE; Phase 3 decision remains NO-GO; Phase 4 method work is not justified by current evidence.** The expanded review found the Bend-MEV PRD's close removal/re-execution concept, but no runnable implementation or experimental baseline in its public repository at review time. This narrows prior-art wording: the project must not claim the general idea is new. The search scope and non-exhaustive limits are in the [Phase 3 review report](phase3-gap-review-20261028.md).

The [independent labeling protocol v1](labeling-protocol-2026-10.md) is frozen for a future holdout. It was written after observing the current pilot, so the 30 cases remain exploratory and are excluded from confirmatory validation. No independent ground-truth labels have been created. ZeroMEV is only a weak candidate/reference source because its sandwich method is modified from `mev-inspect-py`; SandWatch links labeled data and says its benchmark comparison data derives from EigenPhi, but the independence of the underlying labels is not established.

The nonce-gap is confirmed as a consequence of the exact removal: the removed transaction at index 11 and first invalid retained transaction at index 107 have the same sender and signed nonces 12,159 and 12,160. Because the victim succeeded at index 99, this is a full-block-invalid branch but not a victim-horizon-excluded case. One curated observation does not establish a recurring research subgroup or prevalence. Any nonce/dependency repair would be a new intervention.

Next gate: power/precision-plan a new, time- and actor/pool-separated holdout; collect pinned primary evidence; perform blinded double adjudication under protocol v1; then estimate nonce-dependency incidence with its own denominator. Reopen Phase 4 only if this establishes a reproducible limitation or a meaningful recurring group and supports a falsifiable intervention. Keep current verdicts `INCONCLUSIVE`.
