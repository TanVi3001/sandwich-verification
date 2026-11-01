# SandWatch dataset source audit - 2026-11-01

## Finding

The public [SandWatch repository](https://github.com/fduwch/SandWatch) is a new candidate-source lead. Its README advertises labeled transaction graphs, raw mempool logs, and two directories named `SandwichAttackOnBlockchainTest` and `SandwichAttackInMempoolTest`. It also says benchmark comparison data is derived from EigenPhi. The README does not specify an immutable dataset version, block/time coverage, a data license, file checksums, or a transaction-level schema for the advertised files.

## Access and suitability

The repository links its data to OneDrive and Google Drive. The OneDrive destination could not be opened in this environment; the Google Drive destination returned a sign-in page with no public file listing. The repository's MIT badge applies to the code repository; it does not establish reuse rights for the separately hosted dataset. No data was downloaded or imported.

Because the files could not be inspected, their Ethereum block range, pre-Merge coverage, case-level transaction hashes, replay bundle completeness, relationship to EigenPhi, and compatibility with the project's backend remain unverified. The source therefore does not produce a candidate pool or any holdout observations yet. Do not count it as an independent holdout source based on the repository description alone.


The retrieved upstream metadata and access checks are checksum-recorded in [`candidate-source-access-audit-20261101.json`](../data/research/candidate-sources/candidate-source-access-audit-20261101.json), including the pinned SandWatch README commit and the Dataverse empty-version response.

## Admission conditions if the files become accessible

1. Record the downloadable file list, access terms, version/date, and SHA-256 checksums before parsing.
2. Confirm the rows identify Ethereum transaction hashes and establish block range against canonical RPC; exclude post-Merge rows from the project's current pre-Merge cohort.
3. Preserve the dataset's label provenance separately from machine-generated structural nomination. Any EigenPhi-derived label must be flagged as dependent on that provider.
4. Rebuild block/signer/pool/transaction connected components against all pilot and holdout identities before scope gating.
5. Collect full block, transaction, receipt, code, and parent-state witness for eligible rows. Run original replay first; a removal branch is allowed only after every original observation required by the protocol matches.
6. Keep human labels pending until two distinct blinded reviewers return their own annotations.

The present result is **SOURCE LEAD ONLY ? NOT IMPORTED, NOT SCOPE-GATED, NOT A HOLDOUT**.
