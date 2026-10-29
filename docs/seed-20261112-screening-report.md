# Seed 20261112 independent screening report

## Scan and audit

The no-scope public-RPC scan completed **100 windows x 25 blocks = 2,500 blocks**, collecting **17 Swap logs** in **611 RPC calls**. The structural candidate pool is empty; scope gating was not run and no full-block case was collected. The v6 pilot-pool exclusion list was applied.

Before sampling, the scanner excluded **87 prior candidate-run manifests**. The saved manifest records all exclusions. The window audit checked **5,637 prior windows** intersecting the selected interval, found **zero cross-scan overlaps**, and passed its checksum/window checks. The raw checkpoint reached `RAW_SCAN_COMPLETE` at 100/100.

## Disposition

This adds an independent block-screening tranche but **zero candidate cases**. It adds no replay case, human label, or observation toward the 385-primary / 291-external case targets. There is no candidate to send through cross-seed component grouping or scope gating.

See the [run manifest](../data/manifests/rpc-candidate-run-20261029T225958Z_5cefbd71.json), [window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed112.json), and [scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T225958Z_5cefbd71.py).
