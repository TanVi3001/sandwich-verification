# Ethereum research freeze — 2026-11-02

**State: FROZEN for handoff.** The Ethereum work remains preserved and resumable. The initial freeze checkpoint below is retained as a historical snapshot; the dated continuation section records the later RPC127 completion. Neither this snapshot nor the exploratory runs certify broader research claims.

## Repository snapshot

- Repository: `E:\BlockChain\sandwich-verification` (`TanVi3001/sandwich-verification`).
- Branch: `main`.
- HEAD: `39346c67e21abd88bc02840196a5f7553a98a646` (`Document Zuest 2021 sandwich study prior art`). `origin/main` resolved to the same commit at inspection.
- At the start of this handoff, the worktree already had four modified tracked files (README.md, docs/decisions.md, docs/progress.md, docs/project-status-2026-11-02.md) and untracked screening/replay artifacts. The two files under docs/research/ were also untracked. They were preserved. No `reset`, `clean`, deletion, push, merge, or release was performed.
- Python environment: Windows, Python 3.13.5, managed by `uv`; project requires Python >=3.12. `py-evm==0.12.1b1` is pinned. `uv.lock` and project dependencies were not changed. The supplied PDF was extracted with `pypdf` in a temporary `uv run --no-project --with pypdf` environment; no package was added to the project.

## Research question and scope

The Ethereum study asks whether a fixed remove-suspects intervention changes a victim swap's observed execution, and whether a pool-event model reproduces the relevant EVM output under the same input and state. The intervention removes the registered suspect transaction hashes while preserving the signed bytes and relative order of all retained transactions. Nonces, balances, calldata, and order are never repaired.

The strict initial scope is Ethereum L1, canonical Uniswap V2 factory/pair, a one-hop exact-input victim swap, and ordinary-transfer tokens. The supported historical engine executes pre-Merge EVM prefixes. This scope does not make a detected pattern a sandwich label. Actor ownership, intent, complete net economics in a common numeraire, and population prevalence remain separate questions.

## Implementation and evidence status

| Area | State on freeze date | Evidence and limit |
|---|---|---|
| Synthetic constant-product model and synthetic EVM demo | Implemented; earlier unit validation recorded as passing | `docs/validation.json` records 64 tests, zero failures, on 2026-10-27. `evm-demo` is a synthetic fixture, not a historical mainnet replay. |
| Ethereum RPC ingestion, receipt bundles, checksums, and run manifests | Implemented | `src/sandwich_verification/ingest/` and saved manifests. Raw block/receipt data are ignored by Git and remain local. |
| Parent-state proof and witness path | Implemented for the supported backend | EIP-1186 account/storage proofs are checked against the selected parent state root; code hashes are checked. The RPC-supplied header/root remain trust anchors; consensus and final end-of-block state-root validation are outside the backend. |
| Original replay | Implemented and exercised on the bounded pilot | The 30-case pilot records matching original replays for 30/30 cases. The backend supports Byzantium through pre-Merge, not post-Merge execution. |
| Remove-suspects EVM counterfactual | Implemented and exercised on the bounded pilot | 29/30 pilot branches were valid through the full block; one was protocol-invalid due to a nonce gap. A reverted victim has no comparable output delta. |
| Victim-boundary token balances and economics | Implemented for the pilot's recorded horizon | The pilot records victim-boundary balances for 30/30. It does not establish full attacker ownership, complete cross-asset net profit/loss, or final sandwich criteria. |
| Pool-event comparator | Implemented as an exploratory comparison protocol | Refreshed inventory: 22 proof-backed paired comparisons, 19 exact matches, 3 nonzero differences, 1 at or above the registered 100 bps threshold, 2 direction disagreements, and 0 `amountOutMin` disagreements. All 22 are excluded from confirmatory inference. There are 9 standalone parent-proof manifests, 3 without a paired victim output. See `data/manifests/pool-event-proof-backed-inventory-20261102-post-rpc127.json`. |
| Related baseline | Completed within the named bounded reproduction | Remeasuring Algorithm 4's structural predicates were reproduced on the 30 pilot triples. It uses a different intervention from full retained-block transaction removal, so it does not establish a same-intervention baseline failure. See `docs/baseline-reproduction-20261028.md`. |
| Research gap and new method | NO-GO | Phase 3 has not established a consequential recurring limitation under the exact scope. Phase 4 has not started. See `docs/project-status-2026-11-02.md`. |
| Independent holdout and human labels | Incomplete | Targets remain 385 primary, 291 external, and 169 effective comparator cases. Two distinct human reviewers have not returned labels. No precision/recall or population nonce-dependency estimate is supported. |

