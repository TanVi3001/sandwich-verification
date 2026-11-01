# Project status - 2026-11-01

# Superseded status snapshot

This is a historical point-in-time report. For current project status, use [project-status-2026-11-02.md](project-status-2026-11-02.md). The 2026-11-02 audit also clarifies that the final pre-London seed scans used token registry .3, whereas registry .4 is current; aggregate block-position coverage therefore does not represent a same-version current-registry census.

The latest A Flashbot feasibility continuation is consolidated in the [two-case summary](aflashbot-feasibility-summary-2026-11-01.md) and its [machine-readable manifest](../data/manifests/aflashbot-feasibility-summary-20261101.json). It adds zero holdout or confirmatory cases; human labels remain pending.

A bounded follow-up of additional public dataset leads found no admissible candidate pool. The [source-screen note](independent-candidate-source-review-continuation-2026-11-01.md) records access, provenance, and backend-compatibility limits; it is not an exhaustive claim that no source exists.

The reviewer dependency is documented in a [Vietnamese invitation template](reviewer-invitation-template-vi.md); it is a draft only. No reviewer was contacted and no labels were generated.

## Latest feasibility continuation — API3

The corrected external screen excludes recorded signer/pool/block/transaction identities before source-review nominations. One post-hoc API3 candidate passed the bounded local identity audit and parent-state scope gate. Original replay matched 245/245; after that, removal of source-role hypotheses completed 243/243 retained transactions. Victim replay output changed −0.0011260%. Its slot-8 proof-backed pool-event comparison differs from full EVM by 49.9567 bps and has an effect-direction disagreement; both outputs clear `amountOutMin`. The comparison is exploratory and excluded from confirmatory analysis. StarLink from the same source fails the signer-overlap gate, although its proof-backed pool-event comparison happens to match full EVM exactly for that case. Neither case is admitted to a holdout. See [API3 report](aflashbot-api3-feasibility-2026-11-01.md), [API3 manifest](../data/manifests/aflashbot-api3-feasibility-20261101.json), and [corrected screen](../data/manifests/aflashbot-unregistered-token-residual-screen-20261101.json).

## Latest post-hoc feasibility result — A Flashbot StarLink

The earlier A Flashbot source audit found zero candidates under its then-frozen registry and pool filters. A separate expanded-token feasibility branch subsequently source/runtime-reviewed StarLink, selected one case from a single pool-connected component, and passed scope. Its full-block original replay matched 375/375 transactions. Only after the match, remove-suspects completed with 373/373 retained transactions; victim replayed Transfer output rose 4.9494%. A subsequent manifest-wide audit found the front signer overlaps prior case `RPC14098872_fdf474cb`, so it fails signer independence and is excluded from both holdouts. Historical balances remain unchecked; verdict `INCONCLUSIVE`; no sandwich label, victim loss, actor link, intent, or attacker profit is inferred. See [case report](aflashbot-starlink-feasibility-2026-11-01.md), [case manifest](../data/manifests/aflashbot-starlink-feasibility-20261101.json), and [independence audit](../data/manifests/aflashbot-starlink-independence-audit-20261101.json).

## Latest independent-source audit — A Flash(bot) in the Pan

The pinned ACM IMC 2022 artifact contained 10,304 Router02/one-hop/token-registry nominations. After prior scan-window filtering and deduplication, 402 unique nominations remained; all overlap prior excluded pools, and all form one connected component. 163 were pilot-disjoint before pool filtering, and 81 victim hashes overlap Frontrunner-Jones. Zero cases passed independence; scope, replay, and counterfactual did not run. The upstream method is related to Frontrunner-Jones and the repository has no declared data license. See the [source audit](aflashbot-in-the-pan-source-audit-20261101.md) and [aggregate manifest](../data/manifests/aflashbot-imc22-source-audit-20261101.json). The external quota and two-human-reviewer gate remain unmet; Phase 4 is **NO-GO**.

## Latest external-source audit — Frontrunner-Jones

