# Seed 20261115 independent screening report

## Scan and audit

The no-scope public-RPC scan completed **50 windows x 25 blocks = 1,250 blocks** over the full pre-Merge interval. It collected **21 Swap logs** in **557 RPC calls**. The structural candidate pool is empty; scope gating was not run and no full-block case was collected. The v6 pilot-pool exclusion list was applied.

Before sampling, the scanner excluded **90 prior candidate-run manifests**. The saved manifest records all exclusions. The window audit checked **12,439 prior windows** in-range, found **zero cross-scan overlaps**, and passed checksum/window checks. The raw checkpoint reached `RAW_SCAN_COMPLETE` at 50/50.

## Disposition

This adds independent block coverage but **zero candidate cases**. It adds no replay case, human label, or observation toward the 385-primary / 291-external case targets. There is no candidate to advance to cross-seed component grouping or scope gating.

See the [run manifest](../data/manifests/rpc-candidate-run-20261029T230951Z_5cefbd71.json), [window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed115.json), and [scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T230951Z_5cefbd71.py).