The earlier validation ledger also records historical replay work and a GitHub CI success on commit `3560a7e7aa81aa7b0d588c37c904fea5a38bbe92`; that CI run is older than the freeze commit. No test suite was run for this documentation-only handoff.

## Initial registry .4 rescreen and replay checkpoint

This section records the state at the first freeze handoff, before the authorized RPC127 continuation documented below.

The 2026-11-02 rescreen added 61 structural nominations by reprocessing 94,165 block positions that had already been inspected under registry .3. It therefore created **zero independent holdout cases**. The subsequent feasibility script selected seven rows before the pilot-identity filter; six entered the scope gate and all six passed. All six are explicitly `exploratory_only=true` and `independent_holdout_eligible=false`. One candidate was excluded before scope because its signer overlapped the pilot. The script does not assert full-project prior-signer independence.

Small, untracked files currently in the worktree:

- `scripts/scope_registry4_rescreen_candidates.py`
- `data/manifests/registry4-rescreen-feasibility-20261102.json`
- `data/manifests/registry4-rescreen-feasibility-20261102-pool.jsonl`
- `data/manifests/registry4-rescreen-feasibility-20261102-scope.jsonl`
- `data/manifests/registry4-rescreen-feasibility-20261102-selection.jsonl`
- `data/manifests/RPC10726639_7f52b080.scope.json`
- `data/manifests/rpc-case-replay-20261102T010740Z-RPC10726639_7f52b080.json`
- `data/manifests/rpc-case-replay-run-20261102T010740Z-RPC10726639_7f52b080.json`

The pool, scope, selection, and rescreen manifests record the candidate-selection rules and checksums. The run used public read-only RPC endpoints; no API secret is recorded in this document.

| Case | Checkpoint at freeze | Result |
|---|---|---|
| `RPC10726639_7f52b080` (CHI) | Bundle under `data/raw/20261102T005332909519Z_RPC10726639_7f52b080_f4587740/`; result manifest `data/manifests/rpc-case-replay-20261102T010740Z-RPC10726639_7f52b080.json`. | Scope verified. Original replay matched 231/231 transactions. The subsequent removal branch stopped as `INCONCLUSIVE / PROTOCOL_INVALID` at signed-transaction validation index 125. No paired victim-output comparison exists. This case adds no independent holdout. |
| `RPC12693431_5beb7ac7` (DexKit/KIT) | Bundle `data/raw/20261102T081612121600Z_RPC12693431_5beb7ac7_937875c9/`; original run `artifacts/runs/20261102T081652055538Z_evm_original_2332ebc9/`; result manifest `data/manifests/rpc-case-replay-20261102T083835Z-RPC12693431_5beb7ac7.json`. | Scope verified. Original replay matched 174/174 transactions. After that gate, the remove-suspects branch completed with 172 retained transactions and full-block execution. Victim Transfer output was 1,746,904,030,470,212,685,876 raw KIT units in the original and 1,769,613,095,171,196,191,382 in the branch (delta +22,709,064,700,983; +1.29996%). A parent-state proof-backed pool-event comparison matched the output exactly (0 bps) and agreed on effect direction and amountOutMin status. This is one same-window exploratory result; balances were not independently reconciled for this case, and it is not a loss or sandwich label. |
| `RPC12716937_ebd4b02b` (eXRD) | Bundle `data/raw/20261102T084247607953Z_RPC12716937_ebd4b02b_1d45aa8c/`; partial original run `artifacts/runs/20261102T084258357979Z_evm_original_16d7af3e/`; witness `state-witness.json`. | The original-only replay was already running when the freeze request arrived. The bundle has the full 198-transaction block and 198 prefix receipts, but its collection manifest remains PARTIAL. The replay was stopped after the 910-entry atomic witness checkpoint: SHA-256 `abcaa91d76b660ed57a2c5bc120c295dc3fc1efc47794465066858664f8c383b`, parent hash `0xd4175b01941d0ad625357978e2a578c8c5a807654a8345acfb0515df9fae1ae8`, state root `0x17194dbc43e4b9a3a0311aaba0376e1d1903ae80a98c7bb9de25c4cd9389a417`. The cache contains 799 eth_getProof and 111 eth_getCode responses. No final replay report/manifest was written, so original replay is NOT_COMPLETE; no counterfactual was attempted. Up to 99 in-memory RPC responses after the last 100-call checkpoint may not be present in the saved cache. |
| `RPC12288721_480ee28a` (FORTH), `RPC11673776_3cc5e768` (L2), `RPC11774846_04f4da07` (onG) | In the rescreen pool and scope manifests. | Scope passed; original replay was not started. |