The pinned USENIX Security 2021 insertion-results artifact yielded 81 unique registry-eligible nominations outside the pre-London scan-window union. After pilot exclusions, 59 remained pilot-disjoint; however, every nomination hit a previously excluded pool, and the set was one connected component. **Zero independent cases were admitted**, so no scope gate, original replay, or counterfactual ran. The source's detector roles remain hypotheses and the repository has no declared license in inspected metadata. See the [source audit](frontrunner-jones-source-audit-20261101.md) and [aggregate manifest](../data/manifests/frontrunner-jones-source-audit-20261101.json). The external holdout quota and two-human-reviewer gate remain unmet; Phase 4 is **NO-GO**.


## Latest residual scan update

The preregistered seed15-24 continuation closed the recorded pre-London residual: it sampled the final 94,165 positions, yielding 11,552 nominations; 14 canonical identity mismatches; and 45/45 components tainted before scope. The assembled union covers 2,964,165/2,964,165 positions across historical scanner/registry snapshots, with zero residual positions. This is not a same-version census or prevalence sample. No new scope/replay/counterfactual case, holdout row, or human label was added. See the [consolidated results](prelondon-residual-discovery-seeds15-24-results.md), [aggregate manifest](../data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz). The 385-primary, 291-external, 169-effective-comparator, and two-reviewer gates remain unmet; Phase 4 remains **NO-GO**.

## Residual census closure - seed 20261224

The final 4,165-position census emitted 552 nominations, with 551 identities matched and one mismatch. All 11 components were tainted; no scope/replay ran. Across seeds15?24, the 94,165-position residual yielded 11,552 nominations, 14 mismatches, and 45/45 tainted components; zero selected for scope. The assembled coverage union is now 2,964,165/2,964,165, but combines historical scanner/registry snapshots and is not a full-chain same-version census or powered holdout. No independent holdout or human label was added. See the [consolidated paper-ready results](prelondon-residual-discovery-seeds15-24-results.md), [aggregate manifest](../data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json), [seed24 report](prelondon-residual-discovery-seed24-screening-2026-11-01.md), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz).
## Previous continuation — preregistered residual discovery seed 20261213

Seed 20261213 sampled 10,000 distinct positions from the 114,165-block residual without a pool prefilter. It collected 207,186 V2 `Swap` logs (13,310 scan RPC calls) and produced 1,323 nominations. Canonical identity matched 1,296 rows; 27 mismatched. The direct-overlap audit found 6,774 records across 85 archived selection files. Five connected components were formed and all were tainted; zero entered scope or replay. The updated coverage union spans 2,860,000/2,964,165 positions, leaving 104,165 across 71,760 intervals. See the [screen report](prelondon-residual-discovery-seed13-screening-2026-11-01.md), [machine summary](../data/manifests/prelondon-residual-discovery-20261213-summary.json), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed13.json.gz).

## Previous continuation — preregistered residual discovery seed 20261212

A no-pool-prefilter sample covered 10,000 distinct positions from the prior 124,165-block residual and collected 207,625 V2 `Swap` logs (13,387 scan RPC calls). It produced 1,442 raw nominations. Leakage/component audit left one eligible component of nine rows; its selected case passed scope and matched original replay 141/141. The removal branch hit a same-sender nonce gap before the victim, so victim-horizon comparison and pool-event v1 were unavailable. The case is exploratory and adds zero holdout or confirmatory observations. The refreshed union covers 2,850,000/2,964,165 positions, leaving 114,165 across 75,322 intervals. See the [case report](prelondon-residual-discovery-case-20261212.md), [machine summary](../data/manifests/prelondon-residual-discovery-20261212-summary.json), [preregistration](preregistered-prelondon-residual-discovery-2026-11-01.md), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed12.json.gz).

## Earlier feasibility details (point-in-time snapshots; later coverage supersedes scan counts below)

### Seed 20261212 unfiltered residual discovery continuation

A preregistered, no-pool-prefilter sample covered 10,000 distinct positions from the prior 124,165-block residual. It collected 207,625 V2 `Swap` logs (13,387 scan RPC calls) and produced 1,442 raw nominations. Leakage/component audit left one eligible component of nine rows; its selected case passed scope and matched original replay 141/141. The removal branch hit a same-sender nonce gap before the victim, so victim-horizon comparison and pool-event v1 were unavailable. The case is exploratory and adds zero holdout or confirmatory observations. The refreshed union covers 2,850,000/2,964,165 positions, leaving 114,165 across 75,322 intervals. See the [case report](prelondon-residual-discovery-case-20261212.md), [machine summary](../data/manifests/prelondon-residual-discovery-20261212-summary.json), [preregistration](preregistered-prelondon-residual-discovery-2026-11-01.md), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed12.json.gz).

