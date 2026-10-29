# Separate experiment protocol — `reorder-v1`

Status: **SPECIFIED, NOT IMPLEMENTED OR RUN**. This is a separate transaction-order experiment. Its observations must never be pooled with `remove-suspects-v1` results.

## Question

On the same scope-qualified, original-replay-matched pilot cases, how do execution validity and victim-horizon outcomes change when the registered front transaction and victim exchange their two transaction-list positions, while all other transactions remain present and in their original relative order?

This tests sensitivity to a defined order perturbation. It does not simulate “no attacker,” prove a sandwich, or estimate attack loss.

## Treatment definition

For a canonical original block sequence `B = [T_0, ..., T_(n-1)]`, with registered front index `i` and victim index `v` where `i < v`, construct `B'` by placing the original victim transaction at index `i` and the original front transaction at index `v`. Keep every other transaction in the same list slot. Keep each transaction's signed fields unchanged, include every transaction exactly once, and leave the registered back-run at its original slot. Do not repair sender nonces or balances.

Both `actual-v1` and `reorder-v1` start from the same verified parent state and use the same historical block environment. The counterfactual transaction-list root is expected to differ from the canonical block; do not compare its receipts or state root to the canonical block as though it were the original execution. Check transaction-sequence integrity, execution outcomes, cumulative gas, protocol validity, and any engine consistency conditions supported by the backend.

If any transaction has a nonce gap, insufficient upfront funds, or cumulative gas beyond the block limit, record the exact first failure as a protocol-invalid ordering. Do not change the transaction list to make it pass. Keep protocol invalidity distinct from an included transaction reverting.

## Outcomes

- Full reordered-sequence protocol validity and first invalid transaction/reason.
- Victim status and gas used if the reordered execution reaches the victim.
- Victim input/output token and native balance changes at the victim horizon when state observations are available.
- Whether the registered front, victim, and back transactions execute successfully, with their logs and scoped swap directions.
- Per-case and per-stratum denominators, resource cost, missing-state cases, and invalid orderings.

Only compare output in the same token and same victim horizon. Do not combine heterogeneous token units, infer ownership from a common router, or label output differences as profit/loss.

## Relationship to Lechner's method

[Lechner's thesis](https://repositum.tuwien.at/handle/20.500.12708/202784) defines normal and reverse executions for a transaction pair, uses the same original block environment, and uses state changes to account for intervening transactions without simply replaying the entire reordered block. The `reorder-v1` treatment above is a full-EVM pair-slot swap, **not an implementation or reproduction of Lechner's state-delta algorithm**. A faithful Lechner replication would need the exact thesis version/source and transaction-level state-change inputs, plus its filters and validation procedure. Do not compare a mismatch between the two as though one were a failed baseline; record the operation and measured target of each.

The broader [Permuting Transactions in Ethereum Blocks study](https://arxiv.org/abs/2509.25415) reports that order perturbations can create protocol violations and execution/gas changes. It is relevant context but uses a much broader block-permutation design, so its aggregate numbers are not an expected result for this single-pair pilot.

## Reproduction gates before running

1. Pin an immutable pilot snapshot, selected front/victim hashes, source bundles, scope sidecars, original reports, witness hashes, code version, and hardfork rules.
2. Require the same eligibility and original-match gates as `remove-suspects-v1`.
3. Add a dedicated runner that accepts an explicit transaction permutation and writes immutable per-case manifests. Do not adapt the remove-suspects output parser to infer the new order.
4. Validate sequence integrity and block-gas/protocol failure behavior on existing synthetic EVM fixtures before the historical pilot.
5. Run the 30 cases as exploratory, not as independent holdout or ground truth. Report all invalid and incomplete outcomes; no post-hoc nonce/order repair.

The existing backend exposes a remove-suspects intervention, not an explicit permutation API. Until a dedicated runner exists and is audited, `reorder-v1` remains specified only and contributes no experimental result. Phase 2's current scoped completion is based on the pilot and the separately reported pinned T-RACE baseline, not on `reorder-v1`.
