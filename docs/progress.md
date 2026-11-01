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

## Seeded 500-window continuation and first independent case — 2026-10-29

This follow-up supersedes the zero-eligible result above for the extended `20261030` scan. Five hundred checkpointed, disjoint 1,000-block windows covered 500,000 sampled blocks and 1,770,319 Swap logs. After pilot block/signer/pool/transaction exclusions and component sampling, one WBTC/WETH adjacent case passed the frozen scope gate: `RPC13540927_329a3d1b`. The selected case has no audited overlap on those four keys. The batch, frame, and case evidence are linked in the [holdout audit](holdout-feasibility-audit-20261029.md) and [case manifest](../data/manifests/rpc-holdout-case-RPC13540927_329a3d1b-20261029.json).

The original full-block EVM replay matched all 494/494 transactions on the 5,000-cap retry (the initial 1,000-cap attempt stopped at `MISSING_STATE`). Only after that match and a parent-root recheck, the remove-suspects counterfactual replayed the other 492 signed transactions in original order. At this initial report cut, native-ETH output and victim-boundary balances had not yet been postprocessed; the dated **Extended scan and machine outcome reconciliation** below resolves those machine-measurement gaps. The case is still not a completed confirmatory unit, and these measurements do not establish ownership, intent, attacker profit, or sandwich classification.

Two separate blind packet folders with unrelated IDs are ready at [`review-packets-rpc-primary-20261029-v2`](../data/research/holdout-2026-10/review-packets-rpc-primary-20261029-v2/). They must go to two different reviewers; no returned human labels exist yet. Current contribution toward the registered targets is 0 completed/labeled units: 385 primary and 291 external are still unmet. The external candidate source also remains source-overlapping with the pilot. Precision/power evaluation on holdout labels and nonce-dependency rate estimation have not started; Phase 4 remains **NO-GO**.

## Extended scan and machine outcome reconciliation — 2026-10-29

Seed `20261032` completed 100 1,000-block windows in `[15,000,000,15,537,394)`; the four-pool source/runtime-reviewed filter returned 1,447 Swap logs and zero candidates. Seed `20261033` added 100 windows in `[14,000,000,15,000,000)`, returning 1,423 logs and zero candidates. It overlapped earlier exploratory windows in three window pairs / 1,192 blocks, but no prior candidate fell in those intersections. Checkpoints and scanner reports: [`seed 20261032 raw manifest`](../data/raw/20261029T062035Z_public_rpc_v2_3570d155/manifest.json), [`seed 20261032 checkpoint`](../data/raw/20261029T062035Z_public_rpc_v2_3570d155/checkpoint.json), [`seed 20261032 candidate manifest`](../data/manifests/rpc-candidate-run-20261029T062519Z_aa35ba46.json), [`seed 20261033 raw manifest`](../data/raw/20261029T063225Z_public_rpc_v2_3706cb1a/manifest.json), [`seed 20261033 checkpoint`](../data/raw/20261029T063225Z_public_rpc_v2_3706cb1a/checkpoint.json), [`seed 20261033 candidate manifest`](../data/manifests/rpc-candidate-run-20261029T063334Z_3706cb1a.json), and [window-overlap audit](../data/manifests/rpc-scan-overlap-audit-20261029T063334Z.json). The two batches added 200,000 sampled blocks, with no scope, replay, or reviewer unit added.

The first independent WBTC/WETH case is now complete through the machine-measurement stages. The scoped native-ETH decoder agrees with proof-backed victim-boundary balances: original output `95.968655299301416732 ETH`, remove-suspects output `96.448478853865990818 ETH`, gross delta `+0.479823554564574086 ETH` (`+0.49997945%`). The same account's net balance delta after victim gas is `+0.478298512563574086 ETH` in the remove-suspects branch relative to original; counterfactual victim gas is higher by `0.001525042 ETH`. WBTC input spends and both gas/balance observations reconcile; both outputs exceed `amountOutMin`. Evidence: [scoped output](../data/manifests/RPC13540927_329a3d1b.scoped-output.json), [economics case](../data/manifests/pilot-victim-economics-cases-20261029T062724539789Z.jsonl), and [aggregate](../data/manifests/pilot-victim-economics-aggregate-20261029T062724539789Z.json).

The case-wise nonce report is `NOT_PROTOCOL_INVALID`: the remove-suspects branch did not hit a nonce/protocol-validity failure. One case cannot estimate a dependency rate. This remains an intervention-specific output effect, not evidence of sandwich intent, common ownership, attacker profit, or a complete victim-loss measure. See the corrected [primary-arm nonce sidecar](../data/manifests/RPC13540927_329a3d1b.nonce-dependency-v3.json). Two human reviewers still need to return independent blind labels; no holdout labels exist. Confirmatory completed counts remain 0/385 primary and 0/291 external, and Phase 4 remains **NO-GO**.

## Seed 20261034 continuation and pool-event comparison protocol — 2026-10-29

The next 100-window public-RPC scan sampled 100,000 blocks and collected 4,427 Swap logs from four reviewed pools. One candidate passed scope, but `RPC13079247_db957fa3` shares a signer with the pilot and was excluded before original replay. This adds no independent case. Raw data, checkpoint, scanner manifest, and the signer-overlap audit are linked in the [holdout feasibility audit](holdout-feasibility-audit-20261029.md).

The full-EVM versus fixed-input pool-event comparator is now specified prospectively as internal `pool-event-v1`; the exact-binomial plan requires 169 effective, independent, baseline-supported comparable cases for the 5%-versus-10% disagreement scenario (212 enrollment with a 20% reserve). The first exploratory run used log-inferred reserves. A later parent-root proof and rerun produced the same 0 bps method difference, but this pre-protocol case is still excluded from confirmation. Earlier public RPC attempts failed; the default BlastAPI endpoint later supplied the required proof. Protocol and sample calculations: [protocol](pool-only-comparison-protocol-20261029.md) and [calculation output](../data/manifests/pool-event-v1-sample-size-20261029.json). Phase 3 novelty and Phase 4 remain **NO-GO**.
# Major-venue literature check — 2026-10-29

The supplemental review covered official/publisher and author primary sources from IEEE S&P 2021/2022, USENIX Security 2023, Financial Cryptography 2024, ACM CCS 2024, NDSS 2026, ACM Transactions on the Web 2026, Springer, and related recent preprints. The exact locked treatment was not found as a peer-reviewed direct comparator in this bounded screen, but the broader components are established prior art: S&P sandwich modeling and replay, FC reordering-slippage economics, NDSS sandwich-bundle EVM simulation, and a direct remove/re-execute concept in the Bend-MEV PRD. The current conclusion is **no novelty claim**. A possible measurement paper must show an independent, consequential difference between full signed-transaction replay and aligned swap-only/pool-state counterfactuals. The [review report](phase3-major-venues-review-20261029.md) records search limits, intervention alignment, and source links.

The nonce-gap case remains one curated observation; the sole independent scope-pass case did not produce a nonce-invalid branch. There is no incidence estimate. The blinded-label protocol is frozen, but human labels remain unavailable and holdout targets remain 0/385 primary and 0/291 external completed units. Phase 4 stays **NO-GO**.

The internal prospective `pool-event-v1` protocol now freezes the fixed-input CPMM baseline, paired output endpoint, 100 bps materiality threshold, invalid/non-comparable handling, and sensitivity checks. It is not externally time-stamped. Exact one-sided binomial planning for q=5% versus q=10% at alpha=0.05 and 80% power gives 169 effective independent comparable cases (212 enrolled with a 20% reserve). A stratified reuse of the existing holdout design needs a design-based power calculation; the existing 385 target contributes only if at least 169 independent, proof-supported cases are comparable.