Two additional pre-London feasibility cases have completed scope, full-block replay, proof-backed parent reserve verification, victim-boundary balance reconciliation, and the pool-event comparison. The original replay was matched before each removal branch ran.

| Case | Original replay | Removal branch | Victim output delta | Pool-event v1 | Confirmatory |
|---|---:|---|---:|---|---|
| `RPC11594733_208ad30e` | 214/214 matched | Full block valid | +6.7032% raw output | Material difference: 3,419.62 bps | Excluded; post-hoc |
| `RPC11111425_265f9924` | 385/385 matched | Full block valid | +1.9818% raw output | Exact match: 0 bps | Excluded; post-hoc |

The refreshed descriptive aggregate covers 12 proof-backed exploratory comparisons: 10 exact matches and 2 nonzero differences, one of which exceeds the 100 bps materiality threshold. There is one effect-direction disagreement, no `amountOutMin` status disagreement, and **zero confirmatory effective cases**. These post-hoc observations cannot establish a population error rate, validate either model generally, or establish sandwich labels, victim loss, attacker profit, ownership, or intent. See the [aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json) and the [seed 20261107 case](pre-london-case-20261107.md) / [seed 20261108 case](pre-london-case-20261108.md) reports.

## External candidate continuation — Rolling in the Shadows shard 3

The third pinned shard from the same publication was preprocessed and checked against prior component selections. Source/runtime review added SHIB to the 27-address registry and excluded USDT under the ordinary-transfer rule. After pilot/prior block, signer, pool, and transaction exclusions, 15 rows remained in 13 components; none had a registry-eligible path, so the scope gate selected zero cases. This source is not independent of prior Rolling feasibility samples and does not supply independent labels. See the [full screening report](rolling-in-the-shadows-shard3-screening-20261101.md) and [corrected final summary](../data/manifests/holdout-external-shard3-20261101-final-20261101T063108Z-summary.json).

An earlier, less complete leakage pass selected one SHIB/WETH case and triggered an exploratory replay. Original replay matched 230/230 transactions; victim-boundary balances and gas reconciled. The remove-suspects branch hit a nonce gap at transaction 111 and the victim reverted, so no victim output comparison exists. The later complete component audit found its pool and signers overlap earlier selections; it is excluded from holdout counts. This audit history is preserved in the screening report. No sample target or reviewer label was added.

## Data and labeling gates

The GasTrace account-level nomination list was fully screened: 123 Router02 one-hop leads were extracted from 464 accounts. Canonical RPC matched 111 transaction/receipt pairs; 110 successful leads hit prior-excluded pools, and the single nonexcluded lead had only one same-block Swap. No same-pool bracket or structural case remained, so scope and replay did not run. This source adds no holdout cases; see the [source follow-up](gastrace-candidate-source-followup-20261101.md) and [canonical lead audit](../data/research/candidate-sources/gastrace-figshare-v1/canonical-lead-audit.json).

The assembled pre-London scan union now covers **2,964,165 of 2,964,165 recorded block positions** across historical scanner/registry snapshots; this is not a frozen-registry census and does not count toward holdout denominators. In the final residual segment, seeds15-24 scanned 94,165 positions and yielded 11,552 nominations; all 45 connected components were tainted before scope, so no case was selected. Earlier exploratory batches generated 688 structural rows in a single pool-linked component that overlapped pilot/prior identities. These search runs add no holdout cases and cannot estimate prevalence. See [seeds15-24 consolidated results](prelondon-residual-discovery-seeds15-24-results.md), [aggregate manifest](../data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json), [full coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz), and the [parent-proof comparator eligibility audit](parent-proof-pool-event-eligibility-audit-2026-11-01.md).

The registered targets remain unmet: 385 primary cases, 291 external-source cases, and 169 effective comparator cases. The project has no returned annotations from two distinct human reviewers. Existing blind packets are prepared but blank. No labels will be inferred from scanner role hypotheses, replay deltas, or economics.

