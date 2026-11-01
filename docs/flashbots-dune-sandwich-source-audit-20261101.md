# Flashbots on Dune source audit - 2026-11-01

## Finding

The archived [official Dune documentation for Flashbots community tables](https://github.com/duneanalytics/docsV2/tree/master/data-tables/community/flashbots) describes `flashbots.sandwiches` and `flashbots.sandwiched_swaps`. The schema includes a block number, front-run and back-run transaction hashes, sandwicher address, profit fields, and a transaction hash for each associated sandwiched swap. The documentation also states that Dune's Flashbots integration is powered by `mev-inspect-py`.

This is a plausible source of transaction-level nominations. Its output would remain detector-derived and must not be treated as independent ground truth. Since it uses the Flashbots `mev-inspect-py` engine, its overlap and algorithmic dependence must be assessed separately from the project's own sample and from ZeroMEV-derived labels.

## Acquisition status

The upstream documentation repository was archived on 2025-02-17 and does not publish a frozen query result, table snapshot, row coverage, or checksums. No Dune query result was obtained in this environment; no `DUNE_API_KEY` is configured. The documented schema alone does not establish coverage of the project's pre-London interval, data availability, or backend compatibility. No rows were imported or counted.

The documentation file was pinned at commit `b02bbbe84810d5681b1f5450fb18db4a397e2f41`; the current checksum and access state are recorded in [`candidate-source-access-audit-20261101.json`](../data/research/candidate-sources/candidate-source-access-audit-20261101.json).

## Admission gate

If a query result becomes available, preserve its SQL, query ID, Dune execution time, export checksum, and all source/version metadata. Then filter to the frozen block interval, canonical RPC-verify every referenced transaction and receipt, expand to complete blocks, and run block/signer/pool/transaction connected-component exclusions before scope gating. Original replay must match before any counterfactual. Keep Flashbots-derived labels marked as detector nominations, not reviewer ground truth.

Current status: **SCHEMA LEAD ONLY ? NO RESULT ACQUIRED, NO ROWS IMPORTED, NOT A HOLDOUT**.
