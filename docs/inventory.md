# Inventory — 27/10/2026

Đã kiểm tra `E:\BlockChain` trước khi tạo repo. Workspace cha chưa phải Git repo. Không thấy AGENTS.md áp dụng trong workspace/ổ E. Repo mới nằm riêng ở `E:\BlockChain\NCKH_BlockChain`; không sửa các dự án cũ.

| Tài nguyên | Quan sát thực tế | Xử lý |
|---|---|---|
| `PROJECT_BRIEF.md` trong Downloads | Brief v0.1, 27/10/2026 | Copy nguyên bản vào repo; đây là ngữ cảnh task |
| Notion paper hub + hai trang con | Đọc hub, phiếu đọc paper và trang gap | Snapshot phần nghiên cứu, giữ nguồn và ngày sửa |
| `Pro/sandwich-research` | Có SandWatch, dataset DGL, nhãn, scripts và báo cáo audit/huấn luyện cũ | Đọc README; không coi dataset phân loại là state replay |
| `Pro/gastrace-research` | Có GFCC, báo cáo validation và notebook | Đọc README; chưa tái chạy, không dùng làm ground truth |
| `Paper/` | Có PDF MEV Detection, SandWatch, GasTrace và các tài liệu khác | Chưa thực hiện survey toàn văn trong Task 00 |
| Replay/counterfactual scripts | Không tìm thấy tên file tương ứng trong workspace qua tìm kiếm tên | Không xác nhận những lần chạy được Notion nhắc tới đã tồn tại local |
| Biến môi trường RPC | Không thấy ETH_RPC_URL/RPC/Ethereum/Alchemy/Infura/QuickNode khi kiểm tra tên biến | Không in giá trị; historical ingestion và replay chưa chạy |
| Execution client | Không tìm thấy anvil/forge trong PATH; có Docker CLI nhưng chưa kiểm tra daemon | Chưa cài client hoặc khởi động container |
| GitHub | Chưa có remote; gh không có trong PATH; chưa có user.name/email Git | Tạo repo local nhánh main; không cấu hình danh tính hoặc publish |

Không có dữ liệu archive/state witness đầy đủ được xác minh cho R0. Các kết quả cũ và PDF chưa được chứng nhận lại trong tác vụ này. Không tải dataset lớn, không mua RPC/hạ tầng.


## Cập nhật sau tổ chức lại và bước EVM

Repo chính hiện ở E:/BlockChain/sandwich-verification; toàn bộ source, dữ liệu và run cũ được giữ. GitHub private TanVi3001/sandwich-verification đã tạo và push qua kết nối Git có sẵn; không lưu token trong repo hoặc thay config Git global.

Môi trường riêng hiện có Py-EVM 0.12.1b1 cùng dependency trong uv.lock. Không cần Anvil/Forge/Docker cho backend này. 58 kiểm thử local đã pass, gồm real bytecode execution từ proof-backed state.

Chưa có ETH_RPC_URL được cấu hình. Người dùng chọn public/local. PublicNode trả chain ID 1 nhưng null cho R0 transaction; một số RPC/explorer thử khác trả lỗi hoặc timeout. Etherscan victim page đọc được, HTML giữ local kèm checksum; block/calldata discovery nằm riêng ở data/manifests/R0.discovery.json và không được coi là state replay evidence.

PROJECT_BRIEF và nguồn Notion vẫn giữ nguyên. Các metadata, test/run mới là bằng chứng engineering từng bước; chưa có original R0 replay thành công, canonical/token scope hoặc benchmark.
