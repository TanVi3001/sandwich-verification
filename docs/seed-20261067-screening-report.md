# Seed 20261067 reduced-window screening

A 40-window request with seed `20261066` could not draw enough non-overlapping 500-block windows from the remaining range. It failed before RPC initialization; no raw directory, scanner manifest, or candidate was created. See the [attempt record](../data/manifests/rpc-candidate-scan-attempt-seed66.json).

The scan was reduced to 10 windows (5,000 blocks) with seed `20261067`. It collected 19 Swap logs and found zero candidates. The audit checked all raw checksums/counts, 45 prior scan manifests covering 3,551 windows, all output/exclusion checksums, and no overlap. The v5 pool exclusions remained active.

This adds limited search coverage only; no replay or human-label unit was added.

## Artifacts

- [Scanner manifest](../data/manifests/rpc-candidate-run-20261029T152847Z_761c4c22.json)
- [Window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed67.json)
- [Raw-window manifest](../data/raw/20261029T152840Z_public_rpc_v2_761c4c22/manifest.json)
