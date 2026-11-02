# Candidate-source screen follow-up — 2026-11-02

## Scope

This follow-up checks three newly surfaced public leads for hash-level Ethereum data that could supply independent candidates inside the frozen canonical Uniswap V2, pre-London cohort `[10,000,835, 12,965,000)`. A dataset row is only a discovery lead. It does not establish sandwich roles, scope, independence, or a verified replay.

## Results

| Source | Reproducibility and fields | Decision |
|---|---|---|
| [FairOnChain/Open Prices — Ethereum](https://fair.deepmining.ch/ethereum) | The project page advertises unauthenticated CSVs and lists Uniswap V2 WETH/USDC and WETH/USDT swap histories with transaction hash, block, pool and log index. Both advertised direct CSV paths returned HTTP 404 on 2026-11-02. The linked GitHub repository documents the schema but its `eth/` tree contains no `data/` directory or CSV payload. | `NOT_DOWNLOADABLE_AT_AUDIT_TIME`; no rows imported. Recheck the endpoints in a later source sweep. |
| [bhemen/uniswap-data](https://github.com/bhemen/uniswap-data/tree/1d65cedf7d7584a984f446f4afe90cd40a895464/data) | Pinned repository commit `1d65cedf7d7584a984f446f4afe90cd40a895464`. Two advertised Uniswap V2 pool CSVs downloaded and their Git blob IDs matched GitHub's API metadata. The source README identifies these as pool balance snapshots sampled every 100 blocks and explicitly says they do not contain individual swaps. The checked rows have only pool/token metadata, block/time, balances and LP supply; there is no transaction hash or transaction index. The GitHub API reports no repository license. Its Box event-log collection is explicitly Uniswap V3, not V2. | `EXCLUDED_NO_V2_SWAP_OR_TRANSACTION_ROWS`; zero candidate rows. Snapshot bytes were not retained in the project. |
| [SandWatch](https://github.com/fduwch/SandWatch) public artifact links | The README links OneDrive/Google Drive dataset folders and describes graph/CSV data, but the repository itself contains code and links, not a row-level dataset. The paper's real-world collection period is January–May 2024, after the Merge. The benchmark dataset's collection window and hash-level export were not independently established in this screen. | `NOT_ADMITTED_TO_PRE_LONDON_COHORT`; no rows imported. The 2024 collection is out of cohort; the benchmark link remains an unverified lead, not a reproducible sample frame. |

## Integrity and limitations

The two `bhemen/uniswap-data` files were fetched from the pinned repository `main` commit and compared against the GitHub API blob identifiers:

| File | Bytes | Git blob SHA-1 | SHA-256 |
|---|---:|---|---|
| `v2-0xb4e16d0168e52d35cacd2c6185b44281ec28c9dc-USDC-WETH.csv` | 20,426,055 | `91ede60f369add6ff640db24663ee51a04c64d15` | `26db5e19c9d23c22302f0d46f8c7afd9257ee697d7932d8c47c1284a4f11b898` |
| `v2-0x0d4a11d5eeaac28ec3f61d100daf4d40471f1852-WETH-USDT.csv` | 20,256,535 | `365ed5a59be5b6145ffbdf44633847ed89cb2f44` | `0edae0482673aa00a80a79dfa64ec167231641f1f6277f64ff6653a3c7e17d64` |

The downloaded snapshots were removed after schema verification because they cannot identify transactions. Only hashes and source metadata are retained here. No content from any of these sources passed leakage checks, token/source-runtime scope, replay, or case-level independence gates. There are no new candidate, scope, original-replay, counterfactual, holdout, or human-label counts.

Machine-readable evidence: [source-screen manifest](../data/manifests/candidate-source-screen-followup-20261102.json).

## Next action

Continue searching for a public, reproducible, pre-London hash-level case list or raw Uniswap V2 swap export. For any new rows, apply transaction/block/signer/pool leakage filters before scope selection; require an original full-block replay match before any suspect-removal branch. Keep human double-blind labels pending until two independent reviewers provide annotations.
