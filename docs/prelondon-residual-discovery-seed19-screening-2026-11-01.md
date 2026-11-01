# Pre-London residual discovery ? seed 20261219

**Result:** exploratory only; no candidate advanced to scope.

The preregistered sample queried 10,000 positions from the 54,165-block residual, without pool prefilter or scope during discovery. Checkpoint: 10000/10000 windows complete.

- Scan `20261101T140734Z_public_rpc_v2_2248e970`: 206,592 V2 `Swap` logs, 1,266 nominations, 12,655 scan RPC calls.
- Strata: 17 adjacent, 1079 same-pool background, 170 ambiguous/revert.
- Canonical identity matched all 1,266; 2,315 role hashes checked. Pilot overlap (nonexclusive): {'pilot_pool': 339, 'pilot_signer': 31}.
- Direct-overlap audit: 103 archived files / 20,508 rows, 24,782 entity-overlap records.
- Components [1261, 3, 2]; all 3/3 tainted; selected for scope: 0. Scope/replay/counterfactual did not run.

Coverage is 2,920,000/2,964,165 positions; 44,165 remain across 38,263 intervals. Raw evidence is under `data/raw/20261101T140734Z_public_rpc_v2_2248e970`. Paths and SHA-256 digests are in the [machine summary](../data/manifests/prelondon-residual-discovery-20261219-summary.json). This seed adds no holdout or human labels and establishes no loss/profit/intent/sandwich claim.
