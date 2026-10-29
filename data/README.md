# Research data

| Directory | Purpose | Git policy |
|---|---|---|
| `manifests/` | Small sourced candidate/seed manifests, including R0 | Versioned; no credentials |
| `raw/` | Immutable read-only RPC snapshots with file checksums | Ignored except .gitkeep |
| `derived/` | Rebuildable intermediate data | Ignored except .gitkeep |

The initial R0 manifest contains real transaction hashes checked against the
author's pinned source. Its block/parent/hardfork metadata are unresolved and
`scope_verified` is false. No historical replay or ground-truth sandwich label
is implied by its presence.

Collector snapshots are stored in a new timestamped directory on every attempt.
Even a partial failure preserves obtained files and records issues. Validate a
snapshot with `sandwich-verification check-bundle <directory>`. One historical
balance probe, receipts, or traces do not establish complete archive state.

Keep RPC URLs in the environment variable named by config (default ETH_RPC_URL).
Do not commit endpoint credentials, private keys, .env, or large raw datasets.

R0.discovery.json records explorer-derived victim block/calldata metadata and
source HTML checksum. It is not an executable candidate schema, signed transaction
validation, archive witness or canonical/token scope certification. The original
R0.seed.json remains unchanged. Discovery HTML and RPC attempts are preserved
locally under raw/ with checksum manifests; only the small metadata is versioned.

The pinned pre-Merge candidate pool from Rolling in the Shadows is documented in
[`docs/candidate-pool-2026-10.md`](../docs/candidate-pool-2026-10.md). Its 2,234
deduplicated victim candidates, strata CSV, scope sample, and run manifest live in
`manifests/`; downloaded source bytes, same-pool Swap logs, and parent-root
witnesses stay under ignored `raw/`. A scope status of `NOT_SELECTED_FOR_SCOPE_GATE`
or `SCOPE_UNVERIFIED` is not a scope-qualified research case.


### Token source/runtime review

The strict allowlist, pinned runtime hashes, source URLs, and archived source hashes are in [`manifests/token-scope-registry.json`](manifests/token-scope-registry.json). Newly reviewed Solidity source snapshots are under [`research/token-sources/`](research/token-sources/). Scope gates require a parent-root code proof matching the pinned hash; raw per-case proof witnesses and full-block bundles remain in ignored `data/raw/`.

Corrected scope evidence is in [`rolling-shadows-expanded-run-20261028T055740Z_token_scope.json`](manifests/rolling-shadows-expanded-run-20261028T055740Z_token_scope.json). The [current aggregate](manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json), [30-case snapshot](manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl), and [case CSV](manifests/pilot-replay-summary-20261028T120700493441Z.csv) record 30 matched/offline-reproduced originals, 29 complete offline branches and one protocol-invalid nonce gap. All 30 full-block bundles remain checksum-valid (6,376 transactions). Checkpoints preserve retries and per-run witness hashes, including a resource-only offline retry that resolved one MemoryError. Scoped output postprocessing preserves the original reports and compares 22 ERC-20 and seven native-ETH routed outputs. At that stage, victim-boundary balances had not yet been measured. Earlier snapshots and the [single-case resume manifest](manifests/RIS_54e54944d6ca_f11ebe5e.resume-20261028T095235Z.json) remain available for provenance.


The supplemental [victim-economics aggregate](manifests/pilot-victim-economics-aggregate-20261028T132550546202Z.json), [per-case observations](manifests/pilot-victim-economics-cases-20261028T132550546202Z.jsonl), and [summary CSV](manifests/pilot-victim-economics-summary-20261028T132550546202Z.csv) record state-derived balances at the victim boundary. All 30 original and victim-prefix counterfactual observations reconcile with scoped output logs, signed input amounts, native value/gas, and `amountOutMin`; the full-block counterfactual is protocol-valid in 29/30 cases. These balances come from the same proof-backed EVM replay, not a second independent client. No common-numeraire valuation, attacker ownership/profit, victim-loss conclusion, or final sandwich criterion is established; see the [dated economics report](../docs/pilot-victim-economics-20261028T132550546202Z.md).

The partial [Remeasuring structural reproduction](manifests/remeasuring-structural-aggregate-20261028T140317778696Z.json) pins its pilot input and outputs by SHA-256. Per-case JSONL and CSV are beside the aggregate. It checks structural predicates on pilot-selected triples only; it is not a full detector, profitability, or same-intervention replay baseline. See the [baseline report](../docs/baseline-reproduction-20261028.md) and [research-gap decision](../docs/research-gap-decision-2026-10.md).
