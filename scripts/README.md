# Maintainer scripts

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

`screen_public_rpc_candidates.py` is a separate raw-chain scanner that samples
non-overlapping block windows and derives candidates from Uniswap V2 `Swap`
logs. To repeat the supplementary ten-window run against public read-only RPC:

```powershell
uv run python scripts/screen_public_rpc_candidates.py --seed 42 --windows 10 --window-size 1000 --lower-block 14000000 --upper-block-exclusive 15500000
```

The first exploratory attempt's saved logs are under `data/raw/`; its partial
attempt note and one scope-verified case are documented in the candidate-pool
report. Future invocations write a timestamped run manifest.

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

`screen_external_rolling_shard.py` verifies a pinned candidate shard, excludes pilot-linked blocks/accounts/pools/hashes, forms connected components, samples within registry-eligible components with a fixed seed, and applies the parent-state scope gate. It writes separate source-keyed selection and scope manifests. Example for the second pinned Rolling-in-the-Shadows shard:

```powershell
uv run python scripts/screen_external_rolling_shard.py `
  --source data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_2.json `
  --source-sha256 2aa4d02d2a1b6ce9019d4e6d1b0316e9f2e9a2301e6508dc765aaf75b2ca5567 `
  --seed 20261029 `
  --prefix holdout-external-shard2-20261029
```

After a scope pass and matched original replay, run the remove-suspects branch; only then audit nonce dependency. A scope pass or an original replay failure alone never authorizes the counterfactual.

```powershell
uv run python scripts/report_nonce_dependency_case.py `
  --bundle data/raw/<case-bundle> `
  --original artifacts/runs/<matched-original-run> `
  --counterfactual artifacts/runs/<remove-suspects-run> `
  --scope-results data/manifests/<scope-results>.jsonl `
  --case-id <case-id>
```

## Blinded feasibility packets

`prepare_blinded_review_packets.py` creates separate reviewer folders with unrelated blind IDs, primary evidence, an unordered transaction set, and blank protocol-v1 forms. It stores the mapping in a custodian-only key. Send each reviewer folder separately and do not send the key or project replay/nonce outputs before both reviewers lock their initial forms. These current packets are feasibility-only; they are not a powered or source-independent holdout, and the script does not create human labels.

```powershell
uv run python scripts/prepare_blinded_review_packets.py
```

The prepared packet set is [`review-packets-20261029-v1`](../data/research/holdout-2026-10/review-packets-20261029-v1/). Record reviewer IDs, UTC timestamps, and returned-form checksums without overwriting blank templates. The `CUSTODIAN_ONLY_KEY.json` and `packet-checksums.json` contain mapping information and must not be included in reviewer distributions.

## Holdout feasibility audit

`audit_usdc_sourcify_source.py` pins Sourcify's exact-match implementation runtime against the saved parent-state witness and archives the returned source. `reclassify_usdc_scope_candidates.py` applies the frozen ordinary-transfer rule to the USDC candidate rows. `prepare_rpc_holdout_frame.py` fetches role transaction senders, excludes pilot-overlapping block/pool/signer/hash entities, builds connected components, and samples one candidate per component. See [the audit report](../docs/holdout-feasibility-audit-20261029.md) for the current 0-eligible outcome and reproduction commands.
