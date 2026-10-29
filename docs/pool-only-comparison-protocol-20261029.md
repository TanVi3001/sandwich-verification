# Full-EVM vs pool-event comparison — protocol `pool-event-v1`

**Status:** internal prospective protocol, version 1.0, dated 2026-10-29. It has not been externally time-stamped. One independent feasibility case was inspected with a manual prototype before this document was finalized; that case and the curated pilot are excluded from confirmatory inference. No holdout result may be used to change this protocol silently.

## Research question and estimand

Among independent, scope-passed, original-replay-matched pre-Merge Uniswap V2 cases in the declared primary random-block frame, how often does a pool-event approximation produce a materially different victim-horizon output from the same case's exact `remove-suspects-v1` full-EVM replay?

This measures disagreement between two specified calculations. Full EVM replay is the project reference for execution semantics; disagreement alone does not establish that a published method is wrong, that a victim suffered economic harm, or that suspects form a sandwich.

## Treatment and baseline

Both calculations use the same block, parent state, victim, two registered suspect hashes, pair, token order, and original relative order of retained pool interactions.

1. **Full-EVM treatment:** the frozen `remove-suspects-v1` operation. Delete exactly the two suspect hashes, replay all other signed block transactions from the pinned parent state and block context, and do not repair nonce, funding, calldata, order, or transaction contents. Only compare victim output if the matched original succeeded and the counterfactual execution reaches a successful victim.
2. **`pool-event-v1` baseline:** initialize the canonical target pair's reserves from proof-backed parent-state storage. Walk the original pair's `Swap` logs before the victim in transaction/log order. Omit every target-pair event from the two suspect hashes. For each retained pre-victim swap, hold its observed pair input amount(s) fixed and recalculate the pair output with the canonical Uniswap V2 0.3% fee formula (`997/1000`); update the two simulated reserves. At the victim, quote the exact observed input against the simulated reserves and stop at the victim horizon.

The baseline does not execute transactions, routers, callbacks, non-target contracts, token transfers, transaction funding, gas, or nonce checks. It does not recompute a retained transaction's input from changed upstream state. It is an explicitly limited pool-state approximation, not a faithful implementation of FC reordering-slippage or any other paper's method.

Baseline eligibility requires: ordinary one-sided target-pair input and output for every replayed swap; canonical pair bytecode; complete ordered pair logs; parent reserve storage proven at the pinned root; and the event-level recurrence reproducing the original pair's observed outputs/reserves through the victim. For canonical Uniswap V2 Pair, the parent proof must cover the reserve word at storage slot `8`: `reserve0 = word & (2^112-1)` and `reserve1 = (word >> 112) & (2^112-1)`, in token order; preserve the raw `eth_getProof` response and verifier record. The runner requires the reserve sidecar to include that proof artifact path and SHA-256, parent root, slot, verifier ID, and successful verification status. Any unpaired `Sync`, `Mint`, `Burn`, unsupported pair event, two-sided swap, missing log, or failed original recurrence yields `POOL_BASELINE_UNSUPPORTED` with a reason. Do not silently skip it. The feasibility script can reverse-infer starting reserves from the first original `Sync`/`Swap`, but marks those values unproven and the output exploratory only.

## Outcomes

For case `i`, let `Y_actual_i` be the matched original victim output in the same output asset, `Y_full_i` the full-EVM remove-suspects victim output, and `Y_pool_i` the pool-event baseline victim output.

- Paired discrepancy: `D_i_bps = 10,000 * abs(Y_full_i - Y_pool_i) / Y_actual_i`.
- **Material disagreement (primary binary endpoint):** `D_i_bps >= 100` (at least 1% of observed victim output), or the full-EVM and pool model disagree on whether the victim satisfies the transaction's decoded `amountOutMin`. The 100 bps cutoff is a project decision threshold, not a published standard. Report sensitivity at 10 and 1,000 bps.
- **Primary estimand:** `q`, the material-disagreement rate among independent cases for which both methods return a comparable victim-horizon result. Report the flow/coverage denominator from all enrolled cases separately; unsupported or non-comparable cases are never coded as agreement.
- **Secondary outcomes:** signed output difference in raw output-token units; whether the two methods give opposite signs for `Y_cf - Y_actual`; predicted `amountOutMin` success disagreement; full-block validity and first invalid transaction; baseline coverage; gas and resource cost. Keep full-block invalidity separate from victim-horizon availability. A nonce gap after a successful victim leaves a prefix output available but marks the full block invalid. A gap before the victim, original mismatch, missing state, failed victim, or missing proof does not enter the paired numeric denominator.

