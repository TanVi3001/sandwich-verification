# Pre-London residual extension ? seeds 20261203?20261206

## Scope and method

Four checkpointed scans sampled 10,000 disjoint single-block windows each from the residual pre-London interval `[10,000,835, 12,965,000)`. Each excluded the prior completed-window union and applied the same 30-pool exploratory exclusion list. All ran with `--no-scope`; this follow-up changes the sampling frame and is exploratory, not a probability sample for prevalence or a holdout.

## Results

| Seed | Run ID | Blocks | V2 `Swap` logs | RPC calls | Retries | Structural rows | Scope/replay |
|---:|---|---:|---:|---:|---:|---:|---|
| `20261203` | `20261101T075100Z_public_rpc_v2_2248e970` | 10,000 | 128 | 11,246 | 0 | 0 | Not run |
| `20261204` | `20261101T075616Z_public_rpc_v2_2248e970` | 10,000 | 136 | 11,451 | 1 | 0 | Not run |
| `20261205` | `20261101T080222Z_public_rpc_v2_2248e970` | 10,000 | 119 | 11,446 | 0 | 0 | Not run |
| `20261206` | `20261101T080844Z_public_rpc_v2_2248e970` | 10,000 | 124 | 11,346 | 0 | 0 | Not run |
| **Total** |  | **40,000** | **507** | **45,489** | **1** | **0** | **0 scope, 0 original replay, 0 counterfactual** |

All four scan manifests record 10,000 completed raw windows, zero blocks with three same-pair `Swap` transactions, and `scope_gate_executed=false`. Since no candidate was emitted, there was no row to send through the scope gate or original replay. No counterfactual was run.

## Cumulative coverage and disposition

The ten-run residual-screening aggregate now covers 70,000 distinct sampled block positions since the 2,720,000-block historical union. It collected 4,252 `Swap` logs and 80,890 RPC calls. The first two scans yielded 688 raw rows that remain one connected pool component tainted by pilot and prior-identity overlap; all were excluded before scope. The eight later pool-filtered scans, totaling 60,000 blocks, emitted no rows.

The consolidated scanner-window union covers **2,790,000 / 2,964,165** pre-London positions and leaves **174,165** positions in 84,571 intervals. It combines historical scanner and registry snapshots, so this is coverage accounting, not a census under one frozen registry. The pool-filtered batches are not prevalence estimates.

No case, holdout denominator, scope result, replay, comparator, or human label was added. Targets remain 385 primary, 291 external, and 169 effective comparator cases. Two independent blind reviewers are still required; none have been identified or returned annotations. Phase 4 remains **NO-GO** and no sandwich, intent, ownership, victim-loss, or attacker-profit label is supported by these scans.

## Reproducibility artifacts

- [Cumulative machine-readable screen v3](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v3.json), SHA-256 `ce166ce8ee7da0d32208b43d5d88754c8888efeb83fa6ad80cf7f71a6bea4c49`.
- [Compressed completed-window union](../data/manifests/rpc-prelondon-window-union-20261101-post-40k.json.gz), SHA-256 `0a84e87abf2bed945695f0a74a2982eda38be4835bf6098baf225c31cf3c0233` (uncompressed SHA-256 `d7901a57a263a9a2932db6df2e414c68d3d3d70f3cb8ee9d6fc7a62dcf795063`).
- Run manifests: [seed 20261203](../data/manifests/rpc-candidate-run-20261101T075556Z_2248e970.json.gz), [seed 20261204](../data/manifests/rpc-candidate-run-20261101T080159Z_2248e970.json.gz), [seed 20261205](../data/manifests/rpc-candidate-run-20261101T080807Z_2248e970.json.gz), and [seed 20261206](../data/manifests/rpc-candidate-run-20261101T081512Z_2248e970.json.gz). The aggregate records each compressed/decompressed checksum, empty candidate-pool checksum, strata checksum, raw-data path, and scanner snapshot hash.

The next autonomous search step is another disjoint residual scan using the latest union as its exclusion manifest. Any emitted row must undergo block/signer/pool/transaction component leakage checks before scope; original replay must match before any counterfactual. Independent holdout acquisition and two-reviewer labeling remain separate, unmet research requirements.
