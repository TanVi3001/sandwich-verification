# SandWatch dataset source audit - 2026-11-01

## Finding

The public [SandWatch repository](https://github.com/fduwch/SandWatch) is a new candidate-source lead. Its README advertises labeled transaction graphs, raw mempool logs, and two directories named `SandwichAttackOnBlockchainTest` and `SandwichAttackInMempoolTest`. It also says benchmark comparison data is derived from EigenPhi. The README does not specify an immutable dataset version, block/time coverage, a data license, file checksums, or a transaction-level schema for the advertised files.

## Access and suitability

A follow-up retrieved the public Google Drive listing linked by the repository. The small `Dataset 1.tar.gz` archive (20,420,551 bytes; SHA-256 `cbc91e10a25b823dbd701ac547a8d9a42fe87ba25807f7a4a9de274cef76ee02`) was downloaded into ignored raw storage and inspected without extraction. It contains four DGL graph files whose filenames indicate block windows 18,970,000-18,980,000, 18,980,000-18,990,000, 19,020,000-19,030,000, and 19,030,000-19,040,000. Ethereum documents the first post-Merge block as 15,537,394 ([fork timeline](https://ethereum.org/ethereum-forks)); each archive filename indicates a window above that height, so every listed file is post-Merge and outside this project's current pre-Merge backend. These filenames and archive members do not supply the per-case canonical transaction/receipt/code/parent-state witness required for replay. The archive was not parsed into candidates and no scope/replay ran.

The same public listing exposes much larger archives, including roughly 731.6 MB and 19.93/43.46 GB items, which were not downloaded. The repository links data to OneDrive and Google Drive; the OneDrive destination remains unverified. The repository's MIT badge applies to code and does not establish reuse rights for the separately hosted data. Dataset 1 is therefore **inspected and excluded**, not an independent holdout source. The exact small-archive checksum and member inventory are recorded in [`candidate-source-access-audit-20261101.json`](../data/research/candidate-sources/candidate-source-access-audit-20261101.json).

## Admission conditions if the files become accessible

1. Record the downloadable file list, access terms, version/date, and SHA-256 checksums before parsing.
2. Confirm the rows identify Ethereum transaction hashes and establish block range against canonical RPC; exclude post-Merge rows from the project's current pre-Merge cohort.
3. Preserve the dataset's label provenance separately from machine-generated structural nomination. Any EigenPhi-derived label must be flagged as dependent on that provider.
4. Rebuild block/signer/pool/transaction connected components against all pilot and holdout identities before scope gating.
5. Collect full block, transaction, receipt, code, and parent-state witness for eligible rows. Run original replay first; a removal branch is allowed only after every original observation required by the protocol matches.
6. Keep human labels pending until two distinct blinded reviewers return their own annotations.

The present result is **POST-MERGE ARCHIVE INSPECTED AND EXCLUDED; ZERO CASES IMPORTED, SCOPE-GATED, REPLAYED, OR ADMITTED TO HOLDOUT**.
