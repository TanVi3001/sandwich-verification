# sandwich-verification

Current evidence and remaining research gates are summarized in the [2026-11-02 project status](docs/project-status-2026-11-02.md), with the chronological research log in [docs/progress.md](docs/progress.md).

**Archive handoff (2026-11-05):** Two additional same-window exploratory cases completed original replay before their removal branches were run: `RPC12288721_480ee28a` (223/223 original transactions) and `RPC11673776_3cc5e768` (169/169). The refreshed inventory verifies 24 proof-backed exploratory comparisons and 171/171 input digests: 20 exact, 4 nonzero, 1 at or above 100 bps, 2 effect-direction disagreements, and no `amountOutMin` disagreements. There are still zero independent holdouts, confirmatory cases, or human labels. This GitHub archive includes tracked code, manifests, and research notes; about 25.36 GB in ignored `data/raw/` and `artifacts/runs/` is local replay/source material and is not included in Git. See the [2026-11-05 archive handoff](docs/archive-handoff-2026-11-05.md).

**Research handoff (2026-11-02; historical snapshot):** Ethereum was frozen with six exploratory scope passes from already screened windows and zero independent holdouts. Three cases completed original replay; two also completed valid remove-suspects branches. RPC12716937 later completed its replay and removal branch. This earlier snapshot reported 22 exploratory paired cases. The current archive status is in the [2026-11-05 handoff](docs/archive-handoff-2026-11-05.md). The Solana proposal was checked against recent research, public data artifacts, and official protocol sources; no Solana implementation or bulk acquisition had started at that checkpoint. See the [Ethereum freeze](docs/research/ethereum-freeze.md) and [Solana proposal assessment](docs/research/solana-proposal-assessment-2026-11-02.md).

**Latest continuation (2026-11-02):** ArbiNet v5–v8 add 4,000 sampled hashes. Each resolved 1,000/1,000; after block, receipt, pool, and token checks, zero new cases passed scope. All one-hop same-pair leads in v5, v6, and v8 belong to the previously excluded WETH/STATE component; v7 also had one two-hop lead outside scope. Separately, the no-key Alchemy public endpoint returned two EIP-1186 proofs that verified against their pinned parent roots, and both saved witnesses re-verified offline. This proves those specific historical account/slot requests work; it adds no eligible replay case and does not make ArbiNet's detector labels human ground truth. See the [v5 report](docs/arbinet-paris-sample-v5-screening-report-2026-11-02.md), [v6 report](docs/arbinet-paris-sample-v6-screening-report-2026-11-02.md), [v7 report](docs/arbinet-paris-sample-v7-screening-report-2026-11-02.md), [v8 report](docs/arbinet-paris-sample-v8-screening-report-2026-11-02.md), and [updated proof endpoint audit](docs/archive-proof-endpoint-audit-2026-11-02.md).

**Additional pre-Merge source lead (2026-11-02):** Goldphish documents a distinct arbitrage-analysis pipeline over blocks 9,569,113–15,111,876, but its pinned GitHub repository contains code rather than a case-level sandwich export and requires large archive-node/database resources to reproduce. No rows were acquired. See the [source feasibility audit](docs/goldphish-premerge-source-audit-2026-11-02.md) and [manifest](data/manifests/goldphish-premerge-source-audit-20261102.json).

**ASE 2025 external-source audit (2026-11-02):** a reproducibly pinned detector dataset yielded 11 canonical triad candidates in a 36-block screen, but all 1,455,181 eligible source pairs fell inside previously scanned blocks/windows. It adds zero independent holdout cases; no candidate passed scope, and no original replay or counterfactual ran. Raw source data remain local because the repository does not state a data license. See the [audit report](docs/industrial-scale-mev-source-audit-2026-11-02.md) and [checksummed manifest](data/manifests/industrial-scale-mev-source-audit-20261102.json).

**Independent-source access review (2026-11-02):** an additional commercial Hugging Face dataset was excluded because its public page requires contact-info agreement or purchase, does not disclose the target block range/schema, and the seller describes LLM-generated labels. No data was acquired. See the [source review](docs/candidate-source-review-hf-ethereum-mev-labels-2026-11-02.md).

**libMEV candidate-source audit (2026-11-02):** a newly surfaced Ethereum MEV dataset reports 2,216,621 transaction rows, including 890,967 classified as sandwiches, for September 2024–August 2025. It is post-Merge, the reviewed sources do not provide a pinned bulk row export or victim-role hashes, and provider classifications are not independent labels. It adds zero cases to the pre-Merge study. See the [audit](docs/libmev-candidate-source-audit-2026-11-02.md) and [manifest](data/manifests/libmev-source-audit-20261102.json).

**BCCC-DeFiFraudTrans source audit (2026-11-02):** the dataset page reports 1,026,867 Ethereum transaction samples from 2017–2024, but the download requires a request and its public label is broad fraud/legitimate, not sandwich roles. No request was submitted; public metadata cannot isolate pre-Merge rows. It adds zero cases or labels. See the [audit](docs/bccc-defifraudtrans-source-audit-2026-11-02.md) and [manifest](data/manifests/bccc-defifraudtrans-source-audit-20261102.json).

**Additional public-source screen (2026-11-02):** the first-10M-block Ethereum transaction archive ends before Uniswap V2's factory deployment; other surfaced datasets are synthetic/post-Merge or for BSC/Solana. None is eligible for the frozen Ethereum V2 cohort. See the [screen addendum](docs/candidate-source-screen-addendum-2026-11-02.md) and [manifest](data/manifests/candidate-source-screen-addendum-20261102.json).

**Eden/AmericanCrypto lead screen (2026-11-02):** the Eden-linked public gist contains only one 3-transaction example, and its block was already in the fully scanned pre-London window union; the linked dashboard did not expose a pinned full export. AmericanCrypto's event API requires a paid API key, and its public demo is post-Merge. This adds zero independent cases or labels. See the [audit](docs/eden-americancrypto-source-screen-2026-11-02.md) and [manifest](data/manifests/eden-americancrypto-source-screen-20261102.json).

**Additional public data leads (2026-11-02):** FairOnChain's advertised V2 CSV links returned 404; a pinned GitHub source contains 100-block pool-balance snapshots rather than swap transactions; SandWatch's reported 2024 operational sample is post-Merge, while its benchmark hash-level frame was not verified. No candidates were added. See the [source report](docs/candidate-source-screen-followup-2026-11-02.md) and [manifest](data/manifests/candidate-source-screen-followup-20261102.json).

**Prior-work correction (2026-11-02):** added Züst's 2021 ETH Zürich study, which reports 480,276 same-block sandwich pairs across a year overlapping this project's pre-London history. Its thesis does not link a pinned row-level case export in the bounded audit, so it adds no replay candidates; it does rule out broad claims that large-scale sandwich detection/economics is new. See the [source audit](docs/zust-2021-sandwich-study-audit-2026-11-02.md) and [manifest](data/manifests/zust-2021-sandwich-study-audit-20261102.json).

**GasTrace artifact audit (2026-11-02):** pinned Figshare v1 and verified the 1,834 account rows and source label lists. A bounded sample of 50 account histories yielded seven position-only leads in one block; receipt and pair-log checks rejected all seven combinations at the prefilter. The artifact lacks transaction-level labels and remains ineligible as a case-level holdout. See the [audit report](docs/gastrace-account-source-audit-2026-11-02.md), [source manifest](data/manifests/gastrace-figshare-v1-audit-20261102.json), [block-screen manifest](data/manifests/gastrace-positive-block-screen-20261102.json), and [receipt audit](data/manifests/gastrace-position-lead-receipt-audit-20261102.json).

