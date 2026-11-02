# Replay-Matched Counterfactuals for Scoped Uniswap V2 Candidates: A Feasibility Study

**Manuscript status:** working feasibility draft, not a confirmatory paper and not ready for a novelty or detector-performance claim. All numerical results below are tied to the linked, checksum-recorded project artifacts. The pilot and all post-hoc feasibility cases are excluded from confirmatory inference.

## Abstract

Transaction-level counterfactuals ask how a victim swap executes under a specified intervention, but results depend on what the intervention preserves and whether retained signed transactions remain executable. We built a reproducible Ethereum workflow for a narrow pre-Merge scope: canonical Uniswap V2, one-hop exact-input victims, and tokens whose source/runtime review supports ordinary transfers. The locked `remove-suspects-v1` intervention deletes specified transactions, preserves every other signed transaction and relative order, and replays from the same parent state. The curated 30-case pilot reproduced original observations in 30/30 cases; removal produced 29 valid full-block branches and one later nonce-gap branch. An expanded audit found 20 distinct proof-backed pool-event comparisons: 17 exact output matches and 3 nonzero differences, including one above the predeclared 100 bps threshold; all are exploratory and confirmatory effective n is zero. An assembled pre-London coverage union covers 2,964,165/2,964,165 positions across historical scanner and registry snapshots. In the final preregistered residual segment, all 45/45 connected components were tainted by prior/pilot overlap or identity mismatch, so none entered scope or replay. The coverage union is not a same-version full-chain census, independent powered holdout, or prevalence estimate. A newly audited external detector source yielded zero independent cases because its candidates fall inside previously scanned block windows. Independent holdout targets and two-reviewer double-blind labels remain unmet. We report an artifact-centered feasibility study, not detector accuracy, sandwich prevalence, victim loss, attacker profit, or a validated research gap.
## 1. Research question and contribution boundary

The project asks a conditional execution question: given analyst-supplied suspect hashes, how does a specified victim's execution compare between the observed block and an exact removal branch that retains all other signed transactions in order? A second, narrower feasibility question compares that full-EVM result with a fixed-input pool-event recurrence initialized from proof-verified parent reserves.

The intervention is not a method for discovering suspects. Its output does not establish attacker identity, common ownership, intent, a sandwich label, total victim loss, or attacker profit. A valid victim-prefix result can exist even when a later retained transaction makes the full-block branch protocol-invalid; the two outcomes are recorded separately.

The contribution supported by current evidence is the implemented and audited measurement workflow and its feasibility observations. The available results do **not** support a claim that transaction removal/replay is novel, that a prior method fails, or that the measured effects generalize to a population.

## 2. Scope and methods

### 2.1 Inclusion scope

The intended case scope is pre-Merge Ethereum, canonical Uniswap V2 factory/pairs, a direct one-hop exact-input Router02 victim, and token implementations whose source and parent-state runtime were reviewed for ordinary transfer behavior. Cases lacking required parent-state proof or source/runtime evidence remain unknown or out of scope; they are not silently treated as negatives.

### 2.2 Original replay and intervention gate

For every analyzed case, the original block replay must match the pinned historical evidence before a counterfactual is run. The replay checks signed transaction identities and senders, transaction/header commitments, receipts, status, gas, and ordered logs according to the per-case audit. `remove-suspects-v1` then removes exactly the registered suspect transaction hashes, preserves the order and bytes of all remaining signed transactions, and does not repair nonce, funding, calldata, or ordering. Full-block validity and victim-horizon comparability are reported as distinct endpoints.

### 2.3 Victim-boundary accounting

At the victim horizon, the workflow records token balances and native ETH before and after execution, then reconciles token input/output changes with signed input and scoped transfer/swap evidence, native balance changes with value and gas, and output with Router `amountOutMin`. These observations are replay-state-derived; they are not an independent second-client validation. Cross-token differences are not converted to a common numeraire without a pinned price source and uncertainty model.

### 2.4 Related-method reproduction

The project reproduced selected structural predicates from Algorithm 4 of *Remeasuring the Arbitrage and Sandwich Attacks of Maximal Extractable Value in Ethereum* on the already selected pilot triples. It also ran a pinned, adapted T-RACE implementation on the selected front/victim pairs. T-RACE reverses a transaction pair to measure order dependence; it does not implement `remove-suspects-v1`. Neither reproduction is a same-intervention baseline, and neither supports a claim of baseline failure.