The machine-readable [seed 20261107-08 final audit](../data/manifests/rpc-prelondon-seeds20261107-08-final-audit.json) passes all automated integrity checks for window independence, component/direct overlap, scope, ordered replay, reserve proofs, economics, comparator exclusion, aggregate checksums, and the evidence bundle. It records the still-open sample and human-label gates.

The documented 30-case pilot and related-work reproduction remain the scope of Phase 2 completion. Phase 3 remains **NO-GO** for a novelty claim; Phase 4 remains **NO-GO**. The evidence is suitable for a feasibility discussion and a limitations section, not a confirmatory paper claim.

## Next work

1. Acquire an independently sourced, backend-compatible candidate frame or run a powered, preregistered sample under a frozen registry and protocol. Further opportunistic scans are exploratory only.
2. Recruit two independent reviewers, distribute distinct blinded packets, and collect their annotations without exposing case identifiers or outcomes.
3. Reassess precision/power, nonce-dependency rates, and comparator performance only after the sample, source independence, and blind-label gates are satisfied.


## Independent source follow-up

The bounded follow-up found no source to add: Eden?s dashboard was inaccessible without Google sign-in and lacked a pinned query/export; Bitquery?s full-history archive is paid raw data, not labels; Chainticks is post-Merge relay data; and no row-level artifact for Remeasuring was accessible from its paper page. ZeroMEV was re-probed read-only and still returned HTTP 530 with no body. No purchase, sign-in, import, scope, or replay occurred. See [source review](independent-candidate-source-review-followup-2026-11-01.md). This is not an exhaustive no-source claim.


## Latest evidence consolidation - 2026-11-01

The feasibility manuscript was refreshed against the latest residual aggregate and source audits; see [paper draft](paper-draft-feasibility.md). A read-only parent-proof inventory checked all 9 reserve-proof manifests and verified 9/9 proof-file SHA-256 values. It found no case eligible for a new confirmatory pool-event comparison: existing paired comparisons are post-hoc/outside the registered sample, while three cases have no comparable successful victim output in both branches. See [eligibility report](parent-proof-pool-event-eligibility-audit-2026-11-01.md) and [machine inventory](../data/manifests/parent-proof-pool-event-eligibility-audit-20261101.json). A follow-up of the AmericanCrypto lead found its API requires paid/authenticated access and did not establish pre-Merge coverage; no data was requested or imported. The independent-source gate and all holdout/reviewer gates remain open.

A further thesis-cited source lead reports pre-Merge sandwich and ZeroMEV exports, but its exact public GitHub repository URL returned 404 from the browser, GitHub REST, raw-file endpoint, and `git ls-remote`; no artifact could be pinned or imported. The thesis describes Weintraub-derived detections and ZeroMEV comparison data, so even a recovered copy would be a candidate source rather than independent ground truth. See [repository access audit](ma-thesis-dataset-repository-access-audit-2026-11-01.md) and [manifest](../data/manifests/ma-thesis-dataset-repository-access-audit-20261101.json).


## SandWatch archive follow-up

The public listing exposed a small 20,420,551-byte `Dataset 1.tar.gz`; its four DGL filenames indicate windows at blocks 18.97m-18.99m and 19.02m-19.04m. These are above Ethereum's first post-Merge block 15,537,394 ([fork timeline](https://ethereum.org/ethereum-forks)). The archive was checksum-recorded, inspected without extraction, and excluded from the pre-Merge study. No candidate, scope, replay, comparator, or label was added. Larger linked archives were not downloaded. See the [updated source audit](sandwatch-dataset-source-audit-20261101.md).


## Rolling in the Shadows shard 4 follow-up

The pinned same-source shard 4 yielded five scope-verified cases. All five matched full-block original replay, completed remove-suspects counterfactuals, reconciled victim-boundary balances and gas offline, and had verified parent reserve proofs. The fixed-input pool-event comparator matched all five full-EVM victim outputs exactly; all five are post-hoc exploratory exclusions. No nonce-gap invalidity appeared. These cases do not satisfy source independence or the registered holdout targets, and no human labels are available. See the [replay/economics/comparator report](rolling-shadows-shard4-replay-20261101.md) and [checksummed summary](../data/manifests/rolling-shadows-shard4-replay-summary-20261101.json).