The exploratory implementation was applied to `RPC13540927_329a3d1b`. The pool-event output and full-EVM removal output both equal `96.448478853865990818 ETH`; their difference is 0 bps at the 100 bps materiality threshold, and both predict satisfaction of `amountOutMin`. The original pair-event path reproduced the observed victim output and Sync reserves. Starting reserves were reverse-inferred from first in-block Sync/Swap events, not read from a parent storage proof, so this is a script feasibility observation only and the case remains excluded from confirmation. See [protocol](pool-only-comparison-protocol-20261029.md), [sample-size output](../data/manifests/pool-event-v1-sample-size-20261029.json), [exploratory result](../data/manifests/RPC13540927_329a3d1b.pool-event-v1-exploratory.json), and [runner](../scripts/compare_pool_event_baseline.py).

## Parent proof, pool-event feasibility result, and continued scanning — 2026-10-29

Status: **PARTIAL** — parent proof and proof-backed comparator are complete for one feasibility case; the new scans add no independent replay unit, and human review remains pending.

The historical-proof blocker is resolved for `RPC13540927_329a3d1b`. The default public BlastAPI RPC supplied `eth_getProof` for the pair's canonical slot `0x8`; the proof verifier checked the account and storage trie against the pinned parent state root, and the proven code hash matched the scope gate. The initial run exposed and fixed a type mismatch in `prove_v2_parent_reserves.py`. Proof and witness: [local raw proof directory](../data/raw/20261029T081004Z_RPC13540927_329a3d1b_parent_reserves/); versioned summary: [reserve manifest](../data/manifests/RPC13540927_329a3d1b.parent-reserves.json).

Only after this proof was verified did the pool-event comparator run. It also required the already matched 494/494 original replay and completed full-block removal branch. It reproduced the original pair's two-swap path; pool-event and full-EVM removal both output `96.448478853865990818 ETH` for the victim (`0` bps difference), and both pass `amountOutMin`. The machine result is proof-backed but explicitly `PROOF_BACKED_EXPLORATORY_EXCLUDED`: the case was examined before v1 was frozen and is not confirmatory. [Result](../data/manifests/RPC13540927_329a3d1b.pool-event-v1-proof-backed-exploratory-v2.json).

Eight more seeded batches sampled 99 non-overlapping 1,000-block windows and 981 Swap logs across gaps in prior scanner manifests. They yielded zero candidates and no new scope/replay units. The overlap audit found no intersection with 820 prior unique windows or among the new 99 windows: [audit](../data/manifests/rpc-scan-overlap-audit-20261029T081939Z.json). Across all recorded scans the running total is 899,000 sampled blocks; the 385-primary / 291-external targets and human labels remain unmet. The two blind folders for the feasibility case are already prepared, but no reviewer identities or completed forms have been supplied. Phase 3 novelty and Phase 4 remain **NO-GO**.

## Source expansion and seed 20261043 pilot-independent feasibility case — 2026-10-29

The ordinary-transfer registry is now at version `2026-10-29.3` with 22 tokens. Sourcify API v2 source/runtime snapshots and manual transfer reviews were added for LINK, SUSHI, YFI, COMP, CRV, ZRX, and BAT. Their ordinary transfers move the requested amount; COMP also writes vote checkpoints. AAVE remains excluded because its address is an upgradeable proxy whose implementation is not resolved by the current gate; BAL remains excluded because its runtime has unresolved immutable transformations. Source evidence and exclusions are under [`data/manifests/`](../data/manifests/) and [`data/research/token-sources/`](../data/research/token-sources/).

The seed `20261043` scan used the pre-expansion registry snapshot version `2026-10-29.2` and 14 pilot-excluded reviewed pools. It completed 100 disjoint 1,000-block windows across pre-Merge history, collecting 3,641 Swap logs. Its [overlap audit](../data/manifests/rpc-scan-overlap-audit-20261029T091231Z.json) found zero intersections with 919 unique prior windows; total unique sampled coverage is now 1,019,000 blocks. The scan found two scope-verified candidate rows. Both joined one pool-connected component; after pilot block/signer/pool/hash exclusion, the frame selected one unit: `RPC15016908_9241c5a7`, YFI/WETH, block 15,016,908, ambiguous stratum. The [frame](../data/manifests/rpc-holdout-seed-20261043-v1.json), [audit](../data/manifests/rpc-holdout-seed-20261043-v1-audit.jsonl), and [scanner run](../data/manifests/rpc-candidate-run-20261029T091231Z_b4d493b1.json) preserve selection and source hashes.

The selected case's full-block bundle contains 342 transactions and 354 checksum-verified files. The original replay matched all 342 transactions; only then was the full-block remove-suspects branch run. The branch completed all 340 retained transactions, but the victim at index 57 reverted with `UniswapV2Router: INSUFFICIENT_OUTPUT_AMOUNT`. Its output therefore has no paired delta. A victim-boundary replay reconciled original balances and gas; branch balances show the reverted input/output transfers rolled back while gas was paid. Parent slot-8 reserves were separately proven against the pinned root. See the [case audit](../data/manifests/RPC15016908_9241c5a7.feasibility-audit.json), [economics row](../data/manifests/pilot-victim-economics-cases-20261029T094522634155Z.jsonl), [proof-backed reserves](../data/manifests/RPC15016908_9241c5a7.parent-reserves.json), and [pool-event feasibility record](../data/manifests/RPC15016908_9241c5a7.pool-event-v1-feasibility.json).

The pool-event recurrence reproduced both original pair swaps from the verified parent reserves. Its remove-suspects quote is below `amountOutMin`, consistent with the decoded full-EVM revert, but the paired comparator was correctly not run because the EVM victim failed. The case-wise nonce audit returned `NOT_PROTOCOL_INVALID`. Two role-blind packets are prepared, but no reviewer identities or returned annotations exist. This external-candidate feasibility unit is not a powered/confirmatory sample and does not establish sandwich intent, ownership, victim loss in a common numeraire, or attacker profit.

No human reviewer identities or returned forms are available. Human double-blind annotation, 385 primary and 291 external completed units, external-source independence, precision/power inference, and nonce-dependency rate estimation remain incomplete. No sandwich label, victim loss, ownership, or attacker-profit claim is supported. Phase 4 remains **NO-GO**.

## Seed 20261044 primary random-block feasibility extension — 2026-10-29

The next scan used seed `20261044`, 100 non-overlapping 1,000-block windows, and the expanded token registry. It sampled 100,000 additional blocks; the window audit found no intersection with the 25 recorded prior scan manifests, bringing recorded unique sampled coverage to 1,119,000 blocks. One BAT/WETH candidate passed scope; leakage audit found no pilot block, pool, signer, or transaction overlap and selected its one-case component: `RPC14428248_87d9ea70`, block 14,428,248, `background_same_pool_swap`. See the [scanner run](../data/manifests/rpc-candidate-run-20261029T100234Z_b4d493b1.json), [frame](../data/manifests/rpc-holdout-seed-20261044-v1.json), [selection audit](../data/manifests/rpc-holdout-seed-20261044-v1-audit.jsonl), and [replay adapter](../data/manifests/rpc-holdout-seed-20261044-v1-replay-scope.json).

The full-block original matched all 178 transactions. Removing the two suspect hashes reached and successfully executed the victim at original index 2, then became protocol-invalid at index 3: a retained transaction required nonce 59,171, which was removed with the suspect transaction. The nonce audit therefore records a removal-caused nonce gap; the full-block branch remains invalid while its victim-inclusive prefix is comparable. Prefix output was `6,617,073,208,957,493,751,507` to `6,928,520,013,701,768,658,326` raw BAT units (`+4.706715%`).

The parent pair's slot-8 reserve proof was verified against the pinned parent root. The pool-event recurrence reproduced the original pair path and predicted the same victim-prefix output as full EVM (0 bps method difference; no amountOutMin disagreement). This is an exploratory method agreement, not a confirmatory result. Offline victim-boundary balances and gas reconcile on both prefixes: each spends 2 WETH, output logs match balances, both clear `amountOutMin`, and gas fees are separately recorded. There is no common-numeraire valuation, ownership, profit, loss, or sandwich label. See the [case audit](../data/manifests/RPC14428248_87d9ea70.feasibility-audit.json), [nonce/prefix audit](../data/manifests/RPC14428248_87d9ea70.nonce-dependency-v2.json), [pool-event comparison](../data/manifests/RPC14428248_87d9ea70.pool-event-v1-proof-backed-exploratory-v3.json), and [economics row](../data/manifests/pilot-victim-economics-cases-20261029T102002292454Z.jsonl).

