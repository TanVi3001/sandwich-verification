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

Các câu hỏi mở: backend EVM nào hỗ trợ đúng historical block và hardfork; cách lấy state offline/witness đủ; kiểm tra scope token nào đủ thuyết phục; horizon/tiêu chí kinh tế cuối; baseline phiên bản nào dùng cùng can thiệp; liệu selective replay có lợi so full replay trong pilot.

## C?p nh?t theo y?u c?u t?o GitHub private v? c?u tr?c m?i

27/10/2026: chuy?n repo ch?nh sang E:/BlockChain/sandwich-verification, package sandwich_verification; gi? CLI alias nckh. D?i R0 v?o data/manifests, fixture v?o tests/fixtures/synthetic, tests v?o unit/integration. Gi? d? li?u/run c? v? b?n brief nguy?n byte. B? sung config YAML th?c d?ng, importer/sampler v? report comparison; ch?a th?m EVM ho?c nh?n sandwich cu?i. Y?u c?u hi?n t?i thay th? quy?t ??nh ban ??u ch?a publish: ng??i d?ng ?? y?u c?u t?o remote private tr?n t?i kho?n x?c th?c TanVi3001.
