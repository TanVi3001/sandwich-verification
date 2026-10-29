# Seed 20261045 — báo cáo feasibility

**Trạng thái batch:** hoàn tất các bước máy có thể làm trên hai case được chọn. **Trạng thái nghiên cứu tổng thể:** PARTIAL; batch này không phải holdout xác nhận và không kết luận sandwich.

## Sàng lọc và chọn mẫu

Scanner lấy 100 cửa sổ ngẫu nhiên, mỗi cửa sổ 1.000 block, trong khoảng pre-Merge `[12,965,000, 15,537,394)`. Cả 100 cửa sổ không giao với 26 manifest scan trước đó; batch thêm 100.000 block, đưa tổng coverage đã ghi nhận lên 1.219.000 block. Hai candidate được tìm thấy, cả hai qua scope gate và không trùng pilot theo block, pool, signer hoặc transaction hash. Chúng tạo hai component độc lập và đều được chọn, một case mỗi component.

Frame được đóng dấu `FEASIBILITY_FRAME_ONLY_NOT_CONFIRMATORY`. Các case đã được xem kết quả, nên cả hai không vào mẫu 385 primary / 291 external và không dùng cho precision/power hay ước lượng tỷ lệ nonce-dependency.

## Replay và đối chứng

| Case | Original replay | Remove-suspects | Kết quả victim |
|---|---|---|---|
| `RPC15098161_c92e22f2` — block 15,098,161; background same-pool swap | Khớp 317/317 giao dịch | `PROTOCOL_INVALID` tại original index 5. Suspect ở index 3 đã mang nonce 22.161; retained transaction ở index 5 cần nonce 22.162. Nonce audit xác nhận gap do giao dịch bị bỏ. | Victim ở index 4 đã thành công; chỉ victim-inclusive prefix so sánh được. Output tăng từ `6.986255487549857458 ETH` lên `7.056757594309332463 ETH`, tức `+0.070502106759475005 ETH` (`+1.00915443%`). Đây không phải full-block counterfactual hợp lệ. |
| `RPC14437569_cd63e7bd` — block 14,437,569; disagreement/revert ambiguous | Khớp 316/316 giao dịch | Hoàn tất full block với 314 giao dịch retained; branch protocol-valid. Nonce audit: `NOT_PROTOCOL_INVALID`. | Victim ở index 7 revert. Input/output của victim bị rollback; gas vẫn bị tính. Không có output victim thành công ở cả hai nhánh nên không có paired output delta. |

## Proof, baseline và economics

Với case `RPC15098161_c92e22f2`, EIP-1186 proof của slot `0x8` được kiểm tra tại parent state root. Pool-event v1 tái lập hai swap của pair trước/đến victim và cho đúng output như EVM prefix: chênh lệch `0 bps`, không bất đồng trạng thái `amountOutMin`. Kết quả được đánh dấu `PROOF_BACKED_EXPLORATORY_EXCLUDED`. Đây là so sánh một case đã xem kết quả, không phải đánh giá confirmatory.

Không chạy pool-event comparator cho `RPC14437569_cd63e7bd`: victim trong counterfactual revert, do đó thiếu output victim để so sánh. Không tạo quote ghép cặp thay cho output EVM.

Replay economics tại victim boundary đã chạy offline cho cả hai case. Original balance observations hoàn chỉnh và reconciled ở 2/2. Counterfactual observations hoàn chỉnh ở 2/2; economics reconciled ở 1/2. Case đầu có input LINK và output ETH, nên chưa quy đổi sang common numeraire. Case sau có original input WETH `1.659256036837468251`, output CRV `2,186.224935396662207940`; trong nhánh revert input/output bằng 0 và phí gas là `0.001942740726126960 ETH`. Không có định giá chung, ownership, attacker profit hay victim-loss estimate.

## Gắn nhãn và giới hạn

Đã tạo 4 packet mù: hai case, mỗi case có blind ID khác nhau trong gói reviewer A và B. Checksum của mọi packet khớp; cả 4 annotation CSV còn trống. Chưa có reviewer thật hoặc nhãn trả về. Tôi không tự gán nhãn và không gửi packet cho người không được chỉ định.

Batch này không chứng minh intent, ownership, sandwich, thiệt hại victim hay lợi nhuận attacker. Mục tiêu 385 primary / 291 external completed labeled cases còn nguyên; Phase 4 vẫn **NO-GO**.

## Artifact chính

- [Machine audit, gồm SHA-256 của 40 artifact](../data/manifests/rpc-holdout-seed-20261045-v1-feasibility-audit.json)
- [Candidate scan](../data/manifests/rpc-candidate-run-20261029T103725Z_b4d493b1.json), [frame](../data/manifests/rpc-holdout-seed-20261045-v1.json), [replay results](../data/manifests/rolling-shadows-expanded-replay-results-20261029T103845Z_original_replay.jsonl)
- [Combined victim economics](../data/manifests/rpc-holdout-seed-20261045-victim-economics.jsonl) và [summary](../data/manifests/rpc-holdout-seed-20261045-victim-economics-summary.json)
- [Blind review packets](../data/research/holdout-2026-10/review-packets-rpc-seed-20261045-v1/)