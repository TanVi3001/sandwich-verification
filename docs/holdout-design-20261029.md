# Independent holdout design — 2026-10-29

Status: **DESIGN FROZEN; HOLDOUT COLLECTION IN PROGRESS; NO BLINDED LABELS YET.** This document specifies the first confirmatory holdout target after the existing pilot and source audit. It does not convert pilot observations into independent validation.

## Estimands and sample size

The confirmatory sample is intended to evaluate a frozen candidate-generation rule against the labeling protocol in [`labeling-protocol-2026-10.md`](labeling-protocol-2026-10.md). Candidate precision is a property of that frozen rule and the declared sampling frame; it is not the prevalence of sandwiches on Ethereum, and candidate sources are not ground truth.

The sample-size calculation uses the following predeclared targets:

| Objective | Calculation | Required completed sample |
|---|---|---:|
| Detect candidate precision `0.90` against an unacceptable threshold `0.85`, one-sided exact binomial test, `alpha=0.05`, power at least `0.80` | Minimum `n=281`; reject at `k >= 249` confirmed positives; achieved alpha `0.049669`, power `0.811031` | 281 effective independent candidate cases |
| Estimate overall nonce-dependency proportion in the primary random-block arm with 95% margin at most 5 percentage points under worst-case `p=0.50` | Wilson interval; use a conservative rounded target (the minimum is 381) | 385 effective independent cases |
| Estimate nonce-dependency proportion within each of three preregistered strata in the external-candidate arm with 95% margin at most 10 percentage points under worst-case `p=0.50` | Wilson interval; use a conservative rounded target (the minimum is 93) | 97 effective cases per stratum |

Keep the two candidate sources as separate arms. In the **primary random-block arm**, the project rule is applied without using published candidate labels. Obtain at least **385 completed independent candidate cases**, allocated 129/128/128 across `adjacent`, `background_same_pool_swap`, and `disagreement_revert_ambiguous`. This meets the overall nonce-rate precision target and exceeds the separate 281-case power target for project-rule precision. Enroll **482** primary-arm cases (162/160/160 by stratum) for a planning reserve of up to 20%.

In the **external-candidate arm**, the external detector supplies discovery hypotheses only. It cannot contribute to the primary project's precision denominator unless the frozen project rule independently flags that case. For a separate nonce-rate estimate with ±10 percentage-point target in each stratum, obtain at least **97 completed independent cases per stratum** and enroll **122 per stratum** (366 total) for the same 20% reserve. The full planned collection is therefore **676 completed independent cases / 848 enrolled cases** across both arms. This is a planning target; actual scope and evidence coverage must be reported by arm and stratum.

Use one sampled case per connected block/account/pool component for the primary analysis. This makes the independent unit the component rather than the transaction. If later collection keeps multiple cases in a component, estimate a cluster design effect or use a component-level bootstrap and increase the required raw sample; do not count transactions as independent. The planning numbers assume 385 independent completed units. They do not account for temporal or source-level dependence, which will be reported and checked in sensitivity analysis.

Because the strata are deliberately balanced, report stratum-specific rates and confidence intervals. Estimate primary-arm candidate precision with the predeclared block/component inclusion weights and the frame's stratum proportions; do not use an unweighted average of the balanced strata. Report external-arm label yield and nonce dependency separately. Do not pool sources into one precision estimate unless a target deployment mixture and corresponding weights are fixed before labels are opened. Preserve every sampled case and its inclusion probability, including missing, out-of-scope, non-comparable, and unknown outcomes.

## Sampling frame and leakage controls

The frame has two arms, retained separately in all reports:

1. **External candidates:** publicly published candidate records, used only to discover cases. The existing Rolling in the Shadows shard was also used to construct the inspected pilot; therefore exclude every record sharing a block, candidate transaction, signing account, or pool with any pilot case. Source candidate labels and claimed attacker roles are hidden from reviewers. This arm has a nonce-dependency quota but does not validate the project's candidate rule by itself.
2. **Random-block candidates:** pre-Merge Ethereum blocks drawn with a recorded pseudorandom design and fixed, non-overlapping windows, then searched using the frozen project rule without consulting external candidate labels. Record block/component inclusion probabilities. This arm is the primary precision/power sample. It is not a labeled census of all swaps and cannot establish recall unless random negatives and all eligible victims are also annotated.

Before splitting, build connected components over every case's block number, victim/front/back transaction senders, and pool address. A component may appear in only one of development, pilot, or holdout. Exclude any component that touches the inspected 30-case pilot. Select cases randomly within component with a fixed seed; if a component contains multiple cases, retain one for the primary independent-case sample. Keep source and stratum labels in a separate selection key, not in reviewer packets. Do not split cases by transaction hash alone.

Candidate-source agreement is not independent annotation. ZeroMEV describes methods modified from `mev-inspect-py`; SandWatch says its benchmark comparison data derives from EigenPhi. SandWatch's repository links the large dataset through external Drive folders, and the dataset license/row-level pre-Merge suitability were not verified. A separate public GitHub candidate archive is a 1.99 GB Git LFS object and its repository does not declare a license. These are not adopted as ground-truth labels. Use them as candidate sources only if the exact artifact, version, license, and overlap checks are documented before selection.

