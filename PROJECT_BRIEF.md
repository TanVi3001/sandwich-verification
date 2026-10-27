# Project Brief — Kiểm chứng sandwich bằng đối chứng thực thi

Phiên bản: 0.1 — 27/10/2026  
Trạng thái: Định hướng nghiên cứu; chưa chốt novelty; chưa xác nhận kết quả thực nghiệm.

## 1. Đọc trước khi triển khai

Tài liệu này giúp Codex hiểu mục tiêu và cùng người dùng triển khai nghiên cứu theo từng bước. Đây là kế hoạch, không phải mô tả một hệ thống đã hoàn thành. Không được biến các giả thuyết trong tài liệu thành phát hiện đã được chứng minh.

Ưu tiên: đóng góp phương pháp cho blockchain trước; chỉ bổ sung AI khi có bài toán rõ ràng và dữ liệu kiểm chứng phù hợp. Không mặc định phải dùng GNN/GAT, replay chọn lọc hoặc học sâu.

Khi được giao triển khai, Codex đọc hướng dẫn repository hiện có, kiểm tra code/dữ liệu/thí nghiệm thực tế, rồi thực hiện giai đoạn đầu chưa hoàn thành. Không dựng lại những phần đã tồn tại và không ghi đè thay đổi của người dùng.

## 2. Bài toán dễ hiểu

Các bộ phát hiện sandwich dựa trên quy tắc có thể đưa ra kết quả khác nhau. Sự đồng thuận chỉ cho biết chúng đánh dấu giống nhau, chưa cho biết đúng sai. Dự án muốn kiểm tra bằng thực thi: dưới một thay đổi đã định nghĩa đối với các giao dịch nghi vấn, kết quả của nạn nhân thay đổi như thế nào và phép kiểm tra đó có hợp lệ không?

Replay là thực thi lại giao dịch trên trạng thái lịch sử. Counterfactual (đối chứng giả định) là kịch bản thay đổi một yếu tố, như bỏ một nhóm giao dịch nghi vấn, rồi tính lại kết quả. Đối chứng không duy nhất; đổi thứ tự và bỏ giao dịch là hai phép can thiệp khác nhau.

Mục tiêu gần: tái lập được một giới hạn của phương pháp kiểm chứng hiện có. Mục tiêu tiếp theo: phát triển và đánh giá cách khắc phục giới hạn đó. Mục tiêu dài hạn: nếu xác minh diện rộng tốn chi phí, dùng AI ưu tiên trường hợp cần kiểm tra.

## 3. Câu hỏi nghiên cứu và giả thuyết

- RQ1: Với phạm vi và phép can thiệp cố định, phương pháp trước kết luận sai, không ổn định hoặc không xử lý được những trường hợp nào?
- RQ2: Có thể khắc phục một nhóm trường hợp đó bằng phương pháp có điều kiện áp dụng và bằng chứng rõ ràng không?
- RQ3: Phương pháp mới cải thiện độ đúng hoặc phạm vi kiểm chứng với chi phí bao nhiêu?
- RQ4 (sau này): Cùng ngân sách xác minh, AI chọn ứng viên có ích hơn chiến lược đơn giản không?

Giả thuyết cần kiểm tra: giao dịch xen giữa có thể làm một cách tạo đối chứng đơn giản bỏ mất phụ thuộc quan trọng. Chưa xác nhận mức độ phổ biến trong phạm vi dự án. Thực thi chọn lọc chỉ là phương án ứng viên nếu đo được nhu cầu và có cơ sở bảo đảm kết quả.

## 4. Phạm vi ban đầu

| Thuộc tính | Phạm vi dự kiến |
|---|---|
| Mạng | Ethereum L1 |
| Pool | Uniswap V2 canonical, kiểm tra factory và mã hợp đồng |
| Thời gian | Các giao dịch nghi vấn trong cùng block |
| Victim | Một chặng swap, lượng đầu vào cố định (exact-input) |
| Token | ERC-20 có hành vi chuyển thông thường |
| Ngữ cảnh | Cho phép giao dịch nền xen giữa |
| Loại phân tích | Ngoại tuyến trên giao dịch đã ghi nhận |

Chưa bao gồm V3/V4, cross-block, cross-chain, multi-hop, fee-on-transfer, rebasing và kết luận về danh tính thật/ý định của người giao dịch. Thiếu bằng chứng xác nhận phạm vi thì đánh dấu ngoài phạm vi hoặc chưa kết luận, không tự suy đoán.

## 5. Phân biệt bốn mức bằng chứng

