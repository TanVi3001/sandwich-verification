# ArbiNet Paris sample v7 screening — 2026-11-02

## Selection and block acquisition

This exploratory sample follows [Paris protocol v1](paris-exploratory-protocol-v1.md), outside the pre-London holdout. It uses ArbiNet commit `214e20d396e540fd4295c43c7875afbc3511c120`, dataset SHA-256 `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`, and seed `arbinet-paris-probe-v7`. It selected 1,000 positive hashes after excluding 4,544 distinct hashes from six earlier sample manifests. Blockscout resolved 900; a checksum-linked Alchemy Public fallback resolved the remaining 100. The resolved sample maps to 959 blocks.

Full-block retrieval validated each block number, hash, transaction list, and transaction index. The scan matched 4,793 source-positive transactions and produced 874 position-only Router02 leads. Excluding blocks in the union of seven prior full-block screens removed 279 blocks, leaving 680 blocks and 466 leads. Transaction and receipt enrichment covered all 466 leads.

## Receipt and scope results

Enrichment found 27 leads whose nearest sampled source-positive neighbors had the same destination, two leads with a common V2 pair in the three receipts, and one one-hop same-pair victim. All three transactions in both patterns had successful receipts.

| Block | Victim | Route | Disposition |
|---:|---|---|---|
| 15,562,010 | `0x84fbf419eb809eddc6555733017358adb7bd06e494304a73c1f23c8abc6ed32e` | one-hop STATE → WETH | Pair `0xd34d4916440dba56a5719af981e646d69c9cec0d`, the already excluded WETH/STATE pool component. STATE is unreviewed under the frozen token registry and prior source review documented owner-controlled pausing. Excluded before scope/replay. |
| 15,577,214 | `0xda657b6c3a58369d9663fc5a58b33ced20ef36e7a0620ce2de989357d30c1148` | two-hop USDT → WETH → token | Fails the frozen one-hop victim condition; the output token is also not source/runtime reviewed. Excluded before scope/replay. |

Neither lead passed scope. No original replay, counterfactual, or economics was run. These patterns are structural leads, not proof of attack roles, common ownership, profit, or victim loss.

## Counts and reproducibility

| Stage | Count |
|---|---:|
| Selected / resolved hashes | 1,000 / 1,000 |
| Blocks scanned / source-positive transactions matched | 959 / 4,793 |
| Positional leads before / after block-overlap filter | 874 / 466 |
| Same-pair receipt patterns / one-hop same-pair victims | 2 / 1 |
| Scope passes / original replays / counterfactuals | 0 / 0 / 0 |
| Independent holdout cases / human labels added | 0 / 0 |

ArbiNet labels are detector nominations, not independent human ground truth; the source repository does not explicitly license the dataset. This exploratory sample cannot enter confirmatory denominators. Machine records: [initial sample](../data/manifests/arbinet-training-positive-sample1000-v7-20261102.json), [RPC fallback](../data/manifests/arbinet-training-positive-sample1000-v7-rpc-fallback-20261102.json), [merged lookups](../data/manifests/arbinet-training-positive-sample1000-v7-complete-20261102.json), [full-block scan](../data/manifests/arbinet-training-positive-sample1000-v7-block-screen-20261102.json), [block-independent frame](../data/manifests/arbinet-training-positive-sample1000-v7-block-independent-20261102.json), and [receipt/route enrichment](../data/manifests/arbinet-training-positive-sample1000-v7-enriched-20261102.json).
