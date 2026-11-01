# Independent candidate-source review — 2026-10-30

## Question

Can another public source supply a reproducible, pilot-independent Ethereum candidate list that can be reconstructed as complete block inputs for the project's pre-Merge replay backend? A source's attack labels are not treated as ground truth; at most they nominate cases for a source-blind scope and replay workflow.

## Sources checked

| Source | Publicly documented material | Decision for this pipeline |
|---|---|---|
| [SandWatch repository](https://github.com/fduwch/SandWatch) | README links hosted graph datasets and detection outputs; expected files include DGL transaction graphs, CSV test sets, and label metadata. | Do not import as a confirmatory holdout. The repository page does not provide a pinned per-case full-block transaction/receipt/proof bundle compatible with this backend. Its detector outputs may only be candidate leads, never ground truth. A new data-access and provenance audit would be required before admission. |
| [Forta Uniswap V2 detector test data](https://github.com/j2abro/UniswapV2-Sandwich-Attack-Detector) and [author's transaction list](https://gist.github.com/j2abro) | A small, explicit test vector in block 14,597,944 and separately listed historical examples, including a FARM sequence with front/victim in block 11,908,528 and backrun in block 11,908,530. | The block-14,597,944 example is not independent of the existing R3 case; reusing another triplet from that block fails block-level separation. The FARM example spans blocks and fails this project's same-block scope. Retain only as known-case feasibility material, not holdout data. |
| [Soundesk MEV detector repository](https://github.com/soundesk/mev-attack-detector) | A generated dataset described as synthetic, shaped to resemble real Uniswap V3/Dune data; its displayed 2024 block numbers are simulated. | Exclude from Ethereum historical replay and empirical holdout. Synthetic labels and synthetic rows cannot supply mainnet transactions, receipts, or historical state. |
| [High-Frequency Trading on Decentralized On-Chain Exchanges](https://levduc.github.io/hft-dex/) | The paper website reports an archive-Geth study of 105,161 trades across Ethereum blocks 8,000,000–9,000,000 and shows selected results/examples. | The range is pre-Merge, but the reviewed site exposes no downloadable machine-readable candidate/hash manifest or full case bundles. It is a literature result, not an importable independent candidate pool. |
| [Remeasuring MEV paper](https://arxiv.org/abs/2405.17944) | The preprint documents large-scale Geth transaction, event, trace, and block collection spanning 2015–2023, plus its own detected-sandwich results. | Useful related work and a potential future candidate lead only. No pinned, directly downloadable case-level manifest was identified in this review, and its detector classifications cannot replace independent labels. |
| [Trading Strategy DEX trade dataset](https://tradingstrategy.ai/blog/announcing-uniswap-dex-trade-datasets) | A large Parquet dataset of decoded DEX Swap events; trade records can be cross-referenced to chain transactions. Its documentation says backtesting data downloads require an API key because of file size. | Not acquired or admitted. Event rows are not complete block/receipt/parent-proof bundles; the documented dataset is very large, and the source is not a substitute for our full-block replay inputs. Reassess only if access, exact version/checksum, field coverage, and treatment of reverted transactions are documented. |

The initial project search already imported and hashed the [Rolling in the Shadows dataset](candidate-pool-2026-10.md). That dataset and the RPC scan series remain the project's independent candidate-pool inputs. The Forta vector is retained only as a known-case study and is not independent holdout data. Seeds 96–100 extended the RPC search by 145,000 blocks but produced zero candidates; see the [seed96–97 report](seed-20261096-screening-report.md) and [seed98–100 batch report](seed-20261098-100-screening-report.md).

## Outcome and boundary

This bounded search found no additional source that currently satisfies all three requirements: a documented candidate/hash list, a provenance path that is independent of the project's existing pilot components, and enough raw block data to pass the existing scope and original-replay gates. It does not establish that no such dataset exists. The next data action is either to obtain a reproducible case-level artifact from a listed research source and audit it, or to keep collecting under a predeclared sampling frame; detector output alone must not be counted as labels.

The candidate-source search cannot solve the human-label gate. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two different reviewers must independently annotate cases under the frozen protocol; software cannot supply those labels.

The existing 101 scanner manifests cover only blocks at or after the London fork. The previously unscanned pre-London V2 interval is therefore a separate, eligible exploratory acquisition frame; see [`pre-london-extension-2026-10.md`](pre-london-extension-2026-10.md). The Uniswap V2 mainnet factory address is documented by Uniswap, and the CHI'22 study independently records its analysis start at block 10,000,835. This interval extension is not a new published candidate pool and does not change the frozen holdout design.

## SBRC 2024 dataset audit — 2026-11-01

The public [LABPAAD/blockchain_defi](https://github.com/LABPAAD/blockchain_defi) repository was pinned to commit `dc0a75502268b6a67fe0f2f7e080b546597e0c83` and its two 2023 result workbooks were inspected read-only. The positive-delta workbook has 4,042 rows and block numbers 16,341,132–18,906,228; the aggregate workbook lists blocks 16,308,191–16,730,069. Both ranges are post-Merge, while the current backend rejects post-Merge history. Neither workbook contains a 32-byte transaction hash; the row-level workbook has no explicit pool-address column. The source is therefore **not admitted** to this pipeline, and no candidate or holdout count changes. Full hashes, schema, and compatibility reasoning are in the [dataset audit](sbrc-2024-dataset-audit-20261101.md).

## Follow-up candidate-source check — 2026-11-01

A recheck of additional public leads found no newly admissible holdout source:

- The [Forta Uniswap V2 detector test vector](https://gist.github.com/j2abro) contains only a few transaction examples. Its FARM sequence places the victim in block 11,908,528 and the listed backrun in block 11,908,530; it does not satisfy the project's same-block scope. The block 14,597,944 vector is already excluded by pilot block leakage. Keep it as illustrative feasibility material only.
- The [Rolling in the Shadows Zenodo record](https://zenodo.org/records/12786367) publishes a 20.9 GB cross-chain archive. Its current record does not expose a license value or a compact Ethereum pre-Merge case manifest. The existing project artifact remains pinned, but no new rows were extracted or admitted from the large archive in this follow-up.
- The [Ethereum DEFIER dataset page](https://serea.github.io/dataset/) describes 42 manually reconstructed DApp exploit incidents and 58,555 transactions, but access requires contacting the authors; this is not a directly retrievable sandwich-candidate pool.
- The pinned [ZeroMEV API audit](external-candidate-source-audit-20261101.md) found the public route unavailable from this environment (HTTP 530 on two historical-block requests). Its classifier output would in any event be only a weak nomination source, not independent truth.

No source in this follow-up was imported. The 385-primary / 291-external holdout counts and independent human-review requirement are unchanged.
