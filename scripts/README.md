# Maintainer scripts

## Audit the ASE 2025 Industrial-Scale MEV source

The following scripts safely index source-labeled transaction groups, screen same-block pair hypotheses, prefilter against local block/window history, and validate a deterministic block sample against canonical RPC transactions and receipts:

```powershell
uv run python scripts/audit_industrial_scale_mev_dataset.py --reuse-index
uv run python scripts/index_industrial_scale_mev_groups.py
uv run python scripts/screen_industrial_scale_mev_groups.py --exclude-local-history
uv run python scripts/verify_industrial_scale_mev_pairs_rpc.py
```

The source archive is not tracked. Obtain it from the pinned [public repository](https://github.com/OntheEvolutionOfMEVData/Industrial-Scale-MEV-Detection-and-Analysis-in-Ethereum), verify the commit and SHA-256 in the [audit report](../docs/industrial-scale-mev-source-audit-2026-11-02.md), then place it in ignored `data/raw/` as described by each script's `--help`. The repository does not declare a data license. Do not redistribute the archive or derived row-level candidates. These steps only create nominations and canonical triad candidates; they do not establish scope or attack labels. The 2026-11-02 frame-wide prefilter found no blocks outside the prior scan windows, so it added zero independent holdout candidates.

## Audit saved pool-event comparisons

`audit_pool_event_comparator_inventory.py` scans saved comparison manifests, selects the highest explicitly versioned result per case, resolves each recorded input digest against local artifacts or Git history, and rechecks each referenced parent proof file. It writes a machine-readable inventory and exits nonzero if any recorded input/proof or matched-original check is unavailable:

```powershell
uv run python scripts/audit_pool_event_comparator_inventory.py `
  --output data/manifests/pool-event-proof-backed-inventory-20261102.json
```

This is an artifact audit; it does not replay blocks or run counterfactuals. Exploratory cases remain excluded from confirmatory analysis. See the [inventory report](../docs/parent-proof-pool-event-inventory-2026-11-02.md).

`build_fixtures.py` constructs the synthetic fixtures using a rational-arithmetic
oracle without importing `sandwich_verification`. It uses exclusive creation;
running it on the checked-in fixture directory intentionally fails rather than
overwriting observations. Use a separate reviewed destination when developing
new fixture versions, and explain any changes to expected evidence.

Routine commands use the installed package:

```powershell
uv sync --frozen
uv run sandwich-verification doctor
uv run sandwich-verification demo
uv run python -m unittest discover -s tests -v
```

There are no scripts that submit transactions, repair counterfactual nonces,
train an AI model, or claim historical EVM replay. The SandWatch first-stage
prefilter run documented in `docs/pilot-protocol.md` was an exploratory one-off;
its complete receipt window and candidate list are not yet packaged as a
reproducible maintainer script or checked-in data artifact.

`import_rolling_shadows_candidates.py` imports the pinned pre-Merge shard,
filters direct canonical Router02 one-hop exact-input victims, verifies the
same-pool Swap-log structure, and runs a deterministic stratified parent-state
scope sample. It downloads the pinned 17 MB JSONL shard only when requested:

```powershell
uv run python scripts/import_rolling_shadows_candidates.py --download-source --seed 42 --scope-per-stratum 10
```

The source URL and SHA-256 are fixed in the script. It writes new timestamped
candidate/strata/scope manifests and preserves raw RPC logs and witnesses; it
never overwrites an earlier run. See `docs/candidate-pool-2026-10.md` for the
filters, stratum definitions, current screening results, and limitations.

## Full-EVM vs pool-event comparison

`plan_gap_comparison_sample.py` reproduces the exact one-sided binomial plan in
[`pool-event-v1`](../docs/pool-only-comparison-protocol-20261029.md). The
default assumptions are a 5% null rate, 10% alternative material-disagreement
rate, alpha 0.05, power 0.80, and a 20% enrollment reserve:

```powershell
uv run python scripts/plan_gap_comparison_sample.py --out data/manifests/pool-event-v1-sample-size-20261029.json
```

`prove_v2_parent_reserves.py` fetches the canonical pair's slot-8 `eth_getProof`
at the pinned parent block and verifies the account/storage proof against the
parent state root using the project's `Witness` verifier. The default public
BlastAPI endpoint succeeded for the feasibility case; configure `ETH_RPC_URL`
to another archive endpoint if the public service limits historical proofs or
is unavailable. It writes the raw proof, replayable witness, and reserve sidecar
under a new `data/raw/` directory.

`compare_pool_event_baseline.py` checks a matched original's pair Swap/Sync
events, then compares the fixed-input pool-only victim quote with the saved
full-EVM remove-suspects output. Confirmatory use requires the proof sidecar
produced above at the exact parent state root. The explicit
`--allow-inferred-parent-reserves` option exists for exploratory feasibility
only; its output sets `confirmatory_eligible=false`. Use
`--exclude-from-confirmatory` when a proof-backed case was already inspected
before the protocol was frozen; that output remains explicitly exploratory.

The single exploratory run is recorded at
[`RPC13540927_329a3d1b.pool-event-v1-exploratory.json`](../data/manifests/RPC13540927_329a3d1b.pool-event-v1-exploratory.json).
Do not count it toward the holdout sample: its initial reserves were inferred
backward from block Sync/Swap logs rather than verified against a parent
storage proof.

After the parent proof was acquired, the same already-inspected case was rerun
with `--parent-reserves` and `--exclude-from-confirmatory`; see the
[proof-backed result](../data/manifests/RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json).
It remains exploratory because this case's outcome was known before protocol
v1 froze, even though the reserve source is now proven.

`screen_public_rpc_candidates.py` is a separate raw-chain scanner that samples
non-overlapping block windows and derives candidates from Uniswap V2 `Swap`
logs. To repeat the supplementary ten-window run against public read-only RPC:

```powershell
uv run python scripts/screen_public_rpc_candidates.py --seed 42 --windows 10 --window-size 1000 --lower-block 14000000 --upper-block-exclusive 15500000
```

The first exploratory attempt's saved logs are under `data/raw/`; its partial
attempt note and one scope-verified case are documented in the candidate-pool
report. Future invocations write a timestamped run manifest.

`collect_gastrace_account_transactions.py` is a separate candidate-lead
collector for the pinned GasTrace v1 account nominations. It pages public
Blockscout address history into compressed, checksummed checkpoints and emits
direct Router02 one-hop exact-input transaction leads in the pre-Merge interval.
These leads are not canonical replay evidence or labels. See the
[source follow-up](../docs/gastrace-candidate-source-followup-20261101.md).

`screen_gastrace_router_leads.py` verifies those hashes, senders, calldata,
block positions, and receipts through the configured read-only Ethereum RPC,
then checks parent-state pair lookup and same-block pair Swap logs. It applies
the current prior-pool exclusion list and emits only nominated outer-leg
structural candidates. It never opens scope or replay gates by itself:

```powershell
uv run python scripts/screen_gastrace_router_leads.py --rpc-batch-size 20
```

The scanner also supports the distinct pre-London interval
`[10,000,835, 12,965,000)`. Its cohort is marked
`pre_london_exploratory` and cannot cross the London boundary. See the
[extension plan](../docs/pre-london-extension-2026-10.md) for the seeded sample
design. For a new arm, pass `--no-scope`, build the block/signer/pool/transaction
leakage frame, then reprocess its raw directory with `--scope-case-ids`; do not
scope cases before component leakage checks.

`build_evm_fixture.py` creates the SYNTHETIC_EVM bundle with signed transactions
and parent-root proofs. Expected gas, status, logs and account observations are
hand-derived, not taken from engine output. It never saves a signing key and
refuses to replace the existing fixture directory. Use `evm-demo` to execute the
versioned fixture without generating new evidence.

## Expanded token scope and replay

1. Review the pinned token policy and Solidity snapshots in [`docs/token-source-review.md`](../docs/token-source-review.md).
2. Reproduce the deterministic 10-per-stratum rescope with `uv run python scripts/rescope_rolling_shadows_candidates.py` (requires public Ethereum JSON-RPC with historical `eth_getProof`).
3. Collect the full block and run original replay for every scope-pass case with `uv run python scripts/replay_rolling_scope_sample.py`. The script writes per-case results incrementally. It creates the remove-suspects scope sidecar and starts a counterfactual only after the original replay matches and the collected parent root matches the scope witness.
4. Public RPC replay is proof-budgeted. A `MISSING_STATE` result remains inconclusive and does not start a counterfactual. Do not treat collector `PARTIAL` as a replay result; it means the source bundle is ready for replay.

Use `--case-ids CASE_ID ...` to resume collection/replay for a selected subset of scope-pass rows, for example cases newly admitted by a corrected scope gate. `swapExactTokensForETH` output is scope-checked through the pair-to-Router WETH transfer and matching WETH `Withdrawal`, because the Router02 sends native ETH to the recipient rather than a WETH `Transfer` directly to that address.

## Resume existing pilot bundles and witnesses

`resume_pilot_batch.py` resumes the unfinished cases from a checksum-recorded aggregate snapshot without collecting the blocks again. It writes one immutable stage checkpoint per completed replay, verifies an offline original reproduction, and only then writes/verifies the scope sidecar and opens remove-suspects replay. An online counterfactual must also reproduce offline before a case is marked `REPLAY_PIPELINE_COMPLETE`.

```powershell
$env:ETH_RPC_URL = 'https://rpc.mevblocker.io'
$env:ETH_RPC_FALLBACK_URLS = 'https://eth-mainnet.public.blastapi.io'
uv run python scripts/resume_pilot_batch.py --workers 2 --max-rpc-calls 5000
# Continue the same plan after interruption or a recoverable RPC failure:
uv run python scripts/resume_pilot_batch.py --resume data/raw/<pilot-resume-checkpoint-directory> --retry-blocked
```

The 5,000 limit is shared across new logical witness requests for original and counterfactual stages of each case, including checkpointed retries; cached/offline requests cost zero. RPC endpoint failover can send additional transport requests. A completed checkpoint is skipped, while `--retry-blocked` can spend only the remaining budget of a blocked case. Protocol-invalid branches are recorded without repairing nonce/funding/order. Two workers use separate RPC clients; `--workers 1` reduces request concurrency. Checkpoints preserve the original plan, input checksums, per-run artifact hashes, and an invocation record. Provider credentials are never written to the plan or progress output.

For an explicitly recorded setup `MemoryError`, `--retry-blocked` also permits one offline resource retry per invocation. A valid exported branch witness is reused; if setup failed before a witness existed and exported JSON null, the retry uses the matched original's closed witness. This fallback has its own checkpoint phase and is checked by the reporter. Use `--workers 1` to isolate that retry. It does not repair transactions or reset the lifetime request budget.

After a batch (or several checkpoint continuations), audit and summarize it with:

```powershell
uv run python scripts/report_pilot_resume.py --batch-manifest data/manifests/<first-batch-run>.json data/manifests/<later-batch-run>.json
```

Supply the batch manifests in chronological order; only one is needed for an uninterrupted batch. The report checks artifact hashes, witness predecessor reuse, stage gates, shared request counts, and retained transaction order. It writes a new aggregate/case snapshot, a CSV, and a Markdown report with per-stratum denominators. Complete branches, protocol-invalid branches, RPC/state failures, and unavailable output comparisons remain distinct. A native-ETH output case can have complete EVM replay while its output is unavailable to the current ERC-20 Transfer recipient extractor.

The supplementary `scoped_output.py` decoder can compare gross routed output from the preserved logs after all replay/scope gates pass. It uses the Router calldata recipient, matches the pair Swap to the exact output Transfer, and for native ETH additionally requires the pinned Router02 runtime plus a matching subsequent WETH Withdrawal. It checks the original amount against scope receipt evidence and agrees with the existing backend wherever that backend already has comparable output. Reverts, incomplete/protocol-invalid branches, ambiguous events, or unreviewed runtime/anchors have no output delta. These are log-derived quantities, not independent wallet balances or economic loss estimates; the original replay reports are preserved.

`derive_scoped_victim_output.py` is the stricter case-manifest entry point for a proof-backed paired output. It verifies the saved bundle, scope record, matched original, counterfactual branch, and pinned Router02 runtime before decoding the victim output. The case manifest must link the immutable input artifacts and exact replay reports. Its output is still a routed-token quantity; consult the separate victim-boundary economics record for balance/gas reconciliation and do not interpret a token delta as net economic loss.


## Victim-boundary balance and economics pass

`replay_victim_economics.py` reuses the pinned 30-case snapshot, validated full-block bundles, matched original reports, remove-suspects reports, and their proof witnesses. It replays each exact signed prefix through the victim and records ERC-20 `balanceOf` and native ETH balances immediately before and after that transaction. It reconciles token input/output deltas with signed input amounts and scoped logs, native balances with value and gas, and output with Router `amountOutMin`. For a changed remove-suspects execution path, it uses the saved counterfactual witness; the original witness alone may not cover that path.

Run the existing completed batch offline or continue it after interruption:

```powershell
uv run python scripts/replay_victim_economics.py --resume data/raw/victim-economics-cf-witness-20261028T1318Z
```

The runner checks each input bundle and report, writes immutable per-case checkpoints, and reports full-block-valid branches separately from successful victim prefixes in a protocol-invalid branch. Balance observations are state-derived from the same proof-backed EVM replay, not a second independent client. Its output provides token-flow and gas accounting but no common-numeraire valuation, ownership-based attacker profit, victim-loss estimate, or sandwich label. See the pinned [pilot report](../docs/pilot-victim-economics-20261028T132550546202Z.md) and [aggregate](../data/manifests/pilot-victim-economics-aggregate-20261028T132550546202Z.json).

## Published baseline and gap review

`reproduce_remeasuring_structure.py` partially reproduces the structural predicates in Algorithm 4 of Remeasuring on the selected triples in the fixed 30-case pilot. It requires each case's scope evidence and checksum-verified matched original replay. It does not scan whole blocks, reproduce profitability, establish ownership, or compare the paper with the remove-suspects intervention.

```powershell
uv run python scripts/reproduce_remeasuring_structure.py
```

Each invocation writes new timestamped manifests under `data/manifests/`. See the [baseline reproduction report](../docs/baseline-reproduction-20261028.md) and [research gap decision](../docs/research-gap-decision-2026-10.md). Phase 2 remains partial; the Phase 3 decision is no-go for a novelty claim or new Phase 4 method until a same-condition baseline failure or meaningful excluded group is demonstrated.


## Independent holdout feasibility frame

`prepare_holdout_frame.py` excludes all external candidate rows connected to the inspected pilot through block, signer, pool, or transaction hash, forms connected components, then draws one candidate per component with a fixed seed. It writes a keyed feasibility selection and input checksums to `data/manifests/`. This is a frame/leakage audit only: it does not run the scope gate, create labels, estimate accuracy, or authorize counterfactual replay.

```powershell
uv run python scripts/prepare_holdout_frame.py --seed 20261029
```

The completed-case target, exact power calculation, annotation protocol, and current source limitations are in [`holdout-design-20261029.md`](../docs/holdout-design-20261029.md). Do not treat the selected feasibility records as a confirmatory holdout unless their scope, replay, independent labels, inclusion probabilities, and nonce-dependency outcomes are completed as preregistered.

## External-shard screening and nonce dependency

`screen_external_rolling_shard.py` verifies a pinned candidate shard, excludes pilot-linked blocks/accounts/pools/hashes, and accepts repeated `--prior-selection` inputs plus a pool-exclusion JSON via `--exclude-pools`. It expands matching `<stem>-audit.jsonl` component files; for earlier Rolling selections lacking those audits, it reconstructs selected external components from pinned shards 1 and 2. It then forms connected components, samples within registry-eligible components with a fixed seed, and applies the parent-state scope gate. The summary records every source hash, overlap count, missing audit, and reconstruction limitation. It writes separate source-keyed selection and scope manifests. Example for the second pinned Rolling-in-the-Shadows shard:

```powershell
uv run python scripts/screen_external_rolling_shard.py `
  --source data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_2.json `
  --source-sha256 2aa4d02d2a1b6ce9019d4e6d1b0316e9f2e9a2301e6508dc765aaf75b2ca5567 `
  --seed 20261029 `
  --prefix holdout-external-shard2-20261029
```

For later shards, pass every prior selection manifest and the frozen pool exclusion list; repeat `--prior-selection` once per file. A completed run with this stricter leakage frame is documented in [`rolling-in-the-shadows-shard3-screening-20261101.md`](../docs/rolling-in-the-shadows-shard3-screening-20261101.md) and its final summary. A selection generated without all earlier components is exploratory and must not be counted as an independent holdout.

After a scope pass and matched original replay, run the remove-suspects branch; only then audit nonce dependency. A scope pass or an original replay failure alone never authorizes the counterfactual.

```powershell
uv run python scripts/report_nonce_dependency_case.py `
  --bundle data/raw/<case-bundle> `
  --original artifacts/runs/<matched-original-run> `
  --counterfactual artifacts/runs/<remove-suspects-run> `
  --scope-results data/manifests/<scope-results>.jsonl `
  --case-id <case-id> --source-arm primary_random_block
```

Use `--source-arm external_candidate` for the external-source arm (the default). Native-ETH output is labeled ETH and checked through canonical Router02 WETH Withdrawal. A single case diagnostic is not a nonce-dependency rate estimate.

For a protocol-invalid branch whose victim succeeded before a later, nonce-audited gap, use `compare_scoped_victim_prefix.py` to decode and checksum the victim-horizon output. `compare_pool_event_baseline.py --victim-prefix-audit <nonce-sidecar>` then permits a paired victim-horizon calculation only when the audit hashes match the exact replay reports and the first invalid transaction is after the victim. The output keeps `full_block_branch_valid=false`; it does not turn the partial branch into a valid full-block replay.

## Blinded feasibility packets

`prepare_blinded_review_packets.py` creates separate reviewer folders with unrelated blind IDs, primary evidence, an unordered transaction set, and blank protocol-v1 forms. It stores the mapping in a custodian-only key. Send each reviewer folder separately and do not send the key or project replay/nonce outputs before both reviewers lock their initial forms. These current packets are feasibility-only; they are not a powered or source-independent holdout, and the script does not create human labels.

```powershell
uv run python scripts/prepare_blinded_review_packets.py
```

The prepared packet set is [`review-packets-20261029-v1`](../data/research/holdout-2026-10/review-packets-20261029-v1/). Record reviewer IDs, UTC timestamps, and returned-form checksums without overwriting blank templates. The `CUSTODIAN_ONLY_KEY.json` and `packet-checksums.json` contain mapping information and must not be included in reviewer distributions.

## Holdout feasibility audit

For a continuation frame, pass each earlier selected feasibility frame with repeatable `--prior-selection data/manifests/<selection>.jsonl`. The command loads the matching `<selection-stem>-audit.jsonl`, reconstructs the selected components, and excludes candidates linked by block, pool, signer, or role transaction hash. This prevents selecting a different row from a previously examined component as a new independent case.

`audit_usdc_sourcify_source.py` pins Sourcify's exact-match implementation runtime against the saved parent-state witness and archives the returned source. `reclassify_usdc_scope_candidates.py` applies the frozen ordinary-transfer rule to the USDC candidate rows. `prepare_rpc_holdout_frame.py` fetches role transaction senders, excludes pilot-overlapping block/pool/signer/hash entities, builds connected components, and samples one candidate per component. The extended seeded scan uses `screen_public_rpc_candidates.py`; `--resume-raw` continues saved windows with checkpointed transient retries, while `--exclude-pools-file` excludes pilot pools before full-block fetch and narrows newly fetched log queries to the reviewed pool registry. For a new sample disjoint from prior scans, repeat `--exclude-scan-manifest data/manifests/<prior-run>.json` for each prior candidate-run manifest; the selected windows and checksums of these exclusion manifests are recorded in the new checkpoint and run manifest. This option is for new scans and cannot be combined with resume or raw reprocessing. Each completed raw window is checksummed in `checkpoint.json`; the completed scanner manifest records the filter and chunk size used per window. The frame command can consume scanner manifests to audit sampled-window overlap. See the [audit report](../docs/holdout-feasibility-audit-20261029.md) and [progress ledger](../docs/progress.md) for replay gates.

`review_standard_tokens_sourcify.py` archives Sourcify source and runtime evidence for LINK, SUSHI, YFI, COMP, CRV, ZRX, and BAT. The source transfer review is recorded in `token-scope-registry.json`; every candidate still needs a parent-state proof before it passes scope.

```powershell
uv run python scripts/review_standard_tokens_sourcify.py
```

The seed-`20261034` frame contains one scope-passed candidate, excluded before replay due to a pilot signer overlap; see the [`v8 frame audit`](../data/manifests/rpc-holdout-frame-20261029-v8-audit.jsonl). [`prove_v2_parent_reserves.py`](prove_v2_parent_reserves.py) validates `eth_getProof` against the exact parent state root and pair code hash, then writes proof and sidecar artifacts without overwriting prior data. It has now succeeded for the feasibility case through the default public BlastAPI endpoint. Other tested endpoints may be demo-only or impose a historical-proof window, so keep the exact-root verifier as the gate. The proof-backed comparator was run with `--exclude-from-confirmatory` because this case's outcome was known before protocol v1 froze.

For `RPC15016908_9241c5a7`, the parent-reserve proof and source/role-blind packet set are also recorded. Its original matched, but the removal victim reverted with `INSUFFICIENT_OUTPUT_AMOUNT`; `pool-event-v1` can reproduce the original pair recurrence and produce an unpaired feasibility quote, while its paired comparator must remain unrun. See the [case audit](../data/manifests/RPC15016908_9241c5a7.feasibility-audit.json) and [pool-event feasibility record](../data/manifests/RPC15016908_9241c5a7.pool-event-v1-feasibility.json).

To make blind packets for a named eligible case, pass its JSON manifest with `--cases-file`; `--only-supplied-cases` keeps the packet set limited to that manifest. This only creates separate blind reviewer folders and forms: it does not create human labels. Keep the custodian key private and send the two folders to different reviewers.


`prove_v2_parent_reserves.py --witness <matched-original>/state-witness.json` reuses a recorded EIP-1186 witness for the pair code and reserve slot when available; the verifier still checks the proof against the supplied parent hash/state root and canonical pair code hash. The generated slot-8 proof can be copied into a tracked manifest location for portable comparator evidence. The pool-event comparator now records repository-relative proof paths when the proof is inside the repository.

## One-case RPC replay after screening

`audit_rpc_holdout_direct_overlap.py` checks exact block, pair, signer, and transaction identities against archived holdout JSONL files and writes a checksummed-input audit. Use it as a supplement to `prepare_rpc_holdout_frame.py`; it does not replace the pilot/component audit. `replay_scoped_rpc_candidate.py` requires a `SCOPE_VERIFIED` record and a checksum-matched witness, collects the complete block, runs original EVM replay, and opens `remove-suspects-v1` only if that original matches. Its default witness budget is 5,000 RPC requests; `--no-counterfactual` stops after the original.

For an already-scanned, no-scope exploratory candidate frame, `audit_rpc_candidate_signers.py` attaches canonical senders to the front/victim/back transaction hashes and checks transaction hash, block hash, block number, and transaction index. Then `audit_rpc_holdout_direct_overlap.py` checks exact identities against archived selections. `select_rpc_components_from_identity_audit.py` validates those checksums, groups all candidate rows on shared block/pool/signer/transaction identities, and propagates pilot or prior-overlap taint to the entire component before choosing one row per remaining component. A discovery scan with no pool prefilter must pass `--allow-unfiltered-scan`; pilot overlap is still checked through the canonical identity frame and archived direct-overlap audit. This route does not bypass `prepare_rpc_holdout_frame.py` for a new or differently scoped holdout; only rows from eligible audited components may be sent to a later scope gate.

`build_exploratory_pool_exclusions.py` creates a separate, checksum-pinned pool union from a frozen exclusion base, prior holdout identity files, and previously observed exploratory candidate pools. It is an efficiency filter for exploratory continuation only; because it changes the sampling frame, its output must not be described as a frozen confirmatory sample. The 2026-11-01 run and its limits are in [`pre-london-residual-screening-20261101.md`](../docs/pre-london-residual-screening-20261101.md).

```powershell
uv run python scripts/audit_rpc_holdout_direct_overlap.py --candidate-frame data/manifests/<selection>.jsonl --exclude-prefix <selection-prefix> --output data/manifests/<selection>-direct-overlap-audit.json
uv run python scripts/replay_scoped_rpc_candidate.py --pool data/manifests/<pool>.jsonl --scope data/manifests/<scope>.jsonl --case-id <case-id> --max-transactions 1000 --max-rpc-calls 5000
```

Do not interpret a successful replay or output difference as an attacker label, economic loss, or intent. Run the separate victim-boundary economics pass and record its independent limitations. Post-hoc cases must be excluded from confirmatory denominators.

## Validate the pre-London residual aggregate

`validate_prelondon_residual_aggregate.py` is a read-only integrity check for
seeds 20261215-20261224. It verifies each summary/preregistration checksum,
per-seed counts, aggregate arithmetic, and byte-exact gzip packaging of the
coverage union:

```powershell
uv run python scripts/validate_prelondon_residual_aggregate.py
```

## Audit the EigenPhi DeFi-Behavior demo archive

`audit_eigenphi_demo_archive.py` inspects the public 07-28 demo zip without extracting it. It verifies transaction-hash/file-name identity, chain IDs, record uniqueness, labels/roles, block range, archive size, and checksum. The source is post-Merge and provider-labeled, so it cannot enter the current pre-London holdout:

```powershell
uv run python scripts/audit_eigenphi_demo_archive.py
```

The source archive is not tracked; download it from the public folder listed in the [audit report](../docs/eigenphi-defi-behavior-demo-audit-2026-11-01.md) before running the command.

## Audit the BreakingPtxs PoW nominations

`audit_breaking_ptxs_pow.py` checks the four pinned local CSV shards, expands the
multi-victim rows, compares identities with a bounded set of recorded manifests,
and validates a deterministic sample against public Ethereum RPC. The README
for this source says the MEV rows come from ZeroMEV, so this is not an
independent-label dataset:

```powershell
uv run python scripts/audit_breaking_ptxs_pow.py
```

If the raw source has already been downloaded to ignored storage, run the
exploratory parent-state scope check on the reviewed-token cases from that
sample:

```powershell
uv run python scripts/scope_breaking_ptxs_sample.py --limit 2
```

Neither script admits rows to the holdout. See the [source audit](../docs/breaking-ptxs-pow-source-audit-2026-11-01.md).

## Draw a non-overlapping ArbiNet positive-hash sample

`audit_arbinet_tensor_dataset.py` can skip hashes recorded in an earlier sample
manifest. Add one `--exclude-sample-manifest` for each previous sample; the
output records each manifest checksum and the excluded hash count. Exclusion is
by transaction hash only. Block, signer, pool, and transaction-component
leakage still needs a separate audit after resolution and full-block screening.

When Blockscout leaves sampled hashes unresolved, `retry_arbinet_lookup_failures.py`
retries only those hashes through a read-only Ethereum RPC and writes a
checksum-linked fallback manifest. Merge successful lookups only after
verifying the source sample digest; then apply the full-block, overlap, and
scope gates as separate stages.

```powershell
uv run python scripts/retry_arbinet_lookup_failures.py data/manifests/<sample>.json --rpc-url https://ethereum.publicnode.com --out data/manifests/<sample>-rpc-fallback.json
uv run python scripts/merge_arbinet_lookup_fallback.py data/manifests/<sample>.json --fallback-manifest data/manifests/<sample>-rpc-fallback.json --out data/manifests/<sample>-complete.json
```

```powershell
uv run python scripts/audit_arbinet_tensor_dataset.py data/raw/external-arbinet-test_dataset.pt --sample-positive 1000 --workers 12 --seed arbinet-paris-probe-v3 --exclude-sample-manifest data/manifests/arbinet-training-positive-sample500-20261102.json --lookup-source rpc --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample1000-v3-20261102.json
```

After full-block screening, remove blocks already present in earlier ArbiNet
screens before enriching leads:

```powershell
uv run python scripts/filter_arbinet_screen_block_overlap.py data/manifests/<new-screen>.json --exclude-block-screen data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --out data/manifests/<new-screen>-block-independent.json
```

For an already pinned historical block/account, `probe_parent_eip1186.py`
fetches an EIP-1186 proof and code at the parent block, checks the header
context, verifies the account/storage proof against the supplied parent state
root, and verifies the code bytes against the proven runtime hash. It writes a
reusable witness under ignored `data/raw/` and a checksum manifest under
`data/manifests/`. Use a new output directory and case ID for every probe:

```powershell
uv run python scripts/probe_parent_eip1186.py --block-number <parent-number> --block-hash <parent-hash> --parent-state-root <parent-root> --address <account> --expected-code-hash <runtime-hash> --slot 8 --header-context pre-merge --case-id <case-id> --out-dir data/raw/<case-id>-proof
```

Successful probes establish only that the selected endpoint supplied that
specific account/slot proof. They do not replace complete replay witness
acquisition or original-replay validation. See the [bounded endpoint audit](../docs/archive-proof-endpoint-audit-2026-11-02.md).

## Audit the versioned GasTrace Figshare artifact

`audit_gastrace_account_dataset.py` checks the pinned Figshare v1 archive
checksum, address lists, SQLite labels, and whether the table contains
transaction-level identifiers. It reads but does not execute the archive's
classification scripts:

```powershell
uv run python scripts/audit_gastrace_account_dataset.py data/raw/gastrace-figshare-v1-GFCC.zip --out data/manifests/gastrace-figshare-v1-audit-20261102.json
```

This artifact is account-level and cannot be used as a transaction-case holdout.

For an exploratory, bounded account-history probe, first collect disjoint
positive-account samples with `collect_gastrace_account_histories.py`. Then
screen the sampled Router02 blocks against the full 464-address positive list:

```powershell
uv run python scripts/collect_gastrace_account_histories.py data/raw/gastrace-figshare-v1-GFCC.zip --sample-size 20 --max-source-transactions 100 --seed gastrace-account-history-probe-v1 --out data/manifests/gastrace-positive-address-history-probe-20261102.json
uv run python scripts/collect_gastrace_account_histories.py data/raw/gastrace-figshare-v1-GFCC.zip --sample-size 30 --max-source-transactions 100 --seed gastrace-account-history-probe-v1 --exclude-history-manifest data/manifests/gastrace-positive-address-history-probe-20261102.json --out data/manifests/gastrace-positive-address-history-probe2-20261102.json
uv run python scripts/screen_gastrace_positive_blocks.py data/raw/gastrace-figshare-v1-GFCC.zip data/manifests/gastrace-positive-address-history-probe-20261102.json data/manifests/gastrace-positive-address-history-probe2-20261102.json --rpc-url https://eth-mainnet.public.blastapi.io --out data/manifests/gastrace-positive-block-screen-20261102.json
uv run python scripts/audit_gastrace_position_lead_receipts.py data/manifests/gastrace-positive-block-screen-20261102.json --rpc-url https://eth-mainnet.public.blastapi.io --out data/manifests/gastrace-position-lead-receipt-audit-20261102.json
```

The receipt audit checks canonical identity/order, success status, the victim's
registered one-hop route, parent factory pair, and same-pair Swap logs. Neither
screen runs the scope gate or replay; do not treat positive account labels as
transaction roles or human ground truth.

## Audit the Geth multi-token detector archive

Download the released Dataverse `go-ethereum-release-1.14.zip` to ignored
`data/raw` storage and run the streaming auditor. It verifies the pinned
checksum and counts detector records/block/hash identities in text logs without
extracting or executing the Geth source or binaries:

```powershell
uv run python scripts/audit_geth_multitoken_dataverse.py data/raw/geth-multitoken-dataverse-v1-go-ethereum-release-1.14.zip --out data/manifests/geth-multitoken-dataverse-audit-20261102.json
```

The source output is post-Merge and compared against EigenPhi in the paper, so
it is not an independent pre-London holdout or ground-truth label set. See the
[source audit](../docs/geth-multitoken-dataverse-source-audit-2026-11-02.md).
