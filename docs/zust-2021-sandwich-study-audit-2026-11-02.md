# Züst 2021 large-scale sandwich study: source and candidate audit

**Reviewed:** 2026-11-02  
**Primary source:** Patrick Züst, [*Analyzing and Preventing Sandwich Attacks in Ethereum*](https://pub.tik.ee.ethz.ch/students/2021-FS/BA-2021-07.pdf), ETH Zürich bachelor's thesis, August 2, 2021.

## Finding

This thesis is substantial adjacent empirical work and must be included in any account of prior large-scale sandwich analysis. It reports scanning 2,367,980 Ethereum blocks from 2020-05-01 through 2021-04-30 and identifying 480,276 same-block front/back pairs. Its abstract reports aggregate profit estimates and a mitigation study. The period overlaps the project's pre-London historical interval.

The detection rule pairs two distinct ordered transactions that swap in opposite directions in the same pool, requiring the back-run input to equal the front-run output. A victim is optional; the thesis explicitly counts qualifying pairs even when the intervening transactions do not swap in that pool. Its economic subset includes 226,905 profitable attacks with exactly one victim sent to a Uniswap V2 or SushiSwap router. This is evidence that large-scale detection and sandwich economics were studied before the current project. The thesis does not answer the project's narrower measurement question: a proof-backed parent-state pool-event counterfactual versus exact signed-transaction removal and replay, measured at a scoped victim horizon.

## Candidate-pool disposition

The thesis says it ran a modified Geth node and exported swap-containing transaction receipts, then reports aggregate results. The thesis PDF and its bibliography do not identify a versioned row-level attack export, a code repository for the scan, or a downloadable case manifest. A search for the thesis title, its distinctive reported count, and author-linked code did not locate such an artifact. This bounded check does **not** prove that the author has no unpublished or separately hosted data. Without stable candidate hashes and provenance, the thesis cannot currently be imported as an independent replay pool.

The thesis's public order-splitting web tool is a separate artifact. Its illustrative cases or user-submitted simulations are not a substitute for the block-scan output and are not treated as a candidate source.

## Reproducibility and comparison boundary

| Question | Result |
|---|---|
| Large-scale empirical sandwich analysis predates this project? | Yes; this thesis reports a year-long analysis and aggregate outcomes. |
| Observation period overlaps the project's historical cohort? | Yes; 2020-05-01 to 2021-04-30 lies within the reviewed pre-London era. |
| Can reported cases be sampled from a pinned public row-level release located in this audit? | No. No such artifact was linked by the thesis or located in the bounded search. |
| Is the thesis a remove-suspects/full-EVM victim-horizon baseline? | No. Its primary analysis is event-pattern detection and aggregate economics, not that counterfactual intervention. |
| Does it establish the current project's research gap? | No. It narrows the defensible gap to the counterfactual measurement procedure and endpoint, which remain unproven as a consequential open problem. |

## Implication for claims

Do not claim that sandwich attacks lack large-scale empirical study, that their basic detection or economics is new, or that the thesis's aggregate totals were independently reproduced here. Any novelty argument must be limited to a well-specified measurement-validity question and supported by a sufficiently large independent, prospectively sampled, proof-backed comparison. Current exploratory comparator data do not meet that requirement; Phase 3 remains **NO-GO** and Phase 4 remains **NO-GO**.

