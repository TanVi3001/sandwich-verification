# Phase 3 major-venue literature check — 2026-10-29

## Decision

**The exact scoped comparison remains distinguishable from the papers reviewed, but the gap is not yet strong enough to support a novelty claim or a paper centered on “we remove suspected transactions and replay.” Phase 3 stays NO-GO; Phase 4 stays closed.** The gap is strongest as a possible *measurement-validity question*: whether swap-only/pool-level counterfactuals materially disagree with a proof-backed, full-transaction EVM intervention at the victim horizon, and how often exact removal makes the retained block invalid before or after the victim. The current independent evidence is far too small to answer that question.

This is an expanded, targeted literature check, not a systematic review. It found no peer-reviewed paper in the inspected sources with the entire locked treatment below, but it found substantial prior art for each broader ingredient: sandwich economics, per-swap reordering costs, historical EVM replay, counterfactual attribution, sandwich bundle execution, detection at scale, and the high-level remove/re-execute idea.

## Locked question used for screening

The project’s `remove-suspects-v1` case starts from the same parent state and block context, removes exactly the registered suspect transaction hashes, preserves every other signed transaction and its original relative order, and re-executes the retained block. It separately records full-block protocol validity and compares the victim’s output and account balance at the victim horizon. The current scope is pre-Merge Ethereum, canonical Uniswap V2 Router02, a one-hop exact-input victim, and reviewed ordinary-transfer tokens.

This intervention measures a **conditional execution difference given analyst-supplied suspect hashes**. It does not by itself identify an attacker, prove common ownership or intent, establish a sandwich, or estimate total victim loss. A full-block-invalid branch and a victim-horizon observation are separate outcomes.

## Search scope and limits

Review date: 2026-10-29. Targeted queries covered sandwich victim impact, EVM replay/removal, transaction-order counterfactuals, replayed sandwich bundles, source attribution, and published MEV detection. Sources inspected included official IEEE S&P, USENIX Security, NDSS, ACM CCS, Financial Cryptography, Springer, ACM DOI metadata, author repositories, arXiv manuscripts, and the existing project map. Queries included:

- `MEV sandwich transaction removal counterfactual replay victim impact Ethereum paper IEEE S&P CCS USENIX NDSS`
- `Ethereum MEV sandwich counterfactual simulation removing transactions block replay victim output academic paper`
- `transaction reordering order dependence Ethereum block replay transaction removal counterfactual conference paper`
- `victim loss sandwich Ethereum replay state replay counterfactual paper`
- `site:ieeexplore.ieee.org sandwich MEV Ethereum counterfactual replay transaction removal`
- `site:dl.acm.org Ethereum sandwich attacks transaction replay detection CCS paper MEV`
- `site:usenix.org Ethereum sandwich attack MEV replay counterfactual transaction`
- `site:ndss-symposium.org Ethereum MEV sandwich transaction ordering attacks`
- `site:dl.acm.org sandwich Ethereum MEV attack detection replay transaction ordering`
- title/DOI searches for the closest S&P, CCS, FC, NDSS, USENIX, ACM TWEB, Springer, and 2025–2026 preprint results listed below.

This did not exhaustively query every scholarly database, enumerate every journal, or snowball every citation. Full text was inspected for the closest methods where the primary source was available. A publisher page that blocked automated access was cross-checked against its DOI/official proceedings page and the author-hosted primary manuscript. “No exact match found” below is limited to this screening and is not a proof of absence.

## Closest relevant prior work