1. Phát hiện mẫu: giao dịch trông giống sandwich theo quy tắc.
2. Tác động đối chứng: đầu ra victim thay đổi dưới phép can thiệp.
3. Thỏa tiêu chí sandwich của nghiên cứu: cấu trúc, liên hệ và điều kiện kinh tế đáp ứng định nghĩa công bố trước.
4. Ý định tấn công hoặc phối hợp ngoài chuỗi: thường không suy ra chắc chắn chỉ từ dữ liệu on-chain.

Không đồng nhất các mức này. Có lợi nhuận và có ảnh hưởng giá chưa tự chứng minh một cuộc tấn công có phối hợp. Không phát hiện không đồng nghĩa không có sandwich.

## 6. Pipeline hệ thống dự kiến

```mermaid
flowchart TB
 A["Dữ liệu lịch sử và nguồn truy vết"] --> B["Tạo ứng viên và mẫu đối chiếu"]
 B --> C["Kiểm tra dữ liệu và phạm vi"]
 C --> D["Replay thứ tự gốc và đối chiếu"]
 D --> E["Tạo đối chứng theo đặc tả"]
 E --> F["Kiểm tra hợp lệ và thực thi"]
 F --> G["Phân tích cấu trúc và tác động kinh tế"]
 G --> H["Kết luận có điều kiện và bằng chứng"]
 C -. "Không đủ điều kiện" .-> U["Chưa kết luận; ghi nguyên nhân"]
 D -. "Không tái lập khớp" .-> U
 F -. "Không hợp lệ hoặc thiếu trạng thái" .-> U
```

Các khối E–F là vị trí có thể phát triển đóng góp, không có nghĩa đã có một thuật toán mới ở đây. Ba nhãn đầu ra dự kiến: SATISFIES_CRITERIA, DOES_NOT_SATISFY_CRITERIA, INCONCLUSIVE. Nhãn âm chỉ có ý nghĩa đối với tiêu chí và phạm vi đã xác định.

Lưu nguyên nhân riêng: MISSING_STATE, OUT_OF_SCOPE, ORIGINAL_REPLAY_MISMATCH, PROTOCOL_INVALID, EXECUTION_ERROR, INSUFFICIENT_EVIDENCE. Đây là mã đề xuất, có thể điều chỉnh khi đặc tả.

## 7. Đặc tả đối chứng phải có trước khi tính thiệt hại

Tạo `docs/intervention-spec.md` và ghi rõ:

- Trạng thái khởi đầu: block hash, parent hash, chain ID, cấu hình hardfork và vị trí giao dịch.
- Giao dịch nào bị loại/di chuyển, dựa trên bằng chứng nào; giữ nguyên thứ tự những giao dịch còn lại ra sao.
- Khoảng block cần chạy, môi trường block, xử lý nonce, số dư, gas và giới hạn block.
- Cách xác định victim, tập địa chỉ nghi vấn và giới hạn khi quy kết cùng chủ sở hữu.
- Điều kiện thỏa tiêu chí, cách tính lượng token, lợi ích và chi phí giao dịch.
- Cách xử lý giao dịch phụ thuộc, revert và trường hợp không thể tạo đối chứng hợp lệ.

Phương án khởi đầu để đánh giá: bỏ tập giao dịch nghi vấn đã chỉ định, giữ nguyên thứ tự và nội dung giao dịch còn lại. Không tự sửa nonce, bù tiền hoặc thay calldata để ép chạy. Nếu cần một can thiệp khác, tạo phiên bản đặc tả riêng và báo kết quả riêng.

Replay đầy đủ là tham chiếu cho cùng phép can thiệp, không phải chân lý nhân quả tuyệt đối. Khi chỉ cần đầu ra victim, xác định prefix cần thiết; khi phân tích lợi ích cả chuỗi, chạy đủ horizon tương ứng.

Nếu actual và counterfactual đều thành công, cùng đầu vào và cùng token đầu ra, có thể báo `delta_output = output_counterfactual - output_actual` bằng đơn vị token gốc. Delta dương biểu thị đầu ra tốt hơn trong đối chứng. Chưa tự gọi là tổn thất USD. Nếu một nhánh revert, phải phân tích số dư và phí riêng, không lấy output bằng 0 để suy ra thiệt hại toàn bộ đầu vào.

## 8. Dữ liệu và khả năng tái lập

Mỗi case cần tối thiểu:

