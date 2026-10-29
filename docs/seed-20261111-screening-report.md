# Seed 20261111 independent screening report

## Scan and audit

The no-scope public-RPC scan completed **100 windows x 25 blocks = 2,500 blocks**, collecting **12 Swap logs** in **610 RPC calls**. The structural candidate pool is empty; scope gating was not run and no full-block case was collected. The v6 pilot-pool exclusion list was applied.

Before sampling, the scanner excluded **86 prior candidate-run manifests**. The saved manifest records all exclusions. The window audit checked **5,537 prior windows** intersecting the selected block interval, found **zero cross-scan overlaps**, and passed its checksum/window checks. The raw checkpoint reached `RAW_SCAN_COMPLETE` at 100/100.

## Disposition

This adds an independently sampled block-screening tranche, but **zero candidate cases**. It does not add a replay case, human label, or observation toward the 385-primary / 291-external case targets. There is no candidate to send through cross-seed component grouping or scope gating.

See the [run manifest](../data/manifests/rpc-candidate-run-20261029T225611Z_5cefbd71.json), [window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed111.json), and [scanner source snapshot](../data/research/scanner-source-snapshots/screen_public_rpc_candidates_20261029T225611Z_5cefbd71.py). The earlier seed110 scan remains excluded because it overlapped prior block windows; see its [post-hoc report](seed-20261110-screening-report.md).
