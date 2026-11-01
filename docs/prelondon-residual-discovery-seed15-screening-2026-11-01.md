# Pre-London residual discovery ? seed 20261215

**Result:** exploratory only; no candidate advanced to scope.

## Frozen protocol

The scan followed the preregistered seed 20261215 plan: uniform sample of 10,000 single-block windows from the residual pre-London frame, with no pool prefilter and no scope filtering during discovery. The checkpoint shows 10,000/10,000 windows complete. This is not a confirmatory holdout draw.

## Screening result

- Scan run `20261101T134239Z_public_rpc_v2_2248e970`; 1147 nominations from 13,259 RPC calls and 207,342 V2 `Swap` logs.
- Strata: adjacent 17, same-pool background 956, ambiguous/revert 174.
- Canonical role identities matched 1147/1147; 2,207 role transaction hashes checked.
- Prior-selection audit: 91 files / 10,926 rows; 13,099 direct entity-overlap records. Pilot overlap: {'pilot_pool': 287, 'pilot_signer': 35}.
- Components: [1143, 2, 1, 1]; all 4/4 tainted; eligible for scope: 0.
- Stopping rule: no scope, original replay, or counterfactual because no component was eligible.

## Coverage and reproducibility

Cumulative pre-London coverage is 2,880,000 blocks; residual frame 84,165 blocks across 62,926 intervals. Inputs, evidence, and SHA-256 digests are recorded in [machine summary](../data/manifests/prelondon-residual-discovery-20261215-summary.json). Raw RPC evidence and checkpoint are under `data/raw/20261101T134239Z_public_rpc_v2_2248e970`.

## Interpretation

Zero eligible components in this seed does not imply zero eligible cases in the unscanned population. Pool/signer overlap is nonexclusive and the scan is exploratory. No victim loss, attacker profit, intent, or sandwich label is established.