### 2.5 Pool-event comparator

`pool-event-v1` starts from pair reserves proven at the exact parent state root and applies observed pair events under a fixed-input recurrence. It is compared with the full-EVM removal output only after original replay, valid/comparable victim execution, and proof gates pass. The internal protocol sets a 100 bps materiality threshold and an exact-binomial planning target of 169 effective comparable cases (212 enrolled with a 20% reserve) for a 5% versus 10% disagreement scenario. The protocol was written after feasibility outcomes had been inspected and was not externally time-stamped; earlier inspected cases are explicitly excluded from confirmation.

### 2.6 Candidate search and evaluation design

The random-window scanner samples non-overlapping pre-Merge block intervals, applies a frozen pool exclusion list, records raw/query/checksum manifests, and generates candidates from a narrow same-pair Swap-log pattern. It is a candidate generator, not a prevalence sample or detector evaluation. Candidate rows are grouped into connected components and checked for overlap by block, signer, pool, and transaction. The future confirmatory design requires 385 primary and 291 external independently adjudicated cases, with all transactions from a block and connected actor/pool components kept together. Two different reviewers must independently label each case under the frozen protocol; machine outputs cannot substitute.

The recorded pre-Merge scan-window union covers the complete current study interval. Under the frozen block-disjointness rule, another detector source drawn from that interval cannot contribute new independent blocks. A post-Merge cohort would require separate protocol registration and backend validation and must not be mixed into the present pre-Merge estimand.

## 3. Results

### 3.1 Curated 30-case pilot

The fixed pilot contains 30 cases across three strata. Scope and original replay checks passed for all 30. Original replays matched their pinned observations for 30/30 cases. Exact removal produced 29 valid full-block branches and one protocol-invalid branch with a later nonce gap; the victim in that case had already succeeded, so its prefix can be measured but does not make the full block valid. Victim-boundary input/output balance, gas, and `amountOutMin` checks reconciled for all 30 cases.

The 30 cases are curated and were inspected before the future holdout protocol was frozen. They provide feasibility evidence only. No case satisfies the project's composite sandwich-confirmation rule because independent linkage, complete asset-flow accounting, common-numeraire net economics, and independent human labels are absent.

### 3.2 Published-method reproductions

The three selected structural predicates from Remeasuring Algorithm 4 held for 30/30 already-selected pilot triples. The profitability stage was not reproduced, and conditioning on selected triples makes this unsuitable for precision or recall estimates.

The adapted, pinned T-RACE `overall` check returned transaction-order dependence (`TOD`) for 30/30 selected front/victim pairs. Its additional attacker-gain-and-victim-loss property was true for 1/30 pair outputs. Pair reversal and exact suspect deletion are different interventions; these results are not a direct comparison with `remove-suspects-v1` and do not establish either method's error.

### 3.3 Proof-backed exploratory pool-event comparisons

The expanded manifest audit identifies 20 unique exploratory comparisons with parent reserve proofs and paired victim outputs. All 20 parent proof files, matched-original reports and block/parent anchors verify; all 143 recorded non-null input digests resolve to local artifacts or a historical comparator script in Git. Seventeen report zero output difference between `pool-event-v1` and full-EVM removal. Three report nonzero differences: 46.4579 bps, 49.9567 bps, and 3,419.6212 bps. The last exceeds the registered 100 bps threshold. Two cases disagree on effect direction and none disagree on `amountOutMin` status. Seventeen removal branches are full-block valid; three support only a comparable victim prefix. All are exploratory, with zero confirmatory effective cases.

This set was assembled post hoc across pilot-linked and later feasibility components and includes different victim horizons, including prefix-only branches. It cannot estimate a population disagreement rate, prove equivalence, or show either method is generally correct or incorrect. Three additional parent-proof cases have no paired output because the original victim reverted, removal creates a nonce gap before the victim, or the removal victim reverted. Two older comparison artifacts were regenerated from preserved inputs to restore checksum-linked reproducibility; their results matched the saved values. See the [complete comparison inventory](parent-proof-pool-event-inventory-2026-11-02.md) and [machine-readable audit](../data/manifests/pool-event-proof-backed-inventory-20261102.json). The earlier 12-case aggregate remains preserved as a historical checkpoint and is superseded for current case counts by this 20-case inventory.

