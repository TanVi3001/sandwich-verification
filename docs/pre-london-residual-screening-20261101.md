# Pre-London residual scan and component audit — 2026-11-01

## Result

Six checkpointed, disjoint samples queried 30,000 additional single-block windows in the pre-London interval `[10,000,835, 12,965,000)`. They collected 3,745 reviewed-pair `Swap` logs using 35,401 read-only RPC calls and emitted 688 structural candidate rows in the first two batches. Those 688 rows reduce to **one connected component on the same Uniswap V2 pool**, and that component is linked to the pilot by signer overlap. A second-batch audit also links it to the first batch and earlier archived holdout identities. The whole component was excluded before scope gating.

| Seed | Sampled blocks | Swap logs | RPC calls | Structural rows | Component result | Scope/replay |
|---:|---:|---:|---:|---|---|---|
| `20261127` | 5,000 | 1,758 | 6,143 | 348: 315 background, 33 ambiguous | One component, 348 rows; pilot signer overlap taints the component | Not run |
| `20261128` | 5,000 | 1,744 | 6,009 | 340: 304 background, 34 ambiguous, 2 adjacent | One component, 340 rows; prior pool/signer overlap and pilot signer overlap | Not run |
| `20261129` | 5,000 | 59 | 5,846 | 0 | No candidate component | Not run |
| `20261130` | 5,000 | 47 | 5,871 | 0 | No candidate component | Not run |
| `20261201` | 5,000 | 65 | 5,806 | 0 | No candidate component | Not run |
| `20261202` | 5,000 | 72 | 5,726 | 0 | No candidate component | Not run |
| **Total** | **30,000** | **3,745** | **35,401** | **688 raw rows** | **1 shared, excluded component; 0 eligible** | **0 scope, 0 original replay, 0 counterfactual** |

## Identity and leakage checks

Canonical RPC sender/hash/block/index checks matched all **348/348** rows in seed `20261127` and **340/340** rows in seed `20261128`. Their identity frames contain 596 and 622 unique role transaction hashes, respectively. The 348 seed-`20261127` rows all refer to pair `0x811beed0119b4afce20d2583eb608c6f7af1954f`. Ten of them share a pilot signer. Because components are constructed before overlap taint is propagated, all 348 rows are excluded together. Its direct identity audit found no match against the 66 archived holdout files (317 rows) available before this first batch.

Seed `20261128` generated the same pool component. Its direct audit checked 68 archived holdout files (665 rows, including the newly retained first-batch component audit) and recorded 383 exact identity-match records: 348 pool matches and 35 signer matches, representing one pool and 10 unique signers. One candidate row also shares a pilot signer. The 340 rows therefore form a single component linked to both the earlier candidate batch and archived holdout identities, and are excluded in full. Match records are not unique cases; the report preserves their source row and entity type.

The four later runs used the generated [30-pool exploratory exclusion union](../data/manifests/rpc-prelondon-exploratory-pool-exclusions-20261101.json) and found no candidate rows. This filter intentionally changes the exploratory sampling frame; the four zero-yield scans must not be interpreted as a zero prevalence estimate for the full interval.

## Coverage and artifacts

The completed scanner-window union covers **2,750,000 / 2,964,165** block positions; **214,165** remain in 78,884 intervals. The union combines historic scanner and registry snapshots, so it is coverage accounting rather than a census under one frozen registry. The current machine-readable aggregate is [`rpc-prelondon-residual-candidate-screen-20261101-v2.json`](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v2.json), and its consolidated scanner-window index is available as [gzip JSON](../data/manifests/rpc-prelondon-window-union-20261101-final.json.gz). The aggregate records compressed run manifests and their uncompressed checksums, candidate/strata checksums, signer and component audit checksums, overlap source inventory, exclusion list, and remaining interval count.

The two candidate-producing batches have retained [seed 20261127 pool](../data/manifests/rpc-candidate-pool-20261101T071959Z_2248e970.jsonl), [strata](../data/manifests/rpc-candidate-strata-20261101T071959Z_2248e970.csv), [signer frame](../data/manifests/rpc-candidate-signers-seed20261127.jsonl), [direct-overlap audit](../data/manifests/rpc-candidate-direct-overlap-seed20261127.json), and [component audit](../data/manifests/rpc-holdout-prelondon-seed20261127-final-v2-audit.jsonl); and [seed 20261128 pool](../data/manifests/rpc-candidate-pool-20261101T072917Z_2248e970.jsonl), [strata](../data/manifests/rpc-candidate-strata-20261101T072917Z_2248e970.csv), [signer frame](../data/manifests/rpc-candidate-signers-seed20261128.jsonl), [direct-overlap audit](../data/manifests/rpc-candidate-direct-overlap-seed20261128.json), and [component audit](../data/manifests/rpc-holdout-prelondon-seed20261128-final-v2-audit.jsonl). Scanner run manifests for all six samples are linked from the aggregate.

No row advanced to the canonical scope gate, complete block collection, original replay, or counterfactual. The holdout denominators, comparator count, and human-label count are unchanged. The 385-primary, 291-external, 169-effective-comparator, and two-distinct-reviewer gates remain open; Phase 4 remains **NO-GO**.
