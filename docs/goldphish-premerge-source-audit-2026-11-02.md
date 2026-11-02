# Goldphish pre-Merge candidate-source audit — 2026-11-02

## Candidate source

Goldphish is a distinct research implementation from the ArbiNet/ZeroMEV sources screened above. Its paper studies Ethereum blocks `9,569,113–15,111,876` (2020-02-28 through 2022-07-10) and reports 4,070,938 detected arbitrage transactions. The paper describes identifying 63,257 arbitrage transactions associated with sandwich behavior and removing them from its remaining arbitrage dataset. This makes its detection pipeline a plausible source for independently generated candidate nominations, but its output is still algorithmic and is not independent human ground truth.

The paper says its code and artifacts are in the public [Goldphish repository](https://github.com/ucsb-seclab/goldphish), pinned here to commit `51760b19416025f53bff65a6a78a4725f736fd01` (2023-10-04). The repository tree contains analysis and scraping code and exchange-address gzip files; the pinned tree has no published case-level sandwich transaction export, database dump, or frozen output manifest. No candidate rows or code were imported or executed in this audit. The repository's GitHub license endpoint returns 404, so a license for the code/data was not identified.

## Acquisition feasibility

The repository README requires a Geth archive node, estimates about 12 TB for that node and at least 2 TB for its PostgreSQL working directory, and says the top-of-block opportunity search may need about 500 workers for under a month. Its historical workflow scrapes and computes outputs from chain state; it is not a small downloadable candidate pool. The paper's described source code/artifacts therefore do not provide a directly reproducible row-level case file in this workspace. No archive node, PostgreSQL cluster, or bulk historical output was available, and none was provisioned.

This is a bounded availability/resource audit, not proof that the authors' raw database can never be obtained. A future run would need a lawful, versioned result export or the compute/storage resources to reproduce the pipeline, followed by direct hash recovery, canonical block/receipt checks, and all existing block/signer/pool/transaction gates. Only a fully scoped candidate could proceed to original replay; counterfactual must remain conditional on an original match.

## Result

Status: **PROMISING METHOD, NO CASE ROWS ACQUIRED**. Added zero candidate hashes, scope passes, replays, counterfactuals, comparator rows, holdout cases, or human labels. The source's published sandwich-related transactions were identified through its own arbitrage analysis and are not equivalent to a independently adjudicated sandwich dataset.

Machine-readable source and access evidence is in the [audit manifest](../data/manifests/goldphish-premerge-source-audit-20261102.json).

## Primary sources

- McLaughlin et al., [A Large Scale Study of the Ethereum Arbitrage Ecosystem](https://www.usenix.org/conference/usenixsecurity23/presentation/mclaughlin), USENIX Security 2023. The paper gives the study interval, output counts, and sandwich-identification procedure.
- [Goldphish source repository](https://github.com/ucsb-seclab/goldphish), pinned at the commit above. Its README documents the archive-node, database, and compute requirements.
