# Parent-proof / pool-event eligibility audit - 2026-11-01

This read-only audit checked every `*.parent-reserves.json` manifest, the referenced proof checksum where the raw proof is present, pool-event artifacts keyed to each case, and nonce-dependency sidecars. It did not run replay, a counterfactual, or tests. Machine inventory: [`parent-proof-pool-event-eligibility-audit-20261101.json`](../data/manifests/parent-proof-pool-event-eligibility-audit-20261101.json).

**Inventory:** 9 parent-reserve manifests; 9/9 referenced proof files found and checksum-matched.

## Case disposition

- `RPC12993417_0be89a58` - PROOF_BACKED_EXPLORATORY_EXCLUDED. Post-hoc feasibility sample; outcomes were inspected during pipeline development, so this comparison is excluded from confirmatory analysis.
- `RPC12996087_215240f9` - PROOF_BACKED_EXPLORATORY_EXCLUDED. Post-hoc feasibility sample; outcomes were inspected during pipeline development, so this comparison is excluded from confirmatory analysis.
- `RPC13124205_09fe49b9` - no pool-event comparator: removal creates a same-sender nonce gap at original transaction index 6 before the victim, so victim-horizon outputs are not comparable.
- `RPC13540927_329a3d1b` - EXPLORATORY_UNPROVEN_PARENT_RESERVES, PROOF_BACKED_EXPLORATORY_EXCLUDED. Case outcome was examined during feasibility work before pool-event-v1 was frozen.
- `RPC13588008_c59a833e` - PROOF_BACKED_EXPLORATORY_EXCLUDED. Post-hoc seed109 feasibility screening; this case is exploratory and outside the frozen confirmatory holdout.
- `RPC14249223_d78e18b9` - no pool-event comparator: original victim reverted; no successful victim output exists to pair with the removal branch.
- `RPC14428248_87d9ea70` - PROOF_BACKED_EXPLORATORY_EXCLUDED. external_candidate arm; source-level independence and known inclusion probabilities are not established; primary random-block feasibility extension; not the registered completed 385-case confirmatory primary holdout
- `RPC14856486_ab75600d` - PROOF_BACKED_EXPLORATORY_EXCLUDED. Post-hoc feasibility case in an existing connected component; comparator inputs and outcome inspected during screening.
- `RPC15016908_9241c5a7` - POOL_BASELINE_SUPPORTED_UNPAIRED. Counterfactual victim reverted (INSUFFICIENT_OUTPUT_AMOUNT), so no paired victim output delta exists; feasibility only.

## Decision

There is no remaining case that can be promoted to a fresh confirmatory comparison from this proof inventory. Existing proof-backed pool-event files are intentionally exploratory because their outcomes were seen during feasibility/screening or because the case is outside the registered holdout. The three non-paired situations (nonce gap, original victim revert, counterfactual victim revert) correctly have no comparable output delta. Re-running or relabeling these cases would not repair the frozen-design exclusions.

## Project status consequence

This closes the inventory question only. It does **not** complete the research project or Phase 4: independent powered holdout targets and two independent human annotations remain unmet; the current automated evidence does not support a sandwich label, victim-loss claim, or attacker-profit claim. The next work requiring outside participation is to recruit two reviewers and collect independently sampled eligible cases under a fresh preregistered protocol.