### 3.4 External feasibility case

The corrected-registry external shard case `RIS_9b868e474b7b_f181e339` passed the narrow source/runtime scope gate. Its original replay matched 181/181 transactions; after that gate, the exact removal branch executed all 179 retained transactions validly. At the victim, the branch produced 21.882172626101845440 fewer raw DAI than the observed branch, with input balance, output log/balance, gas, and minimum-output checks reconciled. The proof-backed pool-event output was 46.4579 bps above the full-EVM removal output and reversed the sign of the conditional effect. This case is post-hoc, excluded from confirmation, and does not establish economic harm or a sandwich.

### 3.5 Candidate-screening outcome

The post-London exploratory union covers all 2,572,394 positions in `[12,965,000, 15,537,394)`, but scans used different scanner and token-registry snapshots; this is coverage accounting rather than a frozen-registry census. The pre-London assembled union now covers 2,964,165/2,964,165 recorded positions across 49 source manifests. In the preregistered final residual continuation (seeds 20261215-20261224), the remaining 94,165 positions produced 1,948,479 V2 `Swap` logs and 11,552 nominations. Canonical identity matched 11,538 and mismatched 14. All 45 connected components were tainted by prior/pilot overlap or identity mismatch, so zero entered scope or replay. The full union still combines historical scanner/registry snapshots and does not establish a same-version census, independent holdout, or prevalence estimate. The search predicate remains limited to the recorded token/pool registry and structural rule. See the [post-London residual report](seed-20261126-residual-frame-closure.md), [pre-London seeds 15-24 consolidated results](prelondon-residual-discovery-seeds15-24-results.md), and [coverage aggregate](../data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json).
### 3.6 Seed 109 independent feasibility case

Seeds 102-109 add 123,500 sampled pre-Merge blocks across 2,285 disjoint windows, with 2,182 Swap logs and 12 structural candidates. Cross-seed grouping connected all ten seed-102 rows to earlier components. Seed 109 yielded two candidates in one new two-case component; one case was selected for scope review with within-component inclusion probability 1/2 and passed canonical Uniswap V2, one-hop exact-input, and ordinary-transfer checks.

For `RPC13588008_c59a833e`, full-block collection captured 67 transactions and receipts. Original replay matched all 67. The remove-suspects branch removed indices 0 and 2 and executed all 65 retained transactions through the full block; the victim succeeded. The separately decoded native ETH output changed from 3.338429605325976410 ETH to 3.397789919960400884 ETH (+0.059360314634424474 ETH, +1.7781%) under this intervention. Victim-boundary LRC input, ETH output, gas, and amountOutMin reconciled on both branches. The proof-backed pool-event model matched full EVM exactly at this case. This post-hoc case is exploratory and excluded from confirmation; it establishes neither sandwich intent nor realized harm/profit. See the [case audit](../data/manifests/RPC13588008_c59a833e.full-replay-audit.json), [economics](../data/manifests/RPC13588008_c59a833e.victim-economics.json), and [seed report](seed-20261102-09-screening-and-case-report.md).

### 3.7 Seed101 feasibility cases

Seed101 selected one case from each of three connected components after block, signer, pool, and transaction overlap checks. All three cases passed the scope gate and their original replay matched all receipts and checked observations. Exact suspect removal yielded three different outcomes: one full-block-valid victim comparison, one successful victim prefix followed by a later nonce gap, and one nonce gap before the victim with no comparable effect. The first two have proof-backed pool-event comparisons that match their respective EVM victim outputs exactly. These post-hoc feasibility cases do not add confirmatory observations. See the [seed101 report](seed-20261101-screening-and-feasibility-report.md) and [completion manifest](../data/manifests/rpc-seed101-completion-20261030.json).

### 3.8 External candidate sources and leakage-gated feasibility

