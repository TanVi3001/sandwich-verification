# Tiến độ có bằng chứng — 28/10/2026
## Phase 2 — baseline và pilot: DONE (phạm vi pilot và tái lập baseline liên quan)

### Candidate pool — scope gate ban đầu (đã được lượt mở rộng thay thế)

Đã lấy shard Ethereum pre-Merge từ Rolling in the Shadows tại commit `79d31e0a07b702b5eabb849ac5d513863cad8bb3`; file nguồn được pin bằng SHA-256 trong [candidate-pool report](candidate-pool-2026-10.md). Pool không trùng các role hashes R0–R3 đã biết. Sau lọc trực tiếp canonical Router02 exact-input một hop và dedupe victim còn 2,234 candidate. Đối chiếu Swap logs cho 2,225 cặp block/pool tạo ba tầng: 1,211 adjacent, 206 có background same-pool Swap, 817 ambiguous.

Ở lượt scope ban đầu, mẫu seed 42 có 36 case và chỉ 7 SCOPE_VERIFIED; lượt mở rộng sau đó đã rà thêm token runtime, sửa gate cho output native ETH, và thay mẫu cũ bằng pilot 30 case. Các kết quả ban đầu được giữ làm lịch sử; trạng thái mới nằm trong các mục sau và [pilot report](pilot-batch-20261028T120700493441Z.md). Không chạy unittest trên dataset nghiên cứu.

Artifact pool, strata, scope output và run manifest ở `data/manifests/rolling-shadows-*20261028T021341Z_rolling_10a64416*`; raw shard/logs/witness ở `data/raw/` và bị gitignore. Quy trình, hashes, filters, strata, gate rule và next step được ghi trong report liên kết ở trên.

Nguồn bổ sung không dùng detector: scanner trực tiếp trên các cửa sổ public-RPC có một candidate khác tại block 14,292,808 và scope-verified parent witness; giữ riêng vì đây là một lần lấy mẫu nhỏ, và raw scan có manifest tổng kết chưa hoàn tất. Chi tiết và giới hạn nằm trong [candidate-pool report](candidate-pool-2026-10.md).

Đã ghim source SandWatch ở commit `b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5` và chạy riêng heuristic transfer-pattern prefilter quanh R2. Cửa sổ có 566 giao dịch từ ba block, tạo 81 cặp pattern; 3 cặp có victim ở giữa, trong đó một cặp trùng hai suspect hash đã biết trước. Đây là overlap hậu nghiệm, không phải phát hiện độc lập, nhãn chuẩn hay phép đo accuracy/recall.

Ở thời điểm sàng lọc seed ban đầu, R2 có hai leg ở index 120/182 quanh victim 170: không thuộc stratum adjacent; giữa hai leg có 0 giao dịch khác phát Swap log từ cùng pool, nên không vào stratum background-swap. R2 chỉ là case study ngoài quota. R0 bị loại vì ERC-777 hooks; R1 chưa xác minh scope. Khi đó chưa tuyển case nào từ candidate pool mới; phần này đã được supersede bởi pilot 30 case ở các mục sau. Mẫu pilot vẫn không phải holdout độc lập hay ground truth.

Engineering check: `uv run python -m unittest discover -s tests -v` chạy trên HEAD `9c51b71`, kết quả 64 tests pass trong 12.521 giây. Suite bao phủ unit/integration fixture và mocked RPC; không nạp hay đánh giá toàn bộ historical candidate dataset.

Chưa chạy full SandWatch graph/Dual-GNN/PU; danh sách 81 cặp và receipts ba block chưa được đóng gói thành artifact tái lập. Đã kiểm tra public Drive listing: blockchain test tarball ~20 GB, mempool tarball ~43 GB, và result ZIP ~496 MB; result ZIP chứa block buckets 19M–19.9M, ngoài pre-Merge backend hiện có. OneDrive primary trả HTTP 403. Không tải các archive lớn hoặc dùng SandWatch làm pool. Candidate pool phù hợp đã được tìm và sàng lọc riêng như ghi ở cập nhật bên trên; chưa có so sánh thực nghiệm giữa các phương pháp replay dưới cùng can thiệp. Protocol và quota hiện ghi trong [`pilot-protocol.md`](pilot-protocol.md) và [`pilot.yaml`](../configs/experiments/pilot.yaml).

## Case study R3 — Forta detector triplet, 28/10/2026

