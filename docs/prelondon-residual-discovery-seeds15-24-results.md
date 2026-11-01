# Pre-London residual discovery results: seeds 20261215-20261224

**Follow-up:** this historical registry .3 result was reprocessed against current registry .4 on the same saved windows. It yielded 61 additional exploratory nominations and zero independent holdout cases; see the [rescreen report](token-registry-rescreen-seeds15-24-2026-11-02.md) and [comparison manifest](../data/manifests/token-registry-rescreen-seeds15-24-20261102.json).

## Design and scope

These ten sequential, preregistered discovery batches covered **94,165** positions that remained after seed14: nine 10,000-position uniform-without-replacement draws from the then-current residual, followed by a census of the last 4,165 positions. Every batch used scanner SHA-256 `2248e970b82a8f3f141fc7abdc2f3272e0ba58f20d3ccf885afd18a519ccfd13` and token-registry SHA-256 `72f80bbfad371d6f46fb426c2375dc63c2e4f1d4c2856a560947391f08b7059a`; each batch pinned its own prior-coverage union and seed. The block interval is the exploratory pre-London frame `[10,000,835, 12,965,000)`. This is residual-frame closure, not a full-chain same-version census, powered holdout, or prevalence sample.

## Aggregate results

- Positions scanned: 94,165.
- V2 `Swap` logs: 1,948,479.
- Structural nominations: 11,552.
- Canonical identities: 11,538 matched; 14 mismatched.
- Candidate-frame components: 45; tainted before scope: 45.
- Selected for scope: **0**. Therefore no original replay/counterfactual was run for these newly scanned cases.
- Scan RPC calls: 116,560. Direct overlap record counts are listed per seed; these are nonexclusive and must not be added as if unique.

| Seed | Positions | Swap logs | Nominations | Identity mismatch | Components / tainted | Scope selected |
|---:|---:|---:|---:|---:|---:|---:|
| 20261215 | 10,000 | 207,342 | 1,147 | 0 | 4/4 | 0 |
| 20261216 | 10,000 | 206,129 | 1,239 | 0 | 4/4 | 0 |
| 20261217 | 10,000 | 206,492 | 1,103 | 0 | 2/2 | 0 |
| 20261218 | 10,000 | 206,108 | 1,302 | 10 | 4/4 | 0 |
| 20261219 | 10,000 | 206,592 | 1,266 | 0 | 3/3 | 0 |
| 20261220 | 10,000 | 207,933 | 1,221 | 2 | 5/5 | 0 |
| 20261221 | 10,000 | 206,829 | 1,141 | 1 | 3/3 | 0 |
| 20261222 | 10,000 | 204,992 | 1,216 | 0 | 4/4 | 0 |
| 20261223 | 10,000 | 208,642 | 1,365 | 0 | 5/5 | 0 |
| 20261224 | 4,165 | 87,420 | 552 | 1 | 11/11 | 0 |

## Interpretation and remaining requirements

The pipeline found **no leakage-cleared component** in this assembled residual. This supports only a bounded statement about this sampled residual and these scanner/registry/identity rules. It does not establish that no independent sandwich cases exist elsewhere, that the pipeline has zero recall, or that sandwich prevalence is zero. Because no newly nominated case passed independence, scope, replay, pool-event comparator, or economics, this batch contributes no evidence to those outcome comparisons.

The confirmatory primary/external sample targets and blinded double-review labeling remain unmet. Human reviewers cannot be substituted by this scan; no labels were fabricated or solicited. Phase 4 stays **NO-GO**. The next research step is an independently sourced, license/provenance-compatible candidate frame or a revised non-overlapping sampling population with a prespecified independence unit, then scope/original replay on candidates that pass.

## Reproducibility

Every seed has a preregistration, raw checkpoint, candidate pool/strata, identity frame, direct-overlap audit, component selection/audit, machine summary, and individual report. Per-seed SHA-256 values are listed in the [aggregate manifest](../data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json); the residual coverage union is [here](../data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz). The read-only validator `scripts/validate_prelondon_residual_aggregate.py` checks the ten summary/preregistration hash pairs, per-seed arithmetic, aggregate totals, and exact gzip/JSON equality; its current result is PASS.
