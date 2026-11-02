# MEV leakage gist and Bitquery history source screen — 2026-11-02

## Vaibhav Chellani MEV leakage gist

The public gist `vaibhavchellani/356395b7d441c6dbb6e4bf63cb996ddd` is a March 2026 summary of LiFi and Relay Ethereum transactions. It names three CSV files and reports aggregate MEV rates, but the gist's file list contains only `mev.md`; the named CSV inputs are not included. The report says transaction hashes were looked up in EigenPhi's GCS dataset and treats a non-hit as not-MEV, so the labels are provider-derived and coverage-dependent. It exposes only a small set of linked top-loss examples, not the underlying sample frame or complete front/victim/back transaction roles. The source observation window for the named transaction sample is not reported in the gist.

Disposition: `EXCLUDED_NO_SOURCE_ROWS_OR_REPRODUCIBLE_SAMPLE_FRAME_PROVIDER_LABELS`. No identities were inferred from truncated display text, and no examples were imported. Without the underlying rows and a dated population, neither cohort compatibility nor leakage can be established.

## Bitquery Ethereum historical Parquet

Bitquery advertises eight Ethereum Parquet tables from genesis to the present, including transactions, calls, events, transfers, and DEX trades with transaction hashes. Its dataset page lists a full-history price of USD 36,000 and sample files for recent snapshots (e.g. December 2025; DEX trades September 2026). This is a potential raw-data acquisition route, not a labeled sandwich dataset. The current free samples do not cover the frozen pre-Merge cohort; the full-history cut is commercial and was not purchased or downloaded.

Disposition: `NOT_ACQUIRED_COMMERCIAL_FULL_HISTORY_DATASET`. No paid request, download, candidate generation, overlap gate, scope check, replay, or labeling was performed. The project continues to use publicly available chain data and artifacts for its holdout acquisition.

## Counts and references

This bounded source screen adds zero candidate cases, scope passes, original replays, counterfactuals, holdout cases, and human labels. It is not an exhaustive claim about all commercial or public Ethereum data products.

- [Gist summary and disclosed method](https://gist.github.com/vaibhavchellani/356395b7d441c6dbb6e4bf63cb996ddd)
- [Bitquery Ethereum dataset page and pricing](https://www.bitquery.io/datastore/datasets/ethereum)
- Machine disposition: [`mev-gist-bitquery-source-screen-20261102.json`](../data/manifests/mev-gist-bitquery-source-screen-20261102.json)
