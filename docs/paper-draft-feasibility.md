# Replay-Matched Counterfactuals for Scoped Uniswap V2 Candidates: A Feasibility Study

**Manuscript status:** working feasibility draft, not a confirmatory paper and not ready for a novelty or detector-performance claim. All numerical results below are tied to the linked, checksum-recorded project artifacts. The pilot and all post-hoc feasibility cases are excluded from confirmatory inference.

## Abstract

Transaction-level counterfactuals are useful for asking how a victim swap would execute under a specified intervention, but the output depends on what the intervention preserves and whether the retained signed transactions remain executable. We built a reproducible Ethereum replay workflow for a narrow pre-Merge scope: canonical Uniswap V2, one-hop exact-input victims, and tokens whose parent-state source/runtime review supports ordinary transfers. The locked `remove-suspects-v1` intervention deletes specified transactions, preserves every other signed transaction and relative order, and replays from the same parent state. We evaluated the workflow on a curated 30-case pilot, reproduced selected published-method outputs under their own definitions, and added post-hoc feasibility cases. All 30 pilot originals and all three seed101 originals matched. A bounded major-venue review found adjacent work on sandwich economics, swap-cost measurement, transaction-order dependence, and EVM replay, but did not establish a strong novelty claim. Twelve proof-backed pool-event comparisons are exploratory: ten exactly match full-EVM victim output, two differ (one by 46.46 basis points and one beyond 100 bps), and one has an effect-direction disagreement; all agree on the victim's minimum-output condition. These post-hoc observations are not a statistical sample. A post-London residual scan completed its recorded frame, while a separate pre-London interval remains partially sampled. Fifteen checkpointed pre-London samples now cover 2,840,000 of 2,964,165 positions; 688 structural rows collapse into one pilot/prior-overlapping pool component excluded before scope, and thirteen later pool-filtered samples produced no rows. Historical runs span different registry snapshots. Three additional public-source leads were audited: two data links were inaccessible or had no released files, and the Flashbots Dune schema had no query result acquired in this environment. The preregistered independent, double-labeled holdout remains incomplete. We therefore report an artifact-centered feasibility study, not detector accuracy, sandwich prevalence, victim loss, attacker profit, or a validated research gap. Human double annotation and the powered independent holdout remain open requirements.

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

## 3. Results

### 3.1 Curated 30-case pilot

The fixed pilot contains 30 cases across three strata. Scope and original replay checks passed for all 30. Original replays matched their pinned observations for 30/30 cases. Exact removal produced 29 valid full-block branches and one protocol-invalid branch with a later nonce gap; the victim in that case had already succeeded, so its prefix can be measured but does not make the full block valid. Victim-boundary input/output balance, gas, and `amountOutMin` checks reconciled for all 30 cases.

The 30 cases are curated and were inspected before the future holdout protocol was frozen. They provide feasibility evidence only. No case satisfies the project's composite sandwich-confirmation rule because independent linkage, complete asset-flow accounting, common-numeraire net economics, and independent human labels are absent.

### 3.2 Published-method reproductions

The three selected structural predicates from Remeasuring Algorithm 4 held for 30/30 already-selected pilot triples. The profitability stage was not reproduced, and conditioning on selected triples makes this unsuitable for precision or recall estimates.

The adapted, pinned T-RACE `overall` check returned transaction-order dependence (`TOD`) for 30/30 selected front/victim pairs. Its additional attacker-gain-and-victim-loss property was true for 1/30 pair outputs. Pair reversal and exact suspect deletion are different interventions; these results are not a direct comparison with `remove-suspects-v1` and do not establish either method's error.

### 3.3 Proof-backed exploratory pool-event comparisons

Twelve unique exploratory artifacts have verified parent reserve proofs and paired victim outputs. Ten report zero output difference between `pool-event-v1` and full-EVM removal. Two report nonzero differences: 46.4579 bps and a second difference above the registered 100 bps threshold. The aggregate records one effect-direction disagreement and no `amountOutMin` status disagreement. It explicitly has zero confirmatory effective cases and labels the set descriptive feasibility only.

