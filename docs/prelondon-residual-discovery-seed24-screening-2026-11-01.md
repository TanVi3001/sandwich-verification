# Pre-London residual census ? seed 20261224

**Result:** residual coverage is closed; no candidate advanced to scope. This is an exploratory residual-frame census only.

## Frozen frame and scan

The preregistered scan queried all 4,165 positions left in the residual after seed23. Checkpoint completed 4165/4165 positions. It collected 87,420 V2 `Swap` logs and emitted 552 nominations (8 adjacent, 473 same-pool background, 71 ambiguous/revert), using 5,209 RPC calls.

## Identity and independence gates

Canonical identity matched 551/552; 1 mismatch. The direct-overlap audit compared 118 archived files / 32,926 rows and recorded 36,880 identity-overlap records. Eleven connected components (sizes 505, 22, 7, 4, 4, 3, 3, 1, 1, 1, 1) were all tainted by prior/pilot overlap and/or identity mismatch. No case passed to scope, original replay, or counterfactual.

## Coverage and limits

The coverage union now spans 2,964,165/2,964,165 positions, with zero residual positions in this frame. This does not mean the full pre-London chain was exhaustively examined under one frozen scanner/registry; it closes only this assembled residual frame. It is not confirmatory evidence or a prevalence estimate. No holdout row or human label was added, and no sandwich/loss/profit/intent claim follows. Raw bundle: `data/raw/20261101T143859Z_public_rpc_v2_2248e970`. Input paths and hashes: [machine summary](../data/manifests/prelondon-residual-discovery-20261224-summary.json).
