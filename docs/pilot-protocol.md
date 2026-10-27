# Protocol pilot — baseline ứng viên và kiểm chứng replay

Trạng thái: `PARTIAL` — đã chạy một phép sàng lọc hậu nghiệm quanh R2; chưa hình thành pilot 30 case.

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

Bốn seed cục bộ đã rà soát được ghi trong [`data/manifests/pilot-screening.csv`](../data/manifests/pilot-screening.csv): R0 ngoài scope strict, R1 chưa xác minh scope, R2 đủ scope/replay nhưng là case study đã biết trước và không thuộc quota độc lập. R2 và R3 là case study hậu nghiệm; hiện có 0/30 case được chấp nhận vào pilot độc lập.

Đã kiểm tra [danh sách Drive công khai](https://drive.google.com/drive/folders/1uj2pM5KwT7Fqls_xPDB73apkvnMR7J-W) bằng folder listing và ZIP central directory qua HTTP range; link OneDrive primary trả HTTP 403 trong lần truy cập này. Không tải archive lớn. Drive ghi `SandwichAttackOnBlockchainTest.tar.gz` khoảng 20 GB, `SandwichAttackInMempoolTest.tar.gz` khoảng 43 GB, `Eigenphi.tar.gz` khoảng 732 MB; gói `SandWatch.zip` khoảng 496 MB. ZIP này có các thư mục `Blockchain/` và `Mempool/` với file block buckets từ `19000000.json` tới `19900000.json`, không chứa block R2 11,876,661. Đây là dữ liệu post-Merge, còn backend hiện tại chưa hỗ trợ chuyển tiếp post-Merge; không phù hợp cho replay trong phạm vi engine hiện tại. Không tải các archive nhiều chục GB hoặc thêm raw data vào repo.

Một public RPC lấy được block đã biết nhưng không cung cấp chỉ mục toàn mạng để tạo mẫu detector-disagreement có mẫu số. Tiếp tục Phase 2 khi có candidate list/dataset phù hợp với hardfork được hỗ trợ và có thể lưu checksum; sau đó chạy scope gate trước khi chọn theo seed `42`. Không dùng R2 hoặc R3 để lấp quota.
