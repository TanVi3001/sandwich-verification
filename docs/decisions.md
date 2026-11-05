# Quyết định triển khai

| Ngày | Quyết định | Lý do / hệ quả |
|---|---|---|
| 27/10/2026 | Repo riêng, tên NCKH_BlockChain | Yêu cầu tạo repo; bảo toàn SandWatch/GasTrace cũ |
| 27/10/2026 | Task 00 trước các thuật toán mới | Brief mới hơn là lộ trình cụ thể; Notion chứa giả thuyết chưa xác nhận |
| 27/10/2026 | Python >=3.12, Pydantic pin trong uv.lock | Python có sẵn; schema chặt, dễ chạy trên Windows; chưa cần GPU |
| 27/10/2026 | Synthetic oracle hữu tỉ tách engine | Có test kiểm tra cơ chế khi thiếu RPC; không lấy output engine làm expected |
| 27/10/2026 | Bỏ suspect, giữ mọi transaction còn lại | Một can thiệp versioned; không trộn với tuple reorder/state overwrite |
| 27/10/2026 | Không cấp nhãn sandwich ở Task 00 | Chưa có tiêu chí lợi ích ròng/linkage được đánh giá và EVM replay |
| 27/10/2026 | Chưa implement selective replay/AI | Chưa qua gate replay thật hoặc xác nhận gap; tránh dựng thuật toán trước bằng chứng |
| 27/10/2026 | Chưa commit/push remote | Không thấy Git identity/remote; không tự gán danh tính tác giả hoặc công bố repo |
| 02/11/2026 | Đóng băng hướng Ethereum và đánh giá proposal Solana riêng | Bảo toàn code, raw/run artifacts, manifests và checkpoint dở; không tính rescreen trên block cũ thành holdout; chỉ mở repo Solana sau khi chốt câu hỏi và feasibility với GVHD |

Các câu hỏi mở: backend EVM nào hỗ trợ đúng historical block và hardfork; cách lấy state offline/witness đủ; kiểm tra scope token nào đủ thuyết phục; horizon/tiêu chí kinh tế cuối; baseline phiên bản nào dùng cùng can thiệp; liệu selective replay có lợi so full replay trong pilot.


## Cập nhật repo private và cấu trúc mới

Theo yêu cầu người dùng, repo chính đã chuyển sang E:/BlockChain/sandwich-verification, package sandwich_verification; giữ CLI alias nckh. R0 ở data/manifests; fixture pool ở tests/fixtures/synthetic; tests tách unit/integration. Dữ liệu/run cũ và brief được giữ nguyên. Repo private TanVi3001/sandwich-verification đã tạo và push; quyết định ban đầu chưa publish ở bảng trên chỉ ghi nhận trạng thái lịch sử.

## Backend EVM bước tiếp theo

- Người dùng chọn public/local, chưa có archive RPC; không đăng ký hay mua dịch vụ.
- Chọn Py-EVM 0.12.1b1, ghim dependency để replay legacy block. Upstream archived nên không tuyên bố hỗ trợ mọi fork hiện tại.
- Chỉ hỗ trợ original prefix Byzantium đến trước Merge; chưa thực thi EVM counterfactual hoặc post-Merge/system transitions.
- Dùng parent-root account/storage proofs và code hash; lưu witness cho offline. Missing evidence không được coi là zero.
- So header/transaction root, status, gas và logs trước mọi kết luận. Header/root là trust anchor từ nguồn cung cấp, không tự xác minh consensus.
- Fixture EVM có signed transaction và expected gas/state tính trước; không lấy expected từ output engine và không lưu key ký.
- R0 explorer định vị victim nhưng RPC public trả null; giữ Phase 1 PARTIAL/BLOCKED, không thay bằng kết luận âm.

## Holdout pre-Merge: quy tắc pool và token đã chốt

- Chỉ đưa pool vào quét mở rộng nếu factory/pair và runtime token đã được review; gắn danh sách pilot pool để loại trước khi lấy candidate.
- Áp dụng scope rule ordinary-transfer đã đóng băng. USDC proxy FiatTokenV2.1 có quyền pause/blacklist áp lên `transfer`/`transferFrom`, nên candidate dùng USDC bị loại khỏi scope; không nới rule bằng cách chỉ đổi runtime hash.
- Gom candidate thành connected components theo block, signer, pool và transaction; lấy tối đa một unit mỗi component và ghi audit leakage cho cả candidate bị loại.
- Original replay phải khớp trước counterfactual. Một `COUNTERFACTUAL_REPLAYED` không đủ để kết luận tác động nếu output/balance không so sánh được; case WBTC/WETH hiện chưa có delta native-ETH và chưa có nhãn người.
- Holdout chỉ được phân tích confirmatory sau khi đủ mẫu đã preregister và có hai nhãn mù độc lập cho từng case. Các mục tiêu 385 primary / 291 external chưa đạt; Phase 4 vẫn NO-GO.
