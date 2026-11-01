# Geth detector Dataverse source audit - 2026-11-01

## Finding

The 2024 paper [A Geth-based real-time detection system for sandwich attacks in Ethereum](https://link.springer.com/article/10.1007/s10791-024-09445-6) reports a historical detector result set and points to Harvard Dataverse DOI [10.7910/DVN/QIPU8D](https://doi.org/10.7910/DVN/QIPU8D). The paper says its historical evaluation covered blocks 18,500,000-18,720,000 (November 2023) and compares detection output against EigenPhi. Its detector defines a sandwich using a same-block front/victim/back pattern within a bounded transaction distance and returns transaction hashes and pair information.

## Availability and fit

On 2026-11-01, the public Harvard Dataverse dataset API returned dataset metadata but an empty versions list and no downloadable data files. No records could be fetched or checksum-pinned from that repository in this audit.

Even if the detection output becomes available, its stated block range is post-Merge and outside this project's frozen pre-London cohort `[10,000,835, 12,965,000)`. Its comparison against EigenPhi also means it is not independent of that provider's labels. It is therefore not admitted as an independent pre-London holdout source. No rows were imported and no label was added.


The retrieved upstream metadata and access checks are checksum-recorded in [`candidate-source-access-audit-20261101.json`](../data/research/candidate-sources/candidate-source-access-audit-20261101.json), including the pinned SandWatch README commit and the Dataverse empty-version response.

## Potential future use

If a released version appears, the data could be considered as a post-Merge transportability/feasibility cohort only after provenance, license, and checksums are recorded. It must remain separate from the current pre-London estimates. Each hash would still require canonical transaction/receipt matching and a complete original replay; any counterfactual would remain gated on an exact required-observation match.