| Trường | Ý nghĩa |
|---|---|
| case_id, chain_id, block_hash, block_number | Định danh bất biến |
| tx_hashes, transaction_indices | Giao dịch và thứ tự |
| victim_tx, suspected_attacker_txs | Vai trò nghi vấn, không coi là sự thật mặc định |
| pool_addresses, token_addresses | Hợp đồng liên quan |
| candidate_source, sampling_group | Nguồn phát hiện và nhóm lấy mẫu |
| intervention_spec_version | Quy tắc đối chứng đã dùng |
| raw_data_manifest, checksums | File nguồn và kiểm tra toàn vẹn |
| client_version, hardfork, config_hash | Môi trường thực thi |
| actual_replay, counterfactual_execution | Trạng thái và kết quả hai kịch bản |
| verdict, reason_codes, evidence_paths | Kết luận và bằng chứng truy vết |

Giữ dữ liệu tải về bất biến; kết quả dẫn xuất lưu riêng. Dùng số nguyên cho lượng token, không float. Lưu nguồn RPC và thời điểm lấy nhưng không lưu khóa API. Một receipt không thay thế trạng thái cần để replay; một file trace cũng không mặc định đủ để dựng EVM độc lập.

Lấy mẫu từ: (a) detector đồng thuận; (b) detector bất đồng; (c) ngoài tập được detector đánh dấu; (d) synthetic có cơ chế biết trước. Báo nhóm riêng. Synthetic chứng minh cơ chế trong môi trường kiểm soát, không chứng minh tần suất thực tế.

## 9. Các giai đoạn triển khai và cổng quyết định

### Phase 0 — Kiểm kê repository và đặc tả

Đọc code, tài liệu, kết quả có sẵn; kiểm tra quyền truy cập dữ liệu lịch sử. Tạo inventory, environment report, intervention spec và danh sách câu hỏi chưa giải quyết. Chưa tải hàng loạt hoặc mua dịch vụ. Nếu thiếu RPC, tiếp tục bằng fixture nhỏ và báo rõ phần bị chặn.

Hoàn thành khi có phạm vi, schema case và quy tắc đối chứng review được.

### Phase 1 — Replay đúng một trường hợp

Chọn một giao dịch thật trong phạm vi, tải dữ liệu cần thiết, chạy thứ tự gốc. Đối chiếu status, gas dùng khi môi trường cho phép đối chiếu chính xác, log, token output và số dư liên quan. Ghi rõ trường nào đã/ chưa so khớp. Không chỉ kiểm tra lệnh trả exit code 0.

Hoàn thành khi chạy lại được từ dữ liệu/cấu hình đã lưu và giải thích mọi sai lệch. Không bỏ qua mismatch để sang bước đo tác động.

### Phase 2 — Baseline và tập pilot

Mục tiêu kế hoạch: 20–50 case nếu dữ liệu cho phép, không coi đây là số case đã có. Tái lập baseline từ mã hoặc định nghĩa công bố; ghi phiên bản, khác biệt và điều kiện hỗ trợ. Tách lỗi code khỏi giới hạn phương pháp.

So sánh cùng can thiệp. Phương pháp gốc dùng đổi thứ tự và phương pháp dùng loại giao dịch phải ghi là khác câu hỏi, không tự gọi khác kết quả là baseline sai.

Hoàn thành khi có báo cáo case với nguồn, lệnh tái lập, kết quả và phân tích nguyên nhân; trường hợp không tìm thấy thất bại cũng phải báo.

### Phase 3 — Quyết định gap

Tiếp tục thiết kế phương pháp nếu có: thất bại tái lập được hoặc nhóm case bị loại có ý nghĩa; prior work chưa giải quyết cùng điều kiện; và một cách cải thiện có thể kiểm chứng.

Nếu full replay đã rẻ, không lấy tăng tốc làm động lực. Nếu chỉ làm giao diện hoặc đóng gói, ghi là engineering. Không nới phạm vi vô hạn để cố tìm novelty. Đổi phạm vi phải giải thích ảnh hưởng đến dữ liệu và đánh giá.

### Phase 4 — Phương pháp blockchain

Chọn giải pháp từ nguyên nhân thực tế: kiểm tra tính hợp lệ, xử lý phụ thuộc hoặc thực thi chọn lọc. Với chọn lọc, truy cập trạng thái trong lịch sử chưa đủ nếu đường chạy đối chứng đổi nhánh. Cần điều kiện áp dụng, kiểm tra lúc chạy và fallback được đo chi phí.

