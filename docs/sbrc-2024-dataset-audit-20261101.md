# SBRC 2024 public dataset audit — 2026-11-01

## Decision

**NOT ADMITTED to the current pre-Merge holdout or replay pipeline.** The repository is a useful public detection-output source, but its available spreadsheets do not provide transaction hashes or pool addresses, and the observed block ranges are post-Merge. No candidates were imported and no holdout counts changed.

## Pinned source and files

- Source repository: [LABPAAD/blockchain_defi](https://github.com/LABPAAD/blockchain_defi), which links the SBRC 2024 study and states that its transaction data covers January–December 2023.
- Reviewed Git commit: `dc0a75502268b6a67fe0f2f7e080b546597e0c83` (`main` at retrieval time).
- Repository license shown by GitHub: GPL-3.0. The dataset README itself only says “Add the data obtained from the data collection”; a separate dataset license was not found in this audit. The workbooks remain in ignored local raw storage and are not redistributed by this project.

| Workbook | SHA-256 | Relevant structure |
|---|---|---|
| `Results_2023_v2.xlsx` | `47afbd9ccbda6c2797119fcdbbc9e453af59159ac2176c67f1a445aba3a8ed30` | Aggregate sheets; the `Blocos` sheet has 113,774 rows spanning blocks 16,308,191–16,730,069. Its attack-count column sums to 150,945 for the listed blocks. The analysis sheet reports 1,553,362 attacks overall. |
| `Positive_delta_results_2023_v2.xlsx` | `a863818d0ecbb8c4fbd2443ef5acdd1e8d8ae88e832b00aa40a13d6372289d54` | 4,042 row-level records across 2,707 blocks, heights 16,341,132–18,906,228. Its columns include block, first attacker, whale, second attacker, gas-price deltas, profit, cost, interface, exchange, token, and bot. 4,021 rows label the exchange `Uniswap V2`. |

The spreadsheets were fetched from the pinned commit. A read-only OOXML inspection found **zero 32-byte `0x…` transaction hashes** in either workbook. The row-level workbook has no explicit pool-address field. Exchange labels and actor addresses are not enough to uniquely identify the suspected signed transactions, victim transaction, or exact pair.

## Compatibility checks

The project backend explicitly supports Byzantium through the last pre-Merge block, 15,537,393, and rejects post-Merge history. Every block in the positive-delta rows and every block in the aggregate block list is above that boundary. These rows therefore cannot pass the current backend as collected. Converting their detector output into transaction roles by sender coincidence would also bypass the required scope and evidence gates.

Admitting this source would require a separate post-Merge implementation and evidence path, then independent reconstruction of each full block, receipts, parent state, exact pool and victim transaction. That is a future backend extension, not a reason to silently widen this pre-Merge study. Even then, the published detections would remain candidate nominations, not independent human labels.

## Reproduction and local handling

The reviewed source version and file hashes above identify the fetched artifacts. The local copies are under ignored `data/raw/external-sbrc2024/`; they are not committed. The audit read workbook XML directly without altering the files. This repository does not claim the workbook's candidate labels as ground truth.

## Effect on project status

- Imported candidates: **0**.
- Scope gates and original replays run from this source: **0**.
- Primary, external, or comparator holdout denominators changed: **no**.
- Human reviewer labels supplied: **0**.

This source review is bounded to the pinned repository artifacts above. It does not imply that no suitable public post-Merge or pre-Merge dataset exists.
