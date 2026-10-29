# Independent labeling and evaluation protocol — v1

Status: **FROZEN FOR A FUTURE INDEPENDENT HOLDOUT — 2026-10-28**. This protocol was written after the existing 30-case pilot had already been inspected. The pilot is descriptive and is not a confirmatory test set. Do not retroactively treat the pilot's candidate roles, replay outputs, or T-RACE results as independent labels.

## Purpose and limits

This protocol fixes how a future holdout can be adjudicated without treating a detector, dashboard, or the current replay output as ground truth. The target is a scoped same-block Ethereum sandwich candidate: canonical Uniswap V2, one-hop exact-input victim, ordinary-transfer ERC-20 behavior, and the registered `remove-suspects-v1` victim horizon. Out-of-scope or incomplete cases remain visible with explicit reasons.

No independent gold-labeled public dataset was verified in the bounded review. ZeroMEV and SandWatch may provide external candidate records or weak reference labels, but neither is accepted as ground truth. Independent case labels must come from blinded human adjudication over pinned primary evidence. If independent annotators or sufficient evidence are unavailable, labels remain `NOT_AVAILABLE`/`INCONCLUSIVE` and no accuracy claim is made.

## Freeze and separation

1. Freeze this file and record its SHA-256 before any new holdout labels, model predictions, or counterfactual outcome summaries are opened.
2. Keep candidate discovery, scope adjudication, replay/effect computation, and final label adjudication in separate stages. Candidate-source labels are hidden from adjudicators.
3. Two reviewers independently label each case. They receive the transaction hashes, canonical block evidence, contract/runtime and token evidence, and the labeling form. They do not receive the project's suspect score, detector prediction, or `remove-suspects-v1` effect while labeling structure, account linkage, or asset flow.
4. Preserve both initial labels. A third reviewer resolves disagreements while blinded to detector predictions. Do not overwrite the initial disagreement record.
5. The existing 30-case pilot is never used to tune a classifier threshold or as an independent test set. Any pilot-informed development work must be reported as exploratory.

## Independent evidence sources

### Candidate discovery and weak references