Two separate blank review packets are prepared in [`review-packets-rpc-seed-20261044-v1`](../data/research/holdout-2026-10/review-packets-rpc-seed-20261044-v1/). No reviewers are identified and no human labels have been returned. This one feasibility case does not count toward the registered completed 385-case primary or 291-case external holdouts; Phase 4 remains **NO-GO**.

## Seed 20261045 primary random-block feasibility batch — 2026-10-29

The scan used 100 non-overlapping 1,000-block windows and excluded 26 prior scanner manifests. It added 100,000 sampled blocks, bringing recorded unique coverage to 1,219,000. Two candidates passed source/runtime scope and pilot block/pool/signer/transaction exclusions; they formed two separate components and both were selected. The [scanner](../data/manifests/rpc-candidate-run-20261029T103725Z_b4d493b1.json), [frame](../data/manifests/rpc-holdout-seed-20261045-v1.json), [selection audit](../data/manifests/rpc-holdout-seed-20261045-v1-audit.jsonl), and [machine feasibility audit](../data/manifests/rpc-holdout-seed-20261045-v1-feasibility-audit.json) preserve the run.

Both original replays matched: `RPC15098161_c92e22f2` matched 317/317; `RPC14437569_cd63e7bd` matched 316/316. In the first, remove-suspects became protocol-invalid at original index 5 because removing a transaction at index 3 created a nonce gap after the successful victim at index 4. The audited victim-prefix output increased by 1.00915443%; the full-block branch remains invalid. Parent slot-8 reserves were proven, and proof-backed pool-event v1 returned the same prefix output (0 bps difference), explicitly exploratory. In the second, the 314-retained-transaction branch completed, but its victim reverted at index 7, leaving no paired output. The nonce audit was `NOT_PROTOCOL_INVALID`; the pool-event comparator was not run.

Offline victim-boundary economics are complete for both original and counterfactual horizons. Original balance/log/input/gas checks reconcile in 2/2. The first case's counterfactual prefix also reconciles; the second case's reverted victim rolls back input/output while paying gas, so its counterfactual economics is partial and has no output delta. There is no common-numeraire valuation, victim-loss estimate, attacker ownership/profit, intent, or sandwich label. The combined rows are in [economics JSONL](../data/manifests/rpc-holdout-seed-20261045-victim-economics.jsonl) and the [summary](../data/manifests/rpc-holdout-seed-20261045-victim-economics-summary.json).

Two reviewer folders now contain two cases each with unrelated blind IDs; their four forms are blank and checksum-valid. No reviewer identities or returned labels exist. These feasibility cases count as zero toward the registered 385 primary / 291 external labeled targets; Phase 4 remains **NO-GO**. See the [full batch report](seed-20261045-feasibility-report.md) and [review packets](../data/research/holdout-2026-10/review-packets-rpc-seed-20261045-v1/).
## Seed 20261048 screening and cross-seed component audit — 2026-10-29

Seed `20261048` completed 100 disjoint 1,000-block windows using 100-block log chunks (2,279 read-only RPC calls). It found five candidates—two `background_same_pool_swap`, three `disagreement_revert_ambiguous`—and all five passed the frozen source/runtime scope gate. Seed `20261047` is a preserved partial checkpoint at 12/100 windows with zero candidates; its full planned ranges were excluded from seed 20261048. See the [screening report](seed-20261048-screening-report.md).

A combined audit across seeds `20261043`–`20261048` contains 14 mapped candidates, no pilot overlaps on block/pool/signer/transaction, and no overlap among scanned windows. The 14 candidates form five connected components; seed `20261048` adds no new component, and one of its cases shares a component with already-replayed `RPC13056927_bd6e3a7c`. These feasibility candidates do not count toward the 385-primary / 291-external labeled targets.

Correction: the seed-48 scan used an exclusion manifest whose builder read `pool` instead of the strata CSV's `pair` column. That file contained pilot pools only; prior scanner-pool overlap was therefore handled by the post-scan component audit. The correction and properly populated v2 list are recorded in the [filter correction audit](../data/manifests/rpc-pilot-and-prior-pool-exclusions-20261029-v1-correction.json) and [v2 pool exclusions](../data/manifests/rpc-pilot-and-prior-pool-exclusions-20261029-v2.json).

## Seed 20261046 replay continuation — 2026-10-29

The combined component audit shows only `RPC13026211_18474157` adds a new component in this batch. `RPC13056927_bd6e3a7c` shares its pool component with `RPC13065141_6558fa76`; `RPC14249223_d78e18b9` shares LINK/WETH with `RPC15098161_c92e22f2`; and `RPC14856486_ab75600d` belongs to an eight-case component already represented in earlier seeds. These overlaps are preserved as feasibility/robustness evidence and do not increase the independent sample count. See the [combined component audit](../data/manifests/rpc-holdout-combined-seeds-20261043-48-v2-audit.jsonl).

The COMP/WETH independent case `RPC13026211_18474157` matched its 339-transaction original replay and completed the valid 337-transaction removal branch; victim-boundary balances and gas reconcile. Its proof-backed pool-event baseline failed the original event reproduction gate, so no comparator result is reported. SUSHI/WETH `RPC13056927_bd6e3a7c` matched 463/463, completed a valid 461-transaction removal branch, and reconciled native ETH output through WETH `Withdrawal`; that case's exploratory pool-event recurrence matched the EVM output, but it is not an independent component.

LINK/WETH `RPC14249223_d78e18b9` matched 263/263 and completed all 261 retained transactions in the removal branch. The victim reverted with `INSUFFICIENT_OUTPUT_AMOUNT`; therefore there is no counterfactual output delta and no paired comparator. Its original LINK output and gas reconcile; on the branch, input value and output roll back and only gas remains. The economics script was corrected to report this as `REVERTED_GAS_ONLY_RECONCILED` instead of treating the reverted transaction's `value` as spent. See the [case evidence](seed-20261046-case3-evidence.md) and [machine economics result](../data/manifests/pilot-victim-economics-cases-20261029T131259589905Z.jsonl).

After original replay matched, the case's parent pair slot-8 reserve proof was verified against the same parent state root in 4 read-only RPC calls: 473,085.202381383613127357 LINK and 2,581.764195556620368878 WETH. The proof is available in the [reserve manifest](../data/manifests/RPC14249223_d78e18b9.parent-reserves.json); no pool-event comparison was run because the branch victim reverted.

CRV/WETH `RPC14856486_ab75600d` passed scope and has a complete block/receipt bundle, but its large connected component is not an independent unit. An original replay attempt is checkpointed at [`state-witness.json`](../artifacts/runs/20261029T131954172942Z_evm_original_910630a4/state-witness.json); it has not yet produced a terminal original report, so no counterfactual was opened. The witness checkpoint is now written periodically to preserve verified responses if an RPC run is interrupted.

Two blank, source-blinded review packets are prepared for case 3 in [`review-packets-rpc-seed-20261046-case3-v1`](../data/research/holdout-2026-10/review-packets-rpc-seed-20261046-case3-v1/). Reviewers remain unassigned and no human labels exist. The 385-primary / 291-external completed targets remain unmet; Phase 4 stays **NO-GO**. No sandwich label, ownership, common-numeraire victim loss, or attacker-profit claim is supported by these runs.


### Case 4 finalization ? 2026-10-29