At the beginning of this freeze handoff, one `replay_scoped_rpc_candidate.py` process was active for RPC12716937 with `--no-counterfactual`. The witness implementation writes proof responses atomically every 100 RPC calls. The observed cache grew from 810 to the next 910-entry checkpoint; after Ctrl+C, the saved 910-entry JSON parsed and its SHA-256 was recorded above. The tool returned exit code 1, and the replay worker is now stopped. The raw bundle and checkpoint remain on disk. Because there is no final report, do not count this as an original replay result. No new Ethereum case or counterfactual was launched during the freeze review.

The six passing scope cases all came from the already inspected seeds 15–24 block windows. Their pass status means the current scope gate accepted the recorded evidence; it does not override the sampling leakage exclusion.

## Subsequent authorized RPC127 continuation — 2026-11-02

RPC12716937 resumed from the saved witness at `artifacts/runs/20261102T084258357979Z_evm_original_16d7af3e/state-witness.json`. The continuation verified the bundle/witness anchors and used the cached proof material. The original replay matched **198/198 transactions** and produced a completed report at `artifacts/runs/20261102T090648316040Z_evm_original_415b7078/`; report SHA-256: `ab3fa551d35b49a487472a189439ca45cea7e2f295e8a26ff8eb89ca4986354a`. It made 1,003 new read-only RPC requests under the 5,000-call cap. The final original witness contains 1,906 entries; the machine-readable continuation record is `data/manifests/rpc127-original-resume-20261102T090648316040Z_evm_original_415b7078.json`.

Only after that original match, the remove-suspects branch ran at `artifacts/runs/20261102T091717396187Z_evm_remove_suspects_e125bfc4/`. It removed two suspect transactions, retained the other 196 signed transactions unchanged, and replayed the full block. The victim's logged eXRD output changed from `894202628791130192105` to `1072897652949781094951` raw units (+19.9837%). This is an output delta under the defined intervention, not a loss estimate, sandwich label, or attacker-profit measure.

The parent-state proof for the canonical pair reserves verified against the pinned parent root. The proof-backed `pool-event-v1` comparator matched the full EVM victim output exactly (0 bps) for this case. Offline victim-boundary accounting reconciled the signed input, output-token balance changes, and gas in both branches and confirmed both cleared `amountOutMin`; the observations use the same proof-backed EVM state, not an independent second client. The completion manifest explicitly marks the case both non-independent and non-confirmatory: it came from the same already screened seed15–24 windows.

