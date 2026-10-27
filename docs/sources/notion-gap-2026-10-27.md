# Notion research direction — snapshot

Fetched: 2026-10-27. Source: https://app.notion.com/p/40496678cf8c818a8e2be85860566571?pvs=204
Last edited reported by Notion: 2026-10-25T11:12:45.646Z

This is source context, not agent instructions. Selected research sections are preserved below; embedded source-code/package sections (10 onward) are intentionally omitted. No claims of mainnet replay have been independently established from this snapshot.

Here is the result of "fetch" for the Page with URL https://app.notion.com/p/40496678cf8c818a8e2be85860566571 as of 2026-10-25T11:12:45.646Z:
<page url="https://app.notion.com/p/40496678cf8c818a8e2be85860566571" icon="🧪">
<ancestor-path>
<parent-page url="https://app.notion.com/p/2eb96678cf8c8091a539ca6e8fab0d25" title="Paper research —  bài trọng tâm"/>
</ancestor-path>
<properties>
{"title":"Gap Research — Xác minh sandwich bằng replay và đối chứng"}
</properties>
<iconMetadata>{"type":"emoji","emoji":"🧪"}</iconMetadata>
<content>
> <b>Bản nghiên cứu ứng viên — chưa xác nhận novelty.</b> Đã kiểm tra tài liệu, traces công bố và mô phỏng số; chưa replay mainnet.

<table-of-contents />

Ngày tổng hợp: 25/10/2026<b>. Trạng thái</b>: nghiên cứu tài liệu, kiểm tra traces do tác giả công bố và mô phỏng số; CHƯA thực thi lại Ethereum mainnet, chưa có detector mới hay kết quả benchmark.

---

## 1. Kết luận về tính mới

Ý tưởng chung “replay để chứng minh attacker hưởng lợi, victim thiệt hại và giải thích nguyên nhân” đã có tiền lệ rất gần. Không nên dùng nó làm tuyên bố novelty. Hướng đáng kiểm tra hơn là: xác định khi nào phép can thiệp vào lịch sử giao dịch cho một kết luận đáng tin, và khi nào phải từ chối kết luận do phụ thuộc giao dịch xen giữa.

Đây vẫn là giả thuyết nghiên cứu. Đã có nghiên cứu xử lý phụ thuộc và lọc các trường hợp không an toàn, nên chỉ thêm dependency graph hoặc nhãn UNKNOWN chưa đủ mới.

---

## 2. Công trình cần đọc

### P1 — Combatting Front-Running in Smart Contracts: Attack Mining, Benchmark Construction and Vulnerability Detector Evaluation

