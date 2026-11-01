# Current-registry rescreen of pre-London seeds 15–24 — 2026-11-02

## Question

The original seeds 15–24 residual screen used scanner SHA-256 `2248e970b82a8f3f141fc7abdc2f3272e0ba58f20d3ccf885afd18a519ccfd13` and token registry `2026-11-01.3` (29 tokens; SHA-256 `72f80bbfad371d6f46fb426c2375dc63c2e4f1d4c2856a560947391f08b7059a`). The current reviewed registry is `2026-11-01.4` (38 tokens; SHA-256 `04f59dd66c0053adadc91740603fcb39eac41630c544eeb41a69c1be224de8ba`). To quantify what that registry change adds, the same saved Swap-log windows were reprocessed by the same scanner source against registry .4.

This is a post-hoc re-screen of the same 94,165 previously inspected block positions, not a new sample. The raw logs were hardlinked into separate ignored working directories so the original checkpoints remained intact. Candidate block metadata was read from the public BlastAPI JSON-RPC endpoint. The registry and scanner source were not changed during the rescreen.

## Results

| Measure | Registry .3 | Registry .4 | Change |
|---|---:|---:|---:|
| Sampled positions | 94,165 | 94,165 | 0 |
| Structural nominations | 11,552 | 11,613 | +61 |
| Prior candidate IDs retained | — | 11,552/11,552 | all |
| New nominations | — | 61 | +61 |

The 61 new nominations map to seven newly registered tokens: CHI (18), PowerfulERC20 (16), FORTH (10), onG (7), Leverj Gluon/L2 (6), DexKit/KIT (3), and eXRD (1). No additional nominations used TokenMintERC20Token or BUFO. The new nominations span 50 blocks, 7 pool addresses, and 51 block/pool groups. Their candidate strata are 11 adjacent, 28 background same-pool swap, and 22 disagreement/revert/ambiguous.

Per-seed additions were: seed15 +8, seed16 +12, seed17 +5, seed18 +7, seed19 +7, seed20 +2, seed21 +5, seed22 +5, seed23 +7, and seed24 +3. Every old candidate ID was retained in its reprocessed seed; no old-only rows were found.

## Leakage gate and disposition

All 61 rows come from the same seed15–24 block positions and from a registry expansion applied after those positions had already been scanned. They therefore fail the independent-frame gate for this study. This rescreen adds **zero independent holdout cases**. It was stopped before scope selection: no scope gate, parent-state proof, original replay, counterfactual, or economics was run. The rows remain structural nominations, not sandwich labels, evidence of shared ownership, or victim-harm estimates.

The result corrects the interpretation of the mixed-snapshot 2,964,165-position coverage union: it is not a same-version census under registry .4. It does not justify rerunning the same positions and counting their output toward the 385 primary, 291 external, or 169 effective-comparator targets.

## Reproduction artifacts

- [Machine-readable comparison and the 61 new rows](../data/manifests/token-registry-rescreen-seeds15-24-20261102.json)
- [Evidence bundle and index](../data/manifests/token-registry-rescreen-seeds15-24-evidence-20261102-index.json)
- [Original seed15–24 design and results](prelondon-residual-discovery-seeds15-24-results.md)
- [Current token registry](../data/manifests/token-scope-registry.json)

The comparison manifest records the old and rescreened candidate-pool checksums, per-seed input/output manifests, exact equality of all raw-window checksum maps, registry versions, and scanner checksum. The 94,165 window log files are not included in the output bundle; they are public Ethereum logs that can be re-fetched from the recorded block windows and verified against per-window SHA-256 values. On this machine, the original files remain under ignored `data/raw/`; the rescreen working directories are hardlinked copies and are also ignored.
