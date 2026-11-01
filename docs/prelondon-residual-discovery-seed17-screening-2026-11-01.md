# Pre-London residual discovery ? seed 20261217

**Result:** exploratory only; no candidate advanced to scope.

## Frozen protocol

The preregistered plan sampled 10,000 positions uniformly without replacement from the 74,165-block residual, with no pool filter and no scope during discovery. All 10,000/10,000 windows completed. This is not a confirmatory holdout draw.

## Screening

- Scan `20261101T135507Z_public_rpc_v2_2248e970`: 206,492 V2 `Swap` logs, 1,103 nominations, 12,029 scan RPC calls.
- Strata: adjacent 24, same-pool background 910, ambiguous/revert 169.
- Canonical identity matched 1103/1103 nominations (2,194 role transaction hashes). Pilot overlap, nonexclusive: {'pilot_pool': 358, 'pilot_signer': 25}.
- Direct-overlap audit: 97 prior files / 15,698 rows; 18,634 overlap records.
- Components: [1095, 8]; all 2/2 tainted; selected for scope: 0.
- Scope, original replay, and counterfactual did not run because no component passed independence.

## Coverage and interpretation

Coverage is 2,900,000/2,964,165 positions; 64,165 remain across 51,937 intervals. Raw evidence is under `data/raw/20261101T135507Z_public_rpc_v2_2248e970`; checksums and input paths are in the [machine summary](../data/manifests/prelondon-residual-discovery-20261217-summary.json). This adds no holdout cases or human labels and does not establish sandwich status, loss, profit, or intent.
