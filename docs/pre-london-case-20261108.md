# Pre-London exploratory case - seed 20261108

Status: **FULL-BLOCK ORIGINAL AND REMOVAL REPLAY MATCHED; ECONOMICS RECONCILED; BASELINE MATCHES. EXPLORATORY ONLY.**

## Selection and scope

Seed `20261108` sampled 5,000 disjoint 50-block windows (250,000 blocks) from the pre-London interval, using the reviewed token registry and v8 pilot/pool exclusions. The scan produced 2,919 `Swap` logs and one structural candidate in `disagreement_revert_ambiguous`. The independent window audit passed, checked 45,500 prior windows, and found no overlap.

The frame selected one component of size one after pilot and prior-selection filtering. A direct identity audit checked 64 other archived holdout JSONL files (315 rows) and found no block, pool, signer, or transaction overlap. `RPC11111425_265f9924` then passed scope: canonical Uniswap V2, a successful one-hop exact-input Router02 victim, and ordinary UNI/LINK transfer behavior verified against source/runtime evidence. The candidate is post-hoc and excluded from confirmatory analysis.

## Replay and victim-boundary economics

The full original Berlin block replay matched all **385/385** transactions. Only after that match, `remove-suspects-v1` removed the two frozen outer-bracketing hypotheses and preserved the victim and all remaining signed transactions. The counterfactual full-block execution was protocol-valid.

The victim spent `510,121,121,194,289,528,832` raw UNI units in both branches. Its LINK output was `131,119,889,960,354,559,570` raw units in the original and `133,718,376,729,988,026,661` after removal, a gross output difference of `+2,598,486,769,633,467,091` raw units (`+1.9818%`). State-derived sender/recipient balances reconcile with signed input, output transfer logs, and gas in both branches. Victim gas was `7,073,385,599,520,000 wei` original and `7,961,364,635,040,000 wei` after removal. Both outputs exceeded the signed `amountOutMin` of `130,489,263,277,196,869,632` raw units.

This is a conditional output difference under the specified intervention. It is not a USD valuation, victim-loss estimate, attacker-profit estimate, ownership or intent attribution, or a sandwich label. Balance reads use the same proof-backed replay state, not a second independent client.

## Proof-backed pool-event comparison

The parent slot-8 proof verified reserve0 `15,300,349,413,815,551,790,844` and reserve1 `4,156,477,059,454,745,044,886` for the scoped pair against parent root `0x8958e2108c10ace66226d83a85fc09f9a957f3ea6013bc38fa874b8f38c689fe`.

The fixed-input `pool-event-v1` model exactly matched the full-EVM removal output and effect for this case (0 bps difference); it also agreed on the `amountOutMin` outcome. This single post-hoc match does not establish equivalence or general model validity. The pool-only comparator omits router execution, token behavior, nonce/funding constraints, gas, and other whole-block effects.

## Reproduction artifacts

- [Scope sidecar](../data/manifests/RPC11111425_265f9924.scope.json)
- [Matched replay summary](../data/manifests/rpc-case-replay-20261101T045926Z-RPC11111425_265f9924.json)
- [Strict victim-output comparison](../data/manifests/RPC11111425_265f9924.scoped-output.json)
- [Verified parent reserve sidecar](../data/raw/20261101T050132Z_RPC11111425_265f9924_parent_reserves/parent-reserves.json)
- [Pool-event comparator](../data/manifests/RPC11111425_265f9924.pool-event-comparator.json)
- [Victim-boundary economics](../data/manifests/pilot-victim-economics-cases-20261101T050020634840Z.jsonl)

The complete evidence package is the [seed 20261107-08 bundle](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle.tar.gz), SHA-256 `57b935d32791231591bb4fffb4181d935e91a8ba3bfb0972fe8a151f7009eb6d`; its [index](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle-index.json) records members and restore instructions. It includes the 110 prior scan manifests needed to reproduce this seed's overlap audit.
