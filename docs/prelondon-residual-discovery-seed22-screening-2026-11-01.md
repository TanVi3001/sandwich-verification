# Pre-London residual discovery ? seed 20261222

**Result:** exploratory; no candidate advanced to scope.

The preregistered 10,000-position sample queried the remaining 24,165 positions with no pool prefilter. Checkpoint completed 10000/10000 windows.

- Scan `20261101T142715Z_public_rpc_v2_2248e970`: 204,992 V2 `Swap` logs, 1,216 nominations, 11,909 RPC calls.
- Strata: 14 adjacent, 1033 same-pool background, 169 ambiguous/revert.
- Canonical identity matched all 1,216; direct-overlap audit found 33,850 overlaps across 112 archives.
- Components [1178, 24, 13, 1]; all four were tainted; no scope/replay/counterfactual.

Coverage is 2,950,000/2,964,165, leaving 14,165 across 13,578 intervals. Raw evidence: `data/raw/20261101T142715Z_public_rpc_v2_2248e970`. Checksummed [machine summary](../data/manifests/prelondon-residual-discovery-20261222-summary.json). No holdout or human labels added; no classification/economic harm claim.
