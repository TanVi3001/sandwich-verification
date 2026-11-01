# Seed 20261114 independent screening report

> This report documents the earlier run `20261029T230739Z_5cefbd71` (150 windows x 25 blocks). A separate scan on 2026-11-01 reused RNG seed `20261114` with a later exclusion set and different window design; it is reported separately in [the supplemental scan record](pre-london-supplemental-scans-20261101.md). Neither run overwrites the other.

## Scan and audit

The no-scope public-RPC scan covered the full pre-Merge block interval using **150 windows x 25 blocks = 3,750 blocks**, collecting **51 Swap logs** in **773 RPC calls**. The structural candidate pool is empty; scope gating was not run and no full-block case was collected. The v6 pilot-pool exclusion list was applied.

Before sampling, the scanner excluded **89 prior candidate-run manifests**. The saved manifest records all exclusions. The window audit checked **12,289 prior windows** in-range, found **zero cross-scan overlaps**, and passed checksum/window checks. The raw checkpoint reached `RAW_SCAN_COMPLETE` at 150/150.

## Disposition

This adds independent block coverage but **zero candidate cases**. It adds no replay case, human label, or observation toward the 385-primary / 291-external case targets. There is no candidate to advance to cross-seed component grouping or scope gating.

See the [run manifest](../data/manifests/rpc-candidate-run-20261029T230739Z_5cefbd71.json), [window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed114.json), and [scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T230739Z_5cefbd71.py).
