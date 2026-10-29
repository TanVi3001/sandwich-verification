# Expanded token registry and RPC scans - seeds 20261096-20261097

## Scope

The scan extends the pre-Merge Router02 one-hop exact-input candidate search after a manual source/runtime review. Registry version `2026-10-29.5` contains 26 source-reviewed token contracts; USDC remains excluded from the candidate path because of its pause/blacklist controls, leaving 25 eligible token addresses. Four additions were qualified: GNO, GRT, LRC, and RPL. Eleven other archived contracts were excluded because of unresolved proxy implementation, pause/stop/lock state, transfer-window restrictions, or super-operator authority. The detailed decisions, source snapshots, and per-file checksums are in the [token review](token-source-review.md), [batch review manifest](../data/manifests/token-source-runtime-review-expansion-20261029.json), and [registry](../data/manifests/token-scope-registry.json).

## Sampling and result

Seed `20261096` sampled 100 seeded, disjoint windows of 250 blocks each (25,000 blocks total) in blocks 14,000,000-15,499,999. The scanner queried 57 canonical pairs for the eligible token set, excluded 19 pair addresses listed in pool-exclusion file v5, and fetched logs from the remaining 38 pair addresses. It collected 430 `Swap` logs, observed 7 blocks with at least three same-pair swap transactions, and emitted zero candidates under the complete bracket/path rule. There was no case to scope-gate or replay.

The scan used public read-only Ethereum RPC (460 calls, one retry). The completed raw bundle is [`data/raw/20261029T161838Z_public_rpc_v2_627df0a8/`](../data/raw/20261029T161838Z_public_rpc_v2_627df0a8/). Reproduce with the pinned registry, its checksum, the scan manifest, the v5 exclusion file, and the 68 prior scan manifests listed in the run manifest.

## Audit

The regenerated [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed96.json) passes all checks: 100 internal windows are disjoint; there is no overlap with 1,887 prior windows from 68 manifests; raw file checksums/counts, candidate/strata/scope checksums, pool exclusion checksum, and registry version/checksum all match. The run manifest is [`rpc-candidate-run-20261029T162023Z_627df0a8.json`](../data/manifests/rpc-candidate-run-20261029T162023Z_627df0a8.json); its exact scanner source is archived at [`screen_public_rpc_candidates_seed20261096.py`](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_seed20261096.py), matching the execution SHA-256. The token registry SHA-256 is `79088dd0fe688902670d2f8aa45b6d5318cb77cee09b80c74b7f06f59366165b`.

The registry pin was attached to the completed run manifest immediately after the scan because the scanner version used for that run did not yet record it. The registry had not changed since scanner startup. Future scan manifests now include the registry path, version, token count, and checksum automatically.

## Interpretation

This extends search coverage only. The scan is post-hoc and uses a structural candidate rule; zero emitted candidates is not a prevalence or absence estimate. It adds no case to the holdout and changes none of the 385-primary, 291-external, or 169-effective-comparator targets. No human annotations were returned, and Phase 4 remains **NO-GO**. No sandwich, ownership, intent, victim-loss, or attacker-profit claim follows from this scan.

## Seed 20261097 continuation

Seed `20261097` reused registry version `2026-10-29.5` and the same v5 pool exclusions. It sampled 70 seeded, non-overlapping windows of 250 blocks (17,500 blocks) in the same pre-Merge range. The scanner again resolved 57 canonical pairs, excluded 19 previously used pools, and queried the remaining 38 pair addresses. It collected 343 Swap logs, observed 12 blocks with at least three same-pair swaps, and emitted zero candidates. No case entered the scope gate, so there was no replay.

The public RPC run made 418 calls with zero retries. The [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed97.json) passed all checks against 1,987 earlier windows from 69 prior run manifests, with zero internal/cross-scan overlap. Raw files, candidate/strata/scope outputs, v5 exclusions, registry version/checksum, and the automatic [exact scanner snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T162803Z_b70e4cd6.py) were verified. See the [run manifest](../data/manifests/rpc-candidate-run-20261029T162803Z_b70e4cd6.json).

Across seeds 96-97, the expanded registry screened 42,500 new blocks, collected 773 Swap logs, and found zero candidates. This remains post-hoc feasibility work and does not change any holdout or human-label denominator.
