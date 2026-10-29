# Holdout feasibility audit — 2026-10-29

Status: **PARTIAL / NO CONFIRMATORY HOLDOUT CASES YET.** This audit records source, scope, leakage, and provider limits found while executing the frozen holdout design. It does not change the labeling protocol or its sample-size targets.

## Registered target

The frozen plan requires 385 completed, independent primary random-block cases (129/128/128 by stratum) and 291 completed external-candidate cases (97 per stratum). It plans 848 enrollments for a 20% reserve. One unit is a connected block/signer/pool component. Two distinct human reviewers must independently label each reviewed case. The earlier 14-case Rolling-in-the-Shadows feasibility sample shares a candidate source with the pilot and cannot establish source-level independence.

## Random-block scan

The scanner used the frozen project rule against public Ethereum execution-layer Swap logs and did not consult detector labels. The attempted expansion requested 25 disjoint 1,000-block windows, seed `20261030`, over `[13,171,667, 14,000,000)`. The public RPC stopped making progress; the run was stopped after five complete windows had been checkpointed. The exact windows and raw file checksums are in [`20261028T183751Z_public_rpc_v2_fe363d1d/manifest.json`](../data/raw/20261028T183751Z_public_rpc_v2_fe363d1d/manifest.json). Those five windows cover 75,988 Swap logs. The run manifest records the requested count (25) and also lists the five windows actually completed; treat the scan as **5/25 windows**, not a completed 25-window scan.

A second batch completed five disjoint 1,000-block windows, seed `20261031`, over `[14,000,000, 14,500,000)`. It processed 60,100 Swap logs and found one more candidate. Exact windows/checksums are in [`20261028T185606Z_public_rpc_v2_a869051f/manifest.json`](../data/raw/20261028T185606Z_public_rpc_v2_a869051f/manifest.json). A third batch sampled five windows over `[14,500,000, 15,000,000)`, using 100-block `eth_getLogs` requests; it processed 58,141 logs and found zero candidates. Its manifest records the retrieval chunk size and windows: [`rpc-candidate-run-20261028T191110Z_d0b672ff.json`](../data/manifests/rpc-candidate-run-20261028T191110Z_d0b672ff.json). The three later batches total 15,000 blocks; combined with the original ten-window scan, the feasibility effort now covers 25,000 sampled blocks and 372,798 Swap logs, with 19 candidate rows across four scan batches. The combined pilot-exclusion and component audit is [`rpc-holdout-feasibility-combined-v1-20261029.json`](../data/manifests/rpc-holdout-feasibility-combined-v1-20261029.json) and its [selection key](../data/manifests/rpc-holdout-feasibility-combined-v1-20261029.jsonl); the zero-yield batch adds no cases to that frame.

The first expansion produced 13 candidates: 3 `background_same_pool_swap`, 10 `disagreement_revert_ambiguous`, and 0 `adjacent`. The second expansion produced one more ambiguous candidate. All 14 share the WETH/USDC pair and are one component. Pilot leakage audit found no shared pilot block, pool, signer, or role transaction hash in those rows. The original ten-window scan added five rows; its sole scope-pass case shares a pool with the pilot and was excluded, while its four USDC candidates join the same USDC component. After pilot exclusion, the combined RPC frame has 18 remaining rows in one connected component. It contributes at most one independent unit before scope eligibility and zero after scope. The combined selection above is authoritative; per-batch audits [`expanded-v3`](../data/manifests/rpc-holdout-feasibility-expanded-v3-20261029.json), [`14000000`](../data/manifests/rpc-holdout-feasibility-14000000-20261029.json), and [`legacy-v3`](../data/manifests/rpc-holdout-feasibility-legacy-v3-20261029.json) preserve intermediate results.

All 13 original scope runs stopped at the USDC implementation guard. The guard expected a different FiatTokenV2 implementation, so its original status was `SCOPE_UNVERIFIED`; it was not valid to promote the cases by changing a hash alone. The parent-state witness for the USDC proxy at block `13,362,009` records implementation `0xa2327a938febf5fec13bacfb16ae10ecbc4cbdcf`, runtime hash `0x10d68f9bb2ba9f5e9163cadc4a3446be0c6b2ab8b1b65079e79dcd94a6dc329c`.

