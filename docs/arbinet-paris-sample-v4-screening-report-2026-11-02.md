# ArbiNet Paris sample v4 screening — 2026-11-02

## Protocol and source

This is an exploratory Paris-era follow-up under [Paris protocol v1](paris-exploratory-protocol-v1.md), frozen before selecting this sample. ArbiNet is pinned to commit `214e20d396e540fd4295c43c7875afbc3511c120`; its 91,393 source-generated labels are nominations, not independent ground truth. The local source artifact SHA-256 is `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`.

The deterministic seed `arbinet-paris-probe-v4` selected 1,000 positive hashes after excluding all 1,500 hashes from v2 and v3. Blockscout resolved 748. A public Ethereum RPC fallback resolved the remaining 252; all 1,000 hashes now have a block lookup. Full block bodies for 945 distinct blocks were fetched and their transaction indexes checked, producing 808 positional Router02 leads.

## Leakage, route, and receipt gates

The explicit block-overlap filter removed 108 of the 945 sampled blocks because they appeared in the two earlier ArbiNet block screens. The remaining frame has 837 blocks and 672 positional leads. All 672 leads were enriched against full transactions and receipts. Six leads had a one-hop victim and a common Uniswap V2 `Swap` pair across the before/victim/after receipts; all six transactions in each triple had receipt status 1. This is structural evidence only.

Those six leads reduce to two pool components:

| Component | Leads | Blocks | Route | Disposition |
|---|---:|---|---|---|
| `0xd34d4916440dba56a5719af981e646d69c9cec0d` | 5 | 15,561,613; 15,562,847 | WETH/STATE | Pool overlaps the earlier ArbiNet samples; STATE has owner-controlled pause behavior and is excluded. |
| `0x3155acd9f75915fcc21d34035f440da7040bd3ba` | 1 | 15,546,788 | USDC/PROS | USDC is excluded by the frozen pause/blacklist rule. One candidate sender also exactly matches a sender in the bounded prior project identity manifests. |

The bounded identity audit found zero repeated transaction hashes among these six leads, six sender identities overlapping the earlier ArbiNet samples, and one sender identity matching one of 13 scanned project identity manifests. The signer intersections are leakage flags only; they do not establish common ownership. The first pool component is excluded by pool overlap. The second fails scope and the signer-overlap rule. No candidate remains for the full scope gate.

## Replay and interpretation

The full Paris scope gate was not run, no EIP-1186 parent proof was produced, and the current EVM backend still rejects Paris blocks. Therefore no original replay or counterfactual ran, and no pool-event comparison is available for this sample. This sample adds zero independent holdout cases and zero labels. It does not change the 385-primary, 291-external, or 169-comparator targets.

The source sample, fallback lookups, full-block scans, block-leakage result, receipt enrichment, code checksum, and counts are linked in the [machine-readable summary](../data/manifests/arbinet-paris-sample-v4-summary-20261102.json). The raw ArbiNet artifact remains in ignored local storage; only reproducibility manifests are tracked.

**Follow-up correction (2026-11-02):** a later public Alchemy probe verified an EIP-1186 parent proof for the WETH/STATE pair and its runtime code at block 15,561,614, associated with an exploratory lead in the same pool component. The earlier statement that no proof was produced applies only to the provider/lead probes described above. This proof does not change the v4 exclusions, because that pool component and STATE token remain outside the frozen scope. See the [v5 screening report](arbinet-paris-sample-v5-screening-report-2026-11-02.md) and [updated endpoint audit](archive-proof-endpoint-audit-2026-11-02.md).