Nguồn candidate là test data trong README của [UniswapV2-Sandwich-Attack-Detector tại commit `73c8c3aaeec623965fc762665bb19066e5299fe1`](https://github.com/j2abro/UniswapV2-Sandwich-Attack-Detector/blob/73c8c3aaeec623965fc762665bb19066e5299fe1/README.md#test-data). Triplet được kiểm tra là block 14,597,944, transaction index 3/4/5: front candidate, victim, back candidate. Nguồn detector chỉ tạo candidate; không được dùng làm ground truth.

Scope đã xác minh tại parent state: pool thuộc canonical Uniswap V2 factory; victim dùng exact-input một hop WETH→SQUAWK; runtime/source token xác minh hành vi transfer thông thường cho transfer quan sát được. Các bằng chứng và hash nằm trong [`R3_Forta_adjacent_SQUAWK.scope.json`](../data/manifests/R3_Forta_adjacent_SQUAWK.scope.json). Bundle full block có 283 signed transactions và receipts tại `data/raw/20261027T162451332238Z_R3_Forta_adjacent_SQUAWK_8b9616ea`.

Original replay `ORIGINAL_REPLAY_MATCHED` (283/283; [report](../artifacts/runs/20261027T170128130430Z_evm_original_718c9b34/report.json)): transaction trie/header checks, receipt status, gasUsed, cumulativeGasUsed và ordered logs đều khớp. Victim status 1, gas 102,511; Transfer log ghi 6,548,251,832.924259576383263145 SQUAWK. Proofs được kiểm tra với đúng parent root; việc lấy witness hoàn tất sau khi thêm public BlastAPI làm fallback và tái sử dụng cache.

Counterfactual `COUNTERFACTUAL_REPLAYED` ([report](../artifacts/runs/20261027T170240519873Z_evm_remove_suspects_f156f90f/report.json)): chỉ bỏ suspect candidates ở index 3 và 5, giữ 281 signed transactions còn lại theo thứ tự gốc. Tất cả 281 giao dịch được thực thi; 273 thành công và 8 revert. Victim vẫn status 1, gas 112,927. Transfer log ghi 6,613,378,435.950948819857985443 SQUAWK, tăng 65,126,603.026689243474722298 SQUAWK (khoảng 0.9946% so với output gốc).

Đây là output effect có điều kiện của đúng phép bỏ hai candidate hashes. Token balance độc lập, end-of-block state root, consensus, common ownership, intent và attacker profit chưa được xác minh; vì vậy verdict vẫn `INCONCLUSIVE`, không kết luận đây là sandwich đã được chứng minh hay con số delta là attacker profit/victim loss. R3 là case study hậu nghiệm từ detector đã biết, nên không vào quota pilot 30 case.

## Case thật được chọn

R0 không đủ scope cho nghiên cứu strict: token pSAFEMOON là proxy và implementation tại parent có ERC-777 hooks. R1 ETHZ/UNN không được chọn vì chưa xác minh được source/runtime token. Cả hai manifest và raw attempts được giữ nguyên.

R2 `R2_WETH_USDC_single_hop` được scope-qualified: block 11,876,661, transaction victim ở index 170 gọi Router02 `swapExactETHForTokens` với path WETH→USDC đúng một hop. Router `factory()` trả canonical Uniswap V2 factory; `getPair(WETH,USDC)` trả `0xb4e16d...c9dc`, và pair `factory()`, `token0`, `token1` khớp. USDC proxy implementation slot có parent-state proof trỏ tới `0xb7277a6e...2023778a2` (FiatTokenV2); code được xác minh bằng hash dưới đúng parent state root. `decimals()` đọc tại parent trả về 6. Transfer từ pair tới victim là 38,776,710,501 raw USDC, bằng đúng `amount0Out` trong pair Swap log. Xem [scope assessment](../data/manifests/R2_WETH_USDC_single_hop.scope.json).

Hai suspect hashes ở index 120 và 182 chỉ là vai trò giả thuyết. Không có khẳng định cùng chủ sở hữu, ý định, hay ground truth attack label.

## Dữ liệu và replay

Bundle R2 full-block thu từ public MEVblocker có block, parent, 194 signed txs/receipts và parent balance probe; bulk receipt response được kiểm thứ tự/hash. 206 file checksum hợp lệ. Parent-state proof/code được lấy qua MEVblocker và BlastAPI, pinned bằng parent hash/root; full-block replay dùng thêm 115 witness RPC calls sau khi tái sử dụng cache.

Original replay `ORIGINAL_REPLAY_MATCHED` (`artifacts/runs/20261027T144218804422Z_evm_original_cec72ce1`): 194/194 tx khớp signed hash/sender, full transaction trie root, header hashes, receipt status, gasUsed, cumulativeGasUsed và ordered logs. Victim status 1, gas 121,324. Token output đọc từ Transfer log đã replay và khớp receipt log: 38,776,710,501 raw = 38,776.710501 USDC (6 decimals). Số dư token/native độc lập tại cuối block chưa được kiểm tra; output vẫn phụ thuộc log.

Counterfactual `COUNTERFACTUAL_REPLAYED` (`artifacts/runs/20261027T144402906014Z_evm_remove_suspects_5bdf04a4`): chỉ bỏ giao dịch nghi vấn ở index 120 và 182; giữ nguyên 192 giao dịch còn lại của block cùng signed fields và thứ tự. Tất cả 192 giao dịch được EVM thực thi, victim vẫn SUCCESS. Transfer log của victim cho 38,781.067461 USDC; chênh lệch so original là +4.356960 USDC (`+4,356,960` raw). Đây chỉ là hiệu ứng có điều kiện của phép bỏ đúng hai hash, không phải kết luận sandwich, attacker profit hay victim loss. Balances ở cuối block vẫn chưa được đối chiếu độc lập.

## Cấu hình và kiểm thử

Collector hỗ trợ `eth_getBlockReceipts` có kiểm tra đầy đủ, fallback per-tx, bỏ raw-tx endpoint tùy chọn, và nhiều RPC read-only round-robin/failover qua `ETH_RPC_FALLBACK_URLS`. EIP-1186 proof cho account absent chỉ chấp nhận zero-hash encoding sau khi Merkle absence proof hợp lệ.

64 kiểm thử local pass trong 12.521 giây ở lần chạy mới nhất; gồm EVM thực thi legacy/access-list/dynamic-fee, gas/refund, fee, nonce gap, revert, BLOCKHASH, proof sai/thiếu, RPC failover, scope gate và remove-suspects replay. Đây là bằng chứng engineering, không thay thế kết quả nghiên cứu về ownership/intent hay economics.

Code được lưu tại commit `3560a7e7aa81aa7b0d588c37c904fea5a38bbe92`; GitHub Actions `research-checks` cho commit này kết thúc `success` (run [40524841633](https://github.com/TanVi3001/sandwich-verification/actions/runs/40524841633)).

Lệnh:

```powershell
uv run sandwich-verification check-bundle data/raw/20261027T144155558074Z_R2_WETH_USDC_single_hop_468c844c
uv run sandwich-verification replay-actual <bundle> --offline --witness <original-run>\state-witness.json --max-rpc-calls 0
uv run sandwich-verification replay-counterfactual <bundle> <matched-original-run>
```

Verdict nghiên cứu vẫn `INCONCLUSIVE`: chưa có liên kết ownership/intent, economics đầy đủ, đối chiếu số dư ở prefix, PoW/consensus hoặc end-of-block state root. Không gửi giao dịch lên mainnet.


## Expanded token source/runtime review and replay ? 2026-10-28

The strict token registry now adds ten source-reviewed assets (BabyStarLink, Star Foxx, PHA, MuskCoin, Super Heavy Booster 4, BONDLY, DAO Maker DAO, Blank Token, Basis Cash BAS, and MUSH) alongside WETH, USDC, DAI, UNI, and WBTC. Source sets, source/runtime hashes, and transfer-behavior notes are pinned in [`token-scope-registry.json`](../data/manifests/token-scope-registry.json) and [`token-source-review.md`](token-source-review.md). Fee/reflection tokens, conditional pause/freeze/allowlist tokens, unresolved proxies, and tokens without exact source/runtime confirmation remain excluded.

The deterministic expanded sample selected 10 cases per stratum. Scope passed 23/30: 10 adjacent, 7 background-same-pool-swap, and 6 disagreement/revert/ambiguous; 7 remained unverified. The seven scope failures (3 background, 4 ambiguous) did not match victim output `Transfer` amount to the pair `Swap` output. The [scope run](../data/manifests/rolling-shadows-expanded-run-20261028T024757Z_token_scope.json), [sample](../data/manifests/rolling-shadows-expanded-sample-20261028T024757Z_token_scope.csv), and [scope results](../data/manifests/rolling-shadows-expanded-scope-20261028T024757Z_token_scope.jsonl) record the selected cases and evidence.

All 23 scope-pass cases now have full-block bundles and receipts: 4,937 transactions across 23 blocks, with no collection issues. Original replay was attempted for all 23, but none matched: 17 ended `INCONCLUSIVE / MISSING_STATE` after exhausting the 1,000-proof request budget; 6 ended `INCONCLUSIVE / MISSING_STATE` on public-RPC transport/JSON errors for `eth_getProof`. The reports recorded 2,928 replay steps before stopping, not complete block comparisons. No counterfactual ran because no original replay matched. Pilot completion therefore remains 0/30.

The [replay run manifest](../data/manifests/rolling-shadows-expanded-replay-run-20261028T025422Z_original_replay.json) and [per-case results](../data/manifests/rolling-shadows-expanded-replay-results-20261028T025422Z_original_replay.jsonl) contain all 23 outcomes and checksums. Full raw bundles and witnesses are under ignored `data/raw/`; original EVM reports are under `artifacts/runs/`.

Next blocker: obtain a reliable archive RPC or local archive backend for historical `eth_getProof`, then resume original replay from the collected bundles with a larger bounded witness budget. Counterfactual replay remains gated on a matching original report and matching scope parent-state root.

## Corrected expanded scope and complete replay attempt — 2026-10-28

The parent-state token registry includes 15 reviewed tokens (the five original plus ten source/runtime additions). The corrected deterministic sample passed scope for all 30 cases, with 10 per stratum. Seven native-ETH output cases had been false negatives because the old gate expected a WETH `Transfer` directly to the recipient. Canonical Router02 sends WETH from the pair to the router, withdraws it, and sends native ETH; the gate now matches pair-to-router WETH `Transfer` and WETH `Withdrawal` amounts to the pair `Swap` output. The [scope run](../data/manifests/rolling-shadows-expanded-run-20261028T055740Z_token_scope.json) records 30/30 `SCOPE_VERIFIED`.

All 30 cases now have full-block bundles with valid checksums: 6,376 transactions across 30 blocks and no collection issues. Original replay was attempted for every case with a 1,000-call witness cap. All 30 are `INCONCLUSIVE / MISSING_STATE`: 24 exhausted the proof budget and 6 failed on public-RPC transport/JSON errors. Replay reports contain 3,913 executed EVM steps, not completed block comparisons. No original replay matched, so all 30 counterfactuals were correctly skipped. Pilot completion remains **0/30**.

The [aggregate manifest](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T070519Z.json) and [30-case JSONL](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T070519Z.jsonl) reconcile the prior 23-case batch with the seven newly scope-qualified cases. The [seven-case run manifest](../data/manifests/rolling-shadows-expanded-replay-run-20261028T060229Z_original_replay.json) was reconstructed because the runner failed only while converting the relative scope-run path after all seven case rows had completed; the runner now resolves that path. The failure did not interrupt collection or replay.

Next step: configure a reliable archive RPC or local archive node that serves parent-state `eth_getProof`, then resume original replay from the existing bundles. Do not run counterfactuals unless an original replay matches and the parent-root scope sidecar is verified.

## Cached single-case resume — 2026-10-28

Status: `DONE` for one case's original and counterfactual replay; `PARTIAL` for the 30-case pilot. Case `RIS_54e54944d6ca_f11ebe5e` (block 12,969,206, adjacent stratum) was selected from the existing 30-case sample because its old cache had executed 154/170 transactions, leaving the fewest remaining transactions. This resume priority is based on cache progress and does not change the sample or establish attack labels.

No configured private archive endpoint or local node was available. Public MEVblocker and BlastAPI both passed short proof/code checks at the exact parent root. Resuming with the old 1,010-entry witness and a 5,000-new-request cap needed only 208 additional requests. The original matched 170/170 transactions, and an offline original reproduction also matched 170/170 with zero new RPC calls. The new witness has 1,218 entries and preserves all old entries.

Only after that original match and a checksum-verified scope sidecar, an offline remove-suspects branch removed exactly the candidate hashes at indices 0 and 2. All 168 retained signed transactions executed in their original order: 167 succeeded, one reverted. Victim status remained 1; gas changed from 92,526 to 102,942. Log-derived output changed from 12639104034209435234002190325 to 13269089077748042865741952580 raw units, a delta of 629985043538607631739762255 (+4.9844122%). The branch used zero new RPC calls.

Current replay counts are **1/30 original matched and counterfactual executed**, with **29/30 original replays still inconclusive**. Independent balances, full economics, end-of-block root/consensus, ownership/intent, and final sandwich criteria remain uncertified; the research verdict stays `INCONCLUSIVE`. This records completion of the replay stage for one case, not final scientific certification.

Evidence: [single-case report and offline commands](pilot-case-resume-2026-10.md), [resume manifest](../data/manifests/RIS_54e54944d6ca_f11ebe5e.resume-20261028T095235Z.json), [current aggregate](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T095235Z.json), and [updated 30-case snapshot](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T095235Z.jsonl). Bundle/run checksums, preservation of cached entries, the retained hash/index sequence, and offline replay reproduction were checked. No application code changed and no unit tests were run for this data/replay task.

## Remaining 29-case batch resume — 2026-10-28

Status: `DONE` for all remaining 29 case attempts and their audits; `PARTIAL` for final scientific certification. The [checkpoint plan](../data/raw/pilot-resume-20261028T102036978724Z/plan.json) fixes the 29 case IDs, input checksums, and a shared 5,000-new-witness-request cap per case across original and counterfactual stages. Two workers used separate RPC clients. Each replay wrote an immutable stage checkpoint before the next gate; ten transient RPC failure stages recovered from saved witnesses using only unspent budget. One setup MemoryError recovered with a closed-cache offline retry under one worker, adding zero RPC requests. The original orchestration source and its resource-retry revision are [archived by hash](../data/manifests/pilot-resume-code-snapshots-20261028T120555Z.json).

The [batch runner](../scripts/resume_pilot_batch.py) requires a matched original plus offline original reproduction and a matching parent-root scope sidecar before removal. An online counterfactual must reproduce offline before being marked complete. The [report generator](../scripts/report_pilot_resume.py) audits checkpoints, predecessor witness hashes, stage gates, budget counts and retained transaction order, then records per-stratum counts. The [supplementary scoped decoder](../scripts/scoped_output.py) matches output to the Router calldata recipient; native ETH additionally requires the pinned Router02 runtime and matching WETH Transfer/Withdrawal. It checks the decoded original against scope receipt evidence. Incomplete/invalid branches, victim reverts and ambiguous evidence have no delta; log-derived gross output remains distinct from independent balances.

Engineering validation: **87 tests passed in 8.861 seconds**, with mocked/fixture evidence and no historical dataset or live RPC used by the tests. The [validation record](validation-pilot-batch-20261028T120555Z.json) pins script/test hashes. Artifact audits verify all source/run hashes, exact witness predecessor reuse, request caps, stage gates and retained transaction sequences.

Current totals, including the previously resumed case:

| Stratum | Cases | Original matched/offline | Complete offline branch | Protocol-invalid branch | Comparable scoped output |
|---|---:|---:|---:|---:|---:|
| adjacent | 10 | 10 | 10 | 0 | 10 |
| background_same_pool_swap | 10 | 10 | 10 | 0 | 10 |
| disagreement_revert_ambiguous | 10 | 10 | 9 | 1 | 9 |
| Total | 30 | 30 | 29 | 1 | 29 |

All 6,376 original transaction receipts match. The 29 valid branches execute 6,080 retained signed transactions in original order. The batch of 29 newly resumed cases used 19,177 new logical witness requests, median 582 and maximum 1,406 per case; each stayed below its shared 5,000 cap. The one invalid branch, `RIS_cbc566ae5cb2_f9382bce`, stops before original index 107: the proven parent nonce is 12159, the retained transaction is signed with 12160, and the transaction using 12159 was removed at index 11. No repair or output delta is applied to that branch.

The supplementary scoped decoder compares 22 ERC-20 outputs and seven native-ETH outputs using exact event amounts/order, the calldata recipient and pinned runtime/parent anchors. It agrees with all 21 output comparisons available from the original backend, and resolves that backend's seven native-ETH and one alternate-recipient omissions. These are conditional log-derived routed outputs; independent balances, full economics, ownership/intent, consensus/end-state root and final sandwich criteria remain unchecked. All final research verdicts remain `INCONCLUSIVE`.

Evidence: [batch report](pilot-batch-20261028T120700493441Z.md), [current aggregate](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json), [30-case JSONL](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl), [case CSV](../data/manifests/pilot-replay-summary-20261028T120700493441Z.csv), [initial batch run](../data/manifests/pilot-resume-run-20261028T120341270500Z.json) and [resource retry run](../data/manifests/pilot-resume-run-20261028T120611206267Z.json). Earlier snapshots and failed attempt reports are preserved.

The [final artifact audit](../data/manifests/pilot-replay-final-audit-20261028T121335Z.json) is `PASS`: 30 unique cases, 30 checksum-valid bundles, 30 zero-RPC offline original reproductions, all request caps valid, and verified report/CSV/code/test hashes and local documentation links. It also preserves hashes for the earlier RPC and memory-error stages.



## Nonce-gap victim-prefix follow-up - 2026-10-28

Status: `DONE` for the scoped prefix-output check; `PARTIAL` for a complete branch. The full pilot remains 29/30 protocol-valid remove-suspects branches. For `RIS_cbc566ae5cb2_f9382bce`, the victim transaction at index 99 succeeded before the nonce gap at index 107. The replayed prefix output is recorded separately from full branches; it does not change the 9/10 ambiguous-stratum complete-branch count. No nonce repair or additional transaction removal was performed. See the [case follow-up](pilot-case-nonce-gap-followup.md) and its hash-pinned [JSON sidecar](../data/manifests/RIS_cbc566ae5cb2_f9382bce-partial-victim-prefix-20261028.json).



Victim-output coverage is now **30/30 through the registered victim horizon** (index 0 through the victim), while complete protocol-valid full-block branches remain **29/30**. The invalid case's victim succeeded before the later nonce gap. See the separate [victim-prefix CSV](../data/manifests/pilot-victim-output-prefix-summary-20261028.csv) and [aggregate](../data/manifests/pilot-victim-output-prefix-aggregate-20261028.json); these do not overwrite the audited full-branch snapshot.


## Victim-boundary balances and economics — 2026-10-28

Status: **DONE** for victim-boundary measurements; **PARTIAL** for final scientific conclusions. All 30 original and remove-suspects victim horizons have complete state-derived balance observations. Output balance changes match scoped replay logs in 30/30 on each side; input spends match signed amounts in 30/30; native sender balance changes reconcile with transaction value and victim gas in 30/30; and all observed outputs meet Router `amountOutMin`. Parent-root token runtime hashes match for all applicable ERC-20 input/output balance checks. Full-block-valid remove-suspects branches remain 29/30; the nonce-gap case is measured only through its successful victim at index 99.

Across the 30 within-case output comparisons, 29 counterfactual victim outputs are larger and one is lower by 0.034048%; unweighted median relative change is +1.902636%. These different token outputs are not combined into a common-value total. Victim gas fees in the sample sum to 0.4006090122416 ETH original and 0.4443068730416 ETH at the counterfactual victim horizons; the latter includes the one prefix-only branch. The balance observations come from the same proof-backed EVM replay, not an independent client. No common numeraire, complete portfolio accounting, attacker ownership/profit, intent, victim loss, or sandwich classification is established; verdict stays `INCONCLUSIVE`.

See the [victim economics report](pilot-victim-economics-20261028T132550546202Z.md), [per-case JSONL](../data/manifests/pilot-victim-economics-cases-20261028T132550546202Z.jsonl), [summary CSV](../data/manifests/pilot-victim-economics-summary-20261028T132550546202Z.csv), and [aggregate](../data/manifests/pilot-victim-economics-aggregate-20261028T132550546202Z.json). The batch reused saved bundles and branch-specific witnesses offline with zero new witness RPC calls.


## Published baseline reproduction and research-gap decision — checkpoint trước T-RACE batch, 2026-10-28

Status at this earlier checkpoint: **PARTIAL** for Phase 2 baseline reproduction; **NO-GO** for a Phase 4 novelty/method claim. This status is superseded for the documented Phase 2 scope by the completed T-RACE batch below. The script [`reproduce_remeasuring_structure.py`](../scripts/reproduce_remeasuring_structure.py) checks Algorithm 4 structural predicates from Remeasuring on the preselected front/victim/back triple in each of the 30 pilot cases. All 30 pass chronology, shared-sender-or-recipient, and swap-direction conditions; 29 share a sender and all 30 share a recipient. This is not precision/recall or independent detector validation because the triples were selected by the pilot.

The paper's profitability stage was not reproduced: available bundles do not include transaction execution traces and the complete per-address balance/path-valuation inputs. The Remeasuring method also identifies sandwich structure/profitability rather than replaying a block after removing suspects, so it is not a same-intervention replay baseline. Lechner's reviewed TOD method reorders transactions, likewise a different intervention. These differences are recorded instead of interpreting them as baseline failures.

The Phase 3 decision is **NO-GO for claiming a research gap or starting a new Phase 4 method** because no same-condition baseline failure or meaningful excluded case group has been established, prior work has not been fully reproduced under the project's intervention, and attacker linkage/complete net economics/final criteria remain open. The nonce-gap case is recorded as an intervention-dependent protocol-validity outcome, not a replay-engine failure. Next gate: pin a baseline that answers the same intervention question or explicitly define a separate comparison; preregister actor/asset-flow/cost criteria and independent labels; reopen Phase 4 only if the bounded evidence gate in the [decision memo](research-gap-decision-2026-10.md) is met.

Artifacts and exact reproduction command are listed in the [baseline report](baseline-reproduction-20261028.md). Aggregate SHA-256 is recorded in [`remeasuring-structural-aggregate-20261028T140317778696Z.json`](../data/manifests/remeasuring-structural-aggregate-20261028T140317778696Z.json). All final case verdicts remain `INCONCLUSIVE`.


## Locked comparison question and separate reorder protocol — 2026-10-28

The `remove-suspects-v1` question and outcome rules are now locked in [`comparison-question-2026-10.md`](comparison-question-2026-10.md). The current full-block `actual-v1` replay is an internal reference, not a published method baseline. A bounded source review now records related counterfactual literature: Qin et al.'s generalized replay replaces/clones an unconfirmed transaction to front-run it; Lechner's TOD method reverses a transaction pair using state changes; The Origins of MEV attributes atomic-arbitrage opportunity creation by replaying the arbitrage transaction at alternate positions; and the block permutation study measures protocol/gas outcomes under wider permutation sets. Their interventions and target outcomes differ from removing two included suspects and measuring the victim horizon. No direct same-condition baseline was identified within this review; this is not an exhaustive absence claim.

The separate [`reorder-v1` protocol](reorder-v1-protocol.md) defines a full-EVM swap of the front/victim transaction slots, preserves every signed transaction and records protocol-invalid orderings without repair. It is `SPECIFIED`, not implemented or run, and is not a faithful replication of Lechner's state-delta algorithm. The two interventions must retain separate datasets and reports. At this earlier checkpoint no new historical result had been generated; the later T-RACE batch is documented below.


## Initial Lechner/T-RACE trace-access attempt - superseded, 2026-10-28

This first attempt was **BLOCKED before execution** because the endpoints first tested did not return the needed historical traces. The chosen adjacent pair is the registered front suspect at block index 0 and victim at index 1 in `RIS_c07b0eb6160c_7bde526c`, block 12,943,900. This attempt is superseded by a later dRPC run of all 30 pairs; its historical traces and status remain preserved. See the [final reproduction report](lechner-tod-pilot-20261028.md) and [completed batch manifest](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.json).

The official implementation at `t_race` commit `0bab1e907c0c70a01473c0201fd460851cfeeea9` depends on `tod_checker` commit `94b9b4ebb37ad110a3befcf9776dc3abcc82a618`. Its state-delta method needs `debug_traceBlockByNumber` with `prestateTracer` diff mode and historical `debug_traceCall` state overrides. The endpoints first tested rejected or did not expose tracing. dRPC later returned the required historical responses, allowing the completed batch documented below. The early failed attempt itself produced no method outcome and is not interpreted as a baseline failure.

## Lechner/T-RACE 30-case reproduction — 2026-10-28

Status: **DONE for the bounded related-baseline reproduction; Phase 2 DONE (scoped pilot/baseline scope); Phase 3 remains NO-GO.** The pinned T-RACE and `tod_checker` code was run for the registered front/victim pair in each of the 30 cases using `tod_method=overall`. All 30 returned `TOD`, with 10/10 in each of the adjacent, background-same-pool-swap, and disagreement/revert-ambiguous strata. The T-RACE attacker-gain-and-victim-loss property was true in 1/30; its approximation was true in 0/30. These are pair-order-dependence outputs, not project sandwich verdicts.

The adapter kept the pinned source checkouts unchanged and addressed provider-specific trace representation: it normalized unsupported `codeHash` metadata, padded state-override storage words, and supplied canonical block-trace sender balance deltas to the affordability gate when dRPC `debug_traceCall` omitted gas fees. Audit found 6,686 code hashes verified against bytecode and nine all-zero codeHash placeholders without code; no nonzero code hash was dropped without bytecode. The 29 normal-call/block fee-delta mismatches and all raw responses are retained and disclosed.

The second-pass audit is `PASS`: 30 unique results, all case/scope/original/bundle hashes valid, 30 ordered block traces matching bundled transactions, 270 pair trace calls for the registered block/pair, 300 checksummed trace captures, and 240 checksummed output files. Reproduce with `uv run --frozen python scripts/run_lechner_tod_batch.py --run-id lechner-tod-pilot-20261028T151700Z-fixedgas`, then `uv run --frozen python scripts/audit_lechner_tod_batch.py --run-id lechner-tod-pilot-20261028T151700Z-fixedgas`. See the [full report](lechner-tod-pilot-20261028.md), [manifest](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.json), and [audit](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas-audit.json).

T-RACE reverses a pair; the project removes suspect transactions. They remain separate questions. No same-intervention baseline failure, sandwich label, ownership/intent, full attacker economics, or victim-loss claim is established. Phase 2 is marked done for the published related-baseline reproduction and pilot deliverables, while the bounded review's lack of a direct remove-suspects published comparator remains explicit. All final project verdicts remain `INCONCLUSIVE`.

## Phase 3 bounded review and labeling protocol — 2026-10-28

Status: **DONE for the bounded prior-art/nonce-gap/criteria review; NO-GO for a Phase 4 novelty or method claim.** The search identified a close removal/re-execution concept in the Bend-MEV PRD, but no runnable published-method baseline in the public repository at review time. Therefore, the broad removal/replay idea is not claimed as novel; no exhaustive absence or prior-method failure is claimed. See the [review report](phase3-gap-review-20261028.md).

The [labeling and evaluation protocol v1](labeling-protocol-2026-10.md) is frozen for a future independent holdout (SHA-256 `8488db7fd4c0d51b6c1cc11c4e1e5bcaac4aad9038b3ad03cb71415691311801`). It requires blinded double adjudication and separates scope, structural pattern, account/entity link, complete asset flow, net economics, and victim effect. The sampling frame combines external candidates with random/time-stratified blocks so candidate-only results do not masquerade as prevalence or recall estimates. No new independent labels were created. The existing pilot was already inspected and is not a confirmatory test set.

Nonce-gap root cause was checked against the signed block bundle: removing index 11 removes sender nonce 12,159; the same sender's retained index-107 transaction is signed with nonce 12,160. Since the victim at index 99 already succeeded, the case remains comparable through the victim horizon even though the full branch is protocol-invalid. This is a valid intervention outcome, not a replay failure, and one curated case does not establish an excluded research population. See the [case follow-up](pilot-case-nonce-gap-followup.md) and [sidecar](../data/manifests/RIS_cbc566ae5cb2_f9382bce-partial-victim-prefix-20261028.json).

Next gate: size an independent holdout by power/precision, keep actor/pool/block clusters separated, obtain blinded labels under protocol v1, and measure nonce-dependency incidence in that same registered sample. All current project verdicts remain `INCONCLUSIVE`.

## Independent holdout design and source feasibility — 2026-10-29

The sample-size design is recorded in [holdout-design-20261029.md](holdout-design-20261029.md). For candidate precision 0.90 versus threshold 0.85, exact one-sided binomial power at alpha 0.05 reaches 0.811 with 281 completed independent cases (critical count 249). The primary random-block arm targets 385 completed independent cases for overall nonce-dependency precision (95% Wilson margin ≤5 percentage points), allocated 129/128/128 across strata; enroll 482 with a 20% reserve. The separate external-candidate arm targets 97 completed per stratum (95% Wilson margin ≤10 percentage points), or 291 total; enroll 366. Combined planning target: 676 completed / 848 enrolled across both arms. The independent unit is a connected block/signer/pool component; clustering can increase the raw number required.

The repeatable frame audit and seeded external-source selection are [`prepare_holdout_frame.py`](../scripts/prepare_holdout_frame.py), [`holdout-external-feasibility-20261029.json`](../data/manifests/holdout-external-feasibility-20261029.json), and its [14-case selection key](../data/manifests/holdout-external-feasibility-20261029.jsonl). After excluding pilot-linked blocks, signers, pools, and transaction hashes, 1,534 Rolling-in-the-Shadows candidate rows remain but form only 14 connected components. One case was sampled from each component with seed 20261029: 7 adjacent, 1 background-same-pool, and 6 disagreement/revert/ambiguous. This is a feasibility selection, not a powered holdout. None of its 14 selected token paths is fully in the current source-reviewed registry. Across the remaining 1,534 rows, only one path is registry-eligible, so this source cannot satisfy the independent scope/sample quotas.

The source audit found no suitable external gold labels. SandWatch links its dataset through external Drive folders and says its benchmark comparison derives from EigenPhi; licensing and row-level pre-Merge suitability were not verified. The Industrial-Scale MEV repo's dataset is a 1,988,261,477-byte Git LFS object and the repository has no declared license. Neither is used as ground truth. Details and source links are in the holdout design report.

A new random-block scan was registered with seed 20261029 over ten disjoint 1,000-block windows in the pre-Merge range `[13,171,667, 14,000,000)`, outside both the inspected pilot blocks and the pinned Rolling shard block range. Its final outcomes are recorded in the later **Holdout feasibility outcomes** section below. The prior outside-detector RPC scan has one scope-verified candidate and remains too small for inference.

No blinded human labels or confirmatory nonce-dependency estimates have been produced. The feasibility screen has one evaluable nonce-gap case and one additional unknown; it cannot support a rate estimate. Blinded double annotation requires two different human reviewers; a single assistant cannot create independent labels by reviewing the same case twice. Phase 4 remains **NO-GO** pending the powered sample, independent annotations, and per-stratum estimates.

## Holdout feasibility outcomes and reviewer packets — 2026-10-29

The sample-size targets remain 281 completed independent candidates for the exact precision-power test (`p0=0.85`, `p1=0.90`, one-sided `alpha=.05`, power `.80`; reject at `k≥249`), and 385 effective independent cases for an overall 95% Wilson margin of at most 5 percentage points on nonce dependency. The separate external-candidate arm requires 97 completed cases per stratum for a ±10-point target. The combined planning target is 676 completed / 848 enrolled. These targets and assumptions are in the [holdout design](holdout-design-20261029.md).

The random-block scan processed 178,569 Swap logs and yielded five candidates. One scope-passed case is in a pilot pool; four remain scope-unverified. **Zero** new pilot-independent scope-qualified components were found, so the primary precision/power arm has not started. Exact scan windows, checksums, and candidate manifests are preserved in [`rpc-candidate-run-20261028T173623Z_fe363d1d.json`](../data/manifests/rpc-candidate-run-20261028T173623Z_fe363d1d.json).

In the external feasibility arm, two scope-qualified cases were screened from pilot-excluded Rolling source components in distinct blocks, signers, and pools. The source itself also contributed to the pilot, so case-level separation does not establish source-level independence. One adjacent case has a matched 244/244 original replay; its exact removal branch becomes nonce-invalid at original index 9 after the victim succeeds at index 7. Removed sender nonces 73,911 and 73,912 are needed by the retained transaction signed at 73,913. The victim-prefix output difference is `+5,102,973` raw WBTC units (`+0.499976%`) from logs; this is neither a full-block branch result nor an independently valued harm measure. In the other, ambiguous-stratum case, scope passed but original replay and its offline-witness retry ended `MISSING_STATE`; no counterfactual was opened. A larger-budget online retry emitted no terminal report before it was stopped. Therefore the same-sample stratum ledger is: adjacent 1/1 dependency among one evaluable case; background 0 qualified cases; ambiguous 0 evaluable / 1 unknown. This is not a rate estimate. See [`nonce-dependency sidecar`](../data/manifests/RIS_d1b229219c1d_72678b9b.nonce-dependency.json) and the [holdout report](holdout-design-20261029.md).

The machine-readable same-sample stratum ledger and interval are [`holdout-nonce-dependency-20261029.json`](../data/manifests/holdout-nonce-dependency-20261029.json).

Four role-unlabeled reviewer packet folders are prepared for the two feasibility cases, with separate blind IDs and blank forms for reviewers A and B. They omit source labels, role assignment, predictions, replay outputs, and nonce results; public transaction identifiers can still permit recognition. There are **no human labels yet**, so agreement and adjudication cannot be reported. The custodian mapping and checksums are in [`review-packets-20261029-v1`](../data/research/holdout-2026-10/review-packets-20261029-v1/). These are feasibility packets, not a powered independent holdout. **Phase 4 remains NO-GO.**

## Holdout source, scope, and leakage audit — 2026-10-29

Status: **PARTIAL; no new independent in-scope case reached original replay.** The registered expansion requested 25 non-overlapping 1,000-block windows (seed `20261030`) in `[13,171,667,14,000,000)`, but the public RPC stopped making progress after five windows. Those windows contain 75,988 Swap logs and 13 candidates (3 background, 10 ambiguous, 0 adjacent); count that batch as 5/25. A second five-window batch (seed `20261031`) in `[14,000,000,14,500,000)` completed with 60,100 logs and one candidate. A third five-window batch over `[14,500,000,15,000,000)` used 100-block log chunks, processed 58,141 logs, and found zero candidates. Together with the original ten-window scan, the feasibility work covers 25,000 sampled blocks and 372,798 Swap logs, yielding 19 rows across four random-block batches. Exact batches: [`first expansion`](../data/raw/20261028T183751Z_public_rpc_v2_fe363d1d/manifest.json), [`second expansion`](../data/raw/20261028T185606Z_public_rpc_v2_a869051f/manifest.json), [`zero-yield chunked scan`](../data/manifests/rpc-candidate-run-20261028T191110Z_d0b672ff.json), and [combined component audit](../data/manifests/rpc-holdout-feasibility-combined-v1-20261029.json).

After pilot exclusion, 18 USDC rows remain in one shared-pool component, and one ordinary-token scope-pass row is excluded for sharing a pilot pool. The 18 USDC candidates all use parent-state implementation `0xa2327a938febf5fec13bacfb16ae10ecbc4cbdcf`, code hash `0x10d68f9bb2ba9f5e9163cadc4a3446be0c6b2ab8b1b65079e79dcd94a6dc329c`. Sourcify exact-match runtime bytes equal the saved parent-state witness. Archived source identifies FiatTokenV2.1; `transfer`/`transferFrom` have pause and blacklist guards, so all 18 are out of scope under the frozen ordinary-transfer rule. Combined component audit: [`combined-v1`](../data/manifests/rpc-holdout-feasibility-combined-v1-20261029.json). Source proof and dispositions: [`USDC source manifest`](../data/research/token-sources/usdc-implementation-a232/manifest.json), [`18-case disposition`](../data/manifests/rpc-holdout-scope-disposition-20261029-v2.jsonl), and [summary](../data/manifests/rpc-holdout-scope-disposition-20261029-v2.json).

Consequently the primary holdout currently has 0 eligible independent cases and 0 completed labeled units. No original replay or counterfactual was opened for these out-of-scope cases. The external arm still has only 14 pilot-excluded Rolling-in-the-Shadows components, with source-level overlap against the pilot; no independent labels or two-person blinded reviews exist. The 385-primary / 291-external completed targets remain unchanged. See the detailed [holdout feasibility audit](holdout-feasibility-audit-20261029.md). Phase 4 remains **NO-GO**.
