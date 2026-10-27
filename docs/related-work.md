# Related work — sổ đối chiếu, chưa phải xác nhận novelty

Nguồn nội bộ: [trang nghiên cứu](https://app.notion.com/p/40496678cf8c818a8e2be85860566571) và brief v0.1. Các mô tả từ Notion là đầu mối cần kiểm tra, không mặc định là kết quả do repo tái lập.

## Đã kiểm tra trong tác vụ này

- [Combatting Front-Running, arXiv v4](https://arxiv.org/abs/2212.12110v4): trang metadata xác nhận phiên bản và DOI TSE. Đã mở [mã test ở commit 4544163](https://github.com/Troublor/erebus-redgiant/blob/4544163f0c6a369b35c3237851f482d240fa7bbd/dataset/attack_test.go#L123), đối chiếu ba hash của R0. Chưa đọc lại toàn văn IV/V, chưa tái lập phương pháp paper.
- [SandWatch source at pinned commit](https://github.com/fduwch/SandWatch/tree/b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5): đã đọc và chạy riêng first-stage transfer-pattern prefilter trong `Heuristic/MethodTotalTestBlockchain.py`. Chưa chạy graph/Dual-GNN/PU/post-checks; không dùng kết quả detector làm ground truth. Kết quả sàng lọc R2 và giới hạn lấy mẫu được ghi trong [pilot protocol](pilot-protocol.md).
- [UniswapV2Library.getAmountOut](https://github.com/Uniswap/v2-periphery/blob/master/contracts/libraries/UniswapV2Library.sol): kiểm tra biểu thức pool math. Tại tác vụ này nhánh master là nguồn tham khảo; fixture đã version bằng Git và oracle hữu tỉ, nhưng chưa ghim commit upstream cho baseline. Mô hình bỏ qua EVM và hành vi token.
- [Ethereum JSON-RPC](https://ethereum.org/developers/docs/apis/json-rpc/): tham khảo các read methods thu thập metadata. Collector không tái thực thi giao dịch.

## Cần đọc và tái lập trước khi dùng baseline

| Đầu mối | Phiên bản/nguồn từ brief hoặc Notion | Cần đối chiếu | Trạng thái Task 00 |
|---|---|---|---|
| Combatting Front-Running | DOI 10.1109/TSE.2023.3270117, arXiv v4 | IV-A/B/D, V; reorder; giao dịch xen giữa; code config | Chỉ metadata và test R0 đã kiểm tra; chưa tái lập phương pháp |
| Using state changes to detect and simulate TOD | [TU Wien 2024](https://repositum.tuwien.at/handle/20.500.12708/202784), luận văn; t_race/t_race_results | 3.4–3.5, 5.2, 7.2, 7.5–7.6, 8; state overwrite, filter, case bị loại | NOT_STARTED, chưa tải repo lớn |
| Remeasuring Arbitrage and Sandwich | [arXiv 2405.17944](https://arxiv.org/abs/2405.17944), v2 theo Notion | Định nghĩa profitability, ghép event, mục đích replay | NOT_STARTED |
| No Place to Hide | [arXiv 2609.28115](https://arxiv.org/abs/2609.28115), v1 theo Notion | Phạm vi cross-block; single-swap so với full transaction | NOT_STARTED; chưa xác minh venue |
| MEV Detection for Ethereum Security | [DOI 10.1109/TETC.2026.3700162](https://doi.org/10.1109/TETC.2026.3700162) | Heuristic, agreement, cách lấy mẫu | Có PDF local nhưng chưa đọc lại toàn văn |
| The Origins of MEV | [arXiv 2604.27979](https://arxiv.org/abs/2604.27979) | Attribution arbitrage khác sandwich | NOT_STARTED |
| Program slicing / incremental execution / dependency replay | Chưa chọn nguồn cụ thể | Kiểm tra trùng thuật toán và điều kiện đủ | NOT_STARTED |

Chưa có bảng so sánh thực nghiệm các phương pháp replay hoặc kết luận baseline sai. SandWatch chỉ được dùng làm candidate prefilter trong một lần sàng lọc hậu nghiệm; không đại diện cho baseline can thiệp. Không dùng bất đồng giữa hai can thiệp làm bằng chứng một phương pháp sai. Không suy ra Q1/venue/phản biện từ preprint. Phase 2 còn PARTIAL vì chưa có candidate dataset phù hợp với hardfork được hỗ trợ/khả năng xử lý hiện tại và chưa tuyển được pilot độc lập 20–50 case.
