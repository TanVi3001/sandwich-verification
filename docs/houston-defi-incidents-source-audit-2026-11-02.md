# HOUSTON DeFi incident index audit — 2026-11-02

## Source and reproducibility

Reviewed the public [HOUSTON repository](https://github.com/ucsb-seclab/houston) at commit [`c3dc7bc49d03c131e721f3b4b2ec6cdbd956c954`](https://github.com/ucsb-seclab/houston/tree/c3dc7bc49d03c131e721f3b4b2ec6cdbd956c954). Its README says the `dataset/defi-incidents-dataset.pdf` index lists the attacks HOUSTON analyzed, with write-up marker, incident, attacked contract, block, and attack transaction hash; it also says only the PolyNetwork raw-data example is included because the remaining raw data are large. The PDF at the pinned commit is 120,347 bytes, four pages, SHA-256 `0113b6fa17fa39a58312627152e8600e1ba1d01b28ac6a52840fd387f83c7535`. Parsing with `pypdf 6.16.2` recovered 115 numbered records.

The repository's documented workflow additionally depends on an Erigon archive node plus a transaction index database. This audit only downloaded and parsed the public incident index; it did not run HOUSTON or acquire its raw protocol histories.

## Fit to this study

Of the 115 listed incident attack hashes, 41 lie between canonical Uniswap V2 deployment and the Merge boundary `[10,000,835, 15,537,394)`. Nineteen lie in the project's pre-London interval `[10,000,835, 12,965,000)`. These block positions fall within the already reviewed pre-Merge scan-window frame. Historical coverage combines scanner and registry versions, so this overlap rules them out as block-disjoint holdout rows but does not claim a same-version census.

The source is an index of DeFi incident exploit transactions, not a sandwich candidate pool: it gives one attack transaction per incident and does not provide front-run/victim/back-run roles or a same-block candidate bundle. Treating the listed attack transaction as a victim would be unsupported. Accordingly, none of the rows entered scope, original replay, or counterfactual. No label was inferred from the source's incident classification.

| Measure | Result |
|---|---:|
| Incident hashes parsed from pinned PDF | 115 |
| Hashes in pre-Merge interval | 41 |
| Hashes in pre-London study interval | 19 |
| Sandwich role sets supplied | 0 |
| New scope passes / matched original replays / counterfactuals | 0 / 0 / 0 |
| Independent holdout rows / human labels | 0 / 0 |

The full parsed row list, block classifications, source pin, and checksums are in the [machine-readable audit](../data/manifests/houston-defi-incidents-source-audit-20261102.json). This is a bounded source exclusion, not evidence that no eligible source exists.