CRV/WETH `RPC14856486_ab75600d` original replay matched all 195 transactions. The full remove-suspects branch then executed all 193 retained transactions validly and the victim succeeded. A parent slot-8 storage proof was verified against the pinned parent state root. Original and removal outputs were reconstructed from one canonical WETH `Withdrawal` each and cross-checked against victim-boundary balances; both input, output, native balance, gas, and amount-out-min checks reconcile. The victim output changes from 2.372669959104276332 ETH to 2.397842897025639362 ETH (+0.025172937921363030 ETH gross); additional gas is 0.0004083072 ETH, leaving +0.024764630721363030 ETH same-account native balance-change difference. The proof-backed pool-event recurrence reproduces the original target-pair events and exactly matches the full-EVM removal output. It is exploratory only: this case belongs to an existing eight-case component and was selected post hoc. See [case 4 evidence](seed-20261046-case4-evidence.md).

The 20261046 batch still adds only one independent connected component (`RPC13026211_18474157`). No returned human annotations exist; the two reviewer packets remain blank. The 385-primary / 291-external case targets and the 169 effective comparator sample remain unmet. Phase 4 remains **NO-GO**; no sandwich, ownership, intent, attacker-profit, or common-numeraire victim-loss claim is established.


## External shard 2 case 5 ? 2026-10-29

The corrected-registry external re-screen selected `RIS_9b868e474b7b_f181e339` from block 11,577,854. Scope verified canonical Uniswap V2 CASH/DAI, one-hop exact-input Router02 behavior, and ordinary transfer runtimes at the pinned parent root. The complete original replay matched 181/181 transactions; only after that match, remove-suspects replay removed the two source-hypothesized transactions and validly executed all 179 retained transactions.

At victim index 34, the original output was 34,286.737001509303788924 DAI; the remove-suspects branch output was 34,264.854828883201943484 DAI (?21.882172626101845440 DAI). Both victim-boundary input/output balances, transfer logs, gas, and `amountOutMin` reconcile. This intervention-specific token delta does not establish common ownership, intent, realized victim loss, or attacker profit. See [case 5 evidence](seed-20261029-external-case5-evidence.md), the [full replay audit](../data/manifests/RIS_9b868e474b7b_f181e339.full-replay-audit.json), and [economics record](../data/manifests/pilot-victim-economics-cases-20261029T144003881509Z.jsonl).

The parent pair reserve proof for this case is now verified against the pinned parent root. The scoped output decoder confirms both victim outputs from pair `Swap` and exact recipient `Transfer` logs. Proof-backed pool-event v1 returns 34,424.143888487678430071 DAI versus 34,264.854828883201943484 DAI from full EVM: the methods differ by 159.289059604476486587 DAI (46.4579 bps of actual output) and disagree on the sign of the intervention effect, while both pass `amountOutMin`. This is below the registered 100 bps materiality threshold and is excluded from confirmation. The [proof record](../data/raw/20261029T155538Z_RIS_9b868e474b7b_f181e339_parent_reserves/parent-reserves.json), [scoped output](../data/manifests/RIS_9b868e474b7b_f181e339.scoped-output.json), and [comparator result](../data/manifests/RIS_9b868e474b7b_f181e339.pool-event-v1-proof-backed-exploratory.json) preserve the checksums.

The overlap audit found no block/pool/signer/role-hash overlap with the 30 pilot cases, the 14 mapped primary cases from seeds 20261043?20261048, or the two previously selected shard-2 cases. This is still a post-hoc, same-source feasibility case: its connected component has 1,433 rows (30 eligible), its case inclusion probability is 1/30 within the component, and the corrected DAI registry followed prior outcome inspection. It contributes zero confirmatory labels. Two separate blank reviewer packets are prepared, but no reviewer identities or human labels exist.

## Corrected-registry scan seed 20261053 ? 2026-10-29

Seed 20261053 used 50 non-overlapping 1,000-block windows (50,000 sampled blocks) and the corrected token registry plus 21 pilot/primary/external pool exclusions. It collected 3,189 Swap logs and counted 22 blocks with at least three same-pair swaps, but emitted zero cases under the full candidate rule. All 50 raw checksums/counts and all 33 prior scan-manifest checksums passed; cross-scan window overlap was zero. The scan is post-hoc feasibility work, not confirmatory. See the [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed53.json).

## Seed 20261055 primary feasibility continuation ? 2026-10-29

Seed `20261055` sampled 100 non-overlapping 500-block windows (50,000 blocks), collected 4,322 Swap logs, and produced one scope-verified, pilot-independent DAI/WETH candidate. Its 196-transaction original replay matched all checked fields; remove-suspects then completed all 194 retained transactions. Victim-boundary balances, input, output logs, gas, and `amountOutMin` reconcile on both branches. The output delta is `+0.007148080680227383 DAI`; the counterfactual uses an extra `0.000149430192709728 ETH` in victim gas, with no common-numeraire valuation. The nonce audit is `NOT_PROTOCOL_INVALID`. A parent slot-8 proof is verified, and pool-event v1 exactly matches the full-EVM removal output (0 bps difference). The comparator is explicitly excluded from confirmation because the scan is post hoc.

Two separate blind packets are checksum-recorded but blank; reviewer identities and human labels remain unknown. This case adds machine feasibility evidence only. It does not establish sandwich intent, victim loss, or attacker profit. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet; Phase 4 remains **NO-GO**. See the [case evidence](seed-20261055-case-evidence.md), [full audit](../data/manifests/RPC15413917_cfac8b23.full-replay-audit.json), and [seed-55 window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed55.json).

## Seed 20261056 corrected-registry scan ? 2026-10-29

Seed `20261056` sampled 40 non-overlapping 500-block windows (20,000 blocks), collected 1,407 Swap logs, and emitted zero candidates under the full rule. The audit checked all raw window checksums/counts, 35 prior scan-manifest checksums covering 3,151 windows, pool/scope outputs, and zero internal or cross-scan window overlap. This adds search coverage only; no case was available for scope or replay. The scan is feasibility-only, not confirmatory. See the [screening report](seed-20261056-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed56.json).

## Seed 20261057 candidate excluded by cross-seed component ? 2026-10-29

Seed `20261057` sampled 40 non-overlapping 500-block windows (20,000 blocks), with 36 prior scan-manifest checksums verified and zero cross-window overlap across 3,191 prior windows. One adjacent DAI/WETH candidate passed the scope gate and had no reported pilot overlap. The subsequent cross-seed component check found that it shares pool `0xa478?ad33eb11` with the replayed seed-55 case `RPC15413917_cfac8b23`. Its merged component size is 2, so it was not collected or replayed as an independent case. The pool has been added to exclusion list v5 for future scans. See the [screening report](seed-20261057-screening-report.md) and [component audit](../data/manifests/RPC14336626_bb130565.cross-arm-overlap-audit.json).

## Seed 20261058 corrected-registry scan ? 2026-10-29

Seed `20261058` sampled 40 disjoint 500-block windows (20,000 blocks), collected 104 Swap logs, and found zero candidates. The audit verified 40 raw window checksums/counts, 38 prior scan manifests covering 3,231 earlier windows, zero internal/cross-scan overlap, and matching candidate/scope/exclusion checksums. This adds coverage only; no case was scope-gated or replayed. See the [screening report](seed-20261058-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed58.json).

## Seed 20261059 corrected-registry scan ? 2026-10-29

Seed `20261059` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 120 Swap logs, and found zero candidates. Checks passed for raw windows, 39 prior scan manifests covering 3,271 windows, all candidate/scope/exclusion checksums, and zero overlap. See the [screening report](seed-20261059-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed59.json).

## Seed 20261060 scan ? 2026-10-29

Seed `20261060` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 105 Swap logs, and emitted zero candidates. Checksums/counts passed for raw data and 40 prior manifests covering 3,311 windows; there was no internal or cross-scan overlap. This adds coverage only. See the [report](seed-20261060-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed60.json).

## Seed 20261061 corrected-registry scan ? 2026-10-29

