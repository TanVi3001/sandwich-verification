# Pre-London residual discovery ? seed 20261220

**Result:** exploratory; no candidate advanced to scope.

The preregistered 10,000-position sample queried the residual 44,165 positions with no pool prefilter. Checkpoint completed 10000/10000 windows.

- Scan `20261101T141455Z_public_rpc_v2_2248e970`: 207,933 V2 `Swap` logs; 1,221 nominations; 12,770 scan RPC calls.
- Strata: adjacent 12, same-pool background 1007, ambiguous/revert 202.
- Identity matched 1,219; mismatched 2.
- Prior overlap: 106 files / 23,040 rows; 27,606 overlaps. Components [1206, 12, 1, 1, 1], all 5 tainted; scope/replay did not run.

Coverage is 2,930,000/2,964,165, with 34,165 positions across 30,671 intervals. Raw evidence: `data/raw/20261101T141455Z_public_rpc_v2_2248e970`. See [machine summary](../data/manifests/prelondon-residual-discovery-20261220-summary.json). The scan adds no holdout or human labels and proves no sandwich, loss, profit, or intent.
