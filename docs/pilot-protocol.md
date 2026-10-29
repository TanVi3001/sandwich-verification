# Protocol pilot — baseline ứng viên và kiểm chứng replay

Trạng thái: `PARTIAL` về tiêu chí nghiên cứu; `DONE` cho lượt replay mẫu 30 case: 30 original khớp và tái lập offline, 29 đối chứng hoàn tất offline, một đối chứng protocol-invalid do nonce gap. Xem [báo cáo batch](pilot-batch-20261028T120700493441Z.md). Số dư độc lập, economics và tiêu chí sandwich chưa được chứng nhận. Các mục ghi nhận ban đầu bên dưới được giữ lại như lịch sử nghiên cứu.

## Mục tiêu và đơn vị

Pilot là nghiên cứu thăm dò có chủ đích, không ước lượng tỷ lệ sandwich trên Ethereum và không tạo nhãn ground truth từ detector. Đơn vị mẫu là một sự kiện victim trong một block; các cặp suspect cho cùng victim không được tính thành các case độc lập.

Mục tiêu kế hoạch từ hướng nghiên cứu là 30 case, chia đều ba nhóm. Chỉ lấy mẫu sau khi rà soát nguồn và điều kiện scope; lưu cả ứng viên bị loại cùng lý do. Nếu các nhóm không đủ dữ liệu, báo số thực có được và không bù bằng synthetic.

| Nhóm chính | Quota | Định nghĩa vận hành pilot |
|---|---:|---|
| `adjacent` | 10 | Hai leg nghi vấn đứng ngay hai phía victim theo transaction index: `front = victim - 1`, `back = victim + 1`. |
| `background_same_pool_swap` | 10 | Có ít nhất một giao dịch khác victim/legs, nằm giữa front và back, thành công và phát `UniswapV2 Swap` từ đúng pool đã xác minh. Ghi riêng số event và transaction. |
| `disagreement_revert_ambiguous` | 10 | Một trong các trường hợp: detector đã định danh bất đồng; giao dịch liên quan revert; hoặc quy tắc không quyết định được vai trò. Ghi subtype; không gộp chúng thành một loại lỗi. |

Mỗi case chỉ có một `primary_stratum` để tránh đếm lặp; các thuộc tính khác được lưu làm cờ phụ. Các định nghĩa này là quy tắc lấy mẫu cho pilot, không phải định nghĩa phổ quát về sandwich.

## Candidate baseline

