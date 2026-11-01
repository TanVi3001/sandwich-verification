# Independent candidate-source review continuation — 2026-11-01

## Question

Does a newly located public dataset provide reproducible, independent Ethereum pre-Merge transaction nominations that can enter the existing block/signer/pool/transaction leakage gate and proof-backed original replay?

## Sources checked

| Source | Evidence observed | Decision |
|---|---|---|
| [`dtstready/ethereum-mev-labels`](https://huggingface.co/datasets/dtstready/ethereum-mev-labels) | Hugging Face reports a Parquet dataset of 2,936 labeled transactions, requires agreement to share contact information, and lists a $197 full-dataset purchase. The exposed page does not establish source provenance, pre-Merge coverage, full sandwich role tuples, or an open research license. | Do not acquire or admit. It is gated/commercial and its independence and pipeline compatibility cannot be verified from the public metadata. |
| [`soundesk/mev-attack-detector`](https://github.com/soundesk/mev-attack-detector) | Its README describes the included 9,920-transaction data as synthetic, generated to resemble Dune/Uniswap V3 data. | Reject as a historical candidate pool. It may be useful only as synthetic detector material, outside the mainnet replay evidence. |
| [`LABPAAD/blockchain_defi`](https://github.com/LABPAAD/blockchain_defi) | The repository says its transaction data spans January–December 2023 and links to SBRC 2024. The project’s prior pinned audit found its available block rows post-Merge and without the transaction-hash/pool fields needed by this backend. | No new admission; prior compatibility finding still applies. |

This is a bounded source-screen update, not an exhaustive literature or dataset survey. No source files were downloaded, no access agreement was accepted, and no purchase was made.

## Pipeline effect

No independent candidate frame was acquired. Therefore no row entered component grouping, scope, original replay, or counterfactual. Holdout denominators, nonce-dependency counts, and reviewer-label counts are unchanged. The existing A Flashbot feasibility extension remains post-hoc and contributes zero admitted cases; see the [two-case summary](aflashbot-feasibility-summary-2026-11-01.md).

## Decision and next dependency

The candidate-source acquisition branch remains **BLOCKED BY SOURCE AVAILABILITY**. The pre-London residual scans also cannot substitute for the preregistered unfiltered sample: recent scans used exploratory pool exclusions, and historical coverage combines different scanner/registry snapshots. Continue only after obtaining an admissible independent source or freezing a new unfiltered sampling frame and its exclusions before outcomes are observed.

The human-label branch remains **BLOCKED BY REVIEWER AVAILABILITY**. It requires two distinct reviewers to complete separate blinded packets. No detector outputs, heuristics, or replay deltas are substituted for those labels.
