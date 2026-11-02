# No Place to Hide: candidate-source audit — 2026-11-02

## Source and artifact

The arXiv v1 paper *No Place to Hide: An Analysis on Protected Order Flow Sandwich Attacks* states that its Ethereum collection spans 1 July 2023 through 30 June 2026 and includes Uniswap V2–V4 and forks. Appendix A says swap rows, transaction metadata, and related analysis inputs are collected from chain RPC. The paper's Appendix E separately analyzes public-mempool Ethereum sandwiches; its reported public-scope corpus is 1,786,785 attacks. These are detector-produced research outputs, not independent blinded annotations.

The authors link a public collection/detection repository. The pinned default-branch commit reviewed here is `f5d2eb742612e0b56cd778ad9a41fd52c5a1d4b8` (2026-09-22). Its tree contains collection, detection, and CSV export scripts, but no released Ethereum DuckDB, CSV/Parquet candidate dump, or transaction-role bundle. The EVM README says the scripts populate a per-chain DuckDB from an RPC endpoint. The repository metadata does not declare a license. Thus the repository makes the method reproducible given RPC access; it is not a ready-to-sample hash-level dataset under the reviewed revision.

## Fit to the frozen project cohort

The collection starts after the Ethereum Merge (15,537,394), so none of the reported observation period overlaps the project's frozen pre-Merge cohort (canonical Uniswap V2 blocks 10,000,835–15,537,393). The paper's public-sandwich appendix is relevant adjacent work and a potential source for a separately specified post-Merge study, but it cannot supply cases to this project's current cohort. Its detection rule also groups legs across several transactions and can count multiple victims, which does not itself certify the project's one-hop exact-input victim scope or transaction-removal replay requirements.

The bounded artifact audit did not download or run the collection pipeline, access any private data, or query an RPC. No row-level hashes were available for leakage checks. Therefore no block/signer/pool/transaction overlap gate, scope gate, parent proof, original replay, counterfactual, or economics analysis was run for this source.

## Disposition

`RELATED_WORK_AND_REPRODUCIBLE_PIPELINE_ONLY_POST_MERGE_NO_RELEASED_CASE_EXPORT`.

This adds zero candidate cases, holdout cases, scope passes, replays, counterfactuals, or human labels. It is a bounded review of the public paper and pinned repository, not evidence that a usable export cannot be obtained from the authors or regenerated from RPC. The exact source findings and checks are in the [machine-readable manifest](../data/manifests/no-place-to-hide-source-audit-20261102.json).

## Reproduction references

- Paper: [arXiv:2609.28115](https://arxiv.org/abs/2609.28115); [HTML v1](https://arxiv.org/html/2609.28115v1), Sections 3 and Appendix A, Appendix E.
- Public artifact: [repository](https://github.com/liobaheimbach/No-Place-to-Hide-An-Analysis-on-Protected-Order-Flow-Sandwich-Attacks) at commit [`f5d2eb7`](https://github.com/liobaheimbach/No-Place-to-Hide-An-Analysis-on-Protected-Order-Flow-Sandwich-Attacks/tree/f5d2eb742612e0b56cd778ad9a41fd52c5a1d4b8); [EVM pipeline README](https://github.com/liobaheimbach/No-Place-to-Hide-An-Analysis-on-Protected-Order-Flow-Sandwich-Attacks/blob/f5d2eb742612e0b56cd778ad9a41fd52c5a1d4b8/evm/README.md).
- Frozen project scope: [`holdout-design-20261029.md`](holdout-design-20261029.md).