**Geth multi-token detector archive (2026-11-02):** the newly rechecked Dataverse release contains 67,091 detector records in 21 logs (63,579 distinct exact event keys), all in post-Merge blocks. Because the paper compares its outputs against EigenPhi and the current replay backend is pre-London, this is not an independent holdout source. See the [source audit](docs/geth-multitoken-dataverse-source-audit-2026-11-02.md) and [manifest](data/manifests/geth-multitoken-dataverse-audit-20261102.json).

**Pool-event comparator inventory (2026-11-05):** the latest audit verifies 24 comparisons and all 171 input digests: 20 exact matches, 4 nonzero differences, 1 at or above 100 bps, 2 direction disagreements, and 0 `amountOutMin` disagreements. All remain exploratory; zero are confirmatory. See the [earlier inventory report](docs/parent-proof-pool-event-inventory-2026-11-02.md) and [latest machine-readable inventory](data/manifests/pool-event-proof-backed-inventory-20261105.json).

**BreakingPtxs PoW source audit (2026-11-01):** 120,665 unique pre-Merge nominations were extracted from a pinned source whose README attributes the MEV data to ZeroMEV. A 240-block RPC sample contained 16 Router02 one-hop exact-input victims, but neither reviewed-token candidate passed scope. This adds no independent holdout, original replay, counterfactual, or human label. See the [audit report](docs/breaking-ptxs-pow-source-audit-2026-11-01.md) and [machine manifest](data/manifests/breaking-ptxs-pow-audit-20261101.json).

The two latest A Flashbot feasibility cases, their proof-backed pool-event comparisons, exclusions, and open project gates are consolidated in the [feasibility summary](docs/aflashbot-feasibility-summary-2026-11-01.md) and [machine-readable summary](data/manifests/aflashbot-feasibility-summary-20261101.json). Both remain exploratory; neither adds a holdout or human label.

The [EigenPhi DeFi-Behavior demo audit](docs/eigenphi-defi-behavior-demo-audit-2026-11-01.md) records a newly acquired external sample; it is post-Merge and provider-labeled, so it is excluded from the current holdout. Earlier source reviews are [here](docs/independent-candidate-source-review-continuation-2026-11-01.md) and [here](docs/candidate-source-review-additional-leads-2026-11-01.md).

**Current status (2026-11-02):** the exploratory pre-London residual union records 2,964,165/2,964,165 positions across mixed scanner/registry snapshots. The final seeds15–24 batch used registry .3 (29 tokens); current registry .4 has 38 tokens, so this is not a same-version census under the current registry. That batch screened 94,165 positions, nominated 11,552 rows, found 14 identity mismatches and 45/45 previously tainted components, and selected zero for scope. It adds no replay or counterfactual. Primary/external targets (385/291), comparator target (169 effective cases), and two-reviewer labeling remain unmet; Phase 3 novelty and Phase 4 method work remain **NO-GO**. See the [current status report](docs/project-status-2026-11-02.md), [residual results](docs/prelondon-residual-discovery-seeds15-24-results.md), [aggregate manifest](data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json), and [coverage union](data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz).

**Registry .4 rescreen (2026-11-02):** reprocessing the same 94,165 saved block positions added 61 nominations (11,613 total vs 11,552 under registry .3); all old candidate IDs remained. The new rows involve seven newly registered tokens, but all are from previously inspected windows, so they add zero independent cases and were excluded before scope. No replay was run. See the [rescreen report](docs/token-registry-rescreen-seeds15-24-2026-11-02.md) and [checksummed comparison manifest](data/manifests/token-registry-rescreen-seeds15-24-20261102.json).

**Frontrunner-Jones source audit (2026-11-01):** an independent published nomination artifact was downloaded and pinned, then filtered through the frozen Router02/token rules and existing block/pool/component exclusions. It yielded zero independent holdout candidates: all 81 deduplicated rows outside prior scan windows overlap previously excluded pools and form one connected component. No scope gate or replay ran. See the [audit report](docs/frontrunner-jones-source-audit-20261101.md), [checksummed aggregate](data/manifests/frontrunner-jones-source-audit-20261101.json), and [audit script](scripts/audit_frontrunner_jones_source.py).

**A Flash(bot) in the Pan source audit (2026-11-01):** streamed the public 797 MiB artifact and screened 10,304 registry-eligible candidates. The 402 unique nominations outside prior scan windows all overlap previously excluded pools and form one connected component; 81 victim hashes overlap Frontrunner-Jones. No case passed the independence gate, so scope/replay did not run. See the [audit report](docs/aflashbot-in-the-pan-source-audit-20261101.md), [aggregate manifest](data/manifests/aflashbot-imc22-source-audit-20261101.json), and [streaming audit script](scripts/audit_aflashbot_dataset.py).

**Post-hoc feasibility extension:** after a separately recorded StarLink source/runtime review, one candidate outside prior block windows passed canonical scope, full-block original replay (375/375), and the gated remove-suspects replay (373 retained transactions). Its victim Transfer-log output is 4.9494% higher in the removal branch. A later manifest-wide check found its front signer overlaps prior case `RPC14098872_fdf474cb`, so it fails signer independence and is excluded from both holdouts. The slot-8 proof-backed pool-event model exactly matched the victim output for this case (0 bps), but this post-hoc result is excluded from confirmatory analysis. See the [case report](docs/aflashbot-starlink-feasibility-2026-11-01.md) and [independence audit](data/manifests/aflashbot-starlink-independence-audit-20261101.json).

**API3 feasibility continuation:** a stricter source screen removed previously recorded signer, pool, block, and transaction identities before selecting an API3 case. Its bounded local audit had no identity/window collisions; scope passed, original replay matched 245/245, and the gated removal branch completed 243 retained transactions. A slot-8 parent proof enabled pool-event v1: the model and full-EVM removal outputs differed by 49.9567 bps, with opposing effect directions, both above `amountOutMin`. This post-hoc single-component case is excluded from confirmatory analysis and does not count toward holdout targets or establish a sandwich/loss label. See the [case report](docs/aflashbot-api3-feasibility-2026-11-01.md) and [comparison manifest](data/manifests/aflashbot-api3-pool-event-comparison-20261101.json).




**Latest external-shard continuation (2026-11-01):** the pinned Rolling in the Shadows shard 3 produced zero newly eligible scope cases after prior block/signer/pool/transaction component reconstruction. One initially scoped case was already replayed, but the final leakage audit found it overlaps earlier selected pool/signer components; it is feasibility-only and excluded from holdout counts. Its original replay matched 230/230 transactions; removal became nonce-invalid and the victim reverted, so there is no paired output effect. See the [screening and replay report](docs/rolling-in-the-shadows-shard3-screening-20261101.md), [corrected final summary](data/manifests/holdout-external-shard3-20261101-final-20261101T063108Z-summary.json), and [case evidence bundle](data/manifests/rpc-case-shard3-RIS_0cb170020b04_4f97f0e4-exploratory-evidence.tar.gz). The 385 / 291 / 169 sample targets and two-reviewer labeling gate remain open.
**Independent data-source checks (2026-11-01):** the small public SandWatch `Dataset 1.tar.gz` archive was retrieved and inspected without extraction; its four DGL filenames indicate only post-Merge block windows, so it is excluded. The Geth detector Dataverse DOI has no released files and covers post-Merge blocks; the Flashbots Dune table is only a schema lead with no query snapshot acquired. None adds a candidate or holdout row. See the [SandWatch audit](docs/sandwatch-dataset-source-audit-20261101.md), [Dataverse audit](docs/ethereum-detection-dataverse-source-audit-20261101.md), [Dune audit](docs/flashbots-dune-sandwich-source-audit-20261101.md), and [checksummed access manifest](data/research/candidate-sources/candidate-source-access-audit-20261101.json).