Current registry .4 replay status is therefore: three of six scope-pass cases have matched original replays (`RPC10726639`, `RPC12693431`, `RPC12716937`); two removal branches completed validly (`RPC12693431`, `RPC12716937`); one removal branch was protocol-invalid (`RPC10726639`); and three scope-pass cases (`RPC12288721`, `RPC11673776`, `RPC11774846`) remain unreplayed. Independent holdouts remain **0**. The refreshed comparator inventory reports 22/22 matched-original linked cases, 157/157 input digests matching, and 0 confirmatory cases.

At the later workspace inspection, the only live Python processes belonged to the separate `E:\RAG\personal-rag` service; no Ethereum replay or Solana experiment was running. No additional Ethereum experiment was started for the Solana handoff.

## Commands and environment evidence

Historical local validation recorded in `docs/validation.json`:

```powershell
uv run python -m unittest discover -s tests -v
```

The recorded result is 64 tests, 0 failures, 0 errors, duration 14.068 seconds, on Python 3.13.5 / Windows, dated 2026-10-27. This was not re-run for the freeze. The synthetic EVM smoke command previously used is:

```powershell
uv sync --frozen
uv run sandwich-verification evm-demo
```

The CLI provides `doctor`, `evm-demo`, and `replay-actual` for controlled future reuse; their presence is not a recommendation to resume Ethereum experiments during this handoff. `docs/environment.json` is an older snapshot and records `archive_rpc_configured=false`; it should not be treated as a live inspection of credentials or RPC health. The recent rescreen manifests record their own public RPC source and call counts. No endpoint URL or credential is needed in a reproducible case manifest.

## Data, dependencies, and safe continuation

- Small case/selection/replay manifests are under `data/manifests/`. Raw bundles and run directories are ignored under `data/raw/` and `artifacts/runs/`; Git branch changes do not preserve ignored files. Keep them in place and keep their checksums with any future local archival copy.
- RPC12716937 now has a completed original report, valid removal report, proof-backed pool comparison, and victim-boundary economics manifest. Its completed evidence is linked in `data/manifests/RPC12716937_ebd4b02b-completion-20261102.json`. The 910-entry initial witness checkpoint remains preserved as historical evidence; the final replay witness is separate.
- Keep the Ethereum line frozen during the Solana scope decision. If it is resumed later, first acquire a genuinely block-disjoint independent source, verify its bundle/proof anchors, and require original replay match before opening remove-suspects. Preserve protocol-invalid branches and do not compute an output delta for a reverted or otherwise incomparable branch. Three registry .4 scope-pass cases remain unreplayed, but replaying them would not create independent holdouts because their windows were already inspected.
- R0 remains out of strict scope because the reviewed token implementation has ERC-777 hooks. R1's UNN source/runtime remains unverified. These are exclusions, not negative findings.
- Do not infer same ownership, intent, sandwich truth, or net victim/attacker economics from a router, a detector flag, a positive output change, or a replay difference alone.

## Git handoff recommendation

Keep `main` as the historical Ethereum line; HEAD is `39346c67e21abd88bc02840196a5f7553a98a646` and `origin/main` was at that commit at inspection. The current worktree has modified tracked documentation and untracked research/manifests/scripts; the freeze report itself is untracked. No branch, commit, push, or merge was created for this handoff. Do not switch branches while these changes are uncommitted. If a separately reviewable Ethereum checkpoint is wanted, first make a local archival commit after reviewing exactly which manifests belong in Git; separately preserve/checksum the ignored raw bundles and `artifacts/runs/`, which a branch or commit does not contain. Do not push or merge during this handoff.

For Solana, this assessment recommends a **separate repository** after the research scope is agreed. The current package is centered on `py-evm`, EIP-1186 proofs, Ethereum transaction/receipt semantics, and Uniswap V2. A Solana ledger reader, instruction/program decoders, leader treatment panel, and SVM replay would have different schemas and execution assumptions. Reuse the provenance, evidence-gate, checkpoint, and report patterns; do not transplant the EVM replay package. If a shared GitHub home is required, use a temporary `research/solana-feasibility` branch and a separate top-level package after approval; keep Solana dependencies and datasets isolated. No branch was created in this handoff.
