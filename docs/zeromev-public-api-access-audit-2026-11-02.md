# ZeroMEV public API historical-source audit — 2026-11-02

## Dataset fit

ZeroMEV published a transaction-level API intended to return MEV summaries by Ethereum block. The pinned public API repository is `zeromev/zeromev-api`, commit `c929a87d2656267a14f8ec2384685335820a9721` (2025-01-05), with MIT-licensed API code. Its OpenAPI schema describes `GET /v1/mevBlock?block_number=...&count=...`, including block number, transaction index, MEV type (`sandwich`, `frontrun`, `backrun`, and others), protocol, sender/recipient, and estimated economics. The API schema does not include a transaction hash; a returned block/index could be resolved against a canonical full block if the API data were available.

This is **not an independent detector source** for confirmatory holdout: ZeroMEV's own technical documentation says its sandwich classifier was modified from Flashbots `mev-inspect-py`, and its arbitrage/liquidation source is `mev-inspect-py`. It could still serve as a historical detector nomination/comparison source, but its labels cannot be treated as ground truth. The API repository's MIT license covers the server code; no separate license for the underlying MEV database was identified.

## Current endpoint checks

The CoW forum's 2025 maintenance post lists `api-zeromev.cow.fi` as the public API host. On 2026-11-02, that hostname returned DNS `NXDOMAIN`. The older `data.zeromev.org` host resolved but both its root and `/v1/mevBlock?block_number=12584666` returned HTTP 530 / Cloudflare error 1016. `api.zeromev.org` and `zeromev.org` returned HTTP 200 with the literal body `Hello World!` for the same route and `/docs`, not API data. No response contained a row. These were read-only requests; no credentials, account, or data export was obtained.

The public API repository itself is still available and its OpenAPI file documents the historical query shape, but the exposed API hosts checked above do not serve the dataset at the time of this audit. This is a bounded endpoint check, not proof that a replacement endpoint or private database export cannot exist.

## Result and admission gate

Status: **SCHEMA AVAILABLE, DATA ENDPOINT UNAVAILABLE, DETECTOR-DEPENDENT**. Added zero transaction hashes, candidates, scope passes, replays, counterfactuals, comparator rows, holdout cases, or human labels. Do not count a future ZeroMEV API sample as independent holdout without a separate independence decision and a verified data license. If service is restored, export the raw block/index rows with query time and checksums, reconstruct transaction hashes from canonical blocks, then apply all existing leakage and scope gates before replay.

Machine evidence: [API audit manifest](../data/manifests/zeromev-api-access-audit-20261102.json).

## Primary sources

- [ZeroMEV public API repository](https://github.com/zeromev/zeromev-api) and its pinned [OpenAPI schema](https://github.com/zeromev/zeromev-api/blob/c929a87d2656267a14f8ec2384685335820a9721/api-server/swagger.json).
- ZeroMEV's pinned [technical documentation](https://github.com/zeromev/zeromev.github.io/blob/fa9f166245799c9828bd52d189a4759caed93a5b/technical.md) describes its modified `mev-inspect-py` dependence.
- CoW DAO's [2025 infrastructure post](https://forum.cow.fi/t/grant-application-zeromev-infrastructure-maintenance-and-support/2859/7) lists the now-unresolved `api-zeromev.cow.fi` hostname.