**GasTrace candidate-source follow-up (2026-11-01):** the pinned v1 account list was fully paged through Blockscout (464 accounts, 1,634 pages), producing 123 Router02 one-hop leads. Canonical RPC matched 111; 12 reverted. Of the successful leads, 110 used prior-excluded pools, while the only remaining pool had one same-block Swap log. The source yielded zero structural candidates, so scope/replay did not run and holdout counts remain unchanged. See the [source report](docs/gastrace-candidate-source-followup-20261101.md), [lead audit](data/research/candidate-sources/gastrace-figshare-v1/canonical-lead-audit.json), and [direct-overlap audit](data/manifests/gastrace-v1-lead-direct-overlap-audit-20261101.json). The reviewer gate remains open.

**Earlier pre-London screening (seeds 20261103–20261106):** 1,350,000 additional sampled blocks produced 15,791 Swap logs and zero structural candidates. All four independent window audits passed with zero cross-scan overlap. At that checkpoint, the cumulative pre-London sample was 1,470,000/2,964,165 blocks. These exploratory scans do not add holdout cases. See the [scan report](docs/pre-london-extension-2026-10.md), [seeds 03–05 bundle](data/manifests/rpc-candidate-prelondon-seeds20261103-05-bundle.tar.gz), and [seed 06 bundle](data/manifests/rpc-candidate-prelondon-seed20261106-bundle.tar.gz), SHA-256 `e6b7e1307e1663e2e659438f8f0ea4e01723dac9e27bc73e5d797f8ab812c4fb` for seed 06.

