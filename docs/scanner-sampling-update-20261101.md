# Seeded window sampler update — 2026-11-01

The pre-Merge scan repeatedly sorted and merged every excluded interval while drawing windows. With tens of thousands of prior windows, this made a large no-overlap sample unnecessarily expensive.

For windows wider than one block, `screen_public_rpc_candidates.py` now builds a segment tree over legal start positions. It selects a uniformly random legal rank with the same `random.Random(seed).randrange(...)` draw as the prior implementation, then clears starts whose windows would intersect the selected window. A focused parity check compared the new function with the committed implementation for 12 combinations: seeds `1`, `2026`, `20261114` and widths `2`, `7`, `25`, `50`, over synthetic blocked ranges. All 12 ordered window lists matched exactly.

The width-one path samples a sorted uniform subset of remaining block positions with `random.sample`. This preserves the uniform-without-replacement distribution, but it is not intended to preserve the old seed-to-window sequence. The run manifest and source hash pin the implementation used for every scan. The scans recorded in the 2026-11-01 continuation use width 10 and therefore use the exact-parity segment-tree path.

The change affects sampling runtime only. It does not change the block range, exclusion set, RPC observations, structural candidate rule, scope registry, or candidate disposition. The sampler does not claim that a random-block frame is representative of sandwich prevalence; the current source-level exclusion of pilot pools and post-hoc exploratory scans remain documented limitations.
