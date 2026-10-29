# Seed 20261058 screening report

Seed `20261058` sampled 40 non-overlapping 500-block windows (20,000 blocks) with the updated v5 pool exclusion list. It collected 104 Swap logs and yielded zero candidates under the full candidate rule. The audit verified all 40 raw-file checksums and counts, all 38 prior scan-manifest checksums covering 3,231 earlier windows, zero internal/cross-scan window overlap, and matching pool, strata, scope, and exclusion checksums.

No candidate was available for scope review or replay. This adds reproducible search coverage only, not a holdout or comparator unit; this post-hoc continuation is not confirmatory.

## Artifacts

- [Scanner manifest](../data/manifests/rpc-candidate-run-20261029T151812Z_761c4c22.json)
- [Window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed58.json)
- [Raw-window manifest](../data/raw/20261029T151739Z_public_rpc_v2_761c4c22/manifest.json)
