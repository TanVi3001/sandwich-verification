# ArbiNet Paris sample v5 screening — 2026-11-02

## Frozen selection and lookup

This is an exploratory Paris-era continuation under [Paris protocol v1](paris-exploratory-protocol-v1.md), not part of the pre-London holdout. It uses ArbiNet commit `214e20d396e540fd4295c43c7875afbc3511c120` and dataset SHA-256 `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`. Seed `arbinet-paris-probe-v5` selected 1,000 source-positive hashes after excluding 2,500 hashes from earlier samples. Blockscout resolved 720; a checksum-linked Ethereum PublicNode fallback resolved the remaining 280. All 1,000 transactions resolved, mapping to 950 blocks.

The full-block screen found 726 position-only Router02 leads. Removing the 180 sampled blocks that overlapped earlier ArbiNet block screens retained 770 blocks and 523 leads. Receipt and route enrichment found 24 nearest same-target leads, one lead with the same V2 pair in all three receipts, and one one-hop exact-input victim using that same pair. These are candidate-structure observations, not attack labels.

## Leakage and scope decision

The sole one-hop same-pair lead is in block 15,561,615:

- before: `0x41f81252000ee3c839420051e9c0121e18015500614f4340b9dd1614da6a42be`;
- victim: `0x2d2c92ddd414d27e8cd153ab56b79f635a4f5d649b4783a3aff8e0e7537829a6`;
- after: `0x64ff6cdfcc58fded01214081719b2d90c362471853c44cdfb32ec4575d9984db`;
- route: one-hop WETH → STATE, through canonical Router02;
- pair observed in all three successful receipts: `0xd34d4916440dba56a5719af981e646d69c9cec0d`.

This pair is the same WETH/STATE pool component already excluded in earlier ArbiNet samples. STATE is also outside the frozen token policy: source/runtime review has not approved its transfer behavior (the earlier review found owner-controlled pausing). Therefore the lead is excluded on pool-component overlap and token-scope grounds. It did not pass scope; no original replay or counterfactual was run. No signer identity is used to infer common ownership or intent.

## Parent-proof endpoint finding

The lead's pair account at parent block 15,561,614 did yield a parent-root-verified EIP-1186 proof and code bytes through the public no-key Alchemy endpoint. This is a successful provider capability probe only. It does not override the independent pool/token exclusions and does not make the lead eligible for replay. The witness is retained in ignored local storage; checksum and proof details are in [the probe manifest](../data/manifests/arbinet-paris-v5-state-pool.historical-proof-probe.json) and [endpoint audit](archive-proof-endpoint-audit-2026-11-02.md).

## Counts and reproducibility

| Stage | Count |
|---|---:|
| Hashes selected / resolved | 1,000 / 1,000 |
| Blocks fetched / retained after block-overlap filter | 950 / 770 |
| Position-only leads before / after filter | 726 / 523 |
| Same-pair receipt patterns / one-hop same-pair victims | 1 / 1 |
| Full-scope passes / original replays / counterfactuals | 0 / 0 / 0 |
| Independent holdout cases / human labels added | 0 / 0 |

The source labels are not independent human ground truth, its repository does not explicitly license the dataset, and this already-screened exploratory sample is not eligible for confirmatory inference. Machine-readable artifacts: sample and fallback manifests, [merged lookups](../data/manifests/arbinet-training-positive-sample1000-v5-complete-20261102.json), [full-block screen](../data/manifests/arbinet-training-positive-sample1000-v5-block-screen-20261102.json), [block-independent frame](../data/manifests/arbinet-training-positive-sample1000-v5-block-independent-20261102.json), and [receipt/route enrichment](../data/manifests/arbinet-training-positive-sample1000-v5-enriched-20261102.json).
