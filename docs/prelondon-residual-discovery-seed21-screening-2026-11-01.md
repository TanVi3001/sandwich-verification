# Pre-London residual discovery ? seed 20261221

**Result:** exploratory only; no candidate advanced to scope.

The preregistered sample scanned 10,000 positions from the 34,165-block residual, with no pool prefilter or scope during discovery. Checkpoint: 10000/10000 windows completed.

- Scan `20261101T142115Z_public_rpc_v2_2248e970`: 206,829 V2 `Swap` logs, 1,141 nominations, 12,197 scan RPC calls.
- Strata: 13 adjacent; 928 same-pool background; 200 ambiguous/revert.
- Canonical identity matched 1,140; mismatched 1.
- Prior overlap: 109 files / 25,482 rows; 31,141 entity overlaps. Components [1132, 7, 2]; all tainted. No scope/replay/counterfactual.

Coverage now 2,940,000/2,964,165 with 24,165 positions remaining. Raw data is `data/raw/20261101T142115Z_public_rpc_v2_2248e970`; the [machine summary](../data/manifests/prelondon-residual-discovery-20261221-summary.json) pins inputs and hashes. No holdout or label added; no sandwich/loss/profit/intent claim.
