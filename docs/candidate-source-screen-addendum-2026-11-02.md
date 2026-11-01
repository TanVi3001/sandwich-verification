# Candidate-source screen addendum — 2026-11-02

## Newly checked public leads

| Source | What is public | Fit to the frozen study | Decision |
|---|---|---|---|
| [Ethereum transaction history, first 10 million blocks](https://zenodo.org/records/3906690) | Zenodo v1 describes 10 CSVs covering blocks 0–9,999,999; the listed archive is 27.4 GB. | The project's canonical Uniswap V2 factory deployment boundary is block 10,000,835. This artifact ends before V2 deployment, so it cannot contain a canonical Uniswap V2 case. | `EXCLUDED_BLOCK_RANGE_PRECEDES_UNISWAP_V2` |
| [MEV attack detector demo](https://github.com/soundesk/mev-attack-detector) | Public generated CSV and label files, described by the repository as synthetic. The README gives blocks 18,908,945–19,564,022 (Jan–Mar 2024). | Synthetic rows, post-Merge blocks, and no real transaction evidence; unsuitable for acquisition or replay. | `EXCLUDED_SYNTHETIC_POST_MERGE` |
| [BSC sandwiches dashboard](https://dune.com/blockspace_forensics_consortium/bsc-sandwiches-attacker-details) | Public dashboard listing BNB Smart Chain sandwich details. | Wrong chain for the frozen Ethereum mainnet cohort and current backend. | `EXCLUDED_WRONG_CHAIN` |
| [Solana protected-order-flow sandwich dataset](https://huggingface.co/datasets/Lioba/solana_sandwich_attack_dataset) | Public dataset page describes Solana signatures/slots and record files. | Wrong chain and execution model; not Ethereum transaction hashes or EVM blocks. | `EXCLUDED_WRONG_CHAIN` |

No data was downloaded or imported. No candidate, scope result, original replay, counterfactual, holdout row, or human label was added. The checksummed disposition list is in the [machine-readable manifest](../data/manifests/candidate-source-screen-addendum-20261102.json). This is a bounded source screen, not an exhaustive claim that no usable source exists.

## Implication

These leads do not loosen the remaining gates. Further work must find an independent, publicly reproducible Ethereum source whose block range overlaps the post-factory/pre-Merge cohort and whose raw rows permit reconstructing candidate roles. Any surviving candidate still needs block, signer, pool, and transaction leakage checks before scope; original replay must match before removal replay.
