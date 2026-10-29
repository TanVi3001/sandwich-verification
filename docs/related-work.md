# Related work — sổ đối chiếu, chưa phải xác nhận novelty

Supplemental major-venue review, dated 2026-10-29: [Phase 3 major-venue literature check](phase3-major-venues-review-20261029.md). It expands the bounded review across S&P, USENIX Security, CCS, FC, NDSS, ACM TWEB, Springer, and recent preprints. The result remains NO-GO for a novelty claim.

Nguồn nội bộ: [trang nghiên cứu](https://app.notion.com/p/40496678cf8c818a8e2be85860566571) và brief v0.1. Các mô tả từ Notion là đầu mối cần kiểm tra, không mặc định là kết quả do repo tái lập.

## Đã kiểm tra và tái lập một phần — 2026-10-28

- [Combatting Front-Running, arXiv v4](https://arxiv.org/abs/2212.12110v4): trang metadata xác nhận phiên bản và DOI TSE. Đã mở [mã test ở commit 4544163](https://github.com/Troublor/erebus-redgiant/blob/4544163f0c6a369b35c3237851f482d240fa7bbd/dataset/attack_test.go#L123), đối chiếu ba hash của R0. Chưa tái lập phương pháp paper; đây là hướng khai thác/detect front-running, không phải phép replay bỏ suspect.
- [Using state changes to detect and simulate transaction order dependency](https://repositum.tuwien.at/handle/20.500.12708/202784): phương pháp khảo sát TOD bằng cách đổi thứ tự giao dịch và phân tích state changes. Chưa tái lập implementation; phép can thiệp khác remove-suspects.
- [Remeasuring the Arbitrage and Sandwich Attacks of MEV in Ethereum, arXiv v2](https://arxiv.org/abs/2405.17944v2): đã tái lập một phần ba structural predicates của Algorithm 4 trên triple đã chọn trong 30 case pilot: 30/30 đạt cả ba điều kiện. Profitability stage của Algorithm 1 chưa tái lập vì thiếu execution traces và đầy đủ đầu vào định giá theo swap paths. Đây không phải full detector reproduction hay baseline cùng phép can thiệp. Xem [báo cáo tái lập](baseline-reproduction-20261028.md).
- [Quantifying Blockchain Extractable Value: How dark is the forest?](https://arxiv.org/abs/2101.05511): bài IEEE S&P 2022 có thuật toán generalized transaction replay để clone/replace giao dịch chưa xác nhận nhằm front-run. Đây là prior art counterfactual/replay có liên quan, nhưng intervention khác loại suspect đã nằm trong block rồi chạy lại các tx còn lại.
- [The Origins of MEV: Systematic Attribution of Arbitrage Opportunity Creation at Scale](https://arxiv.org/abs/2604.27979): preprint 2026 mô tả replay-based attribution nguồn atomic-arbitrage bằng cách chạy arbitrage ở các vị trí lịch sử khác nhau; sample tập trung Polygon. Đã rà abstract và mô tả phương pháp; mục tiêu là attribution arbitrage, không phải remove-suspects hay đo victim outcome của sandwich.
- [Permuting Transactions in Ethereum Blocks: An Empirical Study](https://arxiv.org/abs/2509.25415): preprint 2025 chạy nhiều thứ tự block để đo protocol violations, execution errors và gas. Đây là related work cho order validity, không phải phép bỏ suspect hay một lần pair-swap cụ thể.
- [SandWatch source at pinned commit](https://github.com/fduwch/SandWatch/tree/b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5): đã đọc và chạy riêng first-stage transfer-pattern prefilter trong `Heuristic/MethodTotalTestBlockchain.py`. Chưa chạy graph/Dual-GNN/PU/post-checks; không dùng kết quả detector làm ground truth. Kết quả sàng lọc R2 và giới hạn lấy mẫu được ghi trong [pilot protocol](pilot-protocol.md).
- [UniswapV2Library.getAmountOut](https://github.com/Uniswap/v2-periphery/blob/master/contracts/libraries/UniswapV2Library.sol): kiểm tra biểu thức pool math. Tại tác vụ này nhánh master là nguồn tham khảo; fixture đã version bằng Git và oracle hữu tỉ, nhưng chưa ghim commit upstream cho baseline. Mô hình bỏ qua EVM và hành vi token.
- [Ethereum JSON-RPC](https://ethereum.org/developers/docs/apis/json-rpc/): tham khảo các read methods thu thập metadata. Collector không tái thực thi giao dịch.

## Cần đọc và tái lập trước khi dùng baseline

| Đầu mối | Phiên bản/nguồn từ brief hoặc Notion | Cần đối chiếu | Trạng thái Task 00 |
|---|---|---|---|
| Combatting Front-Running | DOI 10.1109/TSE.2023.3270117, arXiv v4 | Khai thác/detect front-running; đối chiếu code config và failure cases | Chưa tái lập paper; không phải remove-suspects replay baseline |
| Using state changes to detect and simulate TOD | [TU Wien 2024](https://repositum.tuwien.at/handle/20.500.12708/202784), luận văn; t_race/t_race_results | 3.4–3.5, 5.2, 7.2, 7.5–7.6, 8; state overwrite, filter, case bị loại | Đã xác định intervention là đổi thứ tự; chưa tái lập; khác remove-suspects |
| Remeasuring Arbitrage and Sandwich | [arXiv 2405.17944 v2](https://arxiv.org/abs/2405.17944v2) | Algorithm 4 structure; Algorithm 1 profitability và event handling | Partial: structural predicates 30/30 trên selected pilot triples; profitability chưa tái lập; khác remove-suspects |
| No Place to Hide | [arXiv 2609.28115](https://arxiv.org/abs/2609.28115), v1 theo Notion | Phạm vi cross-block; single-swap so với full transaction | NOT_STARTED; chưa xác minh venue |
| MEV Detection for Ethereum Security | [DOI 10.1109/TETC.2026.3700162](https://doi.org/10.1109/TETC.2026.3700162) | Heuristic, agreement, cách lấy mẫu | Có PDF local nhưng chưa đọc lại toàn văn |
| The Origins of MEV | [arXiv 2604.27979](https://arxiv.org/abs/2604.27979) | Replay arbitrage tại vị trí lịch sử để quy nguồn MEV; sample Polygon | Đã rà abstract/phương pháp; related nhưng không cùng estimand/intervention |
| Quantifying Blockchain Extractable Value | [arXiv 2101.05511](https://arxiv.org/abs/2101.05511), IEEE S&P 2022 | Generalized replay clone/replace unconfirmed victim để front-run | Prior art replay; không remove các suspect đã include |
| Permuting Transactions in Ethereum Blocks | [arXiv 2509.25415](https://arxiv.org/abs/2509.25415) | Permutation block, protocol validity, execution/gas | Related cho reorder; không phải remove-suspects hay `reorder-v1` pair-slot protocol |
| Program slicing / incremental execution / dependency replay | Chưa chọn nguồn cụ thể | Kiểm tra trùng thuật toán và điều kiện đủ | NOT_STARTED |

Trong các nguồn đã rà, chưa có baseline published nào dùng đúng remove-suspects intervention và cùng victim-horizon outcome; đây không phải khẳng định exhaustive rằng không tồn tại. Chưa có bằng chứng baseline sai. SandWatch chỉ được dùng làm candidate prefilter trong một lần sàng lọc hậu nghiệm; không đại diện cho baseline can thiệp. Không dùng bất đồng giữa hai can thiệp làm bằng chứng một phương pháp sai. Không suy ra Q1/venue/phản biện từ preprint. Phase 2 hiện DONE trong phạm vi pilot và baseline liên quan đã tái lập; không có direct same-intervention comparator. Phase 3 vẫn NO-GO. Xem [comparison question đã khóa](comparison-question-2026-10.md), [protocol reorder-v1](reorder-v1-protocol.md), và [decision memo](research-gap-decision-2026-10.md).


## Lechner/T-RACE initial blocked attempt - superseded

This first attempt pinned the 2024 thesis method, `t_race` commit `0bab1e907c0c70a01473c0201fd460851cfeeea9`, and `tod_checker` commit `94b9b4ebb37ad110a3befcf9776dc3abcc82a618`, but the initially tested endpoints did not return usable historical traces. It was **NOT_REPRODUCED / BLOCKED_TRACE_RPC_UNAVAILABLE** at that time. The later dRPC run supersedes this status; the historical attempt and manifest are preserved. See the [final reproduction report](lechner-tod-pilot-20261028.md), [completed batch manifest](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.json), and [audit](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas-audit.json).

## Lechner/T-RACE 30-pair reproduction — 2026-10-28

Pinned T-RACE and `tod_checker` were run through the documented compatibility adapter for the registered front/victim pair in all 30 cases. The `overall` and approximate methods both returned `TOD` for all 30. The audit verified each full-block trace against the bundled transaction order and all pair trace calls against the selected hashes and block. T-RACE's `attacker_gain_and_victim_loss` property was true in 1/30 cases; its approximation was true in 0/30. This is an order-dependence reproduction, not a sandwich classification or direct remove-suspects comparator. Provider-specific fee and codeHash limitations are in the [full report](lechner-tod-pilot-20261028.md). Phase 2 is **DONE for this documented pilot/baseline scope**; Phase 3 remains **NO-GO** for a novelty claim.

## Bounded remove-suspects / victim-horizon follow-up — 2026-10-28

The targeted search records the [Bend-MEV PRD](https://github.com/SophonPrime/bend-mev/blob/main/docs/PRD.md#counterfactual-simulation-engine), which proposes removing suspected MEV transactions, replaying remaining transactions from pre-block state, and comparing victim outputs. The public [repository tree](https://github.com/SophonPrime/bend-mev) showed one commit and only docs/overview files at review time, with no runnable engine or results. This is a close prior concept, not a verified implementation or a reproduced baseline. It rules out claiming novelty for the high-level removal/replay idea alone.

No runnable published method matching both the exact signed-transaction-preserving `remove-suspects-v1` operation and the victim-horizon outcome was identified in the bounded search. This is not an exhaustive absence claim. Search details and source-by-source compatibility are in the [Phase 3 review](phase3-gap-review-20261028.md).

For external candidate references, [ZeroMEV documents](https://github.com/zeromev/zeromev.github.io/blob/main/technical.md) that its sandwich classifier uses methods modified from `mev-inspect-py`; [SandWatch documents](https://github.com/fduwch/SandWatch) labeled graphs and says benchmark comparison data derives from EigenPhi. These sources are weak candidate/reference labels, not independent gold truth. Independent adjudication rules and economics criteria are frozen in the [labeling protocol](labeling-protocol-2026-10.md); the already-inspected pilot is excluded from confirmatory evaluation.
