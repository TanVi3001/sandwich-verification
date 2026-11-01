# BCCC-DeFiFraudTrans source audit — 2026-11-02

## Finding

York University's BCCC page describes a dataset of 1,026,867 Ethereum transaction samples from 2017–2024, associated with 9,374 wallet addresses and 79 features. The page says fraud labels are based on Etherscan tags and cross-checked with anomaly detection, consistency checks, and duplicate removal ([dataset page](https://www.yorku.ca/research/bccc/ucs-technical/cybersecurity-datasets-cds/defi-fraud-transactions-bccc-defifraudtrans-2025/)). The paper describes JSON files at wallet and transaction level, but the BCCC page's download action goes to a dataset request page rather than a public file archive ([paper](https://doi.org/10.1016/j.bcra.2025.100376); [request page](https://www.yorku.ca/research/bccc/ucs-technical/cybersecurity-datasets-cds/dataset-request/)).

This source cannot enter the current holdout from the public artifacts reviewed:

- The labels distinguish broad fraud from legitimate transactions; they do not identify sandwich front/victim/back roles or the project's one-hop Router02 scope.
- The page reports a 2017–2024 range and block identifiers as features, but does not expose rows or a downloadable block/hash list. The fraction in the frozen pre-Merge interval cannot be established without the requested data.
- Fraud labels are seeded from Etherscan tags; the additional anomaly checks do not make those labels independent human adjudications of sandwich behavior.
- The dataset is request-gated. No request was submitted and no researcher was contacted.

Disposition: `EXCLUDED_REQUEST_GATED_GENERIC_FRAUD_LABELS_NO_PUBLIC_ROWS`. No data was acquired; no scope, replay, or counterfactual ran. This adds zero candidate, holdout, or human-label rows. It remains a potential future nomination lead only if access is obtained and the row schema/provenance are inspected; even then it cannot substitute for role-level adjudication.

## Reproduction record

Source facts, limitations, and counts are recorded in [the machine-readable audit](../data/manifests/bccc-defifraudtrans-source-audit-20261102.json). This is a bounded review of the linked public pages and paper, not an exhaustive search for an alternate author-hosted release.