No unlike token units are pooled. The primary target is a simple random sample from the primary random-block frame of cases that pass the baseline-support screen. The external arm is excluded unless source independence and inclusion probabilities are established. Use one sampled case per block/signer/pool/transaction connected component. Determine baseline support from scope, original replay, pair logs, and parent-storage evidence before opening counterfactual outputs; keep the full flow/coverage ledger for all otherwise eligible cases.

## Sample size and decision rule

The design tests a material-disagreement rate of at most 5% as tolerable (`H0: q <= 0.05`) against 10% as a consequential alternative (`H1: q = 0.10`), with a one-sided exact binomial test, `alpha=0.05`, and power at least 0.80. The reproducible exact calculation in [`scripts/plan_gap_comparison_sample.py`](../scripts/plan_gap_comparison_sample.py) gives **169 effective, independent, baseline-comparable cases**, rejecting at 14 or more material disagreements (achieved alpha 0.04504, power 0.80626). With a 20% enrollment/attrition reserve, enroll at least **212** cases for this endpoint. This exact calculation assumes simple random sampling from the supported-case frame, independent components, and no interim testing.

Sensitivity calculations: 52 cases distinguish 5% from 15%; 27 distinguish 5% from 20%. These are effect-size scenarios, not claims about the expected rate. The existing 385 completed primary cases could supply the target only if at least 169 are independently sampled, proof-supported, and baseline-comparable under this design. Reusing the current stratified 385-case design does not inherit this exact-binomial power; if strata are retained, run a design-based power simulation with fixed frame weights before seeing method outputs. The 291 external target is not added to primary power. No stopping early for significance; stop when the preregistered completed effective sample is reached or a documented source/evidence ceiling makes it infeasible.

Report exact one-sided p-value against 5%, a 95% Wilson interval for `q`, a paired bootstrap interval for median/mean `D_i_bps` clustered by connected component, all stratum-specific rates, and the 10/100/1,000 bps sensitivity table. The result supports a measurement-validity contribution only if the primary estimate exceeds 5% with the predeclared test and the errors are reproducible; any stronger “baseline failure,” loss, or sandwich statement needs independent outcome/label evidence.

## Execution gates and change control

1. Deduplicate and scope-gate. Save inclusion probabilities and component keys.
2. Pin full block, parent state/storage proof, pair code, token source/runtime review, and victim/suspect hashes. [`prove_v2_parent_reserves.py`](../scripts/prove_v2_parent_reserves.py) fetches and validates the pair slot-8 proof against the case's exact parent state root when the configured archive RPC supports historical `eth_getProof`.
3. Require matched original replay before either counterfactual.
4. Run `pool-event-v1`; if it is supported, run exact `remove-suspects-v1` and pair the same victim output. Preserve invalid/missing/unsupported reasons in the flow ledger.
5. Do not open remove-suspects for a case until original replay matches. Labeling remains blinded and double-reviewed under [`labeling-protocol-2026-10.md`](labeling-protocol-2026-10.md); reviewers do not see method outputs before their labels lock.

Implementation note: a nonce gap after a successful victim does not erase the already executed victim horizon. `compare_scoped_victim_prefix.py` and `compare_pool_event_baseline.py --victim-prefix-audit` accept that prefix only when the nonce sidecar hashes the exact original/counterfactual reports, identifies a removal-caused nonce gap, and places the first invalid transaction after the successful victim. The result separately records `full_block_branch_valid=false`; it is never promoted to a full-block-valid outcome. Cases with a gap at or before the victim remain non-comparable.

Any change to baseline mechanics, 100 bps materiality, hypotheses, sample design, invalid-branch rules, or eligibility creates `pool-event-v2`; retain and report v1 separately. The primary analysis is not a claim of generalization beyond the registered frame and pre-Merge canonical Uniswap V2 scope.

## Feasibility observation (exploratory, excluded)

The existing independent case `RPC13540927_329a3d1b` first produced an exploratory pool-only prototype output equal to its full-EVM removal output: `96.448478853865990818` ETH, with `D=0` bps. Its initial reserves were then reverse-inferred from logs, so that first run was not proof-backed. A later slot-8 EIP-1186 proof was verified against the pinned parent root and the comparison was rerun; the two outputs remained equal and both passed `amountOutMin`. This case is still excluded from the confirmatory estimate because its result was inspected during feasibility work before v1 was frozen. The proof-backed rerun is linked in [`RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json`](../data/manifests/RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json).