The May 2026 revision of Mizrach and Yoshida's *The Marginal Effects of Ethereum Network MEV Transaction Reordering* attributes its sandwich data to EigenPhi. The public paper links no row-level hash export or code repository, and its analyzed transactions are post-Merge. We therefore use it only as related-work context, not as a candidate pool, independent labels, or a same-intervention replay baseline. No authenticated provider data were accessed. See the [source audit](marginal-effects-mev-source-audit-2026-11-02.md).

The GasTrace Figshare v1 account nomination source lists 464 author-reported malicious accounts. A read-only Blockscout scan produced 123 direct canonical-Router02 one-hop exact-input leads; canonical Ethereum RPC matched 111, of which 110 used previously excluded pools. The only remaining successful lead had one same-pair `Swap` in its block, so no structural case passed to scope or replay. This account-level output is a nomination source, not transaction ground truth. Other published nomination sets from Frontrunner-Jones, A Flash(bot) in the Pan, and Rolling in the Shadows were screened against block, signer, pool, transaction, and component overlap; their audited follow-ups admitted no independent holdout case. A separate A Flashbot continuation replayed two source-nominated cases for feasibility, but both fail independence/confirmatory inclusion gates and remain exploratory.

A separate inspection of SandWatch?s public small archive found only DGL files whose names indicate post-Merge blocks; the archive was excluded without importing labels or candidate rows (see the [source audit](sandwatch-dataset-source-audit-20261101.md)). The public EigenPhi DeFi-Behavior demo archive contains 27,009 JSON transaction records from blocks 23,013,926-23,021,075 in July 2025; their source hash fields match the filenames structurally, but the fields were not RPC-verified. Its labels are supplied by EigenPhi and the records are post-Merge, outside this backend's supported historical cohort; it contributed zero eligible cases. Other inspected sources were inaccessible, access-gated/paid, not row-level, or lacked a reproducible transaction-level label artifact. These source reviews are bounded and do not establish that no usable source exists. See the [GasTrace report](gastrace-candidate-source-followup-20261101.md), [Frontrunner-Jones audit](frontrunner-jones-source-audit-20261101.md), [A Flashbot source audit](aflashbot-in-the-pan-source-audit-20261101.md), [A Flashbot feasibility summary](aflashbot-feasibility-summary-2026-11-01.md), [Rolling shard 3 report](rolling-in-the-shadows-shard3-screening-20261101.md), [EigenPhi archive audit](eigenphi-defi-behavior-demo-audit-2026-11-01.md), and [independent-source follow-up](independent-candidate-source-review-followup-2026-11-01.md), including the [additional public-lead review](candidate-source-review-additional-leads-2026-11-01.md).

The ASE 2025 Industrial-Scale MEV dataset yielded 11 canonical triad candidates in a 36-block RPC sample, but a frame-wide leakage prefilter excluded all 1,455,181 eligible source pairs: their blocks fall inside the existing full study-range scan window. It contributed zero independent holdout cases; scope and replay were not run. A separate Hugging Face dataset advertises 2,936 labeled transactions but requires a contact-information agreement or paid access; its public block range and scope schema are insufficient, and the seller describes LLM-generated labels. It was not acquired. See the [Industrial-Scale source audit](industrial-scale-mev-source-audit-2026-11-02.md) and [Hugging Face source review](candidate-source-review-hf-ethereum-mev-labels-2026-11-02.md).

A newly rechecked Harvard Dataverse archive for a 2025 Geth-based multi-token sandwich detector contains 67,091 detector log records (63,579 distinct exact event keys) across post-Merge blocks 21,300,001-21,842,977. The paper compares its output with EigenPhi, and the release does not provide an independent adjudicated label set. It is therefore not an independent holdout and its reported detector agreement is not a baseline for the project's remove-suspects/full-EVM victim-horizon estimand. See the [source audit](geth-multitoken-dataverse-source-audit-2026-11-02.md).

A newly surfaced libMEV dataset description reports 2,216,621 Ethereum MEV transaction rows from September 2024 through August 2025, including 890,967 sandwich-classified rows. The source pages describe transaction hash, block, type, tip, and profit, but no pinned bulk export or victim-role hashes were found in this bounded review. The records are post-Merge and provider-classified, so they add zero cases to this pre-Merge cohort and are not independent human labels. See the [libMEV source audit](libmev-candidate-source-audit-2026-11-02.md) and [machine manifest](../data/manifests/libmev-source-audit-20261102.json).

