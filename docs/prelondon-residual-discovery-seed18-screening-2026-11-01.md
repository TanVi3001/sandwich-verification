# Pre-London residual discovery ? seed 20261218

**Result:** exploratory only; no candidate advanced to scope.

## Frozen protocol

The preregistered sample selected 10,000 positions from the 64,165-block residual, without pool prefilter or scope during scan. Checkpoint: 10000/10000 windows complete.

## Screening

- Scan `20261101T140100Z_public_rpc_v2_2248e970`: 206,108 V2 `Swap` logs, 1,302 nominations, 12,439 scan RPC calls.
- Strata: adjacent 13, same-pool background 1088, ambiguous/revert 201.
- Canonical identity matched 1,292/1,302; mismatches: 10.
- Direct-overlap audit: 100 files / 17,904 archived rows; 21,623 entity overlaps. Components [1295, 3, 3, 1]; 4/4 tainted, including identity-mismatch component; selected for scope: 0.
- Scope, original replay, and counterfactual did not run.

## Coverage and interpretation

Coverage is 2,910,000/2,964,165 positions; 54,165 remain across 45,401 intervals. Raw evidence is `data/raw/20261101T140100Z_public_rpc_v2_2248e970`. Input paths and checksums are in the [machine summary](../data/manifests/prelondon-residual-discovery-20261218-summary.json). This seed adds no holdout or human labels and establishes no sandwich status, victim loss, attacker profit, or intent.
