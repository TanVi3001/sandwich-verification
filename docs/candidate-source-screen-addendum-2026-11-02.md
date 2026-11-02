# Candidate-source screen addendum — 2026-11-02

## Newly checked public leads

| Source | What is public | Fit to the frozen study | Decision |
|---|---|---|---|
| [Ethereum transaction history, first 10 million blocks](https://zenodo.org/records/3906690) | Zenodo v1 describes 10 CSVs covering blocks 0–9,999,999; the listed archive is 27.4 GB. | The project's canonical Uniswap V2 factory deployment boundary is block 10,000,835. This artifact ends before V2 deployment, so it cannot contain a canonical Uniswap V2 case. | `EXCLUDED_BLOCK_RANGE_PRECEDES_UNISWAP_V2` |
| [MEV attack detector demo](https://github.com/soundesk/mev-attack-detector) | Public generated CSV and label files, described by the repository as synthetic. The README gives blocks 18,908,945–19,564,022 (Jan–Mar 2024). | Synthetic rows, post-Merge blocks, and no real transaction evidence; unsuitable for acquisition or replay. | `EXCLUDED_SYNTHETIC_POST_MERGE` |
| [BSC sandwiches dashboard](https://dune.com/blockspace_forensics_consortium/bsc-sandwiches-attacker-details) | Public dashboard listing BNB Smart Chain sandwich details. | Wrong chain for the frozen Ethereum mainnet cohort and current backend. | `EXCLUDED_WRONG_CHAIN` |
| [Solana protected-order-flow sandwich dataset](https://huggingface.co/datasets/Lioba/solana_sandwich_attack_dataset) | Public dataset page describes Solana signatures/slots and record files. | Wrong chain and execution model; not Ethereum transaction hashes or EVM blocks. | `EXCLUDED_WRONG_CHAIN` |
| [Mizrach and Yoshida, *The Marginal Effects of Ethereum Network MEV Transaction Reordering*](https://arxiv.org/abs/2508.04003) | The paper says EigenPhi supplied sandwich data and gives aggregate estimates plus a single example; no public row-level export or code release is linked. EigenPhi's official API terms describe paid access and restrict the stated purpose. | The reported sample is post-Merge, no reproducible hash-level export is linked, and provider labels are not independent blinded labels. No authenticated access or data download was used. | `RELATED_WORK_ONLY_NO_PUBLIC_ROW_LEVEL_CANDIDATE_ARTIFACT_POST_MERGE` |
| [Heimbach et al., *No Place to Hide: An Analysis on Protected Order Flow Sandwich Attacks*](https://arxiv.org/abs/2609.28115) | A public, pinned collection/detection/export code repository is available, but its reviewed tree contains no ready-to-sample Ethereum row export; data are collected from RPC. | The reported period is 2023-07-01–2026-06-30, entirely post-Merge; detector outputs are not blinded labels. The code is useful for method reproduction and related work, not the frozen pre-Merge holdout. | `RELATED_WORK_AND_REPRODUCIBLE_PIPELINE_ONLY_POST_MERGE_NO_RELEASED_CASE_EXPORT` |

No data was downloaded or imported. No candidate, scope result, original replay, counterfactual, holdout row, or human label was added. The checksummed disposition list is in the [machine-readable manifest](../data/manifests/candidate-source-screen-addendum-20261102.json). This is a bounded source screen, not an exhaustive claim that no usable source exists.

The separate EigenPhi-dependent paper audit is recorded in the [source report](marginal-effects-mev-source-audit-2026-11-02.md) and [machine-readable manifest](../data/manifests/marginal-effects-mev-source-audit-20261102.json).

The protected-order-flow study and its code artifact are audited separately in the [source report](no-place-to-hide-source-audit-2026-11-02.md) and [machine-readable manifest](../data/manifests/no-place-to-hide-source-audit-20261102.json). Its public-mempool results strengthen adjacent-work coverage but add no current-cohort cases.

## Implication

These leads do not loosen the remaining gates. Further work must find an independent, publicly reproducible Ethereum source whose block range overlaps the post-factory/pre-Merge cohort and whose raw rows permit reconstructing candidate roles. Any surviving candidate still needs block, signer, pool, and transaction leakage checks before scope; original replay must match before removal replay.