The request-gated BCCC-DeFiFraudTrans dataset reports 1,026,867 Ethereum fraud/legitimate transaction samples over 2017–2024. Its public description does not expose rows or role-level sandwich labels, and its fraud labels derive from Etherscan tags with additional consistency checks. The public evidence cannot isolate the pre-Merge records; no request was submitted. It contributes zero cases or independent labels. See the [BCCC source audit](bccc-defifraudtrans-source-audit-2026-11-02.md) and [machine manifest](../data/manifests/bccc-defifraudtrans-source-audit-20261102.json).

The Eden Network's 2021 review links a public dashboard and a GitHub gist. The gist contains one illustrative front/victim/back triad, not a full case pool; the front and victim are in block 11,908,528, already covered by the complete historical pre-London scan-window union, and the back-run is in block 11,908,530. It therefore adds no independent block-disjoint case. A second public MEV API lead requires a paid key for event access; its publicly indexed example is post-Merge, and the historical bulk range could not be verified. See the [Eden/AmericanCrypto source audit](eden-americancrypto-source-screen-2026-11-02.md) and [manifest](../data/manifests/eden-americancrypto-source-screen-20261102.json).

An additional bounded public-source search found an open transaction-history archive limited to blocks 0–9,999,999, before the Uniswap V2 factory was deployed at block 10,000,835. Other surfaced datasets were synthetic/post-Merge or covered BSC/Solana rather than the frozen Ethereum cohort. These leads were excluded without acquisition and add zero cases. See the [source-screen addendum](candidate-source-screen-addendum-2026-11-02.md) and [manifest](../data/manifests/candidate-source-screen-addendum-20261102.json).

An offline victim-boundary rerun of the two post-hoc A Flashbot feasibility cases now observes complete API3 and StarLink token/native balances in both original and removal branches. On both cases, state-derived token deltas match replayed logs, native debits reconcile to signed value plus gas, and both outputs clear `amountOutMin`. The API3 output delta is −0.051058219198783972 API3; the StarLink output delta is +2,485,560,745.943725879672464970 STARLINK, with 0.001031184 ETH more victim gas in the removal branch. This resolves balance/log consistency for these two replays, not independent-client validation or a net economic valuation. StarLink fails signer independence; API3's pass is bounded to local identity records. Neither case enters confirmatory analysis. See the [balance audit](aflashbot-victim-boundary-economics-2026-11-02.md) and [manifest](../data/manifests/aflashbot-victim-boundary-economics-20261102.json).

The 2025 MIP comparative-MEV article reports 66,125 sandwich detections from May 13–19, 2024, but its cited modified-framework repository currently returns 404 and the article supplies no row-level export or immutable dataset release. Its detector-derived outputs are not independent adjudicated labels, and the time window is post-Merge. It adds no case to the frozen cohort. See the [source audit](mip-2025-sandwich-source-audit-2026-11-02.md) and [manifest](../data/manifests/mip-2025-source-audit-20261102.json).

### 3.9 Current-registry residual rescreen

The final 94,165-position pre-London residual sample was reprocessed with the same scanner source and saved Swap logs under the current 38-token registry .4, rather than the 29-token registry .3 used in the original run. Nominations rose from 11,552 to 11,613; all previous candidate IDs remained, and 61 new rows involved seven newly registered tokens across 50 blocks and seven pools. This is a post-hoc rescreen of the same inspected sampling frame. It contributes zero independent holdout cases and was excluded before scope selection; no replay or counterfactual was run. The exact per-seed manifests, pool checksums, and new rows are in the [rescreen report](token-registry-rescreen-seeds15-24-2026-11-02.md) and [machine-readable comparison](../data/manifests/token-registry-rescreen-seeds15-24-20261102.json).

### 3.10 Labels and power

There are currently zero returned independent human labels. Separate blind packet folders and blank forms are prepared, but no two reviewer identities or completed forms are available. Consequently there is no inter-rater agreement, adjudicated ground truth, detector precision/recall, or population nonce-dependency estimate. The registered sample targets of 385 primary cases, 291 external cases, and 169 effective paired-comparator cases remain unmet.

## 4. Related work and research-gap assessment