## Blinded double annotation

For each selected case, prepare the same evidence packet for two reviewers under unrelated randomized IDs. Packets may include the block and transaction order, calldata/receipts/logs, verified pool/token/runtime evidence, and the protocol's required asset-flow evidence. They must omit source name, source detector label, project candidate score/output, nonce-dependency outcome, original/counterfactual comparison, and the other reviewer's answers. Do not expose the selection key until both initial forms are locked and hashed.

Each reviewer independently records every axis in protocol v1, including `UNKNOWN` and `NOT_COMPARABLE`; unknown is never silently treated as negative. Preserve both initial forms and compute raw agreement and Cohen's kappa with uncertainty where estimable. A third reviewer resolves disagreements while blind to detector predictions. The two initial reviewers must be different people. This workspace currently has no second human reviewer, so no pair of labels will be fabricated or claimed complete by filling both forms as one reviewer.

The annotation release needs: two separately completed files, reviewer identifiers, timestamps, file hashes, agreement calculation, and any third-review resolution. No candidate-source labels or project outputs may be unblinded before these are locked.

## Nonce-dependency outcome on the same sample

Use the exact registered `remove-suspects-v1` intervention. First require scope evidence and a matched original replay. Then remove exactly the frozen suspect hashes, preserve every other signed transaction in original relative order, and never repair nonce, funding, calldata, or transaction order. Measure whether the retained block sequence becomes protocol-invalid because a removed transaction consumed a sender nonce required by a later retained transaction. Distinguish this from unrelated invalidity, RPC failure, missing proof, EVM revert, and original replay mismatch.

Report the numerator, denominator, and exact or Wilson 95% interval overall and separately for the three structural strata; additionally break out external-candidate and random-block arms. A nonce gap after a successful victim may invalidate the full-block branch while leaving the victim horizon measurable; report those states separately. Do not extrapolate the existing curated pilot's 1/30 observation.

## Current feasibility screen and stopping rule

The existing 30-case pilot is excluded. A conservative re-audit of the pinned Rolling shard removes candidates linked to pilot blocks, pools, senders, and hashes; the remaining rows currently form only 14 connected components, with a very uneven stratum distribution. This can seed a feasibility set but cannot meet the 385-independent-case target. The earlier random-RPC sample contributed one scope-verified candidate in the ambiguous stratum. A new disjoint random-block scan was registered with seed `20261029` over 10 non-overlapping 1,000-block windows in `[13,171,667, 14,000,000)`. This scan is outside the Rolling shard's block range and the pilot blocks. The completed scan windows, candidates, gate outcomes, hashes, and counts are recorded below.

The study is **not ready for Phase 4** until the required independent cluster count and stratum minima are met, evidence is collected with recorded inclusion probabilities, two independent human labels are locked under the frozen protocol, and nonce-dependency rates are reported on that same sample. If the available public sources cannot supply the target, report the shortfall and redesign the source acquisition before lowering the target or merging strata.

## Feasibility outcomes — 2026-10-29

### Random-block arm

The registered scan completed with seed `20261029`: ten non-overlapping 1,000-block windows in `[13,171,667, 14,000,000)`, outside the pilot and pinned Rolling-in-the-Shadows block range. It processed 178,569 Uniswap V2 `Swap` logs and found five structural candidates. One passed the current scope gate but shares its pool with the inspected pilot; four remain scope-unverified because the historical USDC implementation has not been source-reviewed. Therefore the scan produced **zero pilot-independent, scope-verified components** for the primary precision/power arm. The exact windows, per-window checksums, candidate rows, and scope results are recorded in [`rpc-candidate-run-20261028T173623Z_fe363d1d.json`](../data/manifests/rpc-candidate-run-20261028T173623Z_fe363d1d.json) and its companion manifests.

### External-candidate feasibility arm

The external arm uses the pinned Rolling-in-the-Shadows source, which also contributed to the earlier pilot. Pilot-linked blocks, senders, pools, and transactions were excluded, and the two screened cases below have distinct block, signer, and pool components. This is case-cluster separation, not source-level independence; the arm remains exploratory and cannot supply primary project-rule precision.

| Stratum | Selected and scope-qualified | Original replay matched | Removal nonce dependency observed | Status |
|---|---:|---:|---:|---|
| `adjacent` | 1 | 1 | 1/1 evaluable (Wilson 95%: 0.207–1.000) | Descriptive feasibility only; full block becomes protocol-invalid after the successful victim |
| `background_same_pool_swap` | 0 | 0 | Not measured | No qualified sampled case |
| `disagreement_revert_ambiguous` | 1 | 0 | Unknown | Scope passed, but online replay returned `MISSING_STATE`; saved witness also lacks the required proof. A larger-budget online retry produced no terminal report before it was stopped |
| **Total** | **2** | **1** | **1/1 evaluable; 1 additional unknown** | Not a rate estimate |

