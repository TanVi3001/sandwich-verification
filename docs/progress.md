# Tiến độ có bằng chứng — 27/10/2026

| Hạng mục | Trạng thái | Bằng chứng / giới hạn |
|---|---|---|
| Repo private và cấu trúc người dùng yêu cầu | DONE | TanVi3001/sandwich-verification; source package sandwich_verification |
| Phase 0, schema, đặc tả, inventory | DONE | PROJECT_BRIEF, AGENTS, schemas/, docs/ |
| Mô hình pool synthetic | DONE | 13 fixture, original/counterfactual gates, các kiểm thử trước vẫn pass |
| Backend original-prefix EVM | DONE | Py-EVM 0.12.1b1; Byzantium đến trước Merge; signed type 0/1/2 |
| Witness parent state | DONE | EIP-1186 account/storage proof và code hash, pinned parent hash, budget, lưu cache; missing không thành zero |
| Đối chiếu original EVM | DONE | Header hash, full transaction trie, status, gasUsed, cumulativeGasUsed, logs; balance/nonce/storage khi có quan sát rõ nguồn và horizon |
| EVM fixture offline | DONE | 3 transaction ký: ghi/xóa storage, log và revert; gas 26898 / 22086 / 21006 được tính trước |
| Kiểm thử local | DONE | 58/58 PASS, 13.782 giây, Windows/Python 3.13.5; docs/test-output.txt và docs/validation.json |
| Discovery R0 public | PARTIAL | Etherscan victim ở block 13,503,172; selector/path đã trích; chưa xác minh scope đầy đủ |
| Thu thập/replay R0 thật | BLOCKED | PublicNode trả null cho eth_getTransactionByHash; chưa có bundle/witness đủ; docs/r0-phase1-status.json |
| Phase 1: replay đúng một case thật | PARTIAL | Backend/local validation đã có; R0 historical replay chưa hoàn thành |
| EVM counterfactual / post-Merge | NOT_STARTED | Chờ original mainnet replay khớp; không gán tính năng pool model cho EVM |
| Baseline / pilot / gap / selective replay / AI | NOT_STARTED | Chưa qua gate dữ liệu thật và đánh giá phương pháp |
| GitHub CI phiên bản 0.3.0 | DONE | Run 40512090893 completed/success trên Ubuntu, commit triển khai 3e728cd |

Lệnh mới: `uv run sandwich-verification evm-demo`, `replay-actual <bundle> --offline`, `replay-actual <bundle> --witness <cache> --offline`. Mô hình pool vẫn dùng `demo`.

`ORIGINAL_REPLAY_MATCHED` nghĩa là các trường original đã kiểm tra khớp. Nhãn nghiên cứu `verdict=INCONCLUSIVE` vẫn giữ vì chưa chứng nhận sandwich. Một fixture EVM synthetic không chứng minh original mainnet replay, scope canonical V2, lợi ích ròng hay ý định tấn công.

Theo lựa chọn người dùng, tác vụ này chỉ dùng public/local, không đăng ký hay mua RPC. PublicNode trả chain ID 1 nhưng không trả transaction R0; các lần thử explorer/RPC được lưu local. Trang Etherscan đọc được, HTML có checksum; metadata discovery không thay thế receipt/state proof hoặc signed transaction từ lịch sử.

Đã giữ dữ liệu/run cũ và các báo cáo phiên bản trước trong docs/history. Một số tài liệu tiếng Việt từ lần ghi trước bị lỗi mã hóa; README và tiến độ đã được ghi lại bằng UTF-8. PROJECT_BRIEF và các nguồn gốc không bị sửa.

Giới hạn: chỉ pre-Merge transaction prefix; không PoW/consensus, không block rewards/finalization, không bảo đảm final block root, không đầy đủ token balance/output độc lập cho R0. Header/root được tin từ nguồn cung cấp. Proof sai hoặc thiếu phải dừng. Py-EVM upstream archived, phiên bản được khóa để tái lập legacy execution.

Bước tiếp theo: tìm nguồn miễn phí có thể trả body/receipt cho R0 và proof/code tại parent hash; nếu không có, giữ blocker và tiếp tục kiểm thử local. Khi có dữ liệu đủ, chạy original rồi kiểm tra scope/token/balance/output còn thiếu trước khi chuyển sang đối chứng thật.

CI đã xác minh: https://github.com/TanVi3001/sandwich-verification/actions/runs/40512090893. Các bước cài dependency theo lock và kiểm thử đều pass. Commit ghi nhận kết quả CI sau đó chỉ cập nhật tài liệu.
