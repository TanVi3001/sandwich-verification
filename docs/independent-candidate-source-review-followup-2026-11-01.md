# Independent candidate-source review follow-up ? 2026-11-01

## Result

This bounded follow-up found no new source that can be admitted to the pre-Merge independent holdout without an inaccessible row export, paid full-history purchase, post-Merge-only data, or a materially different label unit. This is not an exhaustive claim that no source exists. No data was purchased, no sign-in was attempted with user credentials, no rows were imported, and no scope/replay was run.

## Leads reviewed

### Eden Network ? So You?ve Been Sandwiched (2021 review)

- Source: https://medium.com/edennetwork/so-youve-been-sandwiched-24ea7b689c9f
- Period: 2021 Ethereum
- Access: Article says output came from public BigQuery Ethereum dataset and links a Looker Studio dashboard; dashboard retrieval redirected to Google sign-in in this environment.
- Reproducibility: The article describes three consecutive transactions, same front/back from/to, victim different sender, WETH endpoint, profitable attack, followed by common-pool and transfer-flow parsing. It does not provide a pinned SQL query or an accessible row-level snapshot in the reviewed link.
- Fit: Potential independent candidate list for one-hop WETH cases, but methodology filters to profitable and single-pool cases; it is not independent gold truth and does not cover all project scope.
- Decision: `NOT_ACQUIRED_NO_REPRODUCIBLE_ROW_EXPORT`

### Bitquery Ethereum Historical Dataset

- Source: https://bitquery.io/datastore/datasets/ethereum
- Period: Genesis through 2026-10-22 as advertised at review time
- Access: Schema and sample files are public; full-history tier shown at USD 36,000. Delivery is paid.
- Reproducibility: Parquet transactions/events/transfers/traces/DEX trades can support reconstruction, but the product is raw chain data rather than an independent sandwich label pool.
- Fit: Technically compatible source of raw evidence but not an affordable independent candidate/label dataset for this project. No purchase or order was made.
- Decision: `EXCLUDED_COST_AND_NO_LABELS`

### Chainticks mev-tape Hugging Face dataset

- Source: https://huggingface.co/datasets/Chainticks/mev-tape
- Period: Visible examples block 25.1M?26.2M; Merge-era/post-Merge
- Access: Public dataset card reports CC-BY-4.0 and about 16k rows.
- Reproducibility: Rows are relay/builder MEV tape with transaction hashes and block metadata; no sandwich victim/front/back role label was established from the reviewed schema.
- Fit: Post-Merge and wrong label unit for a pre-Merge candidate pool.
- Decision: `EXCLUDED_TIME_PERIOD_AND_LABEL_SCHEMA`

### Remeasuring the Arbitrage and Sandwich Attacks of MEV in Ethereum

- Source: https://arxiv.org/abs/2405.17944
- Period: Paper reports chain-derived data through block 18,000,000 (2015?2023)
- Access: Paper describes large derived dataset and comparisons to ZeroMEV/Weintraub; no public row-level download or code artifact was found from the reviewed paper page.
- Reproducibility: Detection uses token balance changes, 44 DEX event patterns, and generalized multi-layer/conjoined sandwich logic; not directly aligned with this project?s narrow canonical V2 one-hop scope.
- Fit: Important prior work to compare in related work, but no admissible candidate export acquired.
- Decision: `NOT_ACQUIRED_NO_PUBLIC_ARTIFACT_FOUND`

### MEV Recon detector repository

- Source: https://github.com/koriyoshi2041/mev-recon
- Period: Live/current Ethereum blocks; observed examples are post-Merge
- Access: Public source code and live capture format.
- Reproducibility: Repository describes heuristic same-sender ordering and receipt verification; stored data accrues during a live run rather than a frozen pre-Merge sample.
- Fit: Useful implementation reference, no compatible historical candidate frame.
- Decision: `EXCLUDED_NO_HISTORICAL_FRAME`

## Project implication

The pre-London residual-frame census (seeds15?24) is closed for its assembled coverage union, but yielded zero leakage-cleared scope candidates. The source search adds no independent candidates or labels. Current replay and proof-backed comparator results remain limited to previously documented feasibility cases; these new scans contribute none. A full confirmatory evaluation still requires an independent candidate source/holdout, the preregistered sample targets, and two distinct blinded human reviewers. Do not interpret unavailable labels as negatives.

## Method and limits

The search was a bounded web/source screen using the linked source pages and dataset cards on 2026-11-01. Access/provenance statements above are limited to those pages; no hidden/private datasets were inferred. The paper page is not proof that no author-held dataset exists; it only lacked an accessible row-level artifact in this review.

### ZeroMEV API re-probe

The pinned public `/v1/mevBlock` route was re-probed read-only for block 12,584,666. It returned HTTP 530 from Cloudflare with no API body, so it still contributes no candidates. Even if available, the pinned schema lacks transaction hashes and its sandwich detection is methodologically related to `mev-inspect-py`; it would be a weak nomination/reference source, not independent gold truth. The earlier pinned route/schema audit is [here](external-candidate-source-audit-20261101.md).