This set was assembled post hoc across pilot-linked and later feasibility components and includes different victim horizons, including prefix-only branches. It cannot estimate a population disagreement rate, prove equivalence, or show either method is generally correct or incorrect. The refreshed case-level proof, replay, comparator, and checksums are listed in [`pool-event-v1-feasibility-aggregate-refresh-20261101.json`](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json). The earlier aggregate is preserved; the refreshed file adds later proof-backed exploratory comparisons and records that the prior aggregate's numeric summary agrees with the current artifacts while the cause of its stale checksum is unknown.

### 3.4 External feasibility case

The corrected-registry external shard case `RIS_9b868e474b7b_f181e339` passed the narrow source/runtime scope gate. Its original replay matched 181/181 transactions; after that gate, the exact removal branch executed all 179 retained transactions validly. At the victim, the branch produced 21.882172626101845440 fewer raw DAI than the observed branch, with input balance, output log/balance, gas, and minimum-output checks reconciled. The proof-backed pool-event output was 46.4579 bps above the full-EVM removal output and reversed the sign of the conditional effect. This case is post-hoc, excluded from confirmation, and does not establish economic harm or a sandwich.

### 3.5 Candidate-screening outcome

After source/runtime review expanded the token registry to 26 contracts (25 eligible after USDC exclusion), seeds 96-100 screened 145,000 blocks and found zero candidates. Later seeds 111-120 and 122-126 added 72,069 blocks and 466 Swap logs. Seed126 queried all 14,319 positions left uncovered by the audited prior windows and found zero candidates. The audited post-London union covers all 2,572,394 block positions in `[12,965,000, 15,537,394)`, but historical runs used different scanner and registry snapshots; this is block-coverage accounting, not a frozen-registry census. A separate pre-London scan series now covers 2,750,000/2,964,165 positions. Its six latest residual batches produced 688 raw candidates in one pilot/prior-overlapping pool component, followed by four pool-filtered zero-candidate batches; no case was sent to scope. See the [post-London residual report](seed-20261126-residual-frame-closure.md), [pre-London residual report](pre-london-residual-screening-20261101.md), and their linked manifests. Earlier allocation failures stopped before RPC and are not observations. The scanner covers only the recorded token/pool registry and structural rule. Zero candidates cannot be generalized to the chain or interpreted as evidence that sandwiches are absent.

### 3.6 Seed 109 independent feasibility case

Seeds 102-109 add 123,500 sampled pre-Merge blocks across 2,285 disjoint windows, with 2,182 Swap logs and 12 structural candidates. Cross-seed grouping connected all ten seed-102 rows to earlier components. Seed 109 yielded two candidates in one new two-case component; one case was selected for scope review with within-component inclusion probability 1/2 and passed canonical Uniswap V2, one-hop exact-input, and ordinary-transfer checks.

For `RPC13588008_c59a833e`, full-block collection captured 67 transactions and receipts. Original replay matched all 67. The remove-suspects branch removed indices 0 and 2 and executed all 65 retained transactions through the full block; the victim succeeded. The separately decoded native ETH output changed from 3.338429605325976410 ETH to 3.397789919960400884 ETH (+0.059360314634424474 ETH, +1.7781%) under this intervention. Victim-boundary LRC input, ETH output, gas, and amountOutMin reconciled on both branches. The proof-backed pool-event model matched full EVM exactly at this case. This post-hoc case is exploratory and excluded from confirmation; it establishes neither sandwich intent nor realized harm/profit. See the [case audit](../data/manifests/RPC13588008_c59a833e.full-replay-audit.json), [economics](../data/manifests/RPC13588008_c59a833e.victim-economics.json), and [seed report](seed-20261102-09-screening-and-case-report.md).

### 3.7 Seed101 feasibility cases

