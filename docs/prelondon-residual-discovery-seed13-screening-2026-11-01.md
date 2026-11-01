# Pre-London residual discovery screen ? seed 20261213

## Frozen sample

Seed `20261213` sampled 10,000 distinct blocks from the 114,165 positions remaining after seed 20261212, uniformly without replacement and without an exploratory pool-exclusion list. The scan collected 207,186 V2 `Swap` logs in 13,310 scan RPC calls and produced 1,323 raw nominations: 20 adjacent, 1,130 background-same-pool-swap, and 173 ambiguous/revert. The [preregistration](../data/manifests/preregistered-prelondon-residual-discovery-20261213.json) pins the seed, registry/scanner/coverage hashes, and gates.

## Leakage gate

Canonical role-identity lookup matched 1,296/1,323 rows; 27 rows had identity mismatches. The direct-overlap audit checked 85 prior holdout selection files and found 6,774 entity overlap records. Component grouping yielded five components of sizes 1,318, 2, 1, 1, and 1. **Every component was tainted** by prior/pilot overlap or a canonical identity mismatch.

No nomination advanced to scope. Original replay, counterfactual, victim economics, and pool-event comparison did not run. This scan adds zero independent scope cases, zero holdout cases, and zero labels.

## Updated coverage

The checksummed [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-seed13.json.gz) now records 2,860,000/2,964,165 covered positions, leaving 104,165 positions in 71,760 intervals. Coverage combines historical scanner/registry snapshots; the sample is conditional on residual positions and is not a full-chain random holdout or prevalence estimate.

See the [machine-readable summary](../data/manifests/prelondon-residual-discovery-20261213-summary.json), [identity summary](../data/manifests/rpc-holdout-prelondon-discovery-20261213-identity-summary.json), [component audit](../data/manifests/rpc-holdout-prelondon-discovery-20261213-summary.json), and [scan manifest](../data/manifests/rpc-candidate-run-20261101T133351Z_2248e970.json).
