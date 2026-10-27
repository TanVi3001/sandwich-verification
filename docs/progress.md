# Tiến độ có bằng chứng — 28/10/2026
## Phase 2 — baseline và pilot: PARTIAL

Đã ghim source SandWatch ở commit `b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5` và chạy riêng heuristic transfer-pattern prefilter quanh R2. Cửa sổ có 566 giao dịch từ ba block, tạo 81 cặp pattern; 3 cặp có victim ở giữa, trong đó một cặp trùng hai suspect hash đã biết trước. Đây là overlap hậu nghiệm, không phải phát hiện độc lập, nhãn chuẩn hay phép đo accuracy/recall.

R2 có hai leg ở index 120/182 quanh victim 170: không thuộc stratum adjacent; giữa hai leg có 0 giao dịch khác phát Swap log từ cùng pool, nên không vào stratum background-swap. R2 chỉ là case study ngoài quota. R0 bị loại vì ERC-777 hooks; R1 còn chưa xác minh scope. Theo [`pilot-screening.csv`](../data/manifests/pilot-screening.csv), hiện có 0/30 case độc lập được tuyển.

Engineering check: `uv run python -m unittest discover -s tests -v` chạy trên HEAD `9c51b71`, kết quả 64 tests pass trong 12.521 giây. Suite bao phủ unit/integration fixture và mocked RPC; không nạp hay đánh giá toàn bộ historical candidate dataset.

Chưa chạy full SandWatch graph/Dual-GNN/PU; danh sách 81 cặp và receipts ba block chưa được đóng gói thành artifact tái lập. Đã kiểm tra public Drive listing: blockchain test tarball ~20 GB, mempool tarball ~43 GB, và result ZIP ~496 MB; result ZIP chứa block buckets 19M–19.9M, ngoài pre-Merge backend hiện có. OneDrive primary trả HTTP 403. Không tải archive lớn, chưa lấy được candidate dataset phù hợp để tuyển pilot. Chưa có so sánh thực nghiệm giữa các phương pháp replay dưới cùng can thiệp. Protocol và quota hiện ghi trong [`pilot-protocol.md`](pilot-protocol.md) và [`pilot.yaml`](../configs/experiments/pilot.yaml).

## Case study R3 — Forta detector triplet, 28/10/2026

Nguồn candidate là test data trong README của [UniswapV2-Sandwich-Attack-Detector tại commit `73c8c3aaeec623965fc762665bb19066e5299fe1`](https://github.com/j2abro/UniswapV2-Sandwich-Attack-Detector/blob/73c8c3aaeec623965fc762665bb19066e5299fe1/README.md#test-data). Triplet được kiểm tra là block 14,597,944, transaction index 3/4/5: front candidate, victim, back candidate. Nguồn detector chỉ tạo candidate; không được dùng làm ground truth.

Scope đã xác minh tại parent state: pool thuộc canonical Uniswap V2 factory; victim dùng exact-input một hop WETH→SQUAWK; runtime/source token xác minh hành vi transfer thông thường cho transfer quan sát được. Các bằng chứng và hash nằm trong [`R3_Forta_adjacent_SQUAWK.scope.json`](../data/manifests/R3_Forta_adjacent_SQUAWK.scope.json). Bundle full block có 283 signed transactions và receipts tại `data/raw/20261027T162451332238Z_R3_Forta_adjacent_SQUAWK_8b9616ea`.

Original replay `ORIGINAL_REPLAY_MATCHED` (283/283; [report](../artifacts/runs/20261027T170128130430Z_evm_original_718c9b34/report.json)): transaction trie/header checks, receipt status, gasUsed, cumulativeGasUsed và ordered logs đều khớp. Victim status 1, gas 102,511; Transfer log ghi 6,548,251,832.924259576383263145 SQUAWK. Proofs được kiểm tra với đúng parent root; việc lấy witness hoàn tất sau khi thêm public BlastAPI làm fallback và tái sử dụng cache.

Counterfactual `COUNTERFACTUAL_REPLAYED` ([report](../artifacts/runs/20261027T170240519873Z_evm_remove_suspects_f156f90f/report.json)): chỉ bỏ suspect candidates ở index 3 và 5, giữ 281 signed transactions còn lại theo thứ tự gốc. Tất cả 281 giao dịch được thực thi; 273 thành công và 8 revert. Victim vẫn status 1, gas 112,927. Transfer log ghi 6,613,378,435.950948819857985443 SQUAWK, tăng 65,126,603.026689243474722298 SQUAWK (khoảng 0.9946% so với output gốc).

Đây là output effect có điều kiện của đúng phép bỏ hai candidate hashes. Token balance độc lập, end-of-block state root, consensus, common ownership, intent và attacker profit chưa được xác minh; vì vậy verdict vẫn `INCONCLUSIVE`, không kết luận đây là sandwich đã được chứng minh hay con số delta là attacker profit/victim loss. R3 là case study hậu nghiệm từ detector đã biết, nên không vào quota độc lập; pilot vẫn 0/30.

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
