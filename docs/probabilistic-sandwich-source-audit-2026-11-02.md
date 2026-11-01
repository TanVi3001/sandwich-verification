# Probabilistic sandwich study: candidate-source audit - 2026-11-02

## Source

The paper *Can Smaller Attacks Be More Effective? Understanding Probabilistic Sandwich Attack Strategies in Decentralized Exchanges* by Bumho Son, Yunyong Lee, and Huisu Jang is available as a PDF hosted by the Korean Securities Association. The PDF labels itself a preprint submitted to Elsevier and is also listed in the 2025 Korean Joint Academic Conference program. The paper reports empirical Uniswap V2/V3 data from November 2022 and describes access to an Erigon archive node. Its example is a Uniswap V2 BIOS/WETH event at block 16,009,112. See the [paper PDF](https://iksa.or.kr/file/download/7230) and [conference listing](https://iksa.or.kr/homepage/custom/announce1).

## Candidate-pool fit

The paper reports 1,263 Uniswap V2 front-run and back-run transactions and 1,089 victim transactions. These aggregate counts are not a row-level candidate manifest. The reviewed PDF does not link a downloadable transaction-hash export, code repository, or data supplement; the methods describe data gathered using an archive node. Therefore the source cannot currently be independently re-sampled or joined to exact canonical block transaction identities from its public artifact.

The reported empirical period is November 2022, after the Ethereum Merge. The displayed example at block 16,009,112 is also post-Merge. These records fall outside this project's frozen pre-Merge cohort and the current replay backend. We did not reconstruct or scope the paper's example from the figure alone, and did not attempt to infer unreported row-level hashes.

## Disposition

`EXCLUDED_POST_MERGE_NO_PUBLIC_ROW_LEVEL_EXPORT`. This is a relevant study of attack sizing, uncertainty, and attacker profit assumptions, but it does not add reproducible candidates to the existing holdout. No data was downloaded beyond the paper, and no scope, replay, counterfactual, comparator, or label was added. This bounded audit does not establish that the authors' data are unavailable by request or that no other source exists.

Machine-readable record: [source audit manifest](../data/manifests/probabilistic-sandwich-source-audit-20261102.json).