Seed `20261061` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 82 Swap logs, and found zero candidates. The audit passed for raw files, 41 prior manifests covering 3,351 windows, and all output/exclusion checksums; overlap was zero. See the [screening report](seed-20261061-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed61.json).

## Seed 20261062 scan ? 2026-10-29

Seed `20261062` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 123 Swap logs, and found zero candidates. Checks passed for raw checksums, 42 prior scan manifests covering 3,391 windows, outputs/exclusions, and zero overlap. See the [report](seed-20261062-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed62.json).

## Seed 20261063 scan ? 2026-10-29

Seed `20261063` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 101 Swap logs, and found zero candidates. Checks passed for raw files, 43 prior scan manifests covering 3,431 windows, all output/exclusion checksums, and zero overlap. See the [report](seed-20261063-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed63.json).

## Seed 20261064 scan ? 2026-10-29

Seed `20261064` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 111 Swap logs, and found zero candidates. Checks passed for raw windows, 44 prior scan manifests covering 3,471 windows, all outputs/exclusion hashes, and zero overlap. See the [report](seed-20261064-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed64.json).

## Seed 20261065 scan ? 2026-10-29

Seed `20261065` sampled 20,000 blocks in 40 disjoint 500-block windows, collected 96 Swap logs, and found zero candidates. Checks passed for raw data, 45 prior scan manifests covering 3,511 windows, all candidate/scope/exclusion hashes, and zero overlap. See the [report](seed-20261065-screening-report.md) and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed65.json).

## Seed 20261066/67 reduced-window continuation ? 2026-10-29

A 40-window request (seed `20261066`) could not draw non-overlapping 500-block windows and failed before any RPC call. The next attempt reduced to 10 windows (seed `20261067`): 5,000 blocks, 19 Swap logs, and zero candidates. All raw/output checksums passed against 45 prior scan manifests covering 3,551 windows; no overlap occurred. This adds only search coverage. See the [report](seed-20261067-screening-report.md), [attempt record](../data/manifests/rpc-candidate-scan-attempt-seed66.json), and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed67.json).

## Seed 20261068/69 reduced-window continuation ? 2026-10-29

A 20-window request (seed `20261068`) could not draw enough 500-block windows and stopped before RPC. The 10-window seed-69 retry sampled 5,000 blocks, collected 32 Swap logs, and found zero candidates. Raw/output checksums and 46 prior manifests covering 3,561 windows passed; no overlap occurred. See the [report](seed-20261068-69-screening-report.md), [failed-attempt record](../data/manifests/rpc-candidate-scan-attempt-seed68.json), and [audit](../data/manifests/rpc-candidate-window-overlap-audit-seed69.json).

## Seeds 20261070–20261089 continued screening — 2026-10-29

Seed 70 (10×500), seed 72 (5×500), and seed 75 (1×500) could not allocate disjoint windows; each stopped before RPC and produced no data. Later, seed87's 40×500 and seed88's 10×500 requests also failed before RPC after the optimized allocator confirmed no space for those windows. The attempt facts are in the [ledger](../data/manifests/rpc-candidate-scan-attempts-20261029.json). Seeds 71, 73, and 74 sampled 1,500 blocks in three 500-block windows; seed76 sampled 1,000 blocks; seeds77–86 sampled 40,000 blocks in 400 100-block windows; seed89 sampled another 1,000 blocks in 10 100-block windows. Across successful seeds 71–86 and 89: 43,500 sampled blocks, 207 Swap logs, and zero emitted candidates. All completed scans have checksum/disjointness audits; the latest eight audits were regenerated using the reproducible [audit script](../scripts/audit_rpc_candidate_windows.py). Scans 80–86 and 89 cover 29,000 blocks and found no candidates. See the consolidated [screening report](seed-20261080-95-screening-report.md).

These scans contribute no replay-eligible case. The registered holdout remains incomplete: 385 primary cases, 291 external cases, and 169 effective comparator cases are unmet. No independent human reviewer labels have been returned; Phase 4 remains **NO-GO**. These narrow post-hoc scans cannot support a prevalence or absence claim.

### Bounded continuation: seeds 20261090–20261095 — 2026-10-29

Six additional seeds sampled 24,000 pre-Merge blocks in 240 non-overlapping 100-block windows, collected 115 Uniswap V2 `Swap` logs, and produced zero candidates. Audits for seeds 90–95 pass raw/output checksums and report zero overlap against prior windows; seed95 checked 66 prior scan manifests covering 4,047 earlier windows. The cumulative successful scans from seeds 71–86 and 89–95 cover 67,500 blocks and 322 Swap logs. No case entered scope/replay. This bounded post-hoc extension adds search coverage only; the independent holdout and human-label counts do not change. See the consolidated [seed80–95 screening report](seed-20261080-95-screening-report.md), [seed95 audit](../data/manifests/rpc-candidate-window-overlap-audit-seed95.json), and [attempt ledger](../data/manifests/rpc-candidate-scan-attempts-20261029.json).

### Project completion package — 2026-10-29

The external shard case5 parent proof and pool-event comparison are complete and linked to a case-specific completion audit. A seven-case descriptive aggregate records six exact pool-event/full-EVM output matches and one 46.46 bps disagreement; all seven remain exploratory with zero confirmatory effective cases. A working feasibility manuscript consolidates the pilot, baseline reproductions, external case, scan results, literature limits, and open gates. It is not a confirmatory or novelty claim. See [case5 evidence](seed-20261029-external-case5-evidence.md), [aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-20261029.json), and [paper draft](paper-draft-feasibility.md).

## Source/runtime expansion and seeds 20261096-20261097 - 2026-10-29

Fifteen additional canonical token source/runtime snapshots were reviewed. The strict registry now has 26 entries (25 eligible addresses after USDC exclusion): GNO, GRT, LRC, and RPL were added after ordinary transfer-path review. Eleven reviewed tokens were excluded for unresolved proxy implementations or conditional/nonstandard transfer behavior. Seeds 20261096-20261097 sampled 42,500 pre-Merge blocks in 170 disjoint 250-block windows with the v5 pilot-pool exclusion list. They queried 57 canonical pairs, fetched from 38 non-excluded pair addresses, collected 773 Swap logs, and emitted zero candidates (seed96 observed seven triple-swap blocks; seed97 observed twelve). There was no scope case or original replay to run. Both audits passed all checks with zero internal/cross-scan overlap: seed96 checked 68 earlier manifests/1,887 windows; seed97 checked 69/1,987. Raw/output/exclusion/registry checksums and automatic scanner-source snapshots match. The scanner and audit script now pin the token registry path/version/hash automatically. See the [seed96 report](seed-20261096-screening-report.md), [run manifest](../data/manifests/rpc-candidate-run-20261029T162023Z_627df0a8.json), [seed96 audit](../data/manifests/rpc-candidate-window-overlap-audit-seed96.json), [seed97 audit](../data/manifests/rpc-candidate-window-overlap-audit-seed97.json), and [token source review](token-source-review.md), with all 15 source/runtime manifest checksums in the [batch review index](../data/manifests/token-source-runtime-review-expansion-20261029.json).

This remains post-hoc feasibility screening. It adds no independently sampled holdout case or human annotation. Primary 385, external 291, effective-comparator 169, and two-reviewer labeling gates remain open; Phase 4 remains **NO-GO**. No sandwich, intent, ownership, victim-loss, or attacker-profit label is warranted.


## Expanded-registry screening continuation ? seeds 20261098?20261100 (2026-10-30)

The reviewed registry `2026-10-29.5` and v5 pool exclusions were reused unchanged. Three checkpointed public-RPC scans sampled 102,500 blocks in 1,650 non-overlapping windows and collected 1,809 Swap logs. Candidate count was zero in all three; therefore no new case entered scope review or replay. The audits passed checksum and cross-scan overlap checks against 2,057, 2,707, and 3,207 prior windows. Full counts, manifest links, source hashes, and limitations are in the [seed98-100 report](seed-20261098-100-screening-report.md).

