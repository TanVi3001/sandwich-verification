# RPC127 exploratory case completion — 2026-11-02

## Result

`RPC12716937_ebd4b02b` completed the original replay, gated remove-suspects replay, proof-backed pool-event comparison, and victim-boundary balance/economics check. It remains `exploratory_only`: it was selected by re-screening previously inspected seeds 15–24 windows, so it adds **zero independent holdout cases**. Suspect roles are hypotheses, not adjudicated labels.

The case is Ethereum mainnet block 12,716,937, pre-London/Berlin. Scope evidence verifies the canonical Uniswap V2 pair, one-hop exact-input victim, and reviewed ordinary-transfer path. The original replay matched all **198/198** signed transactions and observations. It reused the saved 910-entry proof witness, replayed from the block beginning, and fetched 1,003 additional RPC responses. The prior checkpoint checksum was `abcaa91d76b660ed57a2c5bc120c295dc3fc1efc47794465066858664f8c383b`; the completed original report SHA-256 is `ab3fa551d35b49a487472a189439ca45cea7e2f295e8a26ff8eb89ca4986354a`.

After the original match, the counterfactual removed exactly the two registered suspect hashes and retained the other **196** signed transactions in order. Full-block execution completed. The victim's eXRD Transfer output changed from `894202628791130192105` to `1072897652949781094951` raw units: `+178695024158650902846` raw units (`+19.9837283413%`). The counterfactual reused the completed original witness and made zero additional RPC requests. Total new requests for both branches were **1,003/5,000**.

## Independent checks

The victim-boundary replay completed offline from the saved witness. In both branches, the sender's ETH debit matched the signed `0.065 ETH` input, recipient eXRD balance change matched the replayed Transfer, and native balance reconciled with transaction value plus victim gas. Both branches passed `amountOutMin`.

| Measurement | Original | Remove suspects |
|---|---:|---:|
| Recipient output balance change | `894202628791130192105` raw eXRD | `1072897652949781094951` raw eXRD |
| Victim gas fee | `947656350000000` wei | `1055461950000000` wei |
| Output above `amountOutMin` | Yes | Yes |
| Balance and gas status | `BALANCES_AND_GAS_RECONCILED` | `BALANCES_AND_GAS_RECONCILED` |

A parent-state EIP-1186 proof verified the canonical pair's reserve slot `0x8` against parent state root `0x17194dbc43e4b9a3a0311aaba0376e1d1903ae80a98c7bb9de25c4cd9389a417`. The fixed-input pool-event model reproduced the original target-pair outputs and reserve recurrence through the victim, then matched the full-EVM removal output exactly (**0 bps** difference). It agreed on effect direction and `amountOutMin` status. This is one post-hoc exploratory comparison, excluded from confirmation.

## Interpretation limits

The output-token difference is not a victim-loss estimate. The two raw eXRD balances and ETH gas fees are not combined into a common numeraire. Attacker ownership, net profit after all costs, intent, and sandwich classification remain unverified. Balance reads use the same proof-backed EVM state, not an independent second client. RPC-provided block/parent roots remain trust anchors; consensus and end-of-block state-root validation are outside the backend. The pool-only comparator keeps observed pair inputs fixed and omits router, token, nonce, gas, and whole-block effects.

## Reproduction artifacts

- Combined [case-completion manifest](../../data/manifests/RPC12716937_ebd4b02b-completion-20261102.json)
- [Original-resume manifest](../../data/manifests/rpc127-original-resume-20261102T090648316040Z_evm_original_415b7078.json), [original report](../../artifacts/runs/20261102T090648316040Z_evm_original_415b7078/report.json), and completed witness under `artifacts/runs/20261102T090648316040Z_evm_original_415b7078/`
- [Counterfactual manifest](../../data/manifests/rpc127-counterfactual-20261102T091717396187Z_evm_remove_suspects_e125bfc4.json) and [counterfactual report](../../artifacts/runs/20261102T091717396187Z_evm_remove_suspects_e125bfc4/report.json)
- [Scoped output comparison](../../data/manifests/RPC12716937_ebd4b02b.scoped-output-exploratory-20261102.json)
- [Parent-reserve proof sidecar](../../data/raw/20261102T092013Z_RPC12716937_ebd4b02b_parent_reserves/parent-reserves.json) and [proof-backed pool-event comparison](../../data/manifests/RPC12716937_ebd4b02b.pool-event-v1-proof-backed-exploratory-20261102.json)
- [Victim-boundary economics case result](../../data/manifests/pilot-victim-economics-cases-20261102T092124770349Z.jsonl) and [aggregate](../../data/manifests/pilot-victim-economics-aggregate-20261102T092124770349Z.json)
- [Updated proof-backed comparator inventory](../../data/manifests/pool-event-proof-backed-inventory-20261102-post-rpc127.json)
