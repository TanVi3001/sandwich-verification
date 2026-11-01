# Pre-London exploratory case - seed 20261107

Status: **FULL-BLOCK ORIGINAL AND REMOVAL REPLAY MATCHED; ECONOMICS RECONCILED; BASELINE MATERIALLY DIFFERS. EXPLORATORY ONLY.**

## Selection and scope

Seed `20261107` sampled 5,000 disjoint 50-block windows (250,000 blocks) from the pre-London interval. The raw scan produced 2,933 reviewed-registry `Swap` logs and one structural candidate. Its window audit passed all checks against 35,500 earlier windows with no overlap. The leakage frame selected one component of size one; it shared no pilot or previously selected component. A separate exact-identity audit checked 62 archived holdout JSONL files (313 rows) and found no overlap. The case was selected and its outcomes were then inspected, so it is not confirmatory.

`RPC11594733_208ad30e` passed the scope gate: canonical Uniswap V2, one-hop exact-input Router02 victim, and source/runtime-reviewed ordinary token transfers. The two outer-bracketing transactions remain analyst hypotheses; scope does not assign attack roles, common ownership, or intent.

## Replay and victim-boundary economics

The complete original block replay matched all **214/214** transactions before `remove-suspects-v1` ran. Removal deleted the two frozen suspect hashes and retained the victim and all other signed transactions; the complete counterfactual block branch was valid.

The victim's output asset was `0xa7ed29b253d8b4e3109ce07c80fc570f81b63696`. The original output was `399,609,877,073,050,066` raw units; the removal branch output was `426,396,614,681,603,844`, a difference of `+26,786,737,608,553,778` raw units (`+6.7032%`). State-derived balances at the victim boundary reconcile to the corresponding transfer logs in both branches. The victim spent `0.2 ETH` in each branch; gas was `8,778,276,000,000,000 wei` original and `9,715,524,000,000,000 wei` after removal. Both outputs exceeded the signed `amountOutMin`.

These are intervention-specific output and account-balance observations. The replay does not establish a common USD value, victim loss, attacker profit, ownership, intent, or sandwich classification. The balance reads use the proof-backed replay state, not a second independent EVM client.

## Proof-backed pool-event comparison

The parent slot-8 proof verified reserve0 `4,975,199,112,606,193,048` and reserve1 `2,127,200,795,821,176,121` for the scoped pair against parent root `0x760f77cd61e457f685328af03760ab283ce077ef09d6082b7488f4b8f7e166d6`.

`pool-event-v1` predicted a removal-branch victim output of `563,048,055,356,928,520` raw units, versus `426,396,614,681,603,844` in the full-EVM branch. Its effect estimate was `163,438,178,283,878,454` raw units, versus `26,786,737,608,553,778` in the full EVM: an absolute method difference of **3,419.62 bps** of original output, above the frozen 100 bps materiality threshold. Both models predict the same direction and agree on whether the victim output clears `amountOutMin`.

The pool-only model holds observed pair inputs for retained pre-victim swaps fixed. It omits router execution, nonce/funding feasibility, token code, gas, and whole-block execution. The disagreement is one post-hoc feasibility observation, not an estimate of population error or proof that either method is generally valid or invalid.

## Reproduction artifacts

- [Scope sidecar](../data/manifests/RPC11594733_208ad30e.scope.json)
- [Matched replay summary](../data/manifests/rpc-case-replay-20261101T043708Z-RPC11594733_208ad30e.json)
- [Strict victim-output comparison](../data/manifests/RPC11594733_208ad30e.scoped-output.json)
- [Verified parent reserve sidecar](../data/raw/20261101T043804Z_RPC11594733_208ad30e_parent_reserves/parent-reserves.json)
- [Pool-event comparator](../data/manifests/RPC11594733_208ad30e.pool-event-comparator.json)
- [Victim-boundary economics](../data/manifests/pilot-victim-economics-cases-20261101T043938398928Z.jsonl)

The complete evidence package is the [seed 20261107-08 bundle](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle.tar.gz), SHA-256 `57b935d32791231591bb4fffb4181d935e91a8ba3bfb0972fe8a151f7009eb6d`; its [index](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle-index.json) records members and restore instructions. It includes the 110 prior scan manifests needed to reproduce the seed 20261108 overlap audit.