**External dataset review:** the public [SBRC 2024 workbook source](https://github.com/LABPAAD/blockchain_defi) was pinned and audited. Its available rows are post-Merge and contain no transaction hashes, so none were imported into the pre-Merge pipeline. See the [audit](docs/sbrc-2024-dataset-audit-20261101.md).

**Latest residual scan (seed 20261126):** all 14,319 previously unscanned block positions were queried as single-block windows; the scan found 49 Swap logs and zero structural candidates. The audit passed with zero overlap, and the union of the 101 included scan manifests now covers the full 2,572,394-block interval. Historical runs used different scanner/registry snapshots, so this is block-coverage accounting, not a single frozen-registry census. Across successful seeds111-120 and122-126, the incremental scans cover 72,069 blocks and 466 logs. No holdout cases or human labels were added; Phase 4 remains **NO-GO**. See the [seed126 report](docs/seed-20261126-residual-frame-closure.md).

**Pre-London extension (seed 20261030):** a separate uniform sample of 20,000 blocks from `[10,000,835, 12,965,000)` collected 327 registry-filtered Swap logs and zero structural candidates. Its audit passed all checks and found no overlap with the 101 post-London scan manifests. Scope/replay were not run because the candidate set is empty. This is exploratory evidence and contributes no holdout cases or labels. See the [extension report](docs/pre-london-extension-2026-10.md), compressed [run manifest](data/manifests/rpc-candidate-run-20261030T021941Z_5fcf5c8e.json.gz), and complete [raw reproduction bundle](data/manifests/rpc-candidate-prelondon-seed20261030-bundle.tar.gz).

**Seed 20261101 feasibility continuation (2026-10-30):** 50,000 sampled blocks across 500 disjoint windows yielded 11 structural candidates; leakage and component filtering left 10 eligible rows in three components, from which three cases were selected for feasibility only. All three passed scope and original full-block replay; parent reserve proofs verified for all. Remove-suspects reached the victim in two cases (one full-block branch valid) and was nonce-invalid before the victim in the third. See the [screening report](docs/seed-20261101-screening-and-feasibility-report.md) and [completion manifest](data/manifests/rpc-seed101-completion-20261030.json). No human labels were received; confirmatory targets remain unmet and Phase 4 remains **NO-GO**.

**Current completion boundary:** the 2026-11-05 inventory validates 24 proof-backed exploratory pairs: 20 exact, 4 nonzero (one at or above 100 bps), two direction disagreements, and zero `amountOutMin` disagreements; zero are confirmatory. Nine standalone parent-proof manifests are recorded, three without a paired victim output. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet; independent human labeling by two reviewers is pending.

## Current research status — 2026-10-30

**Expanded literature check (2026-10-29):** The exact full-retained-transaction removal and victim-horizon estimand remains distinguishable in the bounded review, but novelty for counterfactual replay, sandwich simulation, or victim-cost measurement is not supported. Recent S&P, FC, CCS, NDSS, and ACM TWEB work covers those broader pieces, while Bend-MEV’s public PRD already states the general remove/replay idea. Phase 3/4 remains **NO-GO** until an independent powered sample establishes a consequential gap. See the [major-venue review](docs/phase3-major-venues-review-20261029.md).

**Latest feasibility continuation (seeds 20261046–20261048):** Cross-seed audit found 14 mapped candidates in five connected components; seed 20261048 added no component. `RPC13026211_18474157` is one new feasibility component with matched original and removal replay, but its proof-backed pool-event baseline failed the original-event gate. `RPC14249223_d78e18b9` has a matched original and full removal branch, but its victim reverted, so there is no paired output delta. The CRV/WETH case now has matched original replay, a valid remove-suspects branch, reconciled victim-boundary economics, and a proof-backed exploratory pool-event comparison; it overlaps an existing component. The batch adds one independent feasibility component but zero confirmatory or human-labeled cases. See the [seed 20261046 feasibility report](docs/seed-20261046-feasibility-report.md).

**Paired comparison protocol (internal v1):** A fixed-input Uniswap V2 pool-event baseline now has a prospective protocol and reproducible sample-size calculation. Under the stated 5% vs 10% material-disagreement scenario, the exact one-sided design requires 169 effective, independently sampled, pool-baseline-comparable cases (212 enrolled with a 20% reserve). The feasibility case's parent slot-8 proof has now been verified against its pinned parent state root, and the comparator was rerun: pool-event and full-EVM removal outputs match exactly. This case remains excluded from confirmation because its outcome was inspected before protocol v1 was frozen. The current 385-primary target is usable only if selection and effective-comparable counts meet the protocol. See the [protocol](docs/pool-only-comparison-protocol-20261029.md), [sample plan](data/manifests/pool-event-v1-sample-size-20261029.json), [versioned reserve manifest](data/manifests/RPC13540927_329a3d1b.parent-reserves.json), and [proof-backed exploratory comparison](data/manifests/RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json).

Phase 2 is **DONE for the documented 30-case pilot and related-baseline reproduction scope**. The bounded Phase 3 review is complete, but the decision remains **NO-GO for a novelty claim or Phase 4 method work**: a similar removal/replay concept exists in a product specification, no runnable same-intervention published baseline or baseline failure was established, no independent gold labels exist, and one nonce-gap case does not establish a recurring subgroup. The current 30 cases remain exploratory and `INCONCLUSIVE` for final sandwich classification. See the [Phase 3 review](docs/phase3-gap-review-20261028.md), [frozen labeling protocol](docs/labeling-protocol-2026-10.md), and [research decision](docs/research-gap-decision-2026-10.md).

**Holdout collection (2026-10-29): feasibility only.** A checkpointed 500-window scan (500,000 sampled blocks; 1,770,319 Swap logs) yielded one pilot-independent, scope-verified WBTC/WETH case. Original replay matched 494/494 transactions; remove-suspects replay executed the 492 retained transactions. A pinned Router02 log decoder and victim-boundary balance replay agree: the remove-suspects victim output is +0.4798235546 ETH gross (+0.49998%), while victim gas is 0.001525042 ETH higher, leaving +0.4782985126 ETH net account-balance difference at that boundary. This is an intervention-specific observation, not a sandwich label or attacker/victim harm finding. Eleven further seeded scans added 399,000 sampled blocks and 8,278 Swap logs. Ten yielded no candidate; one yielded a scope-passed candidate, excluded before replay because one signer overlapped with the pilot. The new proof-backed pool-event comparison is 0 bps different from full-EVM removal on the inspected case, so it remains feasibility evidence only. The latest window audit checked 820 prior unique windows and found no overlap among 99 new windows. No human labels have been returned; 385-primary / 291-external targets remain unmet and Phase 4 remains **NO-GO**. See the [holdout audit](docs/holdout-feasibility-audit-20261029.md), [scan overlap audit](data/manifests/rpc-scan-overlap-audit-20261029T081939Z.json), [case report](data/manifests/rpc-holdout-case-RPC13540927_329a3d1b-20261029.json), [proof-backed comparison](data/manifests/RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json), [victim-boundary economics](data/manifests/pilot-victim-economics-cases-20261029T062724539789Z.jsonl), and [nonce audit](data/manifests/RPC13540927_329a3d1b.nonce-dependency-v3.json).

**Latest expanded-registry scan (seeds 20261098–20261100):** 102,500 additional pre-Merge blocks, 1,650 non-overlapping windows and 1,809 Swap logs produced zero candidates. All three audits passed checksum and cross-scan overlap checks. Combined with seeds 96–97, this registry expansion covers 145,000 blocks and 2,582 Swap logs with zero candidates. These post-hoc scans do not count toward the holdout. No independent reviewer labels exist; the 385-primary, 291-external, and 169-effective-comparator gates remain open. Details: [report](docs/seed-20261098-100-screening-report.md).

**Candidate-source review (2026-10-30):** a bounded review of public alternatives found no additional dataset ready for the pre-Merge replay pipeline. Trading Strategy's event-derived trade dataset was not acquired because access requires an API key and its records are not full-block proof bundles. Other checked sources were synthetic, already represented in a case-study block, detector output without a reproducible full-block case bundle, or a paper result without a downloadable candidate manifest. See the [source review](docs/independent-candidate-source-review-20261030.md). This is not an exhaustive claim that no compatible source exists.

Repo GitHub **private**: [TanVi3001/sandwich-verification](https://github.com/TanVi3001/sandwich-verification), nhánh `main`.

Nghiên cứu kiểm chứng sandwich bằng replay và đối chứng thực thi. Phiên bản 0.3.0 có hai luồng riêng: mô hình pool synthetic và replay bytecode EVM từ witness trạng thái parent block.

**Pilot mainnet:** original replay khớp 30/30 case; exact `remove-suspects-v1` full-block branch hợp lệ ở 29/30; victim horizon có quan sát ở 30/30. Kết quả này chưa chứng minh sandwich, ownership, intent, victim loss hay attacker profit.

## Tiến độ nghiên cứu

**Phase 2: DONE trong phạm vi pilot 30 case và baseline liên quan đã tái lập.** T-RACE `overall` trả `TOD` cho 30/30 cặp front/victim; trace, đầu vào và kết quả đã qua audit checksum. T-RACE đảo thứ tự một cặp, còn `remove-suspects-v1` bỏ giao dịch nghi vấn, nên đây là hai câu hỏi khác nhau và không được xem như baseline trực tiếp của nhau. Chưa xác định được published baseline cùng can thiệp trong phạm vi rà soát hiện tại. **Phase 3 vẫn NO-GO** cho tuyên bố novelty; mọi verdict sandwich vẫn `INCONCLUSIVE`.

Chi tiết và artifacts: [T-RACE reproduction](docs/lechner-tod-pilot-20261028.md), [Phase 2/3 decision](docs/research-gap-decision-2026-10.md), và [research progress](docs/progress.md).

## Chạy nhanh

```powershell
Set-Location 'E:\BlockChain\sandwich-verification'
uv sync --frozen
uv run sandwich-verification doctor
uv run sandwich-verification evm-demo
uv run python -m unittest discover -s tests -v
```

`evm-demo` không cần RPC. Kết quả mong đợi: `replay_status: ORIGINAL_REPLAY_MATCHED`, so khớp 3 giao dịch ký với status, gas, logs và các quan sát balance/nonce/storage được tính trước. Các opcode SSTORE/SLOAD, LOG và REVERT được thực thi bởi Py-EVM. Fixture mang nhãn `SYNTHETIC_EVM`; đây không phải mainnet.

`verdict: INCONCLUSIVE` là nhãn nghiên cứu về sandwich, độc lập với trạng thái replay gốc. Vì chưa kiểm chứng scope/linkage/lợi ích ròng, replay gốc khớp vẫn không được cấp nhãn sandwich.

Mô hình pool 13 case trước đó vẫn chạy bằng `uv run sandwich-verification demo`. CLI `nckh` vẫn là alias. Python >=3.12; môi trường đã kiểm tra 3.13.5; dependency được khóa trong uv.lock.

## Replay EVM từ bundle

```powershell
uv run sandwich-verification replay-actual tests/fixtures/evm/bytecode-prefix --offline
```

Với dữ liệu thật, đặt RPC archive vào biến môi trường của shell hiện tại rồi thu thập một case:

```powershell
$env:ETH_RPC_URL = 'https://your-archive-endpoint'
# Optional: distribute proof reads across public endpoints and fail over on errors.
$env:ETH_RPC_FALLBACK_URLS = 'https://fallback-one;https://fallback-two'
uv run sandwich-verification collect data/manifests/R2_WETH_USDC_single_hop.seed.json --max-transactions 200 --full-block --skip-raw-transactions
uv run sandwich-verification replay-actual data/raw/<bundle-vua-tao> --max-rpc-calls 1000
```

Backend lấy `eth_getProof`/`eth_getCode` tại **parent hash** cố định, kiểm tra proof theo state root, kiểm tra code hash và ghi witness để chạy lại offline:

```powershell
uv run sandwich-verification replay-actual data/raw/<bundle> --offline --witness artifacts/runs/<run-truoc>/state-witness.json
```

Không cấp tiền, sửa nonce, đổi calldata hoặc gửi transaction qua RPC. Thiếu proof/code/ancestor phải dừng với MISSING_STATE, không tự điền zero. Sai receipt dừng trước mọi phép tính tác động.

Phạm vi backend hiện tại: original prefix từ index 0 và remove-suspects counterfactual; hardfork Byzantium đến trước Merge; signed transaction type 0/1/2. Không hỗ trợ post-Merge/system transitions, finalization/reward cuối block hoặc chứng nhận toàn bộ state root cuối block. Header/state root từ nguồn cung cấp là trust anchor; không xác thực PoW/consensus.

Đối chứng chỉ chạy sau original match và scope sidecar khớp block/parent. Nó bỏ đúng suspect hashes, giữ nguyên signed fields và thứ tự các giao dịch còn lại, không sửa nonce/balance. Ví dụ R2: bỏ index 120/182 tăng output log-derived của victim từ 38,776.710501 lên 38,781.067461 USDC (+4.356960 USDC). Đây là kết quả có điều kiện của intervention, không phải kết luận sandwich hay profit.

Candidate pool pre-Merge độc lập với seed R0–R3 có 2,234 ứng viên đã phân tầng. Pilot đã scope-gate và replay 30 case: cả 30 original replay khớp; remove-suspects có 29/30 full-block branch hợp lệ và một nonce gap. Số dư tại victim boundary đã được đo, nhưng chưa có ownership, net economics chung một numeraire hay nhãn sandwich. Xem [candidate pool](docs/candidate-pool-2026-10.md), [pilot report](docs/pilot-batch-20261028T120700493441Z.md) và [economics report](docs/pilot-victim-economics-20261028T132550546202Z.md).

## Case R0, R1 và R2

Đã đọc trang explorer của victim R0 và định vị block 13,503,172, calldata `swapExactETHForTokens`, đường đi WETH đến token 0x1663…285c. Đây chỉ là discovery của victim: chưa chứng nhận factory/runtime, hành vi token hoặc replay.

R0 bị loại khỏi scope strict vì pSAFEMOON implementation có ERC-777 hooks. R1/UNN chưa xác minh được token source/runtime. R2 WETH/USDC được scope-qualified từ parent-pinned factory/pair/token evidence; xem [R2 scope](data/manifests/R2_WETH_USDC_single_hop.scope.json) và [tiến độ](docs/progress.md). Các suspect roles vẫn là giả thuyết, không phải ground truth.

## Cấu trúc và tài liệu

- `configs/`: default và pilot YAML; config được validate, secret chỉ tham chiếu bằng tên biến môi trường.
- `src/sandwich_verification/ingest/`: RPC chỉ đọc, fetch và integrity manifest.
- `candidates/`: import JSON/JSONL, sampling có seed và kiểm tra trùng victim event.
- `replay/`: pool model, EVM headers/transactions, proof witness, original prefix và remove-suspects runner.
- `verification/`: scope, removal intervention, conditional economics, verdict.
- `evaluation/`: mẫu số, checksum, so run cùng input/can thiệp và report.
- `tests/unit/`, `tests/integration/`, `tests/fixtures/synthetic/`, `tests/fixtures/evm/`.
- `data/manifests/`: seed/discovery nhỏ; raw và derived được gitignore.
- `artifacts/runs/`: input descriptor, report, state witness, config/code/lock hashes và Git state.
- `schemas/`: JSON Schema sinh từ model.

Xem [PROJECT_BRIEF](PROJECT_BRIEF.md), [hướng nghiên cứu Notion](https://app.notion.com/p/40496678cf8c818a8e2be85860566571), [đặc tả](docs/intervention-spec.md), [schema](docs/data-schema.md), [backend EVM](docs/evm-backend.md), [tiến độ](docs/progress.md) và [kiểm thử](docs/validation.json).

Kiểm thử local ghi trong [validation](docs/validation.json) gồm EVM thực thi legacy/access-list/dynamic-fee, gas/refund, fee, nonce gap, revert, BLOCKHASH, proof sai/thiếu, RPC failover, scope gate và remove-suspects replay. Đây là bằng chứng engineering, không thay thế kết quả nghiên cứu về ownership/intent hay economics.

Py-EVM được ghim 0.12.1b1 cho legacy replay; upstream đã archived. Giới hạn hardfork là chủ đích, không dùng engine này để tuyên bố hỗ trợ mọi fork hiện hành.

Không commit .env, API key, private key hay dữ liệu raw lớn. Không ghi đè raw/run cũ. Script dựng fixture dùng key tạm để ký rồi bỏ key; expected gas/state được tính trước, không lấy từ output engine.


## Expanded pilot screening

The pinned token source/runtime registry and corrected 30-case scope sample are documented in [`docs/token-source-review.md`](docs/token-source-review.md). All 30 originals now match all 6,376 source transaction receipts and reproduce offline. Removal replay completes offline for 29 cases; one branch is protocol-invalid because removing a transaction leaves a signed nonce gap. Scoped log output is comparable for all 29 valid complete branches, including native ETH and a Router recipient different from the sender. The remaining 29-case batch reused saved witnesses and used 19,177 new logical requests in total, with at most 1,406 per case under the shared 5,000 cap. Independent balances, full economics and final sandwich criteria remain unverified. See the [batch report](docs/pilot-batch-20261028T120700493441Z.md), [`docs/progress.md`](docs/progress.md), and the [current aggregate manifest](data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json).

The partial published baseline reproduction checks Remeasuring Algorithm 4's structural predicates on the 30 pilot-selected triples (30/30 pass); profitability was not reproduced, and this is not a same-intervention replay baseline. Phase 2 is **DONE within the documented scope**; Phase 3 is **NO-GO** for a novelty claim or new Phase 4 method until independent evidence establishes a reproducible limitation or meaningful recurring group. See the [baseline report](docs/baseline-reproduction-20261028.md) and [research-gap decision](docs/research-gap-decision-2026-10.md).

The remove-suspects comparison question is now locked, and a separate `reorder-v1` protocol is specified but not implemented or run. Neither an order-reordering result nor a method comparison has been added to the pilot. See [comparison protocol](docs/comparison-question-2026-10.md) and [reorder-v1 protocol](docs/reorder-v1-protocol.md).

## Independent holdout feasibility — 2026-10-29

The exact precision/power plan calls for 281 independent candidate cases to test precision 0.90 against 0.85 (one-sided alpha 0.05, power 0.80), and 385 effective cases to estimate nonce dependency within a 95% Wilson margin of ±5 percentage points. The separate external arm targets 97 cases per stratum. These are planning targets, not achieved sample sizes.

The follow-up random-block scan screened 500 checkpointed 1,000-block windows, then excluded pilot pools and USDC under the frozen token rule. It produced one pilot-independent, scope-verified WBTC/WETH case. Its full-block original replay matched 494/494 transactions; the remove-suspects branch executed the remaining 492 transactions. A scoped native-ETH decoder and proof-backed victim-boundary balance replay agree: gross victim output delta is +0.4798235546 ETH, and the same-account net balance delta after victim gas is +0.4782985126 ETH. These are intervention-specific measurements, not a sandwich label or proof of attacker profit/intent. The case has blank double-blind packets for two different reviewers; no human labels have been returned. The 385-primary / 291-external targets are not met and **Phase 4 remains NO-GO**. See the [case audit](data/manifests/rpc-holdout-case-RPC13540927_329a3d1b-20261029.json), [holdout audit](docs/holdout-feasibility-audit-20261029.md), [progress ledger](docs/progress.md), and [review packets](data/research/holdout-2026-10/review-packets-rpc-primary-20261029-v2/).

## Latest independent scan — 2026-10-29

The ordinary-transfer registry now includes seven additional Sourcify source/runtime reviews (LINK, SUSHI, YFI, COMP, CRV, ZRX, BAT). A 100-window scan sampled 100,000 non-overlapping blocks and found two scope-verified candidates in one pool-connected component; one pilot-independent case, `RPC15016908_9241c5a7` (YFI/WETH), was selected. Its original replay matched 342/342 transactions. The remove-suspects branch completed 340 retained transactions, while the victim reverted with `INSUFFICIENT_OUTPUT_AMOUNT`; therefore no paired output delta or comparator result exists. Original victim balances and gas reconcile, parent reserves are proof-verified, and the pool-only quote is below `amountOutMin`. The case-wise nonce audit found no protocol-invalid nonce condition. Two blind packets are ready, but there are no human annotations. The case is feasibility-only; holdout targets and Phase 4 remain **NO-GO**. See the [case audit](data/manifests/RPC15016908_9241c5a7.feasibility-audit.json), [progress entry](docs/progress.md#source-expansion-and-seed-20261043-pilot-independent-feasibility-case--2026-10-29), and [holdout audit](docs/holdout-feasibility-audit-20261029.md).

Another 100-window random-block scan (seed `20261044`) added a pilot-independent BAT/WETH feasibility case. The original matched 178/178 transactions; suspect removal made the full block nonce-invalid after a successful victim. The victim-prefix output rose 4.706715%, and the proof-backed pool-event model returned the same victim-prefix output (0 bps difference). This is not a valid full-block result or a confirmatory observation. Victim balances and gas reconcile on both prefixes. Two blank blind-review packets are ready, with no human labels. See the [case audit](data/manifests/RPC14428248_87d9ea70.feasibility-audit.json) and [holdout report](docs/holdout-feasibility-audit-20261029.md); the registered sample targets and Phase 4 remain **NO-GO**.

### Seed 20261045 feasibility extension

A later random-block seed selected two additional pilot-independent scope-pass candidates from separate components. Both originals matched (317/317 and 316/316). One removal branch is invalid after a nonce gap despite a successful victim prefix; the other completes the block but the victim reverts, so no paired output exists. A parent-root proof and exploratory pool-event comparison are supported only for the first case; the model and EVM prefix agree at 0 bps. Victim-boundary economics is recorded for both without common-numeraire valuation. The cases are not confirmatory, human review is still pending, and 385-primary / 291-external labeled targets remain unmet. See the [batch report](docs/seed-20261045-feasibility-report.md), [machine audit](data/manifests/rpc-holdout-seed-20261045-v1-feasibility-audit.json), and [review packets](data/research/holdout-2026-10/review-packets-rpc-seed-20261045-v1/).


## Latest continuation ? external shard 2 case 5 (2026-10-29)

A corrected-registry re-screen produced a feasibility case at block 11,577,854. Its original replay matched all 181 transactions; after that, the remove-suspects branch validly executed all 179 retained transactions. Victim-boundary DAI balance/log output and CASH input/gas reconcile; the intervention-specific branch delta is ?21.882172626101845440 DAI. It is not a sandwich or realized-loss finding. The case is post-hoc and not confirmatory; the sample targets and human double-label gate remain unmet. See [case evidence](docs/seed-20261029-external-case5-evidence.md) and [full replay audit](data/manifests/RIS_9b868e474b7b_f181e339.full-replay-audit.json).

Its parent reserve slot-8 proof is now verified, and proof-backed pool-event v1 reproduces the original pair events. The pool-event and full-EVM removal outputs differ by 46.4579 bps of actual output and disagree on effect direction, below the registered 100 bps materiality cutoff; both pass `amountOutMin`. This remains an exploratory single-case measurement. See its [proof-backed comparison](data/manifests/RIS_9b868e474b7b_f181e339.pool-event-v1-proof-backed-exploratory.json) and [parent reserve record](data/raw/20261029T155538Z_RIS_9b868e474b7b_f181e339_parent_reserves/parent-reserves.json).

The corrected-registry seed 20261053 scan added 50,000 non-overlapping sampled blocks, 3,189 Swap logs, and zero candidate rows. Seed 20261054 could not draw 100 additional disjoint 1,000-block windows from the remaining gaps and made no RPC call. Seed 20261055 then sampled 100 disjoint 500-block windows and produced one post-hoc scope-passed feasibility case; see the report below.

### Seed 20261055 replay and comparator

A corrected-registry scan of 100 disjoint 500-block windows (50,000 blocks) produced one scope-verified DAI/WETH feasibility candidate. Original replay matched 196/196 transactions; the later remove-suspects branch executed all 194 retained transactions. Victim-boundary balances and gas reconcile. Removal changes the victim output by +0.007148080680227383 DAI and adds 0.000149430192709728 ETH in victim gas; no cross-asset net valuation is available. A parent slot-8 proof was verified and pool-event v1 matched the EVM removal output exactly (0 bps), but this post-hoc case is excluded from confirmation. Two blind packet copies are prepared and blank; there are no human labels. The 385-primary / 291-external / 169-comparator targets remain unmet and Phase 4 is **NO-GO**. See the [case evidence](docs/seed-20261055-case-evidence.md), [full audit](data/manifests/RPC15413917_cfac8b23.full-replay-audit.json), and [review packets](data/research/holdout-2026-10/review-packets-rpc-seed-20261055-RPC15413917-v1/).

### Seed 20261056 screening

A further 20,000 disjoint sampled blocks (40 ? 500) produced 1,407 Swap logs and zero candidates under the full rule. Checksums and window exclusions passed against 3,151 prior windows with no overlap. This adds search coverage only; the sample-size and human-label gates remain unmet. See the [screening report](docs/seed-20261056-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed56.json).

### Seed 20261057 component exclusion

A 20,000-block scan found one scope-passed adjacent DAI/WETH candidate. Cross-seed grouping showed it uses the same pool as the completed seed-55 DAI/WETH case, so it was excluded before bundle collection and replay. Pool exclusions v5 now blocks this repeated component in later scans. See the [screening report](docs/seed-20261057-screening-report.md) and [component audit](data/manifests/RPC14336626_bb130565.cross-arm-overlap-audit.json).

### Seed 20261058 screening

A further 20,000 blocks in 40 disjoint 500-block windows yielded 104 Swap logs and zero candidates. The v5 pool exclusions and 3,231 earlier scan windows were checksum-verified; no window overlap was found. See the [screening report](docs/seed-20261058-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed58.json).

### Seed 20261059 screening

Another 20,000 sampled blocks (40 ? 500) yielded 120 Swap logs and no candidates. Checksums passed against 3,271 previous windows with zero overlap. See the [screening report](docs/seed-20261059-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed59.json).

### Seed 20261060 screening

The 20,000-block scan (40 ? 500) yielded 105 Swap logs and no candidates. Checksums passed against 3,311 prior windows with zero overlap. See the [report](docs/seed-20261060-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed60.json).

### Seed 20261061 screening

The 20,000-block scan (40 ? 500) yielded 82 Swap logs and no candidates. Checksums passed against 3,351 earlier windows with zero overlap. See the [report](docs/seed-20261061-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed61.json).

### Seed 20261062 screening

A further 20,000-block scan produced 123 Swap logs and no candidates. Checksums passed against 3,391 prior windows with zero overlap. See the [report](docs/seed-20261062-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed62.json).

### Seed 20261063 screening

A 20,000-block scan yielded 101 Swap logs and zero candidates; checksums passed against 3,431 prior windows with no overlap. See the [screening report](docs/seed-20261063-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed63.json).

### Seed 20261064 screening

A further 20,000-block scan collected 111 Swap logs and found no candidates. Checksums passed against 3,471 previous windows with zero overlap. See the [screening report](docs/seed-20261064-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed64.json).

### Seed 20261065 screening

A 20,000-block scan yielded 96 Swap logs and no candidate. Checksums passed against 3,511 earlier windows with no overlap. See the [screening report](docs/seed-20261065-screening-report.md) and [audit](data/manifests/rpc-candidate-window-overlap-audit-seed65.json).

### Reduced-window continuation (seeds 20261066?20261067)

The 40-window request could not draw enough non-overlapping windows and stopped before RPC. A 10-window retry sampled 5,000 blocks, collected 19 Swap logs, and found no candidate. Checksums passed against 3,551 previous windows with zero overlap. See the [report](docs/seed-20261067-screening-report.md).

### Reduced-window continuation (seeds 20261068?20261069)

The 20-window request failed before RPC because too few disjoint windows remained. A 10-window retry sampled 5,000 blocks, collected 32 Swap logs, and found no candidate. Its checksums passed against 3,561 prior windows with zero overlap. See the [report](docs/seed-20261068-69-screening-report.md).

### Search continuation through seeds 20261080–20261095

Fourteen completed disjoint scans covered 53,000 pre-Merge blocks, collected 250 Swap logs, and emitted zero candidates. The latest six scans (seeds 90–95) added 24,000 blocks and 115 Swap logs; all raw/source checksums and no-overlap audits pass. Across successful seeds 71–86 and 89–95, recorded scan coverage totals 67,500 blocks and 322 Swap logs. See the [consolidated report](docs/seed-20261080-95-screening-report.md), [attempt ledger](data/manifests/rpc-candidate-scan-attempts-20261029.json), and [window-audit script](scripts/audit_rpc_candidate_windows.py). These narrow post-hoc scans add no eligible case; the 385 primary / 291 external / 169 effective comparator targets remain unmet, there are no human double-review labels, and Phase 4 remains **NO-GO**.

The latest proof-backed exploratory pool-event aggregate contains twelve cases: ten exact matches and two nonzero differences, including one above 100 bps and one effect-direction disagreement. It has zero confirmatory cases. The [refreshed aggregate](data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json), [seed 109 case report](docs/seed-20261102-09-screening-and-case-report.md), and earlier [case5 proof/comparator report](docs/seed-20261029-external-case5-evidence.md) preserve the case evidence. The [feasibility manuscript](docs/paper-draft-feasibility.md) consolidates project findings and open gates.

## Source/runtime expansion and seeds 20261096-20261097 - 2026-10-29

Fifteen new token source/runtime snapshots were reviewed. The strict token registry now contains 26 contracts: GNO, GRT, LRC, and RPL were added after ordinary transfer review; eleven tokens with unresolved proxies or nonstandard/conditional transfer behavior were excluded. Seeds 20261096-20261097 used that registry to scan 170 disjoint 250-block windows (42,500 blocks), collected 773 Swap logs from 38 non-excluded canonical pairs, and produced zero candidates. Both audits passed their prior-window comparisons and all raw/output/pool/registry checksums. It added no replay case or human label. See the [token review](docs/token-source-review.md), [scan report](docs/seed-20261096-screening-report.md), and the [seed96 audit](data/manifests/rpc-candidate-window-overlap-audit-seed96.json) / [seed97 audit](data/manifests/rpc-candidate-window-overlap-audit-seed97.json). The 385-primary / 291-external / 169-comparator targets and human double-review gate remain unmet; Phase 4 remains **NO-GO**.


## Seed 109 feasibility case

Seeds 102-109 screened 123,500 disjoint sampled blocks and yielded one new scope-passed, replay-complete feasibility case. The corrected offline original replay matched 67/67 transactions with 0 new witness RPC calls; the generic ERC-20 output extractor did not decode this native-ETH output. The separate Router02/WETH decoder derived the output from matched Swap, Transfer, and Withdrawal events. The remove-suspects branch executed 65/65 retained transactions. Victim-boundary balances and gas reconcile. A parent slot-8 proof verifies, and pool-event v1 matches full EVM exactly (0 bps). This case is exploratory and excluded from confirmation. See the [screening/case report](docs/seed-20261102-09-screening-and-case-report.md) and [checksum-linked audit](data/manifests/RPC13588008_c59a833e.full-replay-audit.json). The independent holdout and two-reviewer label gates remain open; Phase 4 remains **NO-GO**.


## Seed 110 screening disposition

Seed 110 completed 25,000 sampled blocks with zero structural candidates, but 998/1,000 windows overlapped prior scans because prior scan manifests were not excluded before sampling. This run is excluded from independent sample counts. See the [screening report](docs/seed-20261110-screening-report.md) and [post-hoc overlap audit](data/manifests/rpc-candidate-seed110-posthoc-crossscan-audit.json).


## Seed 111 independent block scan

Seed 111 scanned 2,500 blocks across 100 windows after excluding 86 prior run manifests. The window audit found zero overlap; 12 Swap logs yielded zero structural candidates and no case advanced to scope or replay. See the [screening report](docs/seed-20261111-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed111.json). This adds no holdout case or human label.


## Seed 112 independent block scan

Seed 112 sampled 2,500 blocks across 100 windows after excluding 87 prior run manifests. The overlap audit found zero overlap; 17 Swap logs yielded zero structural candidates. No scope or replay was run. See the [screening report](docs/seed-20261112-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed112.json).


## Seed 113 independent block scan

Seed 113 sampled another 2,500 blocks in 250 10-block windows after excluding 88 prior run manifests. Audit found zero overlap; 17 Swap logs yielded zero structural candidates. No scope or replay was run. See the [screening report](docs/seed-20261113-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed113.json).


## Seed 114 full-range independent scan

Seed 114 covered 3,750 blocks in 150 windows across the pre-Merge interval, excluding 89 previous scan manifests. The audit found zero overlap; 51 Swap logs yielded zero structural candidates. See the [screening report](docs/seed-20261114-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed114.json).


## Seed 115 independent full-range scan

Seed 115 sampled 1,250 blocks across 50 windows after excluding 90 prior run manifests. Audit found zero overlap; 21 Swap logs yielded zero candidates. See the [screening report](docs/seed-20261115-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed115.json).


## Seed 116 independent full-range scan

Seed 116 sampled 5,000 blocks across 500 10-block windows, excluding 91 prior run manifests. Audit found zero overlap; 50 Swap logs yielded zero structural candidates. See the [screening report](docs/seed-20261116-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed116.json).


## Seed 117 independent full-range scan

Seed 117 sampled 5,000 blocks across 500 10-block windows, excluding 92 prior run manifests. Audit found zero overlap; 37 Swap logs yielded zero structural candidates. See the [screening report](docs/seed-20261117-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed117.json).


## Seed 118 independent full-range scan

Seed 118 sampled 5,000 blocks across 500 10-block windows, excluding 93 prior run manifests. Audit found zero overlap; 45 Swap logs yielded zero structural candidates. See the [screening report](docs/seed-20261118-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed118.json).


## Seed 119 independent full-range scan

Seed 119 sampled 5,000 blocks across 500 10-block windows, excluding 94 prior run manifests. Audit found zero overlap; 47 Swap logs yielded zero structural candidates. See the [screening report](docs/seed-20261119-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed119.json).

## Seeds 120-122 component-safe screening

Seed120 scanned 5,000 blocks and found two structural rows, but both share a pool with the previously replayed seed109 feasibility case and are excluded from new independent samples. A corrected prior-component audit now leaves zero newly eligible cases across seeds101/102/109/120. Seed121's 500-window allocation stopped before RPC; seed122's smaller retry scanned 2,500 disjoint blocks, collected 12 Swap logs, and found no candidate. The combined scans 111-120 and 122 cover 40,000 blocks with zero window overlap. No new case advanced to scope or replay. Holdout targets and the two-reviewer annotation gate remain unmet; Phase 4 remains **NO-GO**. See the [full report](docs/seed-20261120-22-screening-report.md), [corrected component audit](data/manifests/rpc-holdout-feasibility-seed101-102-109-120-prior-safe.json), and [seed122 window audit](data/manifests/rpc-candidate-window-overlap-audit-seed122.json).

## Seed 123 single-block independent scan

Seed123 scanned 250 independent blocks after excluding 97 prior manifests; its audit found zero overlap and zero Swap logs or candidates. Across successful seeds111-120 and122-123, independent scan coverage is 40,250 blocks and 363 Swap logs. Seed121's failed allocation contributes no data. No candidate advanced to scope or replay; the holdout and reviewer gates remain open. See the [seed123 report](docs/seed-20261123-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed123.json).

## Seed 124 component-safe public RPC scan

Seed124 completed 2,500 disjoint five-block windows (12,500 blocks), collected 33 Swap logs, and found zero structural candidates. The audit checked 15,489 prior windows, all artifact checksums, and found zero overlap. Across successful seeds111-120 and122-124, coverage is 52,750 blocks and 396 Swap logs. Seed121's failed allocation contributes no data. No candidate advanced to scope or replay; holdout targets and human-review gates remain unmet, so Phase 4 remains **NO-GO**. See the [seed124 report](docs/seed-20261124-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed124.json).

## Seed 125 remaining-block single-block scan

Seed125 completed 5,000 individual blocks from the remaining unscanned history. It collected 21 Swap logs and no candidates; the checksum/overlap audit passed across 17,989 prior windows. An initial 2,500-window, five-block allocation failed before RPC because only 480 such windows fit; the one-block retry matches the within-block candidate rule. Across successful seeds111-120 and122-125, scan coverage is 57,750 blocks and 417 Swap logs. No case or label was added; holdout targets and reviewer gates remain unmet, so Phase 4 remains **NO-GO**. See the [seed125 report](docs/seed-20261125-screening-report.md) and [window audit](data/manifests/rpc-candidate-window-overlap-audit-seed125.json).

## Seed 126 residual block-complement scan

Seed126 queried all 14,319 block positions left unscanned by 100 prior candidate-run manifests, using single-block windows and JSON-RPC batches of 20. It collected 49 Swap logs and zero candidates. The audit passed all checks, verified 22,989 prior windows, and found zero overlap; the combined window union now covers all 2,572,394 block numbers with no residual gap. Historical scans used different scanner/registry snapshots, so this closes block coverage while preserving that limitation. Across successful seeds111-120 and122-126, incremental scan coverage is 72,069 blocks and 466 Swap logs. No case or label was added; the registered sample targets and reviewer gates remain unmet, so Phase 4 remains **NO-GO**. See the [seed126 report](docs/seed-20261126-residual-frame-closure.md) and [window/coverage audit](data/manifests/rpc-candidate-window-overlap-audit-seed126.json).

## Pre-London exploratory replay — 2026-11-01

An independent pre-London scan yielded one scope-passed case. Original EVM replay matched all 491 transactions; only then did exact suspect removal run. The full branch completed and the victim received `0.00255317 WBTC` more in the removal branch; state-derived token balances and gas reconcile on both branches. A parent-root reserve proof enabled a pool-event comparator, which matched the EVM output but remains exploratory and excluded from confirmation. This is not a sandwich, attacker-profit, or victim-loss label. Holdout targets and the two-reviewer labeling gate remain open; Phase 4 remains **NO-GO**. See the [case report](docs/pre-london-case-20261101.md) and [progress ledger](docs/progress.md).


## Rolling in the Shadows shard 4 (exploratory)

A pinned shard-4 screen left 12 candidates after overlap exclusions, formed 10 components, and selected 7; scope gate passed 5, left 1 unverified, and rejected 1. All five scope-passed cases matched original replay across the full block, completed the remove-suspects branch, and had victim-boundary token balances and gas reconciled. All five parent-reserve proofs were verified; the fixed-input pool-event comparator matched each full-EVM output exactly (0 bps) and each is marked exploratory/excluded from confirmation. The nonce audit found no removal-induced nonce gap among the five. This is the same source/detector family, so none count toward independent holdout validation or labels. The 385 primary / 291 external targets and two distinct human reviewers remain unmet. See the [audit](docs/rolling-shadows-shard4-replay-20261101.md) and [machine summary](data/manifests/rolling-shadows-shard4-replay-summary-20261101.json).

## ArbiNet full-sample lead audit (exploratory)

Receipt enrichment covered all 439 position-only leads from the 500-hash sample. Seven one-hop same-pair triples form one component, but its STATE token is owner-pausable and fails the frozen scope; the historical RPC also refused parent-state proofs. A bounded local identity audit found signer overlap with earlier cases. No ArbiNet replay, counterfactual, comparator, or holdout label was added. See the [source audit](docs/arbinet-candidate-source-audit-2026-11-02.md) and [progress ledger](docs/progress.md).

A second hash sample excluded the first 500 transactions, then removed 37 repeated blocks. All 792 retained leads were receipt-enriched; six more same-pair triples joined the same WETH/STATE component. The token scope, parent-proof, backend, and holdout gates remain unmet; no replay was run. Details and checksummed manifests are in the [audit report](docs/arbinet-candidate-source-audit-2026-11-02.md).

## ZeroMEV public API access audit — 2026-11-02

Pinned the public API schema and checked the documented historical endpoints. The schema exposes block/index and detector labels but no transaction hash; the listed public hosts returned DNS failure, Cloudflare 1016, or a placeholder response. ZeroMEV also derives its sandwich classifier from modified `mev-inspect-py`, so it is not independent ground truth. The audit adds zero candidates or holdout cases. See [report](docs/zeromev-public-api-access-audit-2026-11-02.md) and [manifest](data/manifests/zeromev-api-access-audit-20261102.json).

## A Flashbot victim-boundary balance audit — 2026-11-02

Saved original and removal branches for the API3 and StarLink feasibility cases were replayed offline through the victim. Both now have complete balance observations: token input/output, replayed logs, native value and gas, and `amountOutMin` reconcile on both branches. API3 output changes by −0.051058219198783972 API3; StarLink output changes by +2,485,560,745.943725879672464970 STARLINK while victim gas rises by 0.001031184 ETH. StarLink fails signer independence; API3 passes only a bounded local identity audit. Neither enters the holdout; no common-numeraire loss/profit claim is made. See the [report](docs/aflashbot-victim-boundary-economics-2026-11-02.md) and [machine summary](data/manifests/aflashbot-victim-boundary-economics-20261102.json).

## MIP 2025 comparative-MEV dataset source audit — 2026-11-02

The paper reports 66,125 sandwich detections from a May 2024 Ethereum window, but its cited modified-MEV-Inspect repository now returns 404 and no row-level dataset export was located. The window is post-Merge and labels are detector-derived, so this source adds no cases to the frozen pre-London cohort. See the [source audit](docs/mip-2025-sandwich-source-audit-2026-11-02.md) and [manifest](data/manifests/mip-2025-source-audit-20261102.json).