Across seeds 96?100, this expansion searched 145,000 blocks in 1,820 windows and collected 2,582 logs with zero candidates. This does not estimate sandwich prevalence or satisfy the 385-primary, 291-external, or 169-effective-comparator targets. No human labels have been returned and reviewers remain unavailable. Phase 4 stays **NO-GO**. The machine pipeline has no candidate to advance; completing confirmatory claims still requires an independently sampled holdout and two actual reviewers.


## Seed 20261101 feasibility continuation ? 2026-10-30

A checkpointed, seeded scan sampled 50,000 pre-Merge blocks across 500 disjoint windows and collected 1,192 canonical-pair Swap logs. It emitted 11 structural candidates. The checksum/overlap audit verified 73 prior scan manifests covering 129 earlier windows in this search interval and found zero cross-scan overlap. After pilot-overlap exclusion and connected-component construction, 10 candidates remained across components of sizes 8, 1, and 1; one case per component was selected for feasibility only.

All three selected cases passed the canonical Uniswap V2 scope gate, complete block/receipt collection, original replay, and parent slot-8 reserve proof verification. Original replay matched 244/244, 302/302, and 66/66 transactions. `remove-suspects-v1` reached the victim in two cases: one later nonce gap made the full branch invalid but left a valid victim prefix; one branch replayed all 300 retained transactions. The third branch hit a parent-nonce dependency before the victim. Victim-boundary balance and gas observations reconcile for the original branch in all three cases and for the two reachable counterfactual victim horizons. Pool-event v1 matched both comparable cases at 0 bps, but both remain post-hoc exploratory and excluded from confirmation.

Three blind packet pairs are prepared with 42 blank annotation axes. No reviewer identities or annotations were supplied, so this software-only project step cannot complete human labeling. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet; Phase 4 remains **NO-GO**. Do not infer sandwich classification, intent, ownership, attacker profit, or realized victim loss from these feasibility cases. See the [seed report](seed-20261101-screening-and-feasibility-report.md), [machine-readable completion manifest](../data/manifests/rpc-seed101-completion-20261030.json), and [sanitized packet checksums](../data/research/holdout-2026-10/review-packets-rpc-seed101-feasibility-v1/packet-checksums-public.json). The source-case mapping and custodian key are intentionally excluded from Git.


## Seed 109 independent case and completed feasibility replay - 2026-10-30

Seeds 102-109 added 123,500 sampled blocks in 2,285 disjoint windows, 2,182 Swap logs, and 12 structural candidate rows. Seed 102 added no independent component after cross-seed grouping; seeds 103-108 produced no candidates. Seed 109 produced two candidates in a new two-case component; one was selected for scope review (within-component inclusion probability 1/2) and passed the frozen Uniswap V2 one-hop exact-input gate.

The selected block bundle contains 67 transactions/receipts and passes all 79 file checks. Corrected offline original replay matches 67/67 with 0 new witness RPC calls. The generic ERC-20 output extractor did not decode this native-ETH output; a separate scoped Router02/WETH Withdrawal decoder derives +0.059360314634424474 ETH for the removal intervention. Remove-suspects-v1 retains and executes the other 65/65 transactions; the victim succeeds, and the nonce audit is `NOT_PROTOCOL_INVALID`. Victim-boundary balances, the identical 5,000 LRC input spend, gas and `amountOutMin` reconcile on both branches. Parent reserve slot 8 is proof-verified; pool-event v1 matches full EVM at 0 bps. This post-hoc feasibility result is excluded from confirmation and is not a sandwich, intent, victim-loss or attacker-profit finding.

See the [seed 102-109 report](seed-20261102-09-screening-and-case-report.md), [case audit](../data/manifests/RPC13588008_c59a833e.full-replay-audit.json), [economics](../data/manifests/RPC13588008_c59a833e.victim-economics.json), and [pool-event comparison](../data/manifests/RPC13588008_c59a833e.pool-event-v1-proof-backed-exploratory.json). The descriptive aggregate now covers eight proof-backed cases: seven exact matches and one 46.46 bps difference, with zero material disagreements and zero confirmatory cases; see [updated aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-20261030.json). The 385-primary, 291-external and 169-effective-comparator goals remain unmet. No two independent reviewers are available; human double-blind labeling remains pending and Phase 4 remains **NO-GO**.


## Seed 110 post-hoc overlap finding - 2026-10-30

The scan completed 1,000 x 25-block windows (25,000 blocks), 201 Swap logs, 3,391 RPC calls, and zero candidates. Its run manifest excluded no prior scan manifests; post-hoc comparison against 85 earlier manifests found 998/1,000 windows overlapped (1,050 intersecting window pairs; 24,368 shared blocks). The run is exploratory only and is excluded from independent sample totals. No candidate advanced to cross-seed grouping or scope. The next scan must pass all previous run manifests to `--exclude-scan-manifest`; 100 x 25-block windows are feasible in the remaining interval. See the [seed 110 report](seed-20261110-screening-report.md) and [post-hoc overlap audit](../data/manifests/rpc-candidate-seed110-posthoc-crossscan-audit.json).


## Seed 111 independent block scan - 2026-10-30

Seed 111 completed 100 x 25-block windows (2,500 blocks), 12 Swap logs, and 610 RPC calls. It excluded all 86 prior candidate-run manifests; the overlap audit checked 5,537 prior windows in the selected range and found zero overlap. There were zero structural candidates, so scope and replay were not run. This adds no case or human label toward the holdout targets. See the [seed111 report](seed-20261111-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed111.json).


## Seed 112 independent block scan - 2026-10-30

Seed 112 completed 100 x 25-block windows (2,500 blocks), 17 Swap logs, and 611 RPC calls. It excluded 87 prior candidate-run manifests; the overlap audit checked 5,637 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed112 report](seed-20261112-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed112.json).


## Seed 113 independent block scan - 2026-10-30

Seed 113 completed 250 x 10-block windows (2,500 blocks), 17 Swap logs, and 551 RPC calls. It excluded 88 prior candidate-run manifests; the overlap audit checked 5,737 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed113 report](seed-20261113-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed113.json).


## Seed 114 full-range independent scan - 2026-10-30

Seed 114 completed 150 x 25-block windows (3,750 blocks), 51 Swap logs, and 773 RPC calls over the full pre-Merge interval. It excluded 89 prior run manifests; the audit checked 12,289 prior windows in-range and found zero overlap. There were zero structural candidates, so no scope/replay or case/label was added. See the [seed114 report](seed-20261114-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed114.json).


## Seed 115 independent full-range scan - 2026-10-30

Seed 115 completed 50 x 25-block windows (1,250 blocks), 21 Swap logs, and 557 RPC calls over the full pre-Merge interval. It excluded 90 prior run manifests; the audit checked 12,439 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed115 report](seed-20261115-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed115.json).


## Seed 116 independent full-range scan - 2026-10-30

Seed 116 completed 500 x 10-block windows (5,000 blocks), 50 Swap logs, and 906 RPC calls over the full pre-Merge interval. It excluded 91 prior run manifests; the audit checked 12,489 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed116 report](seed-20261116-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed116.json).


## Seed 117 independent full-range scan - 2026-10-30

Seed 117 completed 500 x 10-block windows (5,000 blocks), 37 Swap logs, and 802 RPC calls over the full pre-Merge interval. It excluded 92 prior run manifests; the audit checked 12,989 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed117 report](seed-20261117-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed117.json).


## Seed 118 independent full-range scan - 2026-10-30

Seed 118 completed 500 x 10-block windows (5,000 blocks), 45 Swap logs, and 818 RPC calls over the full pre-Merge interval. It excluded 93 prior run manifests; the audit checked 13,489 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed118 report](seed-20261118-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed118.json).


## Seed 119 independent full-range scan - 2026-10-30