Seed101 selected one case from each of three connected components after block, signer, pool, and transaction overlap checks. All three cases passed the scope gate and their original replay matched all receipts and checked observations. Exact suspect removal yielded three different outcomes: one full-block-valid victim comparison, one successful victim prefix followed by a later nonce gap, and one nonce gap before the victim with no comparable effect. The first two have proof-backed pool-event comparisons that match their respective EVM victim outputs exactly. These post-hoc feasibility cases do not add confirmatory observations. See the [seed101 report](seed-20261101-screening-and-feasibility-report.md) and [completion manifest](../data/manifests/rpc-seed101-completion-20261030.json).

### 3.8 External nomination and pre-London residual follow-up

The GasTrace Figshare v1 account nomination source lists 464 reported malicious accounts. A read-only Blockscout scan produced 123 direct canonical-Router02 one-hop exact-input leads; canonical Ethereum RPC matched 111, of which 110 used previously excluded pools. The only remaining successful lead had one same-pair Swap in its block, so no structural case passed to scope or replay. The account-level output is a nomination source, not transaction ground truth.

Fifteen checkpointed pre-London scans sampled 120,000 additional disjoint block positions and collected 4,879 `Swap` logs. The first two runs emitted 688 structural rows, but canonical sender checks and cross-run identity grouping show they form one pool-linked component. Pilot-signer and prior-identity overlap tainted the entire component, so no case was scope-gated. Thirteen later scans applied a 30-pool exploratory exclusion union over 110,000 blocks and yielded zero candidates. Pre-London coverage is 2,840,000/2,964,165 positions, leaving 124,165 unsampled; registry snapshots vary across the historical union. These exploratory scans contribute no holdout cases and do not estimate prevalence. Three additional source leads were checked: SandWatch data links had no accessible listing; the Geth-detector Dataverse DOI had no released files and covered post-Merge blocks compared with EigenPhi; and the Flashbots Dune schema yielded no query snapshot and is powered by `mev-inspect-py`. None supplied an independent pre-London holdout. See the [GasTrace source report](gastrace-candidate-source-followup-20261101.md), [residual scan report](pre-london-residual-screening-20261101.md), [latest scan extension](pre-london-residual-continuation-20261101-seed11.md), [candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json), [SandWatch source audit](sandwatch-dataset-source-audit-20261101.md), and [Geth Dataverse source audit](ethereum-detection-dataverse-source-audit-20261101.md), and [Flashbots Dune source audit](flashbots-dune-sandwich-source-audit-20261101.md).

### 3.9 Labels and power

There are currently zero returned independent human labels. Separate blind packet folders and blank forms are prepared, but no two reviewer identities or completed forms are available. Consequently there is no inter-rater agreement, adjudicated ground truth, detector precision/recall, or population nonce-dependency estimate. The registered sample targets of 385 primary cases, 291 external cases, and 169 effective paired-comparator cases remain unmet.

## 4. Related work and research-gap assessment