- **ZeroMEV**: may be used for candidate discovery if a reproducible export is available. Its technical description says sandwich classification is recreated using methods modified from `mev-inspect-py`; therefore its labels are a weak external reference, not independent ground truth. Pin the exact export/query, retrieval date, API or snapshot version, and hashes. The public technical page does not itself pin a stable API endpoint/schema; if those cannot be recorded, do not use it as an ingestion source.
- **SandWatch**: its repository links labeled transaction graphs and mempool logs, and says benchmark comparison data is derived from EigenPhi. The repository does not establish that all underlying labels are independently adjudicated. Treat them as weak references and preserve their provenance. Check the dataset license/terms before retrieval or redistribution.
- **EigenPhi**: its [published terms](https://eigenphi.io/files/eigenphi-terms-and-conditions-revised0414.pdf) prohibit automated scraping/data mining. Do not automate retrieval. Use only a permitted export or obtain written permission; record the exact snapshot and classify it as a third-party heuristic reference, not a gold label.
- Any other detector output is candidate-generation evidence only unless its labeling process is independently established and adjudicated.

### Primary evidence for adjudication

Use immutable, hash-pinned block transactions, receipts, logs, parent-state proof/code, canonical Uniswap factory/pair/token evidence, victim calldata, and scoped transaction-prefix state observations. Record source/client, block and parent hashes, retrieval timestamp, checksums, and fields not independently cross-checked. An on-chain fact can establish execution or account-level links; by itself it does not establish human identity, intent, or an attack.

## Label form and decision rules

Store each axis separately; never compress missing evidence into a negative label.

| Axis | Allowed values | Positive evidence rule |
|---|---|---|
| Scope | `IN_SCOPE`, `OUT_OF_SCOPE`, `UNKNOWN` | Verify canonical factory/getPair and pair bytecode at parent state; one-hop exact-input victim calldata/path; reviewed ordinary-transfer token behavior. Missing proof is `UNKNOWN`, known mismatch is `OUT_OF_SCOPE`. |
| Structure | `PATTERN_MATCH`, `PATTERN_MISMATCH`, `UNKNOWN` | Same block and pool; registered order `front < victim < back`; front and back swaps form a directionally consistent pool round trip around the victim. Pool/router reuse alone does not establish an actor link. |
| Account/entity linkage | `SAME_SIGNING_ACCOUNT`, `ENTITY_LINK_SUPPORTED`, `NO_LINK_EVIDENCE`, `UNKNOWN` | Same recovered EOA sender supports only a same-signing-account label. A different-address entity link requires direct, reproducible evidence (for example, a verifiable common controller or signed bundle attribution). Same router, token, pool, timing, or a positive delta is insufficient. `NO_LINK_EVIDENCE` is not proof of separate ownership. |
| Asset flow | `ROUND_TRIP_COMPLETE`, `ROUND_TRIP_INCOMPLETE`, `UNKNOWN` | Reconcile every in-scope asset in the linked account set over the complete relevant horizon, including intermediary transfers and relevant fees. Do not group unlinked accounts. |
| Net economics | `POSITIVE_NET`, `NONPOSITIVE_NET`, `UNVALUED` | Convert the complete round trip to one predeclared numeraire at block time. Subtract execution gas, explicit builder/coinbase payments, financing/flash-loan fees, and other directly evidenced costs. Use pinned price inputs and sensitivity bounds; `POSITIVE_NET` requires the lower bound to remain above zero. Missing asset prices or costs means `UNVALUED`. |
| Victim effect | `HARM_SUPPORTED`, `NO_HARM_SUPPORTED`, `NOT_COMPARABLE`, `UNKNOWN` | Compare the same victim's predeclared output-token balance delta at the victim horizon in matched original and exact `remove-suspects-v1` branches. Both victim executions must succeed and use the same input/output assets and amount. Actual output below removal-branch output supports a conditional output effect. A raw token delta alone is not total economic loss; value it with the same pinned numeraire/uncertainty rule before calling it economic harm. |

### Composite conclusion

- `SANDWICH_CONFIRMED`: all of `IN_SCOPE`, `PATTERN_MATCH`, at least `SAME_SIGNING_ACCOUNT` linkage (or stronger `ENTITY_LINK_SUPPORTED`), `ROUND_TRIP_COMPLETE`, `POSITIVE_NET`, and `HARM_SUPPORTED` are established with no unresolved evidence gap. Report whether linkage is only at signing-account level; it does not establish one human owner.
- `STRUCTURAL_CANDIDATE`: scope and structure match, while one or more linkage/economics/harm axes are unknown or incomplete.
- `NOT_CONFIRMED`: use only when positive evidence contradicts at least one required condition (for example, the alleged front/back do not touch the same verified pool). Mere absence of evidence is not enough.
- `INCONCLUSIVE`: a required axis is unknown, not comparable, or blocked by missing/protocol-invalid evidence.
- `OUT_OF_SCOPE`: scope gate fails on known evidence. Keep the case and reason in the flow ledger.

The current pilot does not meet this composite rule. Its case verdicts remain `INCONCLUSIVE`.

## Replay validity and victim horizon

Keep `remove-suspects-v1` exact: remove exactly the registered hashes; preserve every other signed transaction and original relative order; use the same parent state and block context; never repair nonce/funding or drop additional transactions. Record full-block protocol validity separately from victim-horizon comparability. A nonce gap after a successful victim leaves a victim-prefix observation available but does not make the full-block branch valid. A gap before the victim makes the victim comparison `NOT_COMPARABLE`. EVM revert is distinct from protocol invalidity; reverted branches have no output delta.

## Evaluation and reporting

- Report a flow table for every discovered candidate: discovered → deduplicated → scope pass/fail/unknown → original replay match/fail/unknown → full-block removal valid/invalid → victim-horizon comparable/not comparable → adjudication status. Publish reason codes and denominators at each gate.
- Build the sampling frame from both external candidate sources and a predeclared random/time-stratified sample of eligible blocks/victim transactions that does not depend on any detector. Candidate-only evaluation cannot estimate false negatives or population prevalence. Include random negatives and record each inclusion probability.
- Report reviewer agreement before adjudication for each axis (raw agreement and Cohen's kappa with confidence interval where estimable); preserve disagreement counts, prevalence effects on kappa, and third-review resolutions.
- For a future binary detector evaluation, calculate precision, recall, F1, specificity, and precision-recall AUC only on fully adjudicated in-scope cases with known composite labels. Also report label coverage and the number/fraction of unknown, out-of-scope, and non-comparable cases. Never count unknowns as negatives.
- Choose thresholds only on a development partition. Keep all transactions from a block together, and group connected cases by actor/account and pool so they cannot leak across partitions. Use block/actor-clustered confidence intervals; do not treat transactions from one block as independent samples.
- Fix sample size using a power/precision calculation before the holdout is queried. The curated 30-case pilot and its 1/30 nonce-gap observation do not estimate population prevalence.
- Report effects in integer raw units first. Convert to a common numeraire only with pinned price provenance and uncertainty bounds. Do not equate victim output reduction, attacker gross return, and attacker net profit.

## Change control

Any change to scope, actor-link standard, valuation, cost inventory, victim-effect rule, or composite conclusion after holdout inspection creates a new protocol version. Preserve this version and report results against it separately; do not silently relabel old cases.