Seed 119 completed 500 x 10-block windows (5,000 blocks), 47 Swap logs, and 804 RPC calls over the full pre-Merge interval. It excluded 94 prior run manifests; the audit checked 13,989 prior windows in-range and found zero overlap. There were zero structural candidates, so scope/replay did not run and no case or human label was added. See the [seed119 report](seed-20261119-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed119.json).

## Seeds 120-122 component-safe screening - 2026-10-30

Seed120 completed 500 x 10-block windows (5,000 blocks), 54 Swap logs, and two candidate rows. Cross-seed audit showed both rows share the LRC/WETH pool with previously selected and replayed feasibility case `RPC13588008_c59a833e`; they are excluded from independent holdout counts and were not scope-gated. A corrected combined frame for seeds 101, 102, 109, and 120 maps all 25 candidates to previously selected components, leaving zero eligible new components. The frame builder now accepts `--prior-selection` and excludes full component membership, closing the re-selection gap.

Seed121's 500-window allocation failed before RPC with no data. Seed122 retried 250 x 10 blocks and completed 2,500 blocks, 12 Swap logs, zero candidates, and 562 RPC calls. Its overlap audit passed against 96 prior run manifests (14,989 windows). Across successful seeds 111-120 and 122, coverage is 40,000 blocks and 363 Swap logs with no overlapping windows. No new scope/replay case was added. The 385-primary / 291-external / 169-effective-comparator targets and two-reviewer labeling gate remain open; Phase 4 remains **NO-GO**. See the [seed120-122 report](seed-20261120-22-screening-report.md), [corrected prior-component frame](../data/manifests/rpc-holdout-feasibility-seed101-102-109-120-prior-safe.json), and [seed122 audit](../data/manifests/rpc-candidate-window-overlap-audit-seed122.json).

## Seed 123 single-block independent scan - 2026-10-30

Seed123 sampled 250 individual blocks after excluding 97 prior run manifests. All raw/checksum and overlap checks passed; the audit covered 15,239 previous windows with zero overlap. It collected zero Swap logs and zero candidates (560 RPC calls), so no scope or replay ran. Across successful seeds111-120 and122-123, independent coverage is 40,250 blocks and 363 Swap logs. Seed121's failed allocation contributes no data. The corrected prior-component audit excludes all seed120 candidates; no new case was added. Holdout and reviewer-label gates remain unmet; Phase4 remains **NO-GO**. See the [seed123 report](seed-20261123-screening-report.md) and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed123.json).


## Seed 124 component-safe full-range scan - 2026-10-30

Seed124 sampled 2,500 disjoint five-block windows (12,500 blocks) over the full post-London, pre-Merge interval, using the pinned source-reviewed token registry and pool-exclusion manifest v7. All raw windows completed. The run collected 33 Swap logs, emitted zero structural candidates, and made 2,980 RPC calls. The independent audit passed all checks, verified 15,489 prior in-range windows, and found zero cross-scan overlap. No scope, replay, or counterfactual was needed.

Across successful seeds111-120 and122-124, coverage is 52,750 blocks and 396 Swap logs with no overlapping windows. Seed121 stopped before RPC and adds no observations. No holdout case or human label was added; the 385-primary / 291-external / 169-effective-comparator targets and two-reviewer label gate remain unmet. Phase 4 remains **NO-GO**. See the [seed124 report](seed-20261124-screening-report.md), [run manifest](../data/manifests/rpc-candidate-run-20261030T002729Z_5cefbd71.json), and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed124.json).


## Seed 125 remaining-block single-block scan - 2026-10-30

The seed125 width-five allocation of 2,500 windows failed before RPC: the remaining 19,319 free blocks were split into 8,645 gaps and could fit at most 480 nonoverlapping five-block windows. The attempt created no raw data and is recorded in the [allocation manifest](../data/manifests/rpc-candidate-scan-attempt-seed125-window5.json). The successful retry sampled 5,000 individual blocks, matching the candidate rule's within-block unit. It completed 5,000 windows, collected 21 Swap logs, emitted zero candidates, and made 5,413 RPC calls. The audit passed every check, verified 17,989 prior in-range windows, and found zero overlap.

The single-block sampler was optimized to draw a uniform sample without replacement from available block offsets, avoiding repeated reconstruction of thousands of small free intervals. Across successful seeds111-120 and122-125, independent scan coverage is now 57,750 blocks and 417 Swap logs. No case or label was added; the 385-primary / 291-external / 169-effective-comparator targets and two-reviewer label gate remain unmet. Phase 4 stays **NO-GO**. See the [seed125 report](seed-20261125-screening-report.md), [run manifest](../data/manifests/rpc-candidate-run-20261030T012718Z_0604dc91.json), and [window audit](../data/manifests/rpc-candidate-window-overlap-audit-seed125.json).


## Seed 126 residual block-complement scan - 2026-10-30

The 100 previous scan manifests left 14,319 block positions unscanned in the pre-Merge interval. Seed126 queried every remaining position using one-block windows, the source-reviewed registry, pool-exclusion v7, and JSON-RPC batches of 20. All 14,319 windows completed, collecting 49 Swap logs, zero structural candidates, and 16,480 request entries. The audit passed every check, verified 22,989 prior windows, and found zero overlap. Its coverage-union calculation shows all 2,572,394 block numbers in the interval are now covered by at least one included manifest; the historical runs span multiple scanner and registry snapshots, so this does not claim one frozen-registry census of the full history.

Across successful seeds111-120 and122-126, incremental scan coverage is 72,069 blocks and 466 Swap logs. No independent case or label was added. The 385-primary / 291-external / 169-effective-comparator targets and two-reviewer label gate remain unmet; Phase 4 stays **NO-GO**. See the [seed126 report](seed-20261126-residual-frame-closure.md), [run manifest](../data/manifests/rpc-candidate-run-20261030T014410Z_5c127e58.json), and [window/coverage audit](../data/manifests/rpc-candidate-window-overlap-audit-seed126.json).

## Current completion audit and comparator aggregate refresh - 2026-10-30

The recorded pre-Merge block-coverage union is complete for `[12,965,000, 15,537,394)`, with the historical registry/scanner-snapshot caveat described in the seed126 report. Seed101 has three additional post-hoc scope-passed cases; all three original replays matched. Two reached a comparable victim horizon and have proof-backed pool-event comparisons; one branch was full-block valid and the other became nonce-invalid after the victim. The third case became nonce-invalid before the victim, so it has no paired effect.

A checksum audit found that the previous eight-case pool-event aggregate had a stale recorded hash for `RPC13588008_c59a833e` and omitted the two eligible seed101 comparisons. The old aggregate's recorded numeric summary matches the current case artifact; the cause of the stale byte checksum is unknown. A refreshed aggregate preserves the prior file, adds the two cases, records current comparator and parent-proof hashes, and still yields nine exact matches, one 46.4579 bps difference, one direction disagreement, no material-threshold or `amountOutMin` disagreements, and zero confirmatory effective cases. See the [refreshed aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261030.json) and [current project status](project-status-2026-10-30.md).

The holdout and reviewer gates remain open: 385 primary, 291 external, and 169 effective comparator cases are not met, and no human annotations have been received from two distinct reviewers. Further scanning the same recorded block frame does not close those gates. Phase 3 remains **NO-GO** for novelty and Phase 4 remains **NO-GO**.

## Pre-London exploratory scan — seed 20261030

The 101 earlier public-RPC scanner manifests all started at or after London, leaving the Uniswap V2 interval `[10,000,835, 12,965,000)` unsearched by those manifests. The scanner now accepts this interval as a separate `pre_london_exploratory` cohort, records the actual Py-EVM fork name per candidate, rejects scans crossing London, and can change RPC batch size on a checkpointed resume while recording the batch-size history.

Seed `20261030` selected 20,000 distinct individual blocks uniformly without replacement from the pre-London interval. The reviewed token/pair registry was used, pilot pools from exclusion manifest v7 were filtered, and all 101 prior scan manifests were supplied. The collection found 327 `Swap` logs and zero structural candidate rows. The scope gate was disabled; therefore no leakage frame, full-block collection, replay, or counterfactual was run. No holdout case or human label was added.

