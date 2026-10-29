# Expanded-registry RPC screening — seeds 20261098–20261100

## Scope and procedure

These are post-hoc feasibility scans in the already-used pre-Merge block range `[14,000,000, 15,500,000)`. They used registry `2026-10-29.5` (26 source/runtime reviewed contracts; 25 eligible token addresses after excluding USDC) and pool-exclusion manifest v5. Each seed sampled non-overlapping block windows, queried the 57 canonical pairs in the registry, excluded 19 previously used pools, and fetched logs from the remaining 38 pairs. The generator applies the same narrow same-pair swap-bracket and one-hop Router02 rule. It did not consult detector labels.

| Seed | Window size × count | Blocks | Swap logs | Candidates | RPC calls / retries | Prior windows | Audit |
|---|---:|---:|---:|---:|---:|---:|---|
| 20261098 | 100 × 650 | 65,000 | 1,175 | 0 | 1,313 / 3 | 2,057 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed98.json) |
| 20261099 | 50 × 500 | 25,000 | 417 | 0 | 1,067 / 1 | 2,707 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed99.json) |
| 20261100 | 25 × 500 | 12,500 | 217 | 0 | 1,064 / 2 | 3,207 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed100.json) |

All three audits passed: each current sample has internally disjoint windows, no overlap with prior scan windows, matching raw/query/output checksums, the pinned pool-exclusion checksum, registry version/checksum, and the exact source snapshot hash. The runs checked 70, 71, and 72 prior manifests respectively. All use the archived scanner snapshot with SHA-256 `b70e4cd667cade417558a3ab52adc73eef921103debe8e81cbb432165d3284b2`.

- Seed 98: [run manifest](../data/manifests/rpc-candidate-run-20261029T164513Z_b70e4cd6.json), [scanner snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T164513Z_b70e4cd6.py).
- Seed 99: [run manifest](../data/manifests/rpc-candidate-run-20261029T165203Z_b70e4cd6.json), [scanner snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T165203Z_b70e4cd6.py).
- Seed 100: [run manifest](../data/manifests/rpc-candidate-run-20261029T165944Z_b70e4cd6.json), [scanner snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T165944Z_b70e4cd6.py).

The raw RPC captures remain in local `data/raw/` (git-ignored); the tracked run manifests and audits record their paths and checksums. Public RPC hosts were BlastAPI and MEVBlocker. All calls were read-only.

## Combined outcome for seeds 96–100

Together, seeds 96–100 screened 145,000 additional blocks in 1,820 windows and collected 2,582 Swap logs. They emitted zero candidates, so none entered a new scope review, full-block collection, original replay, counterfactual, or label packet. The source-reviewed expansion found no new case under this candidate rule. This does not establish that sandwiches are absent from the scanned range or chain.

These post-hoc samples do not count toward the confirmatory design. The 385 primary, 291 external, and 169 effective-comparator targets remain unmet. There are no returned independent human labels; reviewer identities are unavailable. Phase 4 remains **NO-GO**, and no sandwich, intent, ownership, victim-loss, or attacker-profit conclusion follows.