For the adjacent case, the removed same-sender transactions consume nonces 73,911 and 73,912; the retained later transaction is signed at 73,913. The removal branch therefore has a verified nonce gap at original index 9. The victim at index 7 had already succeeded, so a victim-prefix comparison exists; the full-block branch is invalid. The log-derived prefix output difference is `+5,102,973` raw WBTC units (`+0.499976%`), not an independently valued loss or a sandwich label. For the ambiguous-stratum case, no counterfactual was run because original replay did not match. The individual nonce sidecar is [`RIS_d1b229219c1d_72678b9b.nonce-dependency.json`](../data/manifests/RIS_d1b229219c1d_72678b9b.nonce-dependency.json); the scope-qualified but replay-incomplete case is `RIS_b69dd83c9927_2ad9b21f`.

The machine-readable stratum ledger, including the descriptive Wilson interval and non-estimable strata, is [`holdout-nonce-dependency-20261029.json`](../data/manifests/holdout-nonce-dependency-20261029.json).

An additional deterministic frame audit of the first external shard left 1,534 rows in 14 connected components after pilot exclusions, with only one registry-eligible token path in the full remaining frame. A second pinned shard left 1,464 rows in 23 components, with two components containing registry-eligible paths; one selected case passed scope and one failed the current token source-review gate. These sparse results do not meet any external-arm stratum quota and retain source-level dependence.

### Blinded review preparation

Four source-blinded packet directories are prepared for two feasibility cases, with unrelated case IDs for reviewers A and B, identical primary evidence within each case pair, and blank seven-axis forms. The source/stratum mapping is held separately in `CUSTODIAN_ONLY_KEY.json`. The packets disclose unordered focus transaction hashes but omit source labels, role assignments, project predictions, replay outputs, counterfactual results, and nonce-dependency outcomes. Public block/transaction identifiers may still allow source recognition, which is stated in the packet instructions. Packet hashes are recorded in `packet-checksums.json` under [`review-packets-20261029-v1`](../data/research/holdout-2026-10/review-packets-20261029-v1/).

No human annotation has been submitted. Two distinct reviewers must complete and lock their forms; no reviewer agreement statistic or adjudicated label currently exists. The feasibility packets are not the planned confirmatory holdout, and the single measured adjacent nonce-gap case is not prevalence evidence. **Phase 4 remains NO-GO.** The immediate research gate is to acquire a source-disjoint, scope-qualified random-block frame large enough for the preregistered component quotas, then obtain two independent human reviews before computing per-stratum nonce-dependency rates.

## Source audit references

- Rolling in the Shadows pinned candidate artifact: [repository commit](https://github.com/christoftorres/Rolling-in-the-Shadows/tree/79d31e0a07b702b5eabb849ac5d513863cad8bb3); [Zenodo record](https://zenodo.org/records/12786367).
- SandWatch repository and dataset links: [official repository](https://github.com/fduwch/SandWatch). Its README identifies its code license as MIT but directs data downloads to external Drive folders and says benchmark data derives from EigenPhi.
- Industrial-Scale MEV dataset listing: [official repository](https://github.com/OntheEvolutionOfMEVData/Industrial-Scale-MEV-Detection-and-Analysis-in-Ethereum). The dataset archive is a Git LFS pointer to a 1,988,261,477-byte object; the repository metadata reports no license.
- ZeroMEV detection description: [technical documentation](https://github.com/zeromev/zeromev.github.io/blob/main/technical.md).
- A later interface and availability check pinned the public API at commit `c929a87d2656267a14f8ec2384685335820a9721`; its documented route returned HTTP 530 for two historical-block probes in this environment. See the [2026-11-01 source audit](external-candidate-source-audit-20261101.md). It remains a possible candidate source only, not independent ground truth.

## Addendum: source and component audit — 2026-10-29

The original ten-window scan's four USDC cases were initially left `SCOPE_UNVERIFIED` because the gate's expected implementation hash did not match the historical proxy slot. Exact source/runtime review subsequently identified the witnessed implementation as FiatTokenV2.1. Its source contains exact-amount balance movement but also pause and blacklist guards; the frozen scope registry excludes conditional pause/freeze tokens. These four, plus 14 USDC candidates from two later scan batches, are therefore recorded `OUT_OF_SCOPE`, not as missing-source cases or sandwich labels. The single ordinary-token scope-pass case in the original scan shares a pool with the pilot and is excluded from the independent frame.

The first later scan batch requested 25 windows but checkpointed only five before public RPC progress stopped. Two further batches completed five windows each; one used 100-block log chunks and found no candidates. Together with the original scan, the combined audit covers 25,000 sampled blocks and 372,798 Swap logs and yields 19 candidate rows. After excluding the pilot-pool overlap, 18 USDC rows remain in one pool-connected component; none passes scope. The powered sample target remains unmet. Full source, scan, component, and correction evidence is in the [holdout feasibility audit](holdout-feasibility-audit-20261029.md). This addendum does not change the frozen protocol or targets.
