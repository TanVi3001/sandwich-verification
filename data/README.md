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

The 2026-10-29 source/runtime expansion adds LINK, SUSHI, YFI, COMP, CRV, ZRX, and BAT from Sourcify API v2. Their verified source snapshots, compiler metadata, source hashes, current runtime bytes, and Keccak hashes are under `research/token-sources/sourcify-*/`; the registry records each transfer review and each Sourcify runtime transformation. Source review found exact amount movement for ordinary transfers; COMP also updates delegate vote checkpoints. This establishes source/runtime identity for candidate generation, not historical identity: each selected case still needs its parent-state code proof and scope gate. The reproducible collector is [`scripts/review_standard_tokens_sourcify.py`](../scripts/review_standard_tokens_sourcify.py); summaries are [`LINK/SUSHI/YFI`](manifests/token-source-runtime-review-20261029T085955Z.json) and [`COMP/CRV/ZRX/BAT`](manifests/token-source-runtime-review-20261029T090621Z.json).

AAVE and BAL were screened but not added: AAVE's address is an upgradeable proxy without a generalized parent-state implementation check in the current gate, and BAL's Sourcify runtime has immutable transformations not handled by the source/runtime collector. See [`token-source-runtime-exclusions-20261029.json`](manifests/token-source-runtime-exclusions-20261029.json).

Corrected scope evidence is in [`rolling-shadows-expanded-run-20261028T055740Z_token_scope.json`](manifests/rolling-shadows-expanded-run-20261028T055740Z_token_scope.json). The [current aggregate](manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json), [30-case snapshot](manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl), and [case CSV](manifests/pilot-replay-summary-20261028T120700493441Z.csv) record 30 matched/offline-reproduced originals, 29 complete offline branches and one protocol-invalid nonce gap. All 30 full-block bundles remain checksum-valid (6,376 transactions). Checkpoints preserve retries and per-run witness hashes, including a resource-only offline retry that resolved one MemoryError. Scoped output postprocessing preserves the original reports and compares 22 ERC-20 and seven native-ETH routed outputs. At that stage, victim-boundary balances had not yet been measured. Earlier snapshots and the [single-case resume manifest](manifests/RIS_54e54944d6ca_f11ebe5e.resume-20261028T095235Z.json) remain available for provenance.


The supplemental [victim-economics aggregate](manifests/pilot-victim-economics-aggregate-20261028T132550546202Z.json), [per-case observations](manifests/pilot-victim-economics-cases-20261028T132550546202Z.jsonl), and [summary CSV](manifests/pilot-victim-economics-summary-20261028T132550546202Z.csv) record state-derived balances at the victim boundary. All 30 original and victim-prefix counterfactual observations reconcile with scoped output logs, signed input amounts, native value/gas, and `amountOutMin`; the full-block counterfactual is protocol-valid in 29/30 cases. These balances come from the same proof-backed EVM replay, not a second independent client. No common-numeraire valuation, attacker ownership/profit, victim-loss conclusion, or final sandwich criterion is established; see the [dated economics report](../docs/pilot-victim-economics-20261028T132550546202Z.md).

The partial [Remeasuring structural reproduction](manifests/remeasuring-structural-aggregate-20261028T140317778696Z.json) pins its pilot input and outputs by SHA-256. Per-case JSONL and CSV are beside the aggregate. It checks structural predicates on pilot-selected triples only; it is not a full detector, profitability, or same-intervention replay baseline. See the [baseline report](../docs/baseline-reproduction-20261028.md) and [research-gap decision](../docs/research-gap-decision-2026-10.md).

The proof-backed parent-reserve values for the independent RPC feasibility case are summarized in [`manifests/RPC13540927_329a3d1b.parent-reserves.json`](manifests/RPC13540927_329a3d1b.parent-reserves.json). Its raw EIP-1186 proof and replayable witness remain in ignored `raw/`; if absent, rerun `scripts/prove_v2_parent_reserves.py` against a historical-proof RPC and verify the recorded checksum before reproducing the comparator.

The additional seed-20261043 YFI/WETH case is summarized in [`manifests/RPC15016908_9241c5a7.feasibility-audit.json`](manifests/RPC15016908_9241c5a7.feasibility-audit.json). Its small parent-reserve manifest and pool-event feasibility record are versioned; raw EIP-1186 proof, witness, full-block bundle, and replay witnesses remain under ignored `raw/` and `artifacts/`. The victim reverted after suspect removal, so the paired output comparator was not run. Two role-blind packets are ready under `research/holdout-2026-10/review-packets-rpc-seed-20261043-v1/`; this directory has no human annotations.

The seed-20261044 BAT/WETH random-block feasibility case is summarized in [`manifests/RPC14428248_87d9ea70.feasibility-audit.json`](manifests/RPC14428248_87d9ea70.feasibility-audit.json). Its victim succeeded before a later nonce gap invalidated the full block; the audited prefix comparison and proof-backed pool-event result are versioned. Two blank blinded packet copies are ready under `research/holdout-2026-10/review-packets-rpc-seed-20261044-v1/`; no human annotations have been returned.

The seed-20261045 primary random-block extension is summarized in [`manifests/rpc-holdout-seed-20261045-v1-feasibility-audit.json`](manifests/rpc-holdout-seed-20261045-v1-feasibility-audit.json). It selected two cases in separate pilot-independent components. Both original replays matched; one removal branch has only a nonce-invalid victim prefix, while the other completes but reverts at the victim. The parent reserve proof and exploratory pool-event comparator are supported for the first case only. Combined victim economics is in [`manifests/rpc-holdout-seed-20261045-victim-economics.jsonl`](manifests/rpc-holdout-seed-20261045-victim-economics.jsonl). Four blank blind forms are under `research/holdout-2026-10/review-packets-rpc-seed-20261045-v1/`; no human annotations are present.

The 2026-10-29 expanded source review archived 15 additional canonical token source/runtime snapshots; the checksummed batch index is [`token-source-runtime-review-expansion-20261029.json`](manifests/token-source-runtime-review-expansion-20261029.json). Registry version 2026-10-29.5 adds only GNO, GRT, LRC, and RPL after manual transfer-path review; AAVE/AUDIO proxy implementation, BNT, ENJ, MANA, MKR, NMR, OGN, RLC, RSR, and SAND are excluded for unresolved proxy or nonstandard/conditional transfer behavior. See [token source review](../docs/token-source-review.md) and the individual Sourcify snapshot manifests. Historical parent-state proofs remain required for each candidate.
