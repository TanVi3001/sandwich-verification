# Marginal Effects of Ethereum MEV Reordering: source audit — 2026-11-02

## Source and data provenance

The May 2026 revision of *The Marginal Effects of Ethereum Network MEV Transaction Reordering* reports an analysis of Ethereum transaction ordering and sandwich transactions. The authors state that EigenPhi supplied the sandwich data. The paper describes attack roles and block positions in its analysis, but the public paper page does not link a row-level sandwich export, code repository, or downloadable transaction-hash dataset. It reports a single worked example in block 22,450,093 and gives a back-run transaction hash; it does not provide all three role hashes for that example in the paper text.

The reported sandwich sample spans October 2022 through September 2024; the detailed case analysis includes October 2024. This period is post-Merge and outside this project's frozen pre-Merge execution backend and holdout cohort. The source labels are attributed to EigenPhi's proprietary detection, not to two independent blinded human reviewers.

EigenPhi's public user guide documents dashboard exploration and individual transaction profiles. Its official API terms describe a paid API subscription and limit the stated release purpose to internal business use, excluding benchmarking or building a similar or competitive product. This audit did not use authenticated API access, scrape the dashboard, contact the provider, or download any data. A separate public-data-access review would be needed before using any provider data under suitable terms.

## Leakage, scope, and disposition

No row-level source artifact was available to pin or sample. Therefore no candidate hashes were acquired, and no block, signer, pool, or transaction overlap audit, scope gate, parent proof, original replay, counterfactual, or economics analysis was run. The source cannot contribute to the project's pre-Merge holdout or independent label set as currently published. Its aggregate claims may be cited as related work, with attribution to the provider-supplied dataset and the distinct post-Merge period.

This is a bounded publication and source-availability audit, not a claim that no data can be obtained from the authors or provider. It adds zero candidate cases, scope passes, replays, counterfactuals, holdout rows, and human labels.

## Reproduction references

- Paper: [arXiv:2508.04003](https://arxiv.org/abs/2508.04003), revised May 2026.
- Provider attribution and sample details: the paper's abstract, Section 5, and notes accompanying the October 2024 analysis.
- EigenPhi public dashboard guide: [Sandwich module](https://eigenphi-1.gitbook.io/arbitrage-scan-user-guide/sandwich).
- EigenPhi terms: [Terms and Conditions](https://www.eigenphi.com/terms-and-conditions).
- Machine-readable disposition: [`marginal-effects-mev-source-audit-20261102.json`](../data/manifests/marginal-effects-mev-source-audit-20261102.json).
