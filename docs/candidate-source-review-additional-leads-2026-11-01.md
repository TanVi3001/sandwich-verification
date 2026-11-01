# Candidate-source review: additional public leads (2026-11-01)

## Question

Do additional public leads provide reproducible, independent, pre-Merge Ethereum sandwich candidate rows that can be verified by the existing transaction/block/receipt pipeline?

## Findings

| Lead | Public evidence | Fit decision |
|---|---|---|
| [Ethereum DEFIER dataset](https://serea.github.io/dataset/) / [USENIX Security 2021 paper](https://www.usenix.org/conference/usenixsecurity21/presentation/su) | The author page describes 42 DApp exploit incidents, 126 transaction clusters, 58,555 transactions, manual annotations, and says access requires email. Its schema includes transaction hash, DApp, group, and attack stage. The paper concerns DApp exploits, not sandwich roles or Uniswap V2 victim one-hop swaps. | Not a candidate pool for this study. It is access-gated and the research unit/labels do not match the sandwich scope. No request was sent. |
| [Non-Atomic Arbitrage in Decentralized Finance](https://doi.org/10.1109/sp54263.2024.00256) | The paper describes using ZeroMEV labels to identify sandwiches, arbitrage, and liquidations, then compares non-atomic arbitrage. This points back to the already reviewed ZeroMEV label source; no independent downloadable candidate export was located in this bounded check. | Relevant related work and a secondary label provenance lead, not an independent candidate source. No new rows acquired. |
| [AmericanCrypto MEV Events](https://www.americancrypto.net/sandwich) and [API docs](https://www.americancrypto.net/docs) | Follow-up retrieval succeeded. The public web feed displays only the most recent 15 events; the displayed live examples are post-Merge. The documented JSON API exposes range and event filters, but direct `/v1/*` calls require an API key and the docs specify an active paid subscription. The documentation example range begins at block 19,123,456, also post-Merge; this is example metadata, not proof of the service's complete historical range. The page/docs do not establish a free bulk export, pre-Merge coverage, independent label adjudication, or a redistribution license. | Not admissible for the current pre-Merge holdout without paid/authenticated access and verified older coverage. No account, key, purchase, or data request was made; no rows were imported. |

## Pipeline effect

No dataset was downloaded or imported. No case entered leakage grouping, scope, replay, or a counterfactual. Candidate and label counts are unchanged. This is a bounded source screen; it does not show that no admissible dataset exists.

## Decision

The independent-source gate remains open. The current public leads are either outside the sandwich task definition, derivative of ZeroMEV, access-gated, require paid API access, or do not establish pre-Merge coverage and reproducible data. The pre-London residual frame remains exploratory, and it cannot substitute for the registered independent holdout. See the [prior source review continuation](independent-candidate-source-review-continuation-2026-11-01.md).