| Work and venue/status | Method and overlap | Difference from the locked question; implication |
|---|---|---|
| [High-Frequency Trading on Decentralized On-Chain Exchanges](https://doi.org/10.1109/SP40001.2021.00027), IEEE S&P 2021 | Formalizes sandwich attacks on Uniswap-style AMMs, models victim slippage and attacker profit, and studies transaction positioning and execution. | Important sandwich economics and ordering prior art. It does not perform the locked full-block removal/re-execution treatment. The project cannot claim that measuring sandwich slippage or victim execution effects is new. |
| [Eliminating Sandwich Attacks with the Help of Game Theory](https://doi.org/10.1145/3488932.3517390), ACM ASIA CCS 2022 | Introduces an analytical sandwich game from attacker and victim perspectives and evaluates slippage-tolerance strategies on Uniswap-style AMMs. | Further establishes analytical victim-cost and sandwich-economics prior art. It does not replay complete historical blocks after exact suspect deletion, so it is adjacent rather than a direct baseline. |
| [Quantifying Blockchain Extractable Value: How dark is the forest?](https://doi.org/10.1109/SP46214.2022.9833734), IEEE S&P 2022 | Measures sandwich/arbitrage/liquidation MEV and presents generalized transaction imitation/replay that replaces an unconfirmed victim transaction to front-run it. | Strong prior art for replay-based MEV analysis and block-state simulation, but its counterfactual constructs an attack by cloning/replacing a pending transaction; it does not remove included suspects and replay all other signed transactions. |
| [A Large Scale Study of the Ethereum Arbitrage Ecosystem](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin), USENIX Security 2023 | Large-scale DEX arbitrage analysis and identification of sandwich-attack components that can otherwise be mistaken for standalone arbitrage. | Relevant to structural labeling, attacker asset flows, and MEV accounting. It does not estimate the victim-horizon output under `remove-suspects-v1`. |
| [The Costs of Swapping on Decentralized Exchanges](https://www.ifca.ai/fc24/preproceedings/206.pdf), Financial Cryptography 2024 (the earlier preprint title was *Don't Let MEV Slip: The Costs of Swapping on the Uniswap Protocol*) | Empirically measures swap costs and defines **reordering slippage** by comparing an executed swap with hypothetical prices under random permutations of realized block trades. Its analysis includes sandwich effects and uses a large Uniswap V3 sample. | This is the closest published prior work for user-side execution-cost measurement. Its counterfactual permutes realized pool trades, executing them regardless of transaction-level slippage checks; it is not a full EVM transaction replay, does not remove suspect hashes, and also captures arbitrage/back-run effects. Thus the project's outcome is narrower, but “measure per-swap MEV cost” is not a defensible novelty claim. |
| [Rolling in the Shadows: Analyzing the Extraction of MEV Across Layer-2 Rollups](https://doi.org/10.1145/3658644.3690259), ACM CCS 2024 | Measures MEV across Ethereum and rollups and proposes/evaluates cross-layer sandwich attacks using historical transaction data. The authors publish a dataset and code. | Relevant to empirical sandwich feasibility and impact. It studies cross-layer/Rollup settings and attack feasibility, not exact removal of included L1 suspects with all retained transactions replayed. |
| [MEVisor: High-Throughput MEV Discovery in DEXs with GPU Parallelism](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/), NDSS 2026 | Searches and simulates arbitrage and sandwich bundles. It uses `vm.apply` to simulate the victim’s DEX trade and validates discovered bundles on a CPU mainnet fork. Its sandwich replay table includes 115 Uniswap V2 bundles with matching GPU/CPU outcomes. | This is the closest peer-reviewed EVM execution/replay comparator. It establishes that sandwich-bundle simulation and Uniswap V2 execution validation are already published. However, it optimizes attacker bundles; for throughput it simulates only the victim’s DEX swap execution, and the paper acknowledges that this can miss other transaction state changes. It does not remove suspects and replay the full retained signed block or measure the victim’s actual output delta under that intervention. This narrows a possible contribution to *validated full-transaction completeness and its measured consequences*, not replay itself. |
| [SandWatch: Towards Detecting Sandwich Attacks in Ethereum Using a Dual-Task Graph Neural Network](https://doi.org/10.1145/3787205), ACM Transactions on the Web 2026 | Combines heuristics, graph learning, and positive-unlabeled learning; reports large-scale sandwich detections, including multi-attack and cross-block variants, compared with a benchmark platform. The authors publish code and dataset links in the [project repository](https://github.com/fduwch/SandWatch). | Major-journal prior art for detection and benchmark evaluation. It does not supply a full-block EVM victim-horizon counterfactual. Its benchmark agreement is not independent blind ground truth for this project. |
| [A Geth-based real-time detection system for sandwich attacks in Ethereum](https://doi.org/10.1007/s10791-024-09445-6), *Discover Computing* 2024 | Implements in-block sandwich-pattern detection in Geth and reports throughput/detection results. | Detection system, not counterfactual victim-loss validation; it does not establish the same estimand. It is useful as a journal comparison but carries less weight than the S&P/CCS/USENIX/NDSS papers above. |
| [Design and implementation of a real-time detection system for multi-token sandwich attacks in Ethereum based on Geth client](https://doi.org/10.1007/s10791-025-09694-z), *Discover Computing* 2025 | Extends Geth-based detection to multi-token sandwich patterns. | Detection coverage is adjacent evidence that classification remains active research; it does not compare actual victim output against a full-transaction removal counterfactual. |
| [The Origins of MEV: Systematic Attribution of Arbitrage Opportunity Creation at Scale](https://arxiv.org/abs/2604.27979), arXiv preprint 2026 | Proposes archive-state replay and modified transaction prefixes to attribute atomic-arbitrage profit to source transactions; evaluates over one million Polygon blocks. | Not peer reviewed as of this review and explicitly excludes sandwich attribution. It still weakens novelty claims for deterministic counterfactual replay and transaction-level MEV attribution in general. A future paper must explain why victim-impact attribution is distinct from this source-attribution question. |
| [Permuting Transactions in Ethereum Blocks: An Empirical Study](https://arxiv.org/abs/2509.25415), arXiv preprint 2025 | Executes repeated permutations of over 335,000 Ethereum blocks and measures protocol violations, execution errors, and gas changes. | Not an exact treatment and not peer reviewed as of this review. It is directly relevant to block-level validity: retained transactions can fail when dependencies or ordering change. It does not isolate sandwich suspects or victim economics. |
| [Bend-MEV PRD](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine), product specification / GitHub | Explicitly specifies: remove the suspected MEV transactions, re-execute the remainder from pre-block state, and compare actual vs counterfactual victim output. | This is a direct conceptual match to the high-level operation. The current public repository has one commit and only `docs`, `README.md`, license, and `.gitignore`; the implementation described in the PRD is not present in the public tree. It is not a peer-reviewed or reproducible experimental baseline, but it rules out claiming the *general idea* of removal/replay as new. |

Other already-reviewed adjacent work remains separate: Remeasuring (arXiv 2024) detects and values sandwich/arbitrage patterns; Lechner/T-RACE reverses transaction pairs; block-permutation studies reorder transactions; none is an aligned direct baseline for the locked treatment.

## Gap-strength assessment

### What survives this review

The specific combination is still distinguishable in the bounded literature: proof-backed parent state; a matched original replay; exact suspect deletion; unchanged signed bytes and relative order for every retained transaction; explicit protocol-validity reporting; and a victim-horizon result on a scope-gated Uniswap V2 case. The closest published papers answer neighboring questions, not this exact one. A reproducible comparison may therefore be useful as a **measurement protocol or validation study**.

### What does not survive

- “Counterfactual EVM replay for MEV is new” is contradicted by S&P 2022, FC 2024, NDSS 2026, and the 2026 attribution preprint.
- “Replay sandwich transactions and compare victim outcomes is new” is too broad after MeVisor and the Bend-MEV specification.
- “Measure sandwich victim cost/slippage is new” is contradicted by S&P 2021 and FC 2024.
- “There is no prior idea of deleting MEV transactions and replaying the block” is contradicted directly by the Bend-MEV PRD.
- “Nonce-gap is a novel subgroup” is not supported: one curated pilot case has a gap, while the only current independent case is not protocol-invalid. Neither gives a population rate.

### Current strength rating

**Novelty as a new algorithm/system: weak and unsupported.**

**A narrow empirical question about whether full signed-transaction replay changes victim-horizon measurements relative to swap-only/pool-state counterfactuals: plausible but unproven.** To make that a paper contribution, first freeze an executable comparator and a paired primary endpoint (for example, the rate at which the two methods change the sign or a predeclared materiality classification of victim-boundary output/balance delta). Define the handling of invalid full-block branches, report paired effect sizes and confidence intervals, and calculate sample size for that paired endpoint. The existing 385-primary and 291-external targets were designed for other precision/prevalence goals; they do **not** automatically power this new method-comparison hypothesis. Then demonstrate a meaningful, reproducible difference on independent data. “Our implementation is more exact” alone is not a contribution.

**Current paper readiness: not ready for a novelty or sandwich-loss claim.** A methods/measurement paper becomes plausible only after the independent frame, matched replays, powered sample, and blinded human labels are completed. The frozen [labeling protocol v1](labeling-protocol-2026-10.md) remains appropriate; the current pilot is exploratory and excluded from confirmation.

## Existing evidence gate and nonce question

The current independent feasibility set has one scope-passed case (`RPC13540927_329a3d1b`): original replay matched 494/494 transactions; the exact removal branch replayed 492 retained transactions and did not report a nonce/protocol-invalid outcome. An exploratory fixed-input pool-event calculation produced the same victim output as full-EVM removal (`96.448478853865990818 ETH`, zero method difference), but its starting reserves were reverse-inferred from block logs because the saved witness lacks a parent storage proof. It is not a confirmatory observation. This is one machine-feasibility case, not an independent label or a rate estimate. The curated 30-case pilot and its single nonce-gap case also cannot estimate prevalence. The registered targets remain **385 primary and 291 external cases**, with two distinct blinded reviewers required; there are still no returned human labels. See the [holdout audit](holdout-feasibility-audit-20261029.md), [progress log](progress.md), and [pool-event comparison protocol](pool-only-comparison-protocol-20261029.md).

Treat nonce dependency as an outcome/stratum in the registered intervention, not a new method contribution. Count separately: a gap before the victim (no comparable victim outcome), a gap after the victim (victim horizon measurable but full-block branch invalid), and a branch valid through full block. A nonce-repair or dependency-closure rule is a different intervention and needs its own pre-registration and evaluation.

## Next pipeline step

The internal prospective paired protocol is now recorded in [pool-event-comparison-protocol](pool-only-comparison-protocol-20261029.md); it is not externally time-stamped. Its default exact-binomial plan requires 169 independently sampled, proof-supported, pool-baseline-comparable cases to distinguish a 5% material-disagreement rate from 10% at one-sided alpha 0.05 and 80% power; enroll 212 for a 20% reserve. The existing 385-primary target can supply this only if the case selection and baseline-comparable effective count meet that design. Next, acquire the source-disjoint frame, scope-gate, pin parent reserves and full blocks, match original replay, and run both calculations on the same victim. Submit blind packets to two different reviewers and preserve nonce strata. Do not start Phase 4 or write a novelty claim until independent evidence shows a reproducible, consequential difference.

## Primary source links

- IEEE S&P 2021: [publisher DOI](https://doi.org/10.1109/SP40001.2021.00027), [UCL record and abstract](https://discovery.ucl.ac.uk/id/eprint/10182332/).
- ACM ASIA CCS 2022: [publisher DOI](https://doi.org/10.1145/3488932.3517390), [ETH Zürich publication record](https://www.research-collection.ethz.ch/entities/publication/a995cb22-02fd-4fb1-962d-5455b5417baf).
- IEEE S&P 2022: [publisher DOI](https://doi.org/10.1109/SP46214.2022.9833734), [UCL record](https://discovery.ucl.ac.uk/id/eprint/10182325/).
- USENIX Security 2023: [official conference paper page](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin).
- FC 2024: [official IFCA proceedings PDF](https://www.ifca.ai/fc24/preproceedings/206.pdf).
- ACM CCS 2024: [DOI](https://doi.org/10.1145/3658644.3690259), [author-hosted manuscript](https://www.shwetashinde.org/publications/rollups_ccs24.pdf), [dataset/artifacts](https://zenodo.org/records/12786367).
- NDSS 2026: [official paper page and paper PDF](https://www.ndss-symposium.org/ndss-paper/mevisor-high-throughput-mev-discovery-in-dexs-with-gpu-parallelism/).
- ACM TWEB 2026: [DOI](https://doi.org/10.1145/3787205), [author repository](https://github.com/fduwch/SandWatch).
- Springer 2024: [publisher article](https://doi.org/10.1007/s10791-024-09445-6).
- Springer 2025: [publisher article on multi-token sandwich detection](https://doi.org/10.1007/s10791-025-09694-z).
- Recent preprints: [Origins of MEV](https://arxiv.org/abs/2604.27979), [Permuting Transactions](https://arxiv.org/abs/2509.25415).
- Direct conceptual prior art: [Bend-MEV PRD](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine), [current public repository tree](https://github.com/SophonPrime/bend-mev).

## Post-review feasibility update — 2026-10-29

A parent-root EIP-1186 proof is now available for the existing scope-passed case, and the registered comparator has been executed after the matched original and removal replays. Both methods return the same victim output. The case remains excluded from confirmation because its output was examined before protocol v1 froze; this does not establish that the methods agree generally. Eight additional source-disjoint scan batches found no candidate. The novelty decision remains **NO-GO** pending an independently sampled, consequential result and independent human labels.
