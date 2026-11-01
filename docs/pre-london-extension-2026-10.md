# Pre-London exploratory acquisition extension — 2026-10-30

Status: **THREE EXPLORATORY CASES HAVE COMPLETED THE AVAILABLE SCOPE/REPLAY PIPELINE.** This extension covers a historical interval omitted from the project's existing public-RPC scan manifests. It is a separate exploratory source arm; it does not modify the frozen holdout protocol or its denominators.

## Why this interval is eligible

The 101 existing `rpc-candidate-run-*.json` manifests all have `lower_block >= 12,965,000`. Their sampled-window union therefore contains no pre-London blocks. The pre-Merge EVM backend supports Byzantium through the last pre-Merge block, and its fork selection is pinned to the target block. Canonical Uniswap V2 mainnet factory deployment is listed in the [official Uniswap V2 deployments](https://developers.uniswap.org/docs/protocols/v2/deployments). Wang et al. (CHI '22) independently state that their Uniswap V2 analysis begins at block 10,000,835, the deployment block ([paper](https://tik-db.ee.ethz.ch/file/9308558067fe94695d8d96da65a56a25/)).

The eligible interval is `[10,000,835, 12,965,000)`: from the V2 factory deployment through the block immediately before London. The scanner labels this arm `pre_london_exploratory`; it must not mix a sampled window across the London boundary.

## Candidate-source check

The [Trading Strategy DEX trade dataset](https://tradingstrategy.ai/blog/announcing-uniswap-dex-trade-datasets) is a possible lead, not an admitted source. Its trade records are event-derived and cross-reference transactions, but the backtesting download requires an API key and the published artifact is very large. It does not itself provide complete signed blocks, receipts, or parent-state proofs for this replay backend. No data was downloaded. The selected source for this extension remains read-only public Ethereum JSON-RPC, which can provide raw `Swap` logs and later block/replay inputs, subject to endpoint availability.

## Frozen exploratory scan plan

- Universe: every block number in `[10,000,835, 12,965,000)`.
- Sample: 20,000 distinct block numbers drawn uniformly without replacement by the scanner's seeded single-block sampler.
- Seed: `20261030`.
- Candidate rule: current pinned scanner snapshot; source-reviewed token/pair registry; exclude the v7 pilot-pool list before fetching block data.
- Prior-scan leakage: pass all existing scanner manifests. Their windows lie at/after London, so they exclude zero blocks in this interval; the manifest should record this.
- Scope: first create the raw candidate frame with scope disabled. Run `prepare_rpc_holdout_frame.py` next to exclude overlap by pilot block, signer, pool, and role transaction; only then scope-gate selected non-overlapping components.
- Replay: collect full block and run original replay only for scope-passed, leakage-cleared cases. Counterfactual is permitted only after that case's original replay matches.
- Interpretation: exploratory only. Do not add records to the 385 primary, 291 external, or 169 effective-comparator targets; do not use any scanner hypothesis as a human label or sandwich verdict.

## Reproduction commands

```powershell
$scanArgs = @(
  '--seed', '20261030', '--windows', '20000', '--window-size', '1',
  '--lower-block', '10000835', '--upper-block-exclusive', '12965000',
  '--exclude-pools-file', 'data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json',
  '--no-scope'
)
Get-ChildItem data/manifests/rpc-candidate-run-*.json | ForEach-Object {
  $scanArgs += @('--exclude-scan-manifest', $_.FullName)
}
uv run python scripts/screen_public_rpc_candidates.py @scanArgs
```

Then run the leakage frame on the generated pool/strata/scan manifest. Use the generated selection JSONL as `--scope-case-ids` when reprocessing the same raw directory with `--from-raw`; do not run scope before the frame audit.

## Disjoint follow-up acquisition plan — seed 20261031

Because the first sample yielded no candidate, a second exploratory batch is specified as a separate source arm before collection: 1,000 non-overlapping windows of 100 blocks (100,000 sampled blocks total), seed `20261031`, from the same pre-London universe. Pass every prior scan manifest, including seed 20261030, so selected windows avoid the prior 20,000 sampled blocks. Keep the same reviewed token registry and v7 pilot-pool exclusion. Do not count this post-hoc extension toward confirmatory holdout or pool-event targets. Scope remains disabled until block/signer/pool/transaction component deduplication completes.

```powershell
$scanArgs = @(
  '--seed', '20261031', '--windows', '1000', '--window-size', '100',
  '--lower-block', '10000835', '--upper-block-exclusive', '12965000',
  '--log-chunk-size', '100', '--rpc-batch-size', '100',
  '--exclude-pools-file', 'data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261030-v7.json',
  '--no-scope'
)
Get-ChildItem data/manifests/rpc-candidate-run-*.json | ForEach-Object {
  $scanArgs += @('--exclude-scan-manifest', $_.FullName)
}
uv run python scripts/screen_public_rpc_candidates.py @scanArgs
```

## Result — 2026-10-30

The seeded collection completed 20,000 unique one-block windows and 327 registry-filtered `Swap` logs. It emitted **zero structural candidates**. After 5,280 windows, the run was checkpointed and resumed with RPC batch size 100; the run manifest records the batch-size history `[20, 100]`. The completed invocation recorded 16,522 RPC calls across the public BlastAPI and MEV Blocker endpoints; this field does not include the earlier pre-resume invocation. Scope was disabled. The empty candidate/strata artifacts were saved, and no case advanced to the leakage frame, scope gate, or replay.

The independent audit passed all checks: raw file hashes/counts, raw manifest consistency, 20,000-window count, within-sample disjointness, all 101 prior-manifest checksums, no cross-scan overlap, scanner snapshot, token registry, pool-exclusion manifest, and empty candidate/strata artifacts. None of the 101 prior windows intersected this pre-London interval (`prior_windows_checked=0`). The run manifest and audit are committed as gzip files to keep the repository compact; their compressed SHA-256 hashes are recorded below. See the [compressed run manifest](../data/manifests/rpc-candidate-run-20261030T021941Z_5fcf5c8e.json.gz) and [compressed window audit](../data/manifests/rpc-candidate-window-overlap-audit-prelondon-seed20261030.json.gz).

| Compressed artifact | SHA-256 |
|---|---|
| Run manifest | `70b3e4fd2fae7674507d7dc432213cfad9ca7fac8350190b5d324086a1f4502b` |
| Window audit | `cfc4ae00e75836135f56f2008e7aa44004c68a2bad5ef3283e3352e8ac46b307` |

The complete raw checkpoint, 20,000 per-block log files, raw manifest, run manifest, and audit are also packaged in a 2.76 MB compressed [reproduction bundle](../data/manifests/rpc-candidate-prelondon-seed20261030-bundle.tar.gz) (SHA-256 `d259492a12b565e9befcf7a28690fb4f1808ce4b5bf51a699a432d1a7315648f`). Extract it from the repository root with `tar -xzf data/manifests/rpc-candidate-prelondon-seed20261030-bundle.tar.gz -C .` to restore the ignored raw files and uncompressed indexes. This is one exploratory 20,000-block sample from a 2,964,165-block interval. The zero-candidate finding applies only to the sampled blocks, reviewed token/pair registry, and frozen scanner rule. It is not an estimate of attack prevalence, detector recall, or precision. It adds no case to any holdout target and supplies no labels. Scope failure, missing historical state, replay mismatch, nonce dependency, and human label absence remain separate pipeline outcomes.

## Seed 20261031 result and complete case pipeline — 2026-11-01

The disjoint follow-up sampled 1,000 x 100-block windows (100,000 blocks) and excluded all 102 prior candidate-run manifests. It produced one `adjacent` candidate. The frame audit found one eligible component of size one, no pilot overlap, and no overlap with the 29 cases in the 14 supplied prior audited selections. A supplemental direct scan checked 57 archived holdout JSONL files (308 rows) and found no exact block/pool/signer/transaction overlap. See the [scope-qualified case report](pre-london-case-20261101.md), [frame audit](../data/manifests/rpc-holdout-prelondon-seed20261031-scoped-audit.jsonl), and [direct-overlap audit](../data/manifests/rpc-holdout-prelondon-seed20261031-direct-overlap-audit.json).

`RPC12584666_bbe41768` passed the canonical Uniswap V2 / one-hop exact-input / ordinary-transfer scope gate. Its complete 491-transaction Berlin block replay matched all 491 original receipts. Only after that match, the removal branch deleted the two registered hashes, preserved the victim and all other signed transactions, and completed the full block. The victim output difference was `+255,317` raw WBTC (`+0.00255317 WBTC`). A separate proof-backed victim-boundary replay reconciled DAI input, WBTC output, and gas on both branches. A verified parent slot-8 proof let `pool-event-v1` reproduce the EVM output exactly; that comparison is explicitly exploratory and excluded from confirmation.

These results do not establish actor linkage, intent, attacker profit, victim loss, or a sandwich label. The case is post-hoc and adds nothing to the registered holdout/comparator targets. The 385-primary, 291-external, and 169-effective-comparator targets and two-independent-reviewer label gate remain unmet. Phase 3 and Phase 4 remain **NO-GO**. The source scan, complete block/replay evidence, proof, and economics checkpoint are bundled at [rpc-case-prelondon-seed20261031-RPC12584666-bundle.tar.gz](../data/manifests/rpc-case-prelondon-seed20261031-RPC12584666-bundle.tar.gz).

## Independent scan continuation — seeds 20261103–20261105

Three additional seeded scans used the same pre-London universe, token registry, and v8 pool exclusions. Seed `20261103` sampled 1,000 disjoint 100-block windows (100,000 blocks); seed `20261104` sampled 2,500 (250,000 blocks); seed `20261105` sampled 5,000 (500,000 blocks). All runs used the public read-only RPC path and had scope disabled during acquisition.

Together they covered **850,000 sampled blocks**, collected **9,983 Swap logs**, and made **13,963 RPC calls**. Each produced zero structural candidates, so no new component, scope result, original replay, or counterfactual was generated. Independent audits passed all checks for all three runs. Their audits checked 22,000, 23,000, and 25,500 prior windows respectively and found zero cross-scan overlap. The cumulative sampled union for the pre-London interval is 970,000 of 2,964,165 blocks, leaving 1,994,165 blocks unsampled under this window frame. This post-hoc coverage does not estimate prevalence and does not change the holdout denominators.

The run manifests, raw logs, audits, scanner snapshots, and pool exclusions are preserved in the [seed 20261103–20261105 evidence bundle](../data/manifests/rpc-candidate-prelondon-seeds20261103-05-bundle.tar.gz), SHA-256 `8a85da5a58bc384d13b000aa7598d09ffa63c01a97ea6bd67040944005339300`. Its 8,525 members passed a byte-for-byte verification against the local source files; the three raw directories contain 1,000, 2,500, and 5,000 block-log files. Individual compressed manifests and audits are stored beside it. The exact run identifiers are `20261101T035903Z_5fcf5c8e`, `20261101T040127Z_5fcf5c8e`, and `20261101T040913Z_5fcf5c8e`.

## Independent scan continuation — seed 20261106

Seed `20261106` sampled 5,000 more disjoint 100-block windows (500,000 blocks), collected 5,808 Swap logs, and used 7,903 RPC calls. It produced zero structural candidates. The independent audit passed all checks, verified 30,500 prior windows, and found zero cross-scan overlap. Scope remained disabled; there was no case to scope-gate or replay.

The pre-London sample union then covered **1,470,000 of 2,964,165 blocks**, with 1,494,165 unsampled. This was search coverage under the current registry and structural rule, not a prevalence estimate. The [seed 20261106 evidence bundle](../data/manifests/rpc-candidate-prelondon-seed20261106-bundle.tar.gz) has 5,011 members and SHA-256 `e6b7e1307e1663e2e659438f8f0ea4e01723dac9e27bc73e5d797f8ab812c4fb`.

## Independent scan and two replayed cases - seeds 20261107-20261108

Seeds `20261107` and `20261108` each sampled 5,000 disjoint 50-block windows (250,000 blocks). Seed 20261107 collected 2,933 `Swap` logs and one `background_same_pool_swap` candidate; its window audit passed against 35,500 prior windows. The frame selected one component; the direct overlap check found no exact block/pool/signer/transaction identity in 62 other archived holdout JSONL files (313 rows). Its scope gate passed.

`RPC11594733_208ad30e` matched the complete original replay (214/214) before its valid full-block remove-suspects branch ran. Victim-boundary balances and gas reconciled. Parent slot-8 proof verified the pool reserves. The scoped victim output increased by 6.7032% raw units in the removal branch. The proof-backed pool-event model estimated a 3,419.62 bps different effect; both methods agreed on effect direction and `amountOutMin` outcome. The difference is exploratory evidence about the narrow fixed-input model, not a conclusion about harm or attack attribution. See the [case report](pre-london-case-20261107.md).

Seed 20261108 collected 2,919 `Swap` logs and one `disagreement_revert_ambiguous` candidate. The window audit passed against 45,500 prior windows. One component remained after the frame and prior-selection filters; a direct overlap check over 64 other holdout JSONL files (315 rows) found zero exact identity overlap. Scope passed for canonical V2 and a one-hop exact-input UNI/LINK victim.

`RPC11111425_265f9924` matched the complete original block (385/385) before a valid full-block removal branch ran. Victim-boundary balances and gas reconciled. The victim output increased by 1.9818% raw LINK units; the proof-backed pool-event model matched the EVM output and effect exactly (0 bps). This post-hoc match does not establish model equivalence. See the [case report](pre-london-case-20261108.md).

The cumulative pre-London sample now covers **1,970,000 of 2,964,165 block positions** (994,165 unsampled). The updated [12-case descriptive aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json) contains 10 exact matches, 2 nonzero differences, one above the 100 bps threshold, one direction disagreement, no `amountOutMin` status disagreements, and zero confirmatory effective cases. Both new cases are post-hoc and explicitly excluded from confirmation. The 385-primary, 291-external, and 169-effective-comparator goals and the two-reviewer blind-label requirement remain unmet. The full [seed 20261107-08 evidence bundle](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle.tar.gz) has 10,907 members and SHA-256 `57b935d32791231591bb4fffb4181d935e91a8ba3bfb0972fe8a151f7009eb6d`; see its [index](../data/manifests/rpc-case-prelondon-seeds20261107-08-evidence-bundle-index.json) and [final automated audit](../data/manifests/rpc-prelondon-seeds20261107-08-final-audit.json). See the [current status](project-status-2026-11-01.md).

## Independent scan continuation - seeds 20261109-20261113

Five additional seeded scans sampled 450,000 disjoint pre-London block positions, collected 5,318 `Swap` logs, and used 22,909 public read-only RPC calls. Each scan emitted zero candidates. All five window audits verified raw checksums and counts, prior manifest checksums, and zero cross-scan overlap. Seeds 20261109-20261111 used 50-block windows; seeds 20261112-20261113 used 25-block windows after only 17 non-overlapping 50-block windows remained. Scope was disabled and no case advanced to replay.

The cumulative sample union now covers **2,420,000/2,964,165 blocks**, leaving 544,165 unscanned. These post-hoc scans do not change holdout denominators or support prevalence/precision claims. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet, as does the two-reviewer blind-label gate. See the [seed 20261109-20261113 report](pre-london-case-20261109-13-screening-report.md) and [evidence bundle](../data/manifests/rpc-candidate-prelondon-seeds20261109-13-evidence-bundle.tar.gz), SHA-256 `1af6c0f5f7538519980c6c868892528cd95b0bd2eceeb6a5ec6cb6ce6e5ce035`.
