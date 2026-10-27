# Case and output schemas

Runtime models live in `src/sandwich_verification/schemas.py`; exported JSON
Schema is versioned under `schemas/`. Unknown fields are rejected. Token amounts,
nonces and indices are strict nonnegative integers (positive where required),
never float, bool or numeric strings. Input JSON may have a UTF-8 BOM.

## Historical seed: ETHEREUM_SEED

Required fields: case_id, kind, chain_id=1, candidate_source, source_commit,
sampling_group, intervention_spec_version=remove-suspects-v1, victim_tx,
suspected_attacker_txs, note. Transaction hashes use 0x plus 64 hex digits.
Victim and suspect roles must be distinct; suspect hashes must be unique.

Optional unresolved fields: block_hash, block_number, parent_hash, hardfork.
They remain null until independently obtained. scope_verified is false; seed
manifests cannot assert validated canonical-pool scope. Sampling groups:
published_seed, detector_agreement, detector_disagreement, outside_detector.
These describe selection, not truth labels.

`data/manifests/R0.seed.json` is a sourced seed. The current pool backend rejects
it, and verification returns INCONCLUSIVE without pretending to replay it.
Collector output `resolved_case.json` is a metadata artifact, not an executable
historical-state schema. A complete EVM case/witness contract remains future work.

## Synthetic model: SYNTHETIC_POOL_MODEL

Top-level fields include case_id, source, sampling_group=synthetic,
intervention_spec_version, hardfork=not-applicable-pool-model-v1, token_behaviors,
initial_state, ordered transactions, victim_tx, suspected_attacker_txs, linkage,
observation_source and observed. The exact source key is candidate_source.

- initial_state.pools maps IDs to token0, token1, reserve0, reserve1.
- initial_state.accounts maps IDs to nonce and explicit token balances. NATIVE
  is reserved for abstract fees; an absent balance is missing state, not zero.
- transactions have unique tx_id, a complete index sequence starting at zero,
  sender, nonce, operation, token_in, amount_in_raw, and fee_raw. Swaps also need
  pool_id/token_out and may set min_output_raw; transfers need recipient.
- victim_tx must reference a swap and cannot be removed. All removal targets
  must reference existing transactions.
- token_behaviors declares every used token. Only standard is supported;
  unknown, rebasing and fee-on-transfer are rejected by the scope gate.
- observed maps transaction IDs to status, output_raw and all pools_after.
  A reverted observation has output_raw=null. Missing observations or a
  comparison mismatch block counterfactual effects.

The backend uses the entire provided transaction list as its horizon. No block
hash, signature, real gas or EVM logs are invented for synthetic cases.

## Reports and manifests

Verification reports contain case_id/kind/intervention version, verdict,
reason_codes, evidence_level, actual_replay, original_comparison,
counterfactual_execution and effect. Executions record protocol validity
separately from per-transaction SUCCESS/REVERT. Effects record both outputs,
statuses, final victim balance vectors and delta_output_raw only when comparable.

The three research verdict names remain SATISFIES_CRITERIA,
DOES_NOT_SATISFY_CRITERIA and INCONCLUSIVE. Only INCONCLUSIVE is produced by the
current Task 00 implementation: final net-profit/linkage criteria and historical
EVM evidence are absent. A reason code is not a sandwich class.

Raw manifests record source host, fetch time, checksums, RPC counts/bytes,
historical probe status, issues and replay blockers. A successful metadata fetch
still has PARTIAL research status and original_replay_performed=false.

Candidate import accepts a single complete manifest, an array, or JSONL of full
manifests. Stratified sampling is reproducible under a seed and rejects duplicate
case IDs or historical victim events; it does not create train/test splits or
estimate network prevalence.
