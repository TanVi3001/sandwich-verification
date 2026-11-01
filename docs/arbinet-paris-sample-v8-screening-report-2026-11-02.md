# ArbiNet Paris sample v8 screening — 2026-11-02

## Selection and full-block acquisition

This is another exploratory sample under [Paris protocol v1](paris-exploratory-protocol-v1.md), outside the pre-London holdout. It uses ArbiNet commit `214e20d396e540fd4295c43c7875afbc3511c120`, dataset SHA-256 `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`, and seed `arbinet-paris-probe-v8`. It selected 1,000 positive hashes after excluding 5,544 distinct hashes from seven earlier sample manifests. All 1,000 transaction lookups succeeded against the public Alchemy RPC and mapped to 953 blocks.

The full-block scan validated block identities, complete transaction bodies, and indices. It matched 4,806 source-positive transactions and emitted 874 position-only Router02 leads. Block-overlap filtering against the union of eight earlier full-block screens removed 323 blocks, leaving 630 blocks and 405 leads. All 405 leads were enriched against canonical transaction and receipt responses.

## Receipt, pool, and scope gates

Enrichment found 44 leads whose nearest sampled source-positive neighbors had the same destination, five common-pair patterns in the before/victim/after receipts, and five one-hop same-pair victims. All 15 transactions across these five triples had successful receipts. Every pattern uses the same pair, `0xd34d4916440dba56a5719af981e646d69c9cec0d`, and the WETH/STATE route. This is the previously excluded pool component. STATE remains outside the frozen source/runtime-reviewed token registry; prior source review documented owner-controlled pausing.

All five leads therefore fail both pool-component independence and token scope. No full scope gate, original replay, counterfactual, or economics was run. The repeated source label and same-pool structure do not establish independent attack cases, ownership, intent, or victim harm.

## Counts and reproducibility

| Stage | Count |
|---|---:|
| Selected / resolved hashes | 1,000 / 1,000 |
| Blocks scanned / source-positive transactions matched | 953 / 4,806 |
| Position-only leads before / after block-overlap filter | 874 / 405 |
| Same-pair receipt patterns / one-hop same-pair victims | 5 / 5 |
| Distinct pool components among those five | 1 (already excluded) |
| Scope passes / original replays / counterfactuals | 0 / 0 / 0 |
| Independent holdout cases / human labels added | 0 / 0 |

ArbiNet labels are detector nominations, not independent human ground truth. The source repository does not explicitly license the dataset, and this sample is exploratory only. Machine records: [sample](../data/manifests/arbinet-training-positive-sample1000-v8-20261102.json), [full-block scan](../data/manifests/arbinet-training-positive-sample1000-v8-block-screen-20261102.json), [block-independent frame](../data/manifests/arbinet-training-positive-sample1000-v8-block-independent-20261102.json), and [transaction/receipt enrichment](../data/manifests/arbinet-training-positive-sample1000-v8-enriched-20261102.json).
