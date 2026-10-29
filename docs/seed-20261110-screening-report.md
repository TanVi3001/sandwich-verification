# Seed 20261110 post-hoc screening audit

## Scan result

The public-RPC scan completed 1,000 disjoint 25-block windows (25,000 sampled blocks), returned 201 Swap logs, and used 3,391 RPC calls. The candidate pool is empty: zero structural candidates. Scope gating was not run and no full-block bundles or replays were collected. The v6 pilot-pool exclusion list was applied.

The standard window audit passes the within-run window and checksum checks. However, the run manifest has an empty `excluded_scan_manifests` list, and the standard audit therefore checked **zero prior windows**. The 1,000 windows are not certified as independent of prior scans.

## Post-hoc block-overlap check

A separate audit compared the run against all 85 earlier candidate-run manifests available in the repository (10,839 recorded windows). It found intersections in **998/1,000** sampled windows, across **1,050 window pairs**, covering **24,368/25,000** of the sampled blocks. Only 632 sampled blocks were not covered by those earlier manifests.

Because prior windows were not excluded before selection, this run is excluded from independent holdout and new-block sample totals. Its zero-candidate result is not counted as an independent zero-candidate finding. There were no candidates to advance to cross-seed component grouping or scope gating.

## Follow-up and tooling correction

The next scan must pass every prior candidate-run manifest through the repeatable `--exclude-scan-manifest` option before RPC sampling. An offline feasibility check using all 86 manifests available after seed110 showed that 100 windows of 25 blocks were drawable. This corrected follow-up ran as seed111: it excluded all 86 manifests, audited 5,537 prior windows with zero overlap, and found zero candidates. The scanner now marks the raw checkpoint `RAW_SCAN_COMPLETE` after all requested windows finish; seed110's raw checkpoint was manually closed at 1,000/1,000 after confirming the final run manifest. See the [seed111 report](seed-20261111-screening-report.md).

See the [run manifest](../data/manifests/rpc-candidate-run-20261029T224842Z_ccf4ccbe.json), [within-run audit](../data/manifests/rpc-candidate-window-overlap-audit-seed110.json), and [post-hoc cross-scan overlap audit](../data/manifests/rpc-candidate-seed110-posthoc-crossscan-audit.json). This scan adds no eligible case and changes none of the holdout or human-review counts.
