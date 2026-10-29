# Seed 20261123: single-block independent scan

After the 10-block window allocator could no longer fit a 100-window retry, the scanner switched to randomly sampled one-block windows. This matches the candidate rule, which looks for multiple same-pair swap events inside a single block, while retaining block-level independence.

Seed 20261123 sampled 250 disjoint blocks across the full post-London, pre-Merge interval. It excluded all 97 prior candidate-run manifests, including the seed122 scan, and the audit checked 15,239 prior windows. All checksum, registry, exclusion, raw-count, source-snapshot, and no-overlap checks passed. The scan collected zero Swap logs, emitted zero candidate rows, and made 560 RPC calls. All 250 raw windows reached `RAW_SCAN_COMPLETE`; no scope gate or replay was needed.

Across successful scans 111–120 and 122–123, independent random-window coverage now totals 40,250 blocks and 363 Swap logs, with zero cross-scan overlap. Seed121's failed allocation contributed no observations. Seed120's two candidate rows remain excluded from independent-case counts because they share a previously selected pool component; the corrected prior-selection-aware frame contains zero new eligible cases.

The 385 primary, 291 external, and 169 effective-comparator targets remain unmet. No independent human reviewer labels are available, so Phase 4 remains **NO-GO**. The scan does not estimate sandwich prevalence, detector precision, victim harm, attacker profit, ownership, or intent.

## Reproducibility

- [Run manifest](../data/manifests/rpc-candidate-run-20261029T235707Z_5cefbd71.json)
- [Candidate pool](../data/manifests/rpc-candidate-pool-20261029T235707Z_5cefbd71.jsonl)
- [Window overlap audit](../data/manifests/rpc-candidate-window-overlap-audit-seed123.json)
- [Pool exclusion manifest](../data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json)
- The complete raw block-window sample is stored under `data/raw/20261029T235511Z_public_rpc_v2_5cefbd71/` and is included with this scan's reproducibility artifacts.