Prior work already studies sandwich economics ([*High-Frequency Trading on Decentralized On-Chain Exchanges*, IEEE S&P 2021](https://doi.org/10.1109/SP40001.2021.00027); [*Eliminating Sandwich Attacks with the Help of Game Theory*, ACM ASIA CCS 2022](https://doi.org/10.1145/3488932.3517390)), swap execution costs ([*The Costs of Swapping on Decentralized Exchanges*, FC 2024](https://www.ifca.ai/fc24/preproceedings/206.pdf)), transaction-order dependence, large-scale MEV detection ([*A Large Scale Study of the Ethereum Arbitrage Ecosystem*, USENIX Security 2023](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin); [SandWatch, ACM TWEB 2026](https://doi.org/10.1145/3787205)), and Geth-based real-time single- and multi-token sandwich detection ([2024 detector](https://doi.org/10.1007/s10791-024-09445-6); [2025 multi-token detector](https://doi.org/10.1007/s10791-025-09694-z)). The 2025 detector reports comparison against EigenPhi; its dataset and classification output do not establish the same transaction-removal intervention or victim-horizon estimand. Other related areas include EVM replay ([*Quantifying Blockchain Extractable Value: How dark is the forest?*, IEEE S&P 2022](https://doi.org/10.1109/SP46214.2022.9833734)) and bundle execution ([MEVisor, NDSS 2026](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/)). The bounded major-venue review found no exact peer-reviewed match to the project's complete locked removal-and-full-retained-block procedure paired with the victim-horizon endpoint, but this is not an exhaustive literature search. The [Bend-MEV public product specification](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine) is a close conceptual match to the general remove-and-reexecute idea. T-RACE, Remeasuring, MEVisor, and reordering studies address adjacent but different interventions or outcomes.

An earlier overlapping-period study must also be made explicit: Züst's 2021 ETH Zürich bachelor's thesis reports an analysis of 2,367,980 blocks from May 2020 to April 2021 and 480,276 same-block front/back pairs. Its main heuristic does not require an identified victim; it separately analyzes a profitable one-victim Uniswap V2/SushiSwap subset. This prior work rules out broad claims that large-scale sandwich detection or economics is new. No versioned row-level scan output or scan-code release was linked from the thesis in the bounded source audit, so it currently supplies neither independently replayable candidates nor a reproducible baseline for this project. See the [source audit](zust-2021-sandwich-study-audit-2026-11-02.md).

A 2025 preprint, [*Can Smaller Attacks Be More Effective?*](https://iksa.or.kr/file/download/7230), analyzes probabilistic attack sizing and reports Uniswap V2/V3 observations from November 2022. Its public PDF gives aggregate counts and a post-Merge example but no linked row-level transaction-hash export, so it broadens the related-work discussion without contributing replay candidates. The source audit records this boundary.

The 2026 preprint [*No Place to Hide: An Analysis on Protected Order Flow Sandwich Attacks*](https://arxiv.org/abs/2609.28115) is directly relevant adjacent work: it reports a large post-Merge Ethereum public-mempool sandwich population and publishes a collection/detection pipeline. Its pinned repository contains collection and export code but no ready-to-sample Ethereum case export; the paper's observation period begins in July 2023, outside this study's frozen pre-Merge cohort. Its structural detector and public-scope measurement therefore inform related-work positioning but do not supply independent cases or blinded labels here. See the [artifact audit](no-place-to-hide-source-audit-2026-11-02.md).

Accordingly, generic novelty for replaying or deleting transactions is unsupported. A narrower measurement-validity question—whether proof-backed pool-only counterfactuals materially differ from exact full-transaction execution, and how often deletion makes the retained block invalid before versus after the victim—remains plausible but unproven. The current feasibility cases are insufficient to establish a consequential recurring gap. Phase 3 novelty decision remains **NO-GO** and Phase 4 method work remains **NO-GO**.

## 5. Limitations

1. The pilot is curated; feasibility cases and current comparator results were inspected post hoc and are excluded from confirmatory inference.
2. The search predicate and reviewed pool/token registry are narrow, and the assembled scan unions combine historical scanner/registry snapshots. In particular, final pre-London seeds15–24 used registry `2026-11-01.3` (29 tokens; SHA-256 `72f80bbfad371d6f46fb426c2375dc63c2e4f1d4c2856a560947391f08b7059a`), while registry `2026-11-01.4` contains 38 tokens (SHA-256 `04f59dd66c0053adadc91740603fcb39eac41630c544eeb41a69c1be224de8ba`), including nine tokens absent from the final seed scans. Consequently, the 2,964,165/2,964,165 aggregate is historical mixed-snapshot position coverage, not a census under one current registry. Any rescreen of those already inspected blocks is exploratory and cannot count as independent holdout evidence. No-candidate windows do not estimate prevalence or false negatives.
3. Human double annotation has not occurred. There is no independent ground truth, reviewer agreement, or validated sandwich label.
4. The available replay proofs do not establish PoW/consensus validity or reconstruct every end-of-block root; per-case audits state exact checked fields.
5. Victim-boundary balances are derived from the same proof-backed EVM state transition, not an independent client. The project does not yet account for full victim portfolios or independently value all assets in one numeraire.
6. Suspect-role inputs do not prove common ownership or intent. The project has not established attacker net profit, realized victim loss, or a confirmed sandwich.
7. The proof-backed pool-event inventory has 20 exploratory cases and zero confirmatory cases. The internal protocol was not externally timestamped and does not justify equivalence or general performance claims.
8. The literature review is targeted and bounded, not systematic or exhaustive.

## 6. Conclusion and completion status

The repository now supports reproducible scope screening, original replay gates, exact removal counterfactuals, victim-boundary accounting, proof-backed reserve acquisition, exploratory pool-event comparison, and artifact auditing. Current data establish technical feasibility on selected cases, not the scientific gap or general validity of a detector. The honest deliverable is an artifact-centered feasibility manuscript with explicit open gates. Completing a confirmatory paper still requires the preregistered independent holdout, two distinct human reviewers, and enough method-comparable cases; these cannot be supplied by the current machine artifacts.

## Selected references

- *Analyzing and Preventing Sandwich Attacks in Ethereum.* Patrick Züst, ETH Zürich bachelor's thesis, 2021. [Official PDF](https://pub.tik.ee.ethz.ch/students/2021-FS/BA-2021-07.pdf); [source and candidate audit](zust-2021-sandwich-study-audit-2026-11-02.md)
- *High-Frequency Trading on Decentralized On-Chain Exchanges.* IEEE Symposium on Security and Privacy, 2021. [DOI](https://doi.org/10.1109/SP40001.2021.00027)
- *Eliminating Sandwich Attacks with the Help of Game Theory.* ACM ASIA Conference on Computer and Communications Security, 2022. [DOI](https://doi.org/10.1145/3488932.3517390)
- *Quantifying Blockchain Extractable Value: How dark is the forest?* IEEE Symposium on Security and Privacy, 2022. [DOI](https://doi.org/10.1109/SP46214.2022.9833734)
- *A Large Scale Study of the Ethereum Arbitrage Ecosystem.* USENIX Security Symposium, 2023. [Proceedings](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin)
- *The Costs of Swapping on Decentralized Exchanges.* Financial Cryptography and Data Security, 2024. [Paper](https://www.ifca.ai/fc24/preproceedings/206.pdf)
- *Design and Implementation of a Real-Time Detection System for Multi-Token Sandwich Attacks in Ethereum Based on Geth Client.* Discover Computing, 2025. [Paper](https://doi.org/10.1007/s10791-025-09694-z); [Dataverse data audit](geth-multitoken-dataverse-source-audit-2026-11-02.md)
- *Rolling in the Shadows: Analyzing the Extraction of MEV Across Layer-2 Rollups.* ACM Conference on Computer and Communications Security, 2024. [DOI](https://doi.org/10.1145/3658644.3690259)
- *MEVisor: High-Throughput MEV Discovery in DEXs with GPU Parallelism.* Network and Distributed System Security Symposium, 2026. [Paper page](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/)
- *SandWatch: Towards Detecting Sandwich Attacks in Ethereum Using a Dual-Task Graph Neural Network.* ACM Transactions on the Web, 2026. [DOI](https://doi.org/10.1145/3787205)
- Son, Lee, and Jang. *Can Smaller Attacks Be More Effective? Understanding Probabilistic Sandwich Attack Strategies in Decentralized Exchanges.* 2025 preprint / conference-program listing. [Paper](https://iksa.or.kr/file/download/7230); [source audit](probabilistic-sandwich-source-audit-2026-11-02.md).

The scope and comparison boundaries for these works are documented in the [bounded literature review](phase3-major-venues-review-20261029.md). This selected list is not an exhaustive bibliography.

## Artifact map

- [Project status and open gates](project-status-2026-11-02.md)
- [Phase 2/3 research-gap decision](research-gap-decision-2026-10.md)
- [Major-venue literature review](phase3-major-venues-review-20261029.md)
- [Pilot replay report](pilot-batch-20261028T120700493441Z.md)
- [Victim-boundary economics report](pilot-victim-economics-20261028T132550546202Z.md)
- [T-RACE reproduction](lechner-tod-pilot-20261028.md)
- [Remeasuring structural reproduction](baseline-reproduction-20261028.md)
- [Holdout feasibility audit](holdout-feasibility-audit-20261029.md)
- [GasTrace account nomination follow-up](gastrace-candidate-source-followup-20261101.md)
- [Pre-London residual candidate and component audit](pre-london-residual-screening-20261101.md)
- [Latest pre-London residual scan extension](pre-london-residual-extension-20261101.md)
- [Latest pre-London residual continuation](pre-london-residual-continuation-20261101-seeds07-08.md)
- [Seed 20261209 residual continuation](pre-london-residual-continuation-20261101-seed09.md)
- [SandWatch dataset source audit](sandwatch-dataset-source-audit-20261101.md)
- [Geth detector Dataverse source audit](ethereum-detection-dataverse-source-audit-20261101.md)
- [Geth multi-token detector Dataverse source audit](geth-multitoken-dataverse-source-audit-2026-11-02.md)
- [Candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json)
- [Flashbots Dune source audit](flashbots-dune-sandwich-source-audit-20261101.md)
- [Frozen labeling protocol](labeling-protocol-2026-10.md)
- [Pool-event comparison protocol](pool-only-comparison-protocol-20261029.md)
- [Parent-proof / pool-event eligibility audit](parent-proof-pool-event-eligibility-audit-2026-11-01.md)
- [Expanded proof-backed comparator inventory](parent-proof-pool-event-inventory-2026-11-02.md)
- [ASE Industrial-Scale external-source audit](industrial-scale-mev-source-audit-2026-11-02.md)
- [Gated Hugging Face source review](candidate-source-review-hf-ethereum-mev-labels-2026-11-02.md)
- [Rolling in the Shadows shard 4 exploratory replay, economics, and comparator](rolling-shadows-shard4-replay-20261101.md)
- [MA Thesis dataset repository access audit](ma-thesis-dataset-repository-access-audit-2026-11-01.md)
- [ZeroMEV public API historical-source audit](zeromev-public-api-access-audit-2026-11-02.md)
- [Additional public Uniswap V2 source screen](candidate-source-screen-followup-2026-11-02.md)
- [Züst 2021 large-scale sandwich study source and candidate audit](zust-2021-sandwich-study-audit-2026-11-02.md)

The public HOUSTON DeFi incident index contains 115 exploit transaction hashes; 41 fall in the pre-Merge interval and 19 in the pre-London interval. It records an incident attack transaction, not sandwich front/victim/back roles, and the listed blocks overlap the already reviewed scan frame. It therefore adds no block-disjoint holdout and was not forced through the victim scope gate. See the [source audit](houston-defi-incidents-source-audit-2026-11-02.md) and [manifest](../data/manifests/houston-defi-incidents-source-audit-20261102.json).

A follow-up checked three additional public data leads. The FairOnChain page advertises downloadable Uniswap V2 swap CSVs, but both linked files returned HTTP 404. The pinned `bhemen/uniswap-data` repository contains sampled V2 pool-balance snapshots, not transaction-level swap rows; its separate Box event archive is Uniswap V3. SandWatch links to data folders, but its reported Jan–May 2024 operational sample is post-Merge and the benchmark's hash-level sample frame was not verified. These sources add no candidate rows or replay evidence. See the [source-screen report](candidate-source-screen-followup-2026-11-02.md) and [machine manifest](../data/manifests/candidate-source-screen-followup-20261102.json).
