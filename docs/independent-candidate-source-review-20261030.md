# Independent candidate-source review — 2026-10-30

## Question

Can another public source supply a reproducible, pilot-independent Ethereum candidate list that can be reconstructed as complete block inputs for the project's pre-Merge replay backend? A source's attack labels are not treated as ground truth; at most they nominate cases for a source-blind scope and replay workflow.

## Sources checked

| Source | Publicly documented material | Decision for this pipeline |
|---|---|---|
| [SandWatch repository](https://github.com/fduwch/SandWatch) | README links hosted graph datasets and detection outputs; expected files include DGL transaction graphs, CSV test sets, and label metadata. | Do not import as a confirmatory holdout. The repository page does not provide a pinned per-case full-block transaction/receipt/proof bundle compatible with this backend. Its detector outputs may only be candidate leads, never ground truth. A new data-access and provenance audit would be required before admission. |
| [Forta Uniswap V2 detector test data](https://github.com/j2abro/UniswapV2-Sandwich-Attack-Detector) and [author's transaction list](https://gist.github.com/j2abro) | A small, explicit test vector in block 14,597,944 and a few separately listed historical examples. | Not independent of the existing R3 case: the block and source are already represented in the project's pilot/case-study data. Reusing another triplet from that block would also fail block-level separation. Retain only as a known-case feasibility source. |
| [Soundesk MEV detector repository](https://github.com/soundesk/mev-attack-detector) | A generated dataset described as synthetic, shaped to resemble real Uniswap V3/Dune data; its displayed 2024 block numbers are simulated. | Exclude from Ethereum historical replay and empirical holdout. Synthetic labels and synthetic rows cannot supply mainnet transactions, receipts, or historical state. |
| [High-Frequency Trading on Decentralized On-Chain Exchanges](https://levduc.github.io/hft-dex/) | The paper website reports an archive-Geth study of 105,161 trades across Ethereum blocks 8,000,000–9,000,000 and shows selected results/examples. | The range is pre-Merge, but the reviewed site exposes no downloadable machine-readable candidate/hash manifest or full case bundles. It is a literature result, not an importable independent candidate pool. |
| [Remeasuring MEV paper](https://arxiv.org/abs/2405.17944) | The preprint documents large-scale Geth transaction, event, trace, and block collection spanning 2015–2023, plus its own detected-sandwich results. | Useful related work and a potential future candidate lead only. No pinned, directly downloadable case-level manifest was identified in this review, and its detector classifications cannot replace independent labels. |

The initial project search already imported and hashed the [Rolling in the Shadows dataset](candidate-pool-2026-10.md). That dataset and the RPC scan series remain the project's independent candidate-pool inputs. The Forta vector is retained only as a known-case study and is not independent holdout data. Seeds 96–100 extended the RPC search by 145,000 blocks but produced zero candidates; see the [seed96–97 report](seed-20261096-screening-report.md) and [seed98–100 batch report](seed-20261098-100-screening-report.md).

## Outcome and boundary

This bounded search found no additional source that currently satisfies all three requirements: a documented candidate/hash list, a provenance path that is independent of the project's existing pilot components, and enough raw block data to pass the existing scope and original-replay gates. It does not establish that no such dataset exists. The next data action is either to obtain a reproducible case-level artifact from a listed research source and audit it, or to keep collecting under a predeclared sampling frame; detector output alone must not be counted as labels.

The candidate-source search cannot solve the human-label gate. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two different reviewers must independently annotate cases under the frozen protocol; software cannot supply those labels.