Không gọi là soundness (bảo đảm đúng đắn) chỉ vì test đều pass. Nếu có định lý, nêu mô hình, giả định và chứng minh; nếu chỉ có kiểm chứng thực nghiệm, mô tả đúng mức bằng chứng đó.

### Phase 5 — Đánh giá độc lập

Khóa phương pháp trước tập đánh giá cuối; tách thời gian và không để cùng sự kiện xuất hiện ở nhiều tập. So baseline, full replay và phương pháp mới với cùng dữ liệu/can thiệp. Báo cả lỗi, timeout, fallback và trường hợp chưa kết luận.

### Phase 6 — AI tùy điều kiện

Chỉ bắt đầu khi đã có bộ kiểm chứng và đủ dữ liệu. Nhiệm vụ ưu tiên: xếp hạng case để chọn xác minh dưới ngân sách cố định. So với ngẫu nhiên, luật đơn giản và mức bất đồng. Chỉ dùng feature có trước lúc xác minh, không dùng kết quả replay làm đầu vào dự đoán chính nó.

Định nghĩa trước “case có giá trị” và đơn vị ngân sách (thời gian/RPC/chi phí). Đánh giá theo thời gian, giữ nhóm ngoài phát hiện heuristic. AI không quyết định tính hợp lệ, không vô hiệu hóa kiểm tra bắt buộc. Nếu AI không hơn baseline đơn giản, không đưa AI vào đóng góp chính.

## 10. Chỉ số và kiểm thử

- Tỷ lệ replay gốc khớp; phân loại nguyên nhân mismatch.
- Mức khớp counterfactual với full replay dưới cùng can thiệp.
- Số case baseline không xử lý được nhưng phương pháp mới kiểm chứng được.
- Số kết luận sửa được với bằng chứng tham chiếu độc lập; không tự nhận sửa đúng khi chỉ khác baseline.
- Tỷ lệ INCONCLUSIVE, fallback, timeout; báo mẫu số đầy đủ.
- Thời gian median/p95, RAM, số lần gọi RPC, byte truy xuất; tách tải dữ liệu và thực thi, cold/warm cache.
- AI: số case thỏa mục tiêu được xác minh dưới cùng ngân sách; không suy ra recall toàn mạng từ tập ứng viên.

Kiểm thử cần bao phủ: giao dịch nền độc lập, nền thay đổi cùng pool, phụ thuộc nonce/số dư, nhánh thực thi thay đổi, actual/counterfactual revert, thiếu trạng thái và token ngoài phạm vi. Fixture phải biết nguồn hoặc đánh dấu synthetic. Không hardcode kết quả mong đợi từ chính output của phương pháp đang đánh giá.

## 11. Cấu trúc repository dự kiến

| Đường dẫn | Vai trò |
|---|---|
| PROJECT_BRIEF.md | Bối cảnh tổng thể này |
| docs/intervention-spec.md | Định nghĩa đối chứng |
| docs/related-work.md | Mapping công trình và bằng chứng novelty |
| docs/decisions.md | Quyết định và lý do thay đổi |
| docs/progress.md | Tiến độ có bằng chứng |
| src/ingest/ | Thu thập dữ liệu |
| src/replay/ | Bộ thực thi và kiểm tra replay |
| src/verification/ | Tiêu chí và kết luận |
| src/evaluation/ | Đo đạc và báo cáo |
| tests/fixtures/ | Case nhỏ có thể tái lập |
| data/raw/, data/derived/ | Dữ liệu gốc và dẫn xuất; không commit dữ liệu lớn |
| artifacts/runs/ | Manifest và kết quả từng lần chạy |

Đây là gợi ý, không bắt buộc tái cấu trúc repository đã tồn tại. Ưu tiên stack hiện có. Nếu bắt đầu mới, có thể dùng Python điều phối và một execution client thích hợp; chọn phiên bản sau khi kiểm tra tương thích. Fork mainnet không tự bảo đảm truy cập đủ trạng thái lịch sử hay replay đúng vị trí trong block. Chưa cần GPU.

## 12. Related work bắt buộc đối chiếu

Các nguồn sau là đầu mối từ trao đổi trước; Codex phải đọc phiên bản nguồn và code liên quan trước khi dùng làm baseline. Không coi danh sách này là survey toàn diện hoặc xác nhận novelty.

