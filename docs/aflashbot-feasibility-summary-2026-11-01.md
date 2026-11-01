# A Flashbot feasibility extension summary — 2026-11-01

## Result

This post-hoc extension contains two source-nominated cases. Both passed the reviewed scope gate, matched original full-block replay, completed the remove-suspects branch only after that match, and have a parent-root-verified V2 reserve proof plus a proof-backed pool-event v1 comparison.

| Case | Independence | Original replay | Removal branch | Pool-event v1 | Holdout |
|---|---|---:|---:|---|---|
| API3, `AF_IMC22_API3_11548270_1d2a5d32` | Bounded local identity audit passed; one pool component, post-hoc source selection | 245/245 | 243 retained transactions | 49.9567 bps difference; direction disagrees; both outputs clear `amountOutMin` | Excluded |
| StarLink, `AF_IMC22_STARLINK_12739371_896f7fc6` | Fails signer independence: front signer overlaps `RPC14098872_fdf474cb` | 375/375 | 373 retained transactions | Exact match, 0 bps, for this case | Excluded |

Neither case is confirmatory. The API3 bounded identity pass is not a random holdout or a broad independence guarantee. StarLink fails a direct signer-independence gate. Both candidates come from a post-hoc expansion of a published detector source, and the pool-event comparator is exploratory. The observed output deltas do not establish economic loss, actor ownership, intent, attacker profit, or a sandwich label. The project verdicts remain `INCONCLUSIVE`.

## Reproducibility artifacts

- Machine-readable combined summary: [`aflashbot-feasibility-summary-20261101.json`](../data/manifests/aflashbot-feasibility-summary-20261101.json)
- API3 case report and [manifest](../data/manifests/aflashbot-api3-feasibility-20261101.json)
- StarLink case report and [manifest](../data/manifests/aflashbot-starlink-feasibility-20261101.json)
- [API3 pool-event comparison](../data/manifests/aflashbot-api3-pool-event-comparison-20261101.json)
- [StarLink pool-event comparison](../data/manifests/aflashbot-starlink-pool-event-comparison-20261101.json)

The machine summary records SHA-256 and byte length for each case and comparison manifest. Each case manifest also checksums its inputs, replay outputs, reserve proof, comparison artifacts, and relevant code/documentation files.

## Project gates still open

- Independent holdout targets: 385 primary, 291 external, and 169 effective comparator cases. This extension adds zero admitted cases.
- Two distinct human reviewers must independently annotate blinded packets. No reviewer identities or completed annotations are available; labels remain pending.
- Independent token-balance economics, common-numeraire valuation, actor linkage, and label adjudication remain incomplete for these two cases.
- Phase 3 remains **NO-GO** for a novelty claim and Phase 4 remains **NO-GO** until the preregistered sample, independence, and labeling gates are met.

The next feasible project action is to obtain an admissible independent candidate source or start a frozen, unfiltered preregistered sampling frame. Do not treat additional pool-filtered residual scans as a prevalence sample.
