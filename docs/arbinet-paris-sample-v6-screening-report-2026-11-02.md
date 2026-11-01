# ArbiNet Paris sample v6 screening — 2026-11-02

## Selection and full-block acquisition

This exploratory sample follows [Paris protocol v1](paris-exploratory-protocol-v1.md) and is not part of the pre-London holdout. It uses pinned ArbiNet commit `214e20d396e540fd4295c43c7875afbc3511c120`, dataset SHA-256 `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`, and seed `arbinet-paris-probe-v6`. The 1,000 selected positive hashes exclude 3,500 hashes from prior samples. Blockscout resolved 814 hashes; a checksum-linked Ethereum PublicNode fallback resolved the remaining 186. All 1,000 resolved.

The full-block scan retrieved 957 blocks through Alchemy public after resuming a checkpoint initially populated from PublicNode. The checkpoint retained each verified block body; 4,977 sampled source-positive transactions matched in those blocks. The scan emitted 798 position-only Router02 leads. Block-overlap filtering against six prior full-block manifests removed 242 blocks, retaining 715 blocks and 504 leads. All 504 were enriched against transaction and receipt data using Alchemy public.

## Receipt, pool, and scope gates

Enrichment found 39 leads whose nearest sampled source-positive neighbors had the same target. Six leads had the same V2 pair in the before, victim, and after receipts; each victim was one-hop exact-input, and all nine transactions in the six triples had successful receipts. All six share one pool component:

| Block | Victim transaction | Route | Pair |
|---:|---|---|---|
| 15,561,213 | `0xb0a7df4f57b70e2419e20a1dea8de468591ab7b11872eba94695e361e1cdb710` | WETH → STATE | `0xd34d4916440dba56a5719af981e646d69c9cec0d` |
| 15,561,257 | `0xcb53aa33bf5edf1a7ab996213b6d24dddd06f132496fb019f901d5c9f63f4fcc` | WETH → STATE | same |
| 15,561,653 | `0x110b53cf41528869fda4c3cef1e83e73bd25af16fdd7eeeded1a3ceba544c11b` | STATE → WETH | same |
| 15,561,660 | `0x8696451619ba6e1208911e90dc4ae130e5608ae4f5fe6c4f76187179ab21c6ec` | WETH → STATE | same |
| 15,561,687 | `0x4df0c0b80e1dfa4e2cbb249e94c8f747fa2847cf2c81d9812a7416922d5f7553` | WETH → STATE | same |
| 15,561,946 | `0x0efad4cd0bb90c525058474a6797a7f2b82f2c2d6230e1da47d2280798c85216` | WETH → STATE | same |

The pool is the previously excluded WETH/STATE component. STATE is not approved by the frozen source/runtime token registry, and earlier source review documented owner-controlled pausing. The six leads therefore fail pool-component independence and token scope. No full scope gate, original replay, counterfactual, or economic conclusion was run. ArbiNet's source-generated positive labels remain nominations, not independent human ground truth.

## Counts and interpretation

| Stage | Count |
|---|---:|
| Selected hashes / resolved hashes | 1,000 / 1,000 |
| Full blocks / source-positive transactions matched | 957 / 4,977 |
| Position-only leads before / after block-overlap filter | 798 / 504 |
| Same-pair receipt patterns / one-hop same-pair victims | 6 / 6 |
| Independent pool components among those six | 0 |
| Scope passes / original replays / counterfactuals | 0 / 0 / 0 |
| Independent holdout cases / human labels added | 0 / 0 |

The scan is exploratory, drawn from a detector-generated dataset with no explicit data license in the source repository, and cannot enter confirmatory denominators. Machine artifacts: [selected sample](../data/manifests/arbinet-training-positive-sample1000-v6-20261102.json), [RPC fallback](../data/manifests/arbinet-training-positive-sample1000-v6-rpc-fallback-20261102.json), [merged lookup manifest](../data/manifests/arbinet-training-positive-sample1000-v6-complete-20261102.json), [full-block scan](../data/manifests/arbinet-training-positive-sample1000-v6-block-screen-20261102.json), [block-independent frame](../data/manifests/arbinet-training-positive-sample1000-v6-block-independent-20261102.json), and [transaction/receipt enrichment](../data/manifests/arbinet-training-positive-sample1000-v6-enriched-20261102.json).
