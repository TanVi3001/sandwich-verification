# Seed 20261068/69 reduced-window continuation

A 20-window request (seed `20261068`) could not draw a non-overlapping batch of 500-block windows and failed before RPC initialization. The [attempt record](../data/manifests/rpc-candidate-scan-attempt-seed68.json) records zero RPC calls and no raw/run artifacts.

The next request was reduced to 10 windows (seed `20261069`), sampling 5,000 blocks. It collected 32 Swap logs and found zero candidates. All raw checksums/counts and candidate/scope/exclusion hashes passed; all 46 prior scan-manifest checksums covering 3,561 windows passed, with no window overlap.

This adds limited search coverage only and no replay unit.

## Artifacts

- [Scanner manifest](../data/manifests/rpc-candidate-run-20261029T153024Z_761c4c22.json)
- [Window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed69.json)
- [Failed 20-window attempt](../data/manifests/rpc-candidate-scan-attempt-seed68.json)
