# Pre-London residual discovery ? seed 20261216

**Result:** exploratory only; no candidate advanced to scope.

## Frozen protocol

The preregistered plan sampled 10,000 positions uniformly without replacement from the 84,165-block residual, without pool filtering or scope during discovery. The raw checkpoint records 10,000/10,000 completed windows. This is not a confirmatory holdout draw.

## Screening

- Scan run `20261101T134906Z_public_rpc_v2_2248e970`: 206,129 V2 `Swap` logs, 1,239 nominations, and 12,147 scan RPC calls.
- Strata: adjacent 20, same-pool background 1022, ambiguous/revert 197.
- Canonical role identity matched 1239/1239 candidates (2,385 role transaction hashes). Pilot overlap (nonexclusive): {'pilot_pool': 299, 'pilot_signer': 51}.
- Prior overlap audit: 94 archived files / 13,220 rows; 15,809 entity-overlap records.
- Component sizes [1233, 4, 1, 1]; all 4/4 components tainted; eligible for scope: 0.
- Scope, original replay, and counterfactual were not run because no component passed independence.

## Coverage and interpretation

Coverage includes 2,890,000/2,964,165 pre-London positions; 74,165 remain across 57,737 intervals. Evidence hashes and coverage artifacts are in [machine summary](../data/manifests/prelondon-residual-discovery-20261216-summary.json). Raw RPC evidence is under `data/raw/20261101T134906Z_public_rpc_v2_2248e970`. This exploratory seed adds no holdout rows or labels and establishes no sandwich, victim-loss, attacker-profit, or intent claim.