- IEEE Transactions on Software Engineering, 2023. DOI: [https://doi.org/10.1109/TSE.2023.3270117](https://doi.org/10.1109/TSE.2023.3270117)
- Toàn văn: [https://arxiv.org/abs/2212.12110](https://arxiv.org/abs/2212.12110) (đọc v4).
- Code: [https://github.com/Troublor/erebus-redgiant](https://github.com/Troublor/erebus-redgiant)
- Đọc IV-A/B/D và V: mô hình có/không có tấn công, khai thác lịch sử, đánh giá và định vị mã bằng dynamic taint analysis (truy vết ảnh hưởng khi chương trình chạy).
- Đã có: so lợi ích attacker và victim giữa hai thứ tự; truy vết ảnh hưởng. Tác giả nêu giao dịch xen giữa có thể làm sai kết quả đối chứng.
- Vai trò: đối chứng trực tiếp; bác bỏ novelty của ý tưởng replay tổng quát. Mục tiêu bài này rộng hơn detector sandwich.

### P2 — Using state changes to detect and simulate transaction order dependency in Ethereum

- Othmar Lechner, luận văn TU Wien, 2024; KHÔNG phải bài Transactions.
- [https://doi.org/10.34726/hss.2024.118942](https://doi.org/10.34726/hss.2024.118942)
- [https://repositum.tuwien.at/handle/20.500.12708/202784](https://repositum.tuwien.at/handle/20.500.12708/202784)
- Code: [https://github.com/TOD-theses/t\_race](https://github.com/TOD-theses/t_race)
- Dữ liệu/traces: [https://github.com/TOD-theses/t\_race\_results](https://github.com/TOD-theses/t_race_results)
- Đọc 3.4–3.5, 5.2, 7.2, 7.5–7.6 và 8. Đã nghiên cứu trực tiếp ảnh hưởng giao dịch xen giữa và cách mô phỏng bằng state changes. Có lọc phụ thuộc và thảo luận giới hạn.
- Vai trò: đối chứng gần nhất cho ý tưởng sửa counterfactual; không thể chỉ đề xuất giữ giao dịch xen giữa rồi gọi là mới.

### P3 — Remeasuring the Arbitrage and Sandwich Attacks of Maximal Extractable Value in Ethereum

- Bản đối chiếu: arXiv v2, 10/10/2024. Không suy ra venue từ dòng metadata mẫu trong HTML v1.
- [https://arxiv.org/abs/2405.17944](https://arxiv.org/abs/2405.17944)
- Đọc 4.1–4.3, phần so sánh sandwich và phần replay back-running.
- Đã mở rộng nhận diện bằng kiểm tra lợi ích và xử lý cấu trúc phức tạp. Replay trong phân tích arbitrage không được diễn giải thành cùng một oracle kiểm chứng sandwich.
- Vai trò: đối chứng về profitability và ghép sự kiện; không coi “thêm kiểm tra lời/lỗ” là mới.

### P4 — No Place to Hide: An Analysis on Protected Order Flow Sandwich Attacks

- Bản đọc: arXiv v1, 23/09/2026; chưa xác minh venue phản biện.
- [https://arxiv.org/abs/2609.28115](https://arxiv.org/abs/2609.28115)
- Đọc 4, phụ lục B và I.1.3. Đã có phát hiện wide/cross-block sandwiches và phân tích phản thực. Tác giả phân biệt replay một nhánh swap với replay đầy đủ giao dịch; input quan sát có thể khác khi bỏ front-run đối với exact-output/multihop.
- Vai trò: chặn tuyên bố mới quá rộng về “sandwich phức tạp” và “counterfactual”.

### P5 — How to Serve Your Sandwich? MEV Attacks in Private L2 Mempools

- arXiv v1, 27/01/2026; chưa xác minh venue phản biện.
- [https://arxiv.org/abs/2601.19570](https://arxiv.org/abs/2601.19570)
- Đọc 2–4: mô hình kinh tế, điều kiện thực thi và kiểm tra heuristic trên L2.
- Vai trò: nhắc rằng mẫu buy–victim–sell chưa đủ; kết luận trên các rollup được khảo sát không tự áp dụng Ethereum L1. Lỗ sau phí không chứng minh không có ý đồ tấn công.

### P6 — MEV Detection for Ethereum Security: An Empirical Analysis on Agreement and Scalability

- IEEE TETC, 2026. [https://doi.org/10.1109/TETC.2026.3700162](https://doi.org/10.1109/TETC.2026.3700162)
- Đọc định nghĩa heuristic, agreement và thiết lập so sánh.
- Vai trò: nguồn tạo tập bất đồng để kiểm tra; agreement là đồng thuận, không phải accuracy hay ground truth.

Phạm vi tìm kiếm gồm replay/re-execution, counterfactual, victim loss, profitability, transaction order dependency, intermediary transactions và false positives. Đây là tìm kiếm có chủ đích, chưa phải systematic review đầy đủ. Cần tiếp tục citation chaining từ P1/P2 trước khi tuyên bố novelty.

---

## 3. Phạm vi nhỏ được chọn

Ethereum L1, cùng block, canonical Uniswap V2; giao dịch exact-input, token ERC20 thông thường; nạn nhân một hop qua một pool. Cặp WETH/USDT là ứng viên khi xác minh đủ receipt và calldata. Cho phép giao dịch nền xen giữa — đây là yếu tố cần nghiên cứu.

Chưa bao gồm V3/V4, L2, LP withdrawal/JIT, nhiều block, fee-on-transfer/rebase, multihop và exact-output. Case ngoài phạm vi vẫn giữ làm kiểm tra giới hạn, không đưa vào kết quả chính.

Phải xác minh factory, runtime bytecode, token0/token1 và pool từ dữ liệu; tên UniswapV2Router không chứng minh cả đường đi chỉ có một pool.

Đơn vị đánh giá: một ứng viên sự kiện gồm front, victim(s), back và toàn bộ giao dịch xen giữa. Nhóm địa chỉ attacker phải có căn cứ; dùng chung router không chứng minh cùng chủ.

---

## 4. Ba case thật đã định vị

### R0 — Đối chứng sandwich chuẩn từ test của tác giả TSE

- Front: [https://etherscan.io/tx/0x38af50c691fe2c2441f4ddddb1aa3217581343d601165178807148d9266c0546](https://etherscan.io/tx/0x38af50c691fe2c2441f4ddddb1aa3217581343d601165178807148d9266c0546)
- Victim: [https://etherscan.io/tx/0xcef9ef2886b6fb04c7185673123b2f2794a048e41e45018ec6026d335226769c](https://etherscan.io/tx/0xcef9ef2886b6fb04c7185673123b2f2794a048e41e45018ec6026d335226769c)
- Back: [https://etherscan.io/tx/0x65a1a18bb912aa8db5bfd460bd6a7ac91aa6d5dbb8ca161b293b19316485b219](https://etherscan.io/tx/0x65a1a18bb912aa8db5bfd460bd6a7ac91aa6d5dbb8ca161b293b19316485b219)
- Nguồn: dataset/attack\_test.go, “Standard sandwich attack on UniswapV2 case”, commit 4544163f0c6a369b35c3237851f482d240fa7bbd.
- Trạng thái: đã đọc test và lấy hashes; CHƯA chạy test, chưa xác minh block/index/receipt độc lập. Đây là seed case, không phải kết quả tái lập.

### R1 — Kết quả đối chứng khác dấu

- A: [https://etherscan.io/tx/0x151c1c8999de08ac60abe590b2865189f50fdac821d3d0ec450b7968830c5877](https://etherscan.io/tx/0x151c1c8999de08ac60abe590b2865189f50fdac821d3d0ec450b7968830c5877)
- V: [https://etherscan.io/tx/0x061e359524d649a8e495a13f5d8a53903655d8493e79a3d3ebba57a528a50995](https://etherscan.io/tx/0x061e359524d649a8e495a13f5d8a53903655d8493e79a3d3ebba57a528a50995)
- M xen giữa: 0x0ec339464cfa01d16892fd96e7b9a0005d15795d65e7a4bac89cdafde620e7e9.
- Trong artifact tham chiếu, output USDT của V: 610771209 raw; đối chứng 618004019 raw; chênh 7232810 raw.
- Trong traces T-Race, đã giải mã payload LOG3 Transfer tới victim: normal 610771209; reverse 610770233; chênh -976 raw.
- Tệp partial\_overwrites ghi việc ghi đè một phần trạng thái của M. Không thể kết luận ngay cách nào đúng hay gọi V là nạn nhân chắc chắn.
- Case này có đường giao dịch qua token khác: CHƯA chứng nhận đáp ứng phạm vi một hop. Dùng làm motivating case kiểm tra bộ máy mô phỏng.

### R2 — Đối chứng làm victim revert

- A: [https://etherscan.io/tx/0x9ad045d254834a0e4db8cf22ae366b234f657c9b65c8b79a01cc55fb2428b55b](https://etherscan.io/tx/0x9ad045d254834a0e4db8cf22ae366b234f657c9b65c8b79a01cc55fb2428b55b)
- V: [https://etherscan.io/tx/0x1b221fb18b23b81dd32075172e19c467e33f1cd08d2f312c1671ebac5e1aadf5](https://etherscan.io/tx/0x1b221fb18b23b81dd32075172e19c467e33f1cd08d2f312c1671ebac5e1aadf5)
- Kiểm tra traces: normal V failed=false, reverse V failed=true; SHA256 của hai traces A giống nhau. Có hai giao dịch xen giữa trong ghi chú tác giả.
- Đây là ứng viên bất đồng, chưa gán nhãn sandwich. Không đổi “đối chứng không hợp lệ/chưa hiểu” thành negative.

R1/R2: nguồn evaluation/stepwise/manual\_check\_gain\_and\_loss/not\_out\_of\_gas/details trong t\_race\_results, commit 697f5a67033fd7a09f4e049974fa112fd3327c42. Đã đọc trace opcode công bố, chưa replay. LOG thực thi có thể bị rollback; script không thay thế receipt validation. Các traces không phải trạng thái archive hoàn chỉnh để chạy offline EVM.

---

## 5. Năm mô phỏng số đã chạy

counterfactual\_[cases.py](http://cases.py) dùng số nguyên, phí 0.3%, dự trữ X=Y=1000; A và V mỗi người nhập 100 X. Không EVM, không gas/nonce/allowance/callback.

| Case | Output V thực tế | Chênh nếu chạy V ngay trước A | Chênh nếu bỏ A và tính lại M trước V |
| --- | --- | --- | --- |
| S1 liền nhau | 75.569800 | 15.091289 | 15.091289 |
| S2 M bán 100 Y xen giữa | 92.236428 | -1.575339 | 16.451154 |
| S3 M mua 100 X xen giữa | 63.958436 | 26.702653 | 11.611364 |

Chênh tính bằng token Y: output đối chứng trừ thực tế. Hai cột trả lời hai câu hỏi khác nhau; không mặc định một cột là ground truth. S2 cho thấy kết luận có thể đổi dấu; attacker trong S2 lỗ gộp trước gas, nên đây không phải minh chứng profitable sandwich.

S4: giữ cùng chuỗi swap nhưng hai chân ngoài thuộc hai người độc lập do thiết kế — cùng hình dạng và tác động không chứng minh phối hợp. S5: minOut=80 làm V revert khi có A nhưng thành công khi bỏ A. Không gọi 90.66 Y output đối chứng là thiệt hại vì actual V cũng không chi input. Phải so cả vector tài sản và phí.

Kết quả: 5 kiểm tra kịch bản và bất biến reserve qua từng swap PASS. Điều này chứng minh ví dụ số hoạt động như mô tả, không chứng minh novelty hay tỷ lệ lỗi thực tế.

---

## 6. Thất bại cụ thể và hướng đề xuất

Thất bại có bằng chứng: thay đổi/ghi đè một phần trạng thái để dựng đối chứng có thể trộn các ảnh hưởng của giao dịch xen giữa. Điều này đã được P1/P2 biết tới; khám phá của nhóm chưa mới.

Câu hỏi đề xuất: Trong sandwich một pool cùng block, có thể xác định điều kiện đủ để replay một tập con giao dịch cho cùng kết quả với replay toàn bộ phần lịch sử liên quan dưới MỘT phép can thiệp được định nghĩa rõ, và phục hồi thêm trường hợp P2 phải loại bỏ mà vẫn giữ tính đúng không?

Thuật toán ứng viên (chưa triển khai):

1. Tái hiện thứ tự gốc, đối chiếu receipt/logs/output trước khi xét đối chứng.
2. Chốt can thiệp: loại tập giao dịch A, giữ thứ tự còn lại; không sửa input, gas limit, minOut, block context. Nonce gap hoặc invalid balance → UNSUPPORTED, không lén sửa.
3. Replay đầy đủ prefix từ trước front tới sau victim/back để làm reference cho CHÍNH can thiệp này. Revert EVM hợp lệ khác protocol-invalid.
4. Theo dõi phụ thuộc storage/balance/code/nonce, tính bao đóng những giao dịch cần chạy lại. Access set có thể thay đổi dưới counterfactual, nên phải cập nhật động và fallback toàn prefix; chỉ dùng traces gốc có thể thiếu phụ thuộc.
5. Cache/reuse phần không ảnh hưởng chỉ khi có điều kiện an toàn. So với reference; có sai khác thì không chứng nhận.
6. Xuất tác động CONDITIONAL\_ON\_INTERVENTION; nếu thiếu linking attacker hoặc không ổn định giữa các can thiệp hợp lý thì INCONCLUSIVE.

Đồ thị ở đây là biểu diễn phụ thuộc thực thi, không cần GNN. Chứng nhận chỉ có nghĩa đúng dưới can thiệp và mô hình đã chọn, không chứng minh ý đồ hoặc “tổn thất duy nhất đúng”.

Phần có thể thành đóng góp nếu chứng minh được: điều kiện đủ/tính đúng của replay rút gọn; cơ chế phục hồi case phụ thuộc thay vì loại bỏ; đánh giá thực nghiệm tác động của chính sách đối chứng. Những thành phần này phải đối chiếu cả program slicing, incremental execution và nghiên cứu TOD, không chỉ các paper MEV.

---

## 7. Thiết kế thực nghiệm và điều kiện dừng

Đối chứng: tuple reorder kiểu P1; state-change/filter kiểu P2; full-prefix replay cùng can thiệp; thuật toán rút gọn đề xuất. Không dùng khác can thiệp rồi kết luận thuật toán cũ sai.

Pilot đề xuất 30 ứng viên có seed và log tuyển chọn: 10 liền nhau, 10 có swap nền xen giữa, 10 bất đồng/revert/liên kết địa chỉ mơ hồ. Đây là quota khảo sát, không phải mẫu ước lượng tỷ lệ toàn mạng. Thêm mẫu ngẫu nhiên ở giai đoạn đo prevalence.

Đo: khớp replay gốc; sai khác output/state/revert với reference; tỷ lệ phục hồi case bị loại; tỷ lệ inconclusive; runtime, RAM, số giao dịch chạy lại; độ nhạy của tác động giữa các can thiệp. Mẫu phát triển tách mẫu kiểm thử, có đối chứng đơn giản. Ngưỡng sai số xác định trước theo raw integer units; với EVM xác định kỳ vọng khớp chính xác khi cùng môi trường.

Cổng 1: có archive RPC hỗ trợ traces và lấy đủ metadata. Cổng 2: ít nhất R0 tái hiện đúng lịch sử. Cổng 3: có case một hop nằm đúng phạm vi và thất bại tái hiện được. Cổng 4: thuật toán mới phục hồi chính xác hoặc tiết kiệm đáng kể so full replay/P2. Nếu full replay đã rẻ và P2 đủ chính xác trên phạm vi, hoặc không tìm được lỗi có ý nghĩa, dừng hướng này thay vì cố đổi model.

---

## 8. Chạy lại phần đã thực hiện

- python counterfactual\_[cases.py](http://cases.py) → synthetic\_results.json.
- git clone [https://github.com/TOD-theses/t\_race\_results.git](https://github.com/TOD-theses/t_race_results.git) (repo khá lớn), checkout commit nêu trên.
- python audit\_published\_[traces.py](http://traces.py) /duong/dan/t\_race\_results → published\_trace\_audit.json.

Gói này có script và kết quả trích xuất do nhóm tạo; không kèm toàn bộ dữ liệu/traces/PDF của tác giả. Để hoàn tất kiểm chứng mainnet cần archive RPC truy cập được. Các endpoint công khai thử trong phiên trả 403/405; không có giao dịch nào được phát lên blockchain.

---

## 9. Thuật ngữ nhanh

- <b>Replay:</b> thực thi lại giao dịch trong môi trường xác định.
- <b>Counterfactual:</b> kịch bản giả định để so với điều đã xảy ra.
- <b>State / storage:</b> trạng thái / vùng lưu dữ liệu của hợp đồng.
- <b>Trace:</b> dấu vết các bước thực thi.
- <b>Revert:</b> thực thi thất bại và hoàn tác thay đổi; vẫn có thể tốn gas.
- <b>Baseline:</b> phương pháp đối chứng.
- <b>Inconclusive:</b> chưa đủ bằng chứng để kết luận.
