# libMEV candidate-source audit — 2026-11-02

## Finding

The public libMEV explorer and a 2026 paper using its dataset surfaced as a new candidate-source lead. The paper describes 2,216,621 Ethereum MEV transactions from September 2024 through August 2025, including 890,967 rows classified as sandwiches. Its public description says records contain transaction hash, block number, MEV type, proposer tip, and searcher profit ([paper on arXiv](https://arxiv.org/abs/2603.16333); [author post with data description](https://ethresear.ch/t/open-vs-sealed-auction-format-choice-for-maximal-extractable-value/24454)). The libMEV site offers filters and search over its bundle explorer ([libMEV](https://libmev.com/)).

This does not supply an admissible case for the frozen study:

- Every reported block is post-Merge and post-London; the current replay backend and registered cohort are pre-Merge.
- The reviewed paper and post do not link a pinned bulk row-level export or a downloadable archive. The explorer is interactive; no bulk extraction was attempted.
- The MEV type is a provider/dataset classification. It is a candidate nomination, not independent human adjudication of roles, scope, or victim loss.
- The released fields described in the paper do not include a documented victim hash/role field. Transaction hashes alone would require reconstruction of bundle roles and full-block evidence.

Disposition: `EXCLUDED_POST_MERGE_NO_PINNED_BULK_EXPORT_OR_ROLE_LABELS`. No data was downloaded, no credentials or paid access were used, and no scope or replay ran. This bounded audit adds no candidate or holdout count and does not establish that no usable source exists.

## Reproduction record

The source pages and their stated coverage/fields are recorded in [the machine-readable audit](../data/manifests/libmev-source-audit-20261102.json). Search date: 2026-11-02. The article reports a type total of 890,967 sandwich transactions; this is not treated as a count of independent sandwich events or eligible Uniswap V2 one-hop victims.

## Next research action

Continue searching for a public, pinned, pre-Merge transaction-level source with recoverable role hashes, then apply block/signer/pool/transaction leakage gates before scope selection. If the project deliberately expands beyond its frozen cohort, first specify and implement a separate post-Merge backend and study protocol; do not mix these libMEV records into the existing pre-Merge holdout.