Prior work already studies sandwich economics ([*High-Frequency Trading on Decentralized On-Chain Exchanges*, IEEE S&P 2021](https://doi.org/10.1109/SP40001.2021.00027); [*Eliminating Sandwich Attacks with the Help of Game Theory*, ACM ASIA CCS 2022](https://doi.org/10.1145/3488932.3517390)), swap execution costs ([*The Costs of Swapping on Decentralized Exchanges*, FC 2024](https://www.ifca.ai/fc24/preproceedings/206.pdf)), transaction-order dependence, large-scale MEV detection ([*A Large Scale Study of the Ethereum Arbitrage Ecosystem*, USENIX Security 2023](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin); [SandWatch, ACM TWEB 2026](https://doi.org/10.1145/3787205)), EVM replay ([*Quantifying Blockchain Extractable Value: How dark is the forest?*, IEEE S&P 2022](https://doi.org/10.1109/SP46214.2022.9833734)), and bundle execution ([MEVisor, NDSS 2026](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/)). The bounded major-venue review found no exact peer-reviewed match to the project's complete locked removal-and-full-retained-block procedure paired with the victim-horizon endpoint, but this is not an exhaustive literature search. The [Bend-MEV public product specification](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine) is a close conceptual match to the general remove-and-reexecute idea. T-RACE, Remeasuring, MEVisor, and reordering studies address adjacent but different interventions or outcomes.

Accordingly, generic novelty for replaying or deleting transactions is unsupported. A narrower measurement-validity question—whether proof-backed pool-only counterfactuals materially differ from exact full-transaction execution, and how often deletion makes the retained block invalid before versus after the victim—remains plausible but unproven. The current feasibility cases are insufficient to establish a consequential recurring gap. Phase 3 novelty decision remains **NO-GO** and Phase 4 method work remains **NO-GO**.

## 5. Limitations

1. The pilot is curated; feasibility cases and current comparator results were inspected post hoc and are excluded from confirmatory inference.
2. The search predicate and reviewed pool/token registry are narrow. No-candidate windows do not estimate prevalence or false negatives.
3. Human double annotation has not occurred. There is no independent ground truth, reviewer agreement, or validated sandwich label.
4. The available replay proofs do not establish PoW/consensus validity or reconstruct every end-of-block root; per-case audits state exact checked fields.
5. Victim-boundary balances are derived from the same proof-backed EVM state transition, not an independent client. The project does not yet account for full victim portfolios or independently value all assets in one numeraire.
6. Suspect-role inputs do not prove common ownership or intent. The project has not established attacker net profit, realized victim loss, or a confirmed sandwich.
7. The pool-event comparison has twelve exploratory cases and zero confirmatory cases. The internal protocol was not externally timestamped and does not justify equivalence or general performance claims.
8. The literature review is targeted and bounded, not systematic or exhaustive.

## 6. Conclusion and completion status

The repository now supports reproducible scope screening, original replay gates, exact removal counterfactuals, victim-boundary accounting, proof-backed reserve acquisition, exploratory pool-event comparison, and artifact auditing. Current data establish technical feasibility on selected cases, not the scientific gap or general validity of a detector. The honest deliverable is an artifact-centered feasibility manuscript with explicit open gates. Completing a confirmatory paper still requires the preregistered independent holdout, two distinct human reviewers, and enough method-comparable cases; these cannot be supplied by the current machine artifacts.

## Selected references

- *High-Frequency Trading on Decentralized On-Chain Exchanges.* IEEE Symposium on Security and Privacy, 2021. [DOI](https://doi.org/10.1109/SP40001.2021.00027)
- *Eliminating Sandwich Attacks with the Help of Game Theory.* ACM ASIA Conference on Computer and Communications Security, 2022. [DOI](https://doi.org/10.1145/3488932.3517390)
- *Quantifying Blockchain Extractable Value: How dark is the forest?* IEEE Symposium on Security and Privacy, 2022. [DOI](https://doi.org/10.1109/SP46214.2022.9833734)
- *A Large Scale Study of the Ethereum Arbitrage Ecosystem.* USENIX Security Symposium, 2023. [Proceedings](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin)
- *The Costs of Swapping on Decentralized Exchanges.* Financial Cryptography and Data Security, 2024. [Paper](https://www.ifca.ai/fc24/preproceedings/206.pdf)
- *Rolling in the Shadows: Analyzing the Extraction of MEV Across Layer-2 Rollups.* ACM Conference on Computer and Communications Security, 2024. [DOI](https://doi.org/10.1145/3658644.3690259)
- *MEVisor: High-Throughput MEV Discovery in DEXs with GPU Parallelism.* Network and Distributed System Security Symposium, 2026. [Paper page](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/)
- *SandWatch: Towards Detecting Sandwich Attacks in Ethereum Using a Dual-Task Graph Neural Network.* ACM Transactions on the Web, 2026. [DOI](https://doi.org/10.1145/3787205)

The scope and comparison boundaries for these works are documented in the [bounded literature review](phase3-major-venues-review-20261029.md). This selected list is not an exhaustive bibliography.

## Artifact map

- [Project status and open gates](project-status-2026-11-01.md)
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
- [Candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json)
- [Flashbots Dune source audit](flashbots-dune-sandwich-source-audit-20261101.md)
- [Frozen labeling protocol](labeling-protocol-2026-10.md)
- [Pool-event comparison protocol](pool-only-comparison-protocol-20261029.md)
