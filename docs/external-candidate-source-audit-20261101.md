# External candidate source audit: ZeroMEV public API

## Decision

ZeroMEV is a plausible external source for candidate nomination, but it is not usable from this run environment as of 2026-11-01. The documented public route was queried for two historical Ethereum blocks and both requests returned HTTP 530 with an empty response. No ZeroMEV rows were ingested, and this source contributed zero candidates, replay cases, or labels.

## Pinned interface review

- Repository: [zeromev/zeromev-api](https://github.com/zeromev/zeromev-api)
- Reviewed commit: [`c929a87d2656267a14f8ec2384685335820a9721`](https://github.com/zeromev/zeromev-api/commit/c929a87d2656267a14f8ec2384685335820a9721)
- Server mounts its public router at `/v1`; the Swagger schema describes unauthenticated `GET /mevBlock` with required `block_number` and optional `count` (up to 100).
- The response schema includes fields such as `block_number`, `tx_index`, `mev_type`, `protocol`, and economic estimates. It does not expose a transaction hash in the reviewed schema. A usable record would need to be joined to a canonical block by transaction index, then independently checked against the full block and receipts.
- Example calls tested: `https://data.zeromev.org/v1/mevBlock?block_number=12584666&count=1` and the same route for block `14959522`. Both returned HTTP 530 from this environment; neither produced a body to archive.

## Research use and limits

ZeroMEV describes its sandwich detections as internally reconstructed with methods modified from `mev-inspect-py`; its profit and user-loss values are estimates. Therefore a future API export can nominate candidate transactions and support a weak-reference sensitivity analysis, but cannot provide independent ground-truth labels for precision, recall, or the blinded adjudication target. The detector output must not replace on-chain reconstruction, scope checks, original replay, or human labels.

Because no response was retrieved, this audit does not establish which historical blocks the live API currently retains, the exact runtime payload for those blocks, or the API's data license/terms for bulk research reuse. Retry only after endpoint availability and terms are verified; preserve the raw response, request, retrieval timestamp, schema commit, and checksum before candidate processing.

## Sources

- [Pinned API source](https://github.com/zeromev/zeromev-api/tree/c929a87d2656267a14f8ec2384685335820a9721/api-server)
- [Pinned route mounting source](https://github.com/zeromev/zeromev-api/blob/c929a87d2656267a14f8ec2384685335820a9721/api-server/my-app.js)
- [Pinned public route source](https://github.com/zeromev/zeromev-api/blob/c929a87d2656267a14f8ec2384685335820a9721/api-server/src/routes/routes.js)
- [Pinned Swagger schema](https://github.com/zeromev/zeromev-api/blob/c929a87d2656267a14f8ec2384685335820a9721/api-server/swagger.json)
- [ZeroMEV technical description](https://github.com/zeromev/zeromev.github.io/blob/main/technical.md)
