# Screening report: seeds 20261080–20261095

**Status:** post-hoc feasibility search only. These scans do not supply confirmatory holdout cases.

## Design and result

The completed seeds used the reviewed token/pool rules and pool-exclusion manifest v5 in the pre-Merge range 13,171,667–15,499,999. Seeds 80–86, 90–95 requested 40 disjoint 100-block windows each; seed89 used 10 such windows. Across these 14 completed seeds, 53,000 sampled blocks yielded 250 Uniswap V2 `Swap` logs and zero emitted candidates. No original replay or counterfactual was eligible to run.

| Seed | Windows | Blocks | Swap logs | Candidates | Prior windows checked | Audit |
|---|---:|---:|---:|---:|---:|---|
| 20261080 | 40 | 4,000 | 17 | 0 | 3,557 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed80.json) |
| 20261081 | 40 | 4,000 | 22 | 0 | 3,597 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed81.json) |
| 20261082 | 40 | 4,000 | 16 | 0 | 3,637 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed82.json) |
| 20261083 | 40 | 4,000 | 20 | 0 | 3,677 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed83.json) |
| 20261084 | 40 | 4,000 | 22 | 0 | 3,717 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed84.json) |
| 20261085 | 40 | 4,000 | 15 | 0 | 3,757 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed85.json) |
| 20261086 | 40 | 4,000 | 19 | 0 | 3,797 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed86.json) |
| 20261089 | 10 | 1,000 | 4 | 0 | 3,837 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed89.json) |
| 20261090 | 40 | 4,000 | 16 | 0 | 3,847 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed90.json) |
| 20261091 | 40 | 4,000 | 20 | 0 | 3,887 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed91.json) |
| 20261092 | 40 | 4,000 | 22 | 0 | 3,927 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed92.json) |
| 20261093 | 40 | 4,000 | 19 | 0 | 3,967 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed93.json) |
| 20261094 | 40 | 4,000 | 19 | 0 | 4,007 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed94.json) |
| 20261095 | 40 | 4,000 | 19 | 0 | 4,047 | [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed95.json) |

The audits were independently regenerated with [`audit_rpc_candidate_windows.py`](../scripts/audit_rpc_candidate_windows.py). For every seed, raw log file checksums/counts, pool exclusion, candidate/strata/scope checksums, prior run-manifest checksums, sampled block totals, and within/across-scan window disjointness passed. Each audit reports zero overlap with the earlier scan windows it checked. Seed95 checked 66 prior scan manifests covering 4,047 earlier windows. Its raw scanner used 10-block `eth_getLogs` chunks and made 612 RPC calls; this affects request volume, not the sampled block count or screening rule.

## Interpretation

The 14 completed scans add 53,000 blocks of search coverage but no eligible case. They do not change the independent holdout count, human annotation count, or registered sample targets. Across successful seeds 71–86 and 89–95, cumulative screened coverage is 67,500 blocks and 322 Swap logs, with zero candidates from seeds 80–95. The target remains 385 primary and 291 external reviewed cases; the registered comparator target remains 169 effective cases. There are still no returned labels from two independent human reviewers, so Phase 4 remains **NO-GO**. Do not infer absence of sandwich activity from zero candidates: the generator is a narrow scope filter and these sampled windows are not a prevalence study.

The allocation failures for seeds 20261070, 20261072, 20261075, 20261087, and 20261088 stopped before RPC and produced no observations. The old window rejection sampler was also replaced after seed87 exposed excessive allocation time; the direct allocator confirmed insufficient 500-block space and made the next request fail fast. See the [attempt ledger](../data/manifests/rpc-candidate-scan-attempts-20261029.json). Seed95 closed the prior bounded scan batch. After expanding and reviewing the token registry, seeds 20261096-20261097 added 42,500 more blocks; see the separate [expanded-registry report](seed-20261096-screening-report.md). These post-hoc scans still do not close the independent sampling or human-label gates.