Nguồn tạo ứng viên ban đầu là heuristic transfer-pattern của SandWatch, lấy từ [commit `b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5`](https://github.com/fduwch/SandWatch/tree/b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5), cụ thể [MethodTotalTestBlockchain.py](https://github.com/fduwch/SandWatch/blob/b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5/Heuristic/MethodTotalTestBlockchain.py). README của repo nói dataset đầy đủ được liên kết qua [OneDrive/Google Drive](https://github.com/fduwch/SandWatch/blob/b63c9a4c41f4d5e2f7f0d4e264c9b2ed631ad1b5/README.md). Phần đã khảo sát và chạy là `get_event_from_csv`, `getTokenTransferInfo`, `detectSandwichAttackByHeuristic`: lọc Transfer logs, tìm cặp giao dịch có `from` hoặc `to` trùng và mẫu chuyển token ngược quanh địa chỉ core trong cửa sổ ba block.

Đây chỉ là **candidate prefilter**. Không chạy graph construction, Dual-GNN/PU hay các bước post-check của toàn bộ SandWatch; không gọi output là ground truth, precision, recall hay độ chính xác. Bước baseline này cũng không phải baseline cho phép can thiệp replay. Khi so sánh phương pháp replay, mọi phương pháp phải chạy cùng `remove-suspects-v1`; tuple-reorder và state-overwrite/filter là câu hỏi khác và phải báo riêng.

## Ghi nhận case study R3 ngày 28/10/2026

- Nguồn: test triplet trong README của Forta detector, block 14,597,944; transaction index 3/4/5. Đây là case đã được detector công bố, không phải mẫu độc lập hay ground truth.
- Scope: canonical Uniswap V2, victim exact-input một hop WETH→SQUAWK, transfer behavior được xác minh cho transfer quan sát được tại parent. Xem [`R3_Forta_adjacent_SQUAWK.scope.json`](../data/manifests/R3_Forta_adjacent_SQUAWK.scope.json).
- Original replay: 283/283 transaction receipts khớp status, gas, cumulative gas và logs; victim status 1, gas 102,511, output 6,548,251,832.924259576383263145 SQUAWK.
- Remove-suspects replay: bỏ đúng hai candidate ở index 3 và 5, giữ nguyên 281 signed transactions còn lại; 281/281 được thực thi. Victim status 1, gas 112,927; output 6,613,378,435.950948819857985443 SQUAWK, chênh +65,126,603.026689243474722298 SQUAWK so với original.
- Output lấy từ Transfer log khớp replay/receipt; token balance độc lập và end-of-block state root chưa được kiểm tra. Common ownership, intent, attacker profit và nhãn sandwich vẫn chưa được xác lập. Đây là hiệu ứng của can thiệp cụ thể, không phải kết luận attack/loss.
- R3 được phân loại `adjacent` để mô tả cấu trúc, nhưng là `CASE_STUDY_ONLY` và không tính vào quota 30 vì nguồn là detector test đã biết trước.

## Gate và các trường cần ghi cho mỗi case

1. Ghi nguồn, block hash/number, transaction hashes/indices, pool, token, baseline/version và thời điểm lấy dữ liệu.
2. Xác nhận canonical Uniswap V2, victim exact-input một hop, token transfer thông thường tại parent state; nếu thiếu bằng chứng thì `scope_unverified`, không đưa vào mẫu đủ điều kiện.
3. Lưu original replay và báo trường khớp/chưa kiểm tra. Chỉ đọc counterfactual nếu actual replay đạt điều kiện theo `docs/intervention-spec.md`.
4. Với `remove-suspects-v1`, chỉ bỏ chính xác các hash đã chỉ định; giữ nguyên thứ tự/nội dung signed của giao dịch còn lại; không sửa nonce, balance hay calldata.
5. Ghi status/gas/logs/output/balances, replay status, intervention validity, lý do loại và artifact path. Revert không được đổi thành output bằng 0 để tính delta.

Chỉ báo số đếm với mẫu số rõ ràng: số seed đã rà soát, số scope-qualified, số replay matched, số đủ điều kiện mỗi stratum, số bị loại theo lý do, số inconclusive và số thiếu dữ liệu. Không suy ra prevalence mạng từ pilot có chủ đích.

## Trạng thái tuyển mẫu và điều kiện tiếp tục

Các nhận định 0/30 và scope sample 7/36 trong những đoạn lịch sử phía trên đã được thay thế bởi lượt sàng lọc/replay mở rộng ngày 28/10/2026. Candidate pool pre-Merge có 2,234 ứng viên; pilot cố định 30 case đã qua scope, cả 30 original replay khớp và tái lập offline. Remove-suspects full-block replay hoàn tất hợp lệ ở 29/30; case còn lại dừng do nonce gap, không được sửa. Tất cả 30 victim horizons có balance/economics observations. Xem [candidate-pool report](candidate-pool-2026-10.md), [pilot batch report](pilot-batch-20261028T120700493441Z.md), [nonce-gap follow-up](pilot-case-nonce-gap-followup.md), và [victim economics](pilot-victim-economics-20261028T132550546202Z.md).

Phép so sánh đã khóa trong [comparison question](comparison-question-2026-10.md). Không tìm thấy trong nguồn đã rà một published method dùng đúng remove-suspects intervention và cùng victim-horizon outcome; đây là kết luận của phạm vi rà soát hiện tại, không phải khẳng định exhaustive absence. Protocol `reorder-v1` được ghi riêng trong [tài liệu reorder](reorder-v1-protocol.md) và chưa được implement/run. Phase 2 hiện `DONE` cho pilot và baseline liên quan đã tái lập; kết quả Lechner/T-RACE dùng đảo thứ tự một cặp nên là câu hỏi riêng, không phải baseline trực tiếp của remove-suspects. Phase 3 vẫn `NO-GO` cho novelty claim.
