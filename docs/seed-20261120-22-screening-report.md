# Seeds 20261120-20261122: component-safe screening continuation

## Seed 20261120 candidate disposition

The seeded public-RPC scanner sampled 500 disjoint windows of 10 blocks each across the post-London, pre-Merge interval, for 5,000 blocks. It excluded 95 prior scan manifests. The raw, source, registry, exclusion-list, strata, and window checks all passed; 14,489 earlier windows were checked and no block-window overlap was found. The run collected 54 canonical Uniswap V2 `Swap` logs and emitted two structural candidate rows:

| Case | Block | Pool | Path | Initial status |
|---|---:|---|---|---|
| `RPC13561420_ee27f3fe` | 13,561,420 | `0x8878df9e1a7c87dcbf6d3999d997f262c05d8c70` | WETH → LRC | Scope pending |
| `RPC13709588_6c5c6a01` | 13,709,588 | `0x8878df9e1a7c87dcbf6d3999d997f262c05d8c70` | WETH → LRC | Scope pending |

The first cross-seed frame grouped both rows with `RPC13537367_798db1e3` and the previously scope-verified and replayed `RPC13588008_c59a833e`, because they share the same pair pool. A second audit grouped the rows with the previously selected components from the seed101/102/109 frame. Thus the two new rows are not independent holdout cases. They were not scope-gated or replayed.

## Corrected historical-component exclusion

The earlier frame builder removed overlap with the frozen 30-case pilot and sampled one member per component in each combined frame, but did not accept previously selected feasibility components as exclusions. Re-running all candidate rows from seeds 101, 102, 109, and 120 with those prior selected components produced 25 mapped candidates, three previously selected components (22 component-member rows), and zero eligible new components. This corrects the misleading re-sampling of a different member from a component already examined.

`prepare_rpc_holdout_frame.py` now accepts repeatable `--prior-selection` inputs. It loads the matching `<selection-stem>-audit.jsonl`, reconstructs every selected component, and excludes any new candidate sharing its block, pool, signer, or role transaction hash. The component reference and input checksums are retained in the audit summary. The new pool-exclusion manifest v7 also excludes the seed109 selected LRC/WETH pool before future block fetches; cross-pool block/signer/transaction checks remain required.

## Seed 20261121 allocation and seed 20261122 retry

Seed 20261121 requested 500 windows of 10 blocks with 96 prior run manifests excluded. The deterministic allocator found insufficient free windows and stopped before making RPC calls. No raw directory, scan manifest, candidate, or sampled block was created. A deterministic availability check established that 250 windows were feasible; seed 20261122 retried at that size.

Seed 20261122 sampled 250 disjoint windows (2,500 blocks), excluded the same 96 prior manifests, and completed all 250 raw windows. It collected 12 Swap logs and emitted zero candidates. The independent audit passed all checks, verified 14,989 prior windows, and found zero cross-scan overlap. No scope gate, bundle acquisition, replay, or counterfactual was needed.

## Reproducibility artifacts

- Seed120 run, candidate pool, strata, raw checkpoint, scanner snapshot, and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed120.json).
- Corrected [prior-component candidate audit](../data/manifests/rpc-holdout-feasibility-seed101-102-109-120-prior-safe-audit.jsonl) and [frame summary](../data/manifests/rpc-holdout-feasibility-seed101-102-109-120-prior-safe.json).
- Seed121 [allocation attempt](../data/manifests/rpc-candidate-scan-attempt-seed121.json).
- Seed122 run, empty candidate pool, strata, raw checkpoint, scanner snapshot, and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed122.json).
- [Updated pool exclusions](../data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json).

## Status and limits

Across successful seeds 111–120 and 122, the random-window scans cover 40,000 blocks and 363 Swap logs with zero block-window overlap. Seed120's two structural rows are excluded from independent samples because they overlap prior selected pool components; seed122 has no candidates. Seed121 contributes no observations.

No new candidate has passed scope or original replay. The registered 385 primary, 291 external, and 169 effective-comparator targets remain unmet. No two independent human reviewers or completed annotations are available, so confirmatory evaluation and Phase 4 remain **NO-GO**. These screening results do not estimate sandwich prevalence, detector precision, victim harm, attacker profit, ownership, or intent.

## Superseded frame notice

The initial seed101/102/109/120 combined selections re-sampled rows from already-selected feasibility components and must not be used as independent cases. Their machine-readable disposition is recorded in [the supersession audit](../data/manifests/rpc-holdout-feasibility-seed101-102-109-120-supersession.json); the prior-selection-aware re-audit found zero new eligible cases.
