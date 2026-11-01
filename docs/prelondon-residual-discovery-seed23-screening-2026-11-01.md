# Pre-London residual discovery ? seed 20261223

**Result:** exploratory; no candidate advanced to scope.

The preregistered 10,000-position sample queried the 14,165-block residual without pool filtering. Checkpoint completed 10000/10000 windows.

- Scan `20261101T143257Z_public_rpc_v2_2248e970`: 208,642 V2 `Swap` logs; 1,365 nominations; 11,946 RPC calls.
- Strata: 18 adjacent, 1157 same-pool background, 190 ambiguous/revert.
- Identity matched all 1,365. Prior overlap audit: 115 archives / 30,196 rows / 37,434 entity overlaps.
- Components [1354, 6, 3, 1, 1]; all five tainted; scope/replay did not run.

Coverage now 2,960,000/2,964,165, leaving 4,165 across 4,121 intervals. Evidence is checksummed in [machine summary](../data/manifests/prelondon-residual-discovery-20261223-summary.json); raw data is `data/raw/20261101T143257Z_public_rpc_v2_2248e970`. No holdout or label added.
