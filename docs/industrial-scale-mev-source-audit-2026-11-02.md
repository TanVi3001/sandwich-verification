# Industrial-scale MEV dataset source audit — 2026-11-02

## Source and provenance

The public [ASE 2025 Industry Showcase paper page](https://conf.researchr.org/details/ase-2025/ase-2025-industry-showcase/49/The-Gold-Digger-in-the-Dark-Forest-Industrial-Scale-MEV-Analysis-in-Ethereum) identifies *The Gold Digger in the Dark Forest: Industrial-Scale MEV Analysis in Ethereum*. Its [public repository](https://github.com/OntheEvolutionOfMEVData/Industrial-Scale-MEV-Detection-and-Analysis-in-Ethereum) describes `MEV_transactions.pkl` as transaction hashes grouped under MEV types and `tx_data.pkl` as per-transaction block, initiator, and recipient metadata. The repository describes its sandwich detector as finding two chronological attacker transactions with a victim between them, then checking shared origin/target and opposing swap directions.

The archive was pinned to repository commit `7488885cdfddf0feaec2f8b8501903a7da22e9a2`. Its 1,988,261,477-byte Git LFS object has SHA-256 `44dd8c74d605c27a17c0ef50618e43a6beeb3cc0450427894ae7f82c7477546c`. The repository does not declare a data license. The archive and derived row-level files remain in ignored local raw storage and are not included in this repository.

The pickle files were parsed with `pickletools` opcode inspection; Python pickle deserialization and upstream code execution were not used.

## Candidate preprocessing

The source yielded 2,621,192 transaction groups and 5,274,269 distinct member hashes:

- 2,589,314 two-transaction `Sandwich Attack` groups.
- 31,871 three-transaction and 7 four-transaction `Conjoined Sandwich Attack Transaction` groups.

Of the 5,274,269 source hashes, 2,910,599 joined to metadata in the study range `[10,000,835, 15,537,394)`, across 1,136,371 blocks. The remaining 2,363,670 hashes were outside the Uniswap V2 pre-Merge window.

Requiring both members of a two-transaction group to be in that range, in the same block, and to share a sender or recipient produced 1,455,181 detector-pair candidates. A deterministic reservoir sample selected three unique blocks per 500,000-block stratum (seed `20261102`), for 36 sampled blocks.

## Canonical RPC screen and leakage result

The 36 sampled blocks were fetched from Ethereum mainnet and checked against full block transactions and transaction receipts. Eleven groups had exactly one successful Router02 exact-input one-hop transaction between the source pair that emitted a Swap event on a pair used by both source transactions. Nineteen had no unique qualifying victim; six had no common pair Swap event. The source metadata sender and recipient values matched canonical transaction fields for all 11 derived triads.

All 11 triads failed the local independence audit before scope:

- 11/11 overlapped at least one previously scanned block window; the combined candidate-by-window count was 210.
- 9/11 had at least one exact block, signer/address, pool/address, or transaction identity hit in prior manifests.
- 0/11 passed the bounded independence rule.

A frame-wide prefilter applied the same local manifest history before resampling. It found 1,455,181/1,455,181 eligible detector pairs inside prior block numbers or declared scan windows, leaving zero pairs for a new independent block sample. The prefilter read 1,248 JSON/JSONL manifest paths (56,132 records) and collected 9,124 exact block identities, 25,621 address identities, 52,321 hash identities, and one merged block-window interval. This is a conservative local-history exclusion; the row-level candidate source itself is not ground truth.

I reran the complete frame screen after adding the audit artifacts, now using 1,249 manifest paths and 56,133 records. The result again excluded all 1,455,181 pairs. The merged inclusive scan window is exactly `[10,000,835, 15,537,393]`, which covers the complete study range `[10,000,835, 15,537,394)`. This confirms that the zero-new-block result follows from recorded scan coverage, not merely from the 36-block reservoir sample. The rerun summary is stored in ignored raw data and its checksum is recorded in the aggregate manifest.

The sampled triad paths all contained WETH and a token outside the frozen reviewed-token registry. Since no triad passed independence, no parent-state scope proof was attempted. No original replay or counterfactual ran, and no case was added to either holdout.

## Decision

This is a reproducible external detector source, but it adds **zero independent holdout cases** under the project's block-leakage rule. Its pre-Merge candidate blocks are already present in recorded scan windows. Keep the source as a documented exclusion and do not count the 11 sampled triads as confirmatory evidence. The reviewer-label gate remains pending because two independent reviewers are still unavailable.

Machine-readable counts and checksums are in [`industrial-scale-mev-source-audit-20261102.json`](../data/manifests/industrial-scale-mev-source-audit-20261102.json). The raw archive, SQLite index, candidate rows, and per-case overlap files are local and ignored.