| Công trình | Phần cần đối chiếu |
|---|---|
| [MEV Detection for Ethereum Security](https://doi.org/10.1109/TETC.2026.3700162) | Agreement khác accuracy; hạn chế nhãn và heuristic |
| [Combatting Front-Running in Smart Contracts](https://doi.org/10.1109/TSE.2023.3270117) | Attack/attack-free scenarios; ảnh hưởng giao dịch xen giữa; điều kiện giao thức |
| [Using state changes to detect and simulate transaction order dependency](https://repositum.tuwien.at/handle/20.500.12708/202784) | Luận văn 2024; mô phỏng bằng thay đổi trạng thái, lọc phụ thuộc và case bị loại |
| [Remeasuring Arbitrage and Sandwich Attacks](https://arxiv.org/abs/2405.17944) | Profitability, cấu trúc sandwich và mục đích replay |
| [No Place to Hide](https://arxiv.org/abs/2609.28115) | Phạm vi cross-block và đối chứng một chặng swap; không đồng nhất full transaction replay |
| [The Origins of MEV](https://arxiv.org/abs/2604.27979) | Attribution arbitrage bằng mô phỏng; khác phạm vi sandwich |

Đọc thêm program slicing, incremental execution và dependency-aware replay để kiểm tra trùng ý tưởng thuật toán. Với mỗi nguồn, ghi phiên bản/ngày, section, giả định, can thiệp, dữ liệu, code, hạn chế và phần khác của dự án. Không suy ra trạng thái xuất bản từ tên file; không coi preprint là journal đã phản biện.

## 13. Quy tắc làm việc cho Codex

1. Đọc tài liệu này và hướng dẫn repo; báo ngắn mục tiêu, hiện trạng và bước tiếp theo.
2. Kiểm tra thực tế trước khi tuyên bố đã cài, tải, chạy, tái lập hoặc sửa được lỗi.
3. Triển khai tăng dần; ưu tiên một case end-to-end trước framework lớn.
4. Không bịa transaction hash, số liệu, nhãn, citation hoặc kết quả kiểm thử.
5. Không tự lấy heuristic/ZeroMEV làm ground truth. Không dùng majority vote để chứng minh đúng.
6. Không tự sửa dữ liệu giao dịch để ép đối chứng thành công. Mọi thay đổi ngữ nghĩa phải version và giải thích.
7. Không gửi giao dịch lên mạng thật, dùng private key có tài sản hoặc mua hạ tầng trong tác vụ nghiên cứu này. Chỉ phân tích ngoại tuyến/local fork; giữ bí mật RPC trong biến môi trường.
8. Không ghi đè dữ liệu gốc. Ghi lệnh, config, commit và output để người khác tái lập.
9. Không đưa AI vào trước khi Phase 5 có kết quả và Phase 6 có động lực đo được.
10. Sau mỗi task, cập nhật trạng thái DONE / PARTIAL / BLOCKED / NOT_STARTED, bằng chứng, giới hạn và bước tiếp theo.

## 14. Task đầu tiên cho Codex

**Task 00 — Đọc, kiểm kê và chuẩn bị một case replay.**

- Đọc PROJECT_BRIEF.md và mọi hướng dẫn áp dụng trong repository.
- Kiểm kê code, môi trường, nguồn RPC, dữ liệu và các kết quả đã tồn tại; không in secret.
- Viết bản nháp intervention spec và schema case.
- Chọn một trường hợp có nguồn thật, kiểm tra có đủ dữ liệu thực thi không.
- Nếu đủ điều kiện, triển khai luồng tối thiểu tải/đọc dữ liệu và replay gốc; lưu kết quả đối chiếu.
- Nếu bị chặn, ghi chính xác dữ liệu/quyền truy cập thiếu; vẫn hoàn thiện schema và fixture synthetic được đánh dấu rõ.

Chưa triển khai thuật toán cải tiến, AI hoặc benchmark lớn trong Task 00. Đầu ra cần review được: inventory, intervention spec, case manifest và báo cáo replay hoặc blocker.

## 15. Hiện trạng tại thời điểm viết

Đã thống nhất mục tiêu và pipeline dự kiến. Tài liệu này không xác nhận repository local nào đã có bộ replay hoàn chỉnh, không xác nhận đã chạy mainnet replay, không xác nhận có 20–50 case thật và không xác nhận novelty. Các artifact hoặc thử nghiệm từng trao đổi phải được Codex kiểm tra lại nguồn và khả năng tái lập trước khi sử dụng.

Mốc thành công đầu tiên: một case gốc được replay đúng và một báo cáo đáng tin về khả năng kiểm chứng đối chứng. Mốc nghiên cứu quan trọng: một giới hạn kỹ thuật có bằng chứng và phương pháp cải thiện vượt được baseline trong cùng điều kiện.