Sourcify reports an exact runtime match for that implementation, and its returned on-chain runtime bytes equal the bytes in the parent-state witness. The archived source is [`FiatTokenV2_1.sol`](../data/research/token-sources/usdc-implementation-a232/sources/FiatTokenV2_1.sol); the verification and checksums are in its [manifest](../data/research/token-sources/usdc-implementation-a232/manifest.json). In that source, ERC-20 `transfer` and `transferFrom` use `whenNotPaused` and `notBlacklisted` guards (lines 824–868); the implementation exposes privileged pause and blacklist operations (lines 447–463 and 542–569). All 18 eligible-by-leakage USDC candidates are **OUT_OF_SCOPE**, reason `TOKEN_HAS_ADMIN_PAUSE_AND_BLACKLIST_CONTROLS`. Their dispositions are preserved in [`rpc-holdout-scope-disposition-20261029-v2.jsonl`](../data/manifests/rpc-holdout-scope-disposition-20261029-v2.jsonl) and its [summary](../data/manifests/rpc-holdout-scope-disposition-20261029-v2.json). No original replay or counterfactual was opened for them.

The earlier ten-window scan yielded one scope-pass case with a source-reviewed ordinary token, but its pool overlaps the inspected pilot. Its other four cases use the same conditionally pausable/blacklistable USDC implementation. The corrected leakage audit shows the sole scope-pass case excluded by `pilot_pool`; see [`rpc-holdout-feasibility-legacy-v3-20261029.json`](../data/manifests/rpc-holdout-feasibility-legacy-v3-20261029.json). It is not an independent holdout observation.

### Audit correction trail

The first run of `prepare_rpc_holdout_frame.py` expected a victim hash on each pilot case row, but the frozen pilot file stores case IDs and keeps the transaction mapping in the candidate pool. That run reported zero mapped pilot cases. The mapping code was corrected to join by `case_id`, and the outputs with suffix `v3` above were regenerated without overwriting earlier files. The earlier `rpc-holdout-feasibility-20261029.json` and `...legacy-v2...` are superseded diagnostics and must not be used for exclusion counts or sample selection.

## Source independence and labels

The random-block arm is independent of the published detector as a discovery mechanism. The 18 USDC rows do not overlap the pilot by block, pool, signer, or role transaction hash; they are one component and out of scope. The sole other scope-pass row overlaps the pilot by pool. The current eligible independent scope count remains **0**. This is an incomplete feasibility scan, not a powered sample.

The external arm still has only the earlier 14 pilot-excluded components from Rolling in the Shadows. Case-level separation does not remove source-level dependence because that source also supplied pilot cases. No qualifying independent candidate source with accessible, licensed, row-level data and suitable historical execution evidence was established in this audit. Public detector labels remain discovery hypotheses, not human ground truth.

No original replay or counterfactual was run in this new batch because no pilot-independent case passed the frozen scope rule. No new reviewer packets were opened because there is no new in-scope case; the existing two feasibility cases still have blank forms. Independent two-person blinded labels remain unavailable. The holdout has 0 completed labeled cases and 0 completed units toward the registered targets.

## Reproduction and next gate

The scan and frame commands used are recorded in the manifests. Reprocess the saved windows without new log RPC calls with:

```powershell
uv run python scripts/screen_public_rpc_candidates.py `
  --from-raw data/raw/20261028T183751Z_public_rpc_v2_fe363d1d `
  --scan-source-sha256 fe363d1d1c3ea25eb2bbb29b7b05cb0673f3458b682d529d88d3505537c0c3ef --no-scope

uv run python scripts/prepare_rpc_holdout_frame.py `
  --pool data/manifests/rpc-candidate-pool-20261028T173623Z_fe363d1d.jsonl `
  --pool data/manifests/rpc-candidate-pool-20261028T184603Z_fe363d1d.jsonl `
  --pool data/manifests/rpc-candidate-pool-20261028T190433Z_a869051f.jsonl `
  --strata data/manifests/rpc-candidate-strata-20261028T173623Z_fe363d1d.csv `
  --strata data/manifests/rpc-candidate-strata-20261028T184857Z_fe363d1d.csv `
  --strata data/manifests/rpc-candidate-strata-20261028T190433Z_a869051f.csv `
  --scope data/manifests/rpc-candidate-scope-20261028T173623Z_fe363d1d.jsonl `
  --scope data/manifests/rpc-candidate-scope-20261028T184857Z_fe363d1d.jsonl `
  --scope data/manifests/rpc-candidate-scope-20261028T190433Z_a869051f.jsonl `
  --seed 20261031 --output-prefix rpc-holdout-feasibility-combined-v1-20261029
```

Next gate: resume the registered random-block scan in small checkpointed batches, keep the 0-scope outcome visible, and add only source/runtime-reviewed ordinary-transfer paths. Run original replay only after a new case passes scope and pilot component exclusion. The primary sample-size target stays unchanged. Phase 4 remains **NO-GO** until the powered independent sample, evidence coverage, and two-person blinded annotations exist.