The independent window audit passed every check: all 20,000 raw files and manifest rows, sampled count, within-sample disjointness, all 101 prior manifest checksums, zero cross-scan overlap, scanner snapshot, token registry, pool exclusions, and empty candidate/strata checksums. Zero prior windows intersected the pre-London interval. The complete raw evidence is preserved in the 2.76 MB [reproduction bundle](../data/manifests/rpc-candidate-prelondon-seed20261030-bundle.tar.gz); the [compressed run manifest](../data/manifests/rpc-candidate-run-20261030T021941Z_5fcf5c8e.json.gz) and [compressed window audit](../data/manifests/rpc-candidate-window-overlap-audit-prelondon-seed20261030.json.gz) are separately available for inspection.

The engineering change passed all 96 unit/integration tests with `uv run python -m unittest discover -s tests -v`. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet; two distinct human reviewers still have not returned annotations. Phase 3 remains **NO-GO** for novelty and Phase 4 remains **NO-GO**.

## Pre-London exploratory case — 2026-11-01

Seed `20261031` sampled 100,000 disjoint pre-London blocks and yielded one adjacent candidate. Its frame audit found one component of size one, no pilot overlap, and no overlap with the 29 cases in 14 prior audited selections. A supplemental direct scan of 57 archived holdout JSONL files (308 rows) found no exact identity overlap. `RPC12584666_bbe41768` passed canonical V2, one-hop exact-input, ordinary-token scope; the full Berlin block replay matched **491/491** transactions. After the match, exact removal of the two predeclared suspect hashes produced a complete valid branch and a `+255,317` raw WBTC victim-output difference. Proof-backed victim-boundary balances and gas reconcile in both branches. Parent slot-8 proof also supports `pool-event-v1`, which matches the EVM difference exactly but is explicitly excluded from confirmation. The case is post-hoc; it adds no holdout/comparator count and supplies no reviewer label. No attribution, profit, loss, or sandwich classification is established. See the [case report](pre-london-case-20261101.md), [scan extension](pre-london-extension-2026-10.md), and [evidence bundle](../data/manifests/rpc-case-prelondon-seed20261031-RPC12584666-bundle.tar.gz). Phase 3 and Phase 4 remain **NO-GO**.

## Independent dataset compatibility audit — 2026-11-01

The SBRC 2024 public workbooks were pinned and inspected read-only. Their listed blocks are all post-Merge; the row-level sheet contains actor addresses and block numbers but no transaction hashes or explicit pool address. The current pre-Merge backend cannot admit them, so zero candidates were imported and zero holdout counts changed. See the [source audit](sbrc-2024-dataset-audit-20261101.md) and the [candidate-source review](independent-candidate-source-review-20261030.md).

## Pre-London screening continuation — seeds 20261103–20261105

Three disjoint-window scans sampled 850,000 additional pre-London blocks and collected 9,983 V2 `Swap` logs using 13,963 RPC calls. Each completed scan produced zero candidates. Re-running the independent window audits for seeds `20261103`, `20261104`, and `20261105` passed all checksum and overlap checks, including zero overlap with 22,000, 23,000, and 25,500 prior windows respectively. No case advanced to scope or replay. The pre-London sample union is now 970,000/2,964,165 blocks; the holdout and reviewer counts are unchanged. See the [scan extension report](pre-london-extension-2026-10.md) and the [evidence bundle](../data/manifests/rpc-candidate-prelondon-seeds20261103-05-bundle.tar.gz).

Seed `20261106` sampled 500,000 additional pre-London blocks and collected 5,808 `Swap` logs with zero structural candidates. Its independent audit passed with zero overlap against 30,500 previous windows. The sampled union now covers 1,470,000/2,964,165 blocks, leaving 1,494,165 unsampled. No case advanced to scope/replay, and holdout and reviewer counts remain unchanged. See the [scan report](pre-london-extension-2026-10.md) and [seed bundle](../data/manifests/rpc-candidate-prelondon-seed20261106-bundle.tar.gz).

## Pre-London screening and replay continuation - seeds 20261107-20261108

Two further disjoint samples each queried 250,000 blocks using 5,000 windows of 50. Seed `20261107` produced one leakage-cleared, scope-passed case; original replay matched 214/214 transactions before the valid full-block removal replay. Victim-boundary balances and gas reconciled. Its proof-backed pool-event comparator materially differed from full EVM by 3,419.62 bps. Seed `20261108` also produced one leakage-cleared, scope-passed case; original replay matched 385/385 before valid full-block removal. Balances and gas reconciled, and its proof-backed comparator matched at 0 bps. Both cases were selected after outcomes could be observed and are excluded from confirmation.

The cumulative pre-London sample covers 1,970,000/2,964,165 block positions, leaving 994,165 unsampled. A refreshed 12-case exploratory comparator aggregate has 10 exact matches, 2 differences (one material), one effect-direction disagreement, no `amountOutMin` status disagreements, and zero confirmatory effective cases. The 385-primary / 291-external / 169-effective-comparator targets and two-reviewer blind-label gate remain unmet; Phase 3 novelty and Phase 4 method work remain **NO-GO**. See [current status](project-status-2026-11-01.md), [scan extension](pre-london-extension-2026-10.md), [case 20261107](pre-london-case-20261107.md), [case 20261108](pre-london-case-20261108.md), and the [refreshed comparator aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json).

## Pre-London screening continuation - seeds 20261109-20261113

Five disjoint exploratory scans added 450,000 blocks and 5,318 `Swap` logs with zero structural candidates. All five independent window audits passed; cross-scan overlap was zero across 55,500, 57,500, 59,400, 59,500, and 64,500 prior windows. No scope gate or replay ran. Pre-London coverage is 2,420,000/2,964,165 blocks (544,165 remaining). The frozen holdout targets and human-label count are unchanged. See the [scan report](pre-london-case-20261109-13-screening-report.md), [final audit](../data/manifests/rpc-prelondon-seeds20261109-13-final-audit.json), and [bundle](../data/manifests/rpc-candidate-prelondon-seeds20261109-13-evidence-bundle.tar.gz).

## Pre-London supplemental scans and external API audit — 2026-11-01

Three additional disjoint-window scans used the current token registry and pilot-pool exclusion list. Seed `20261114` sampled 15,000 x 10-block windows (150,000 blocks), collected 1,701 V2 `Swap` logs, and emitted zero candidates. Seed `20261115` sampled 10,000 x 10-block windows (100,000 blocks), collected 1,129 logs, and emitted zero candidates. Seed `20261116` sampled 2,500 x 10-block windows (25,000 blocks), collected 283 logs, and emitted zero candidates. All audits passed artifact/checksum checks, verified disjoint current windows and zero prior-scan overlap, and checked 69,500/84,500/94,500 previous windows respectively. Scope and replay did not run because the candidate pools were empty.

The recorded scan union now covers 2,695,000/2,964,165 pre-London block positions, leaving 269,165 positions in 66,697 gaps. The union includes historical runs with different scanner/registry snapshots and is not a single frozen-registry census. The ZeroMEV API interface was pinned to commit `c929a87d2656267a14f8ec2384685335820a9721`, but requests for two historical blocks returned HTTP 530 and the web retrieval route was inaccessible, so no API candidates were imported. Its classifier output remains unsuitable as independent ground truth.

No case or human label was added; the 385-primary / 291-external targets and two-reviewer gate remain unmet, and Phase 4 remains **NO-GO**. See the [scan report](pre-london-supplemental-scans-20261101.md), [ZeroMEV source audit](external-candidate-source-audit-20261101.md), [evidence bundle](../data/manifests/rpc-candidate-prelondon-supplemental-scans-20261101.tar.gz), and [bundle index](../data/manifests/rpc-candidate-prelondon-supplemental-scans-20261101-index.json).
