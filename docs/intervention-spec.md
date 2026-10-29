# Intervention spec: remove-suspects-v1

Trạng thái: bản nháp review được, 27/10/2026. Đặc tả nghiên cứu cho Ethereum bên dưới là mục tiêu chung. Đã có pool model và backend original-prefix EVM giới hạn trước Merge; R0 mainnet chưa replay thành công.

## Phạm vi

Ethereum L1, cùng block, victim exact-input một hop, canonical Uniswap V2, ERC-20 có chuyển token thông thường. Cần chứng cứ factory/getPair, token0/token1 và runtime bytecode; cần kiểm tra calldata/path và hành vi token. Thiếu chứng cứ -> INCONCLUSIVE/INSUFFICIENT_EVIDENCE; biết là ngoài phạm vi -> INCONCLUSIVE/OUT_OF_SCOPE. Không suy ra scope từ tên router.

V3/V4, cross-block/cross-chain, multi-hop, exact-output, fee-on-transfer, rebasing và suy luận ý định ngoài phạm vi. Detector agreement không phải nhãn đúng.

## Trạng thái và horizon

Case Ethereum phải pin chain ID 1, block number/hash, parent hash, toàn bộ giao dịch từ index 0, client/version/config hash và hardfork tương ứng block. Khởi đầu tại state cuối parent, áp dụng đầy đủ chuyển trạng thái đầu block theo hardfork rồi chạy prefix. Nếu dùng state ngay trước front phải chứng minh nó được dựng từ đúng prefix trước đó; không dùng state cuối target block.

Block context giữ nguyên các trường có nghĩa theo hardfork: number, timestamp, beneficiary/coinbase, gas limit, base fee, difficulty/prevrandao, ancestor hashes, blob fields nếu có. Phải xét system calls/withdrawals và các transition khác tại đúng vị trí. Backend EVM 0.3.0 chỉ hỗ trợ Byzantium đến trước Merge; các system calls/withdrawals và transition sau Merge bị từ chối rõ ràng.

Horizon cho output victim: index 0 đến victim. Horizon khi muốn phân tích toàn sự kiện và lợi ích các chân: ít nhất đến suspect cuối cùng; có thể cần cả block theo câu hỏi đã đăng ký. Collector tải đến max index của victim và các suspect. Lệnh replay-actual thực thi prefix từ index 0 nếu bundle/witness đủ, với gas/context gốc; chưa có R0 mainnet replay thành công. Pool model luôn thực thi toàn bộ danh sách trong fixture, không tự cắt sau victim; số dư trong báo cáo là cuối horizon.

## Can thiệp

Input là tập hash nghi vấn được case chỉ định với nguồn bằng chứng. Bỏ chính các giao dịch đó; không reorder, sửa nonce, input, calldata, minOut, gas, chữ ký, người gửi hoặc cấp thêm số dư. Giữ nguyên thứ tự tương đối và nội dung tất cả giao dịch còn lại, gồm giao dịch nền khác pool. Phải bắt đầu cả hai nhánh từ cùng state/context. Không tái sử dụng kết quả thực thi của giao dịch nền: nó có thể đổi nhánh dưới đối chứng.

Nếu transaction bị loại tạo nonce gap hoặc không đủ số dư trả upfront protocol cost, đối chứng PROTOCOL_INVALID -> INCONCLUSIVE. Thiếu state là MISSING_STATE. Không bù tiền/nonce. EVM revert là thực thi hợp lệ theo protocol; giữ gas/nonce và rollback tác động EVM. Không đồng nhất revert với protocol-invalid. Một giao dịch không đủ ERC-20 trong lúc contract thực thi thường revert; không mặc định đó là invalid transaction.

Một phép reorder hoặc state overwrite là can thiệp khác: cần spec version, kết quả và câu hỏi nghiên cứu riêng. Full replay chỉ là tham chiếu của cùng can thiệp; chưa phải ground truth nhân quả tuyệt đối.

Phạm vi so sánh đã khóa trong [`comparison-question-2026-10.md`](comparison-question-2026-10.md). Thí nghiệm đảo thứ tự, nếu chạy, được đặc tả riêng trong [`reorder-v1-protocol.md`](reorder-v1-protocol.md); nó không thuộc kết quả `remove-suspects-v1`.

## Gate replay gốc

Trước đối chứng phải so original status, receipt logs, victim output, các balance liên quan; gas khi môi trường cho phép so chính xác. Mismatch dừng suy luận. Ghi trường đã so/chưa so và lý do. Receipt/trace không thay thế archive state.

Pool model hiện chỉ so status, output raw và toàn bộ pool reserves sau từng transaction với quan sát synthetic versioned. Không so EVM logs, gas hay state root. Report luôn ghi checked/unchecked fields và nguồn quan sát. Thiếu bất kỳ quan sát giao dịch nào -> INSUFFICIENT_EVIDENCE; khác quan sát -> ORIGINAL_REPLAY_MISMATCH.

## Đại lượng báo cáo

Victim và input giữ nguyên giữa hai nhánh theo cùng transaction object. Chỉ khi hai nhánh SUCCESS và cùng token đầu ra, tính `delta_output_raw = output_counterfactual - output_actual`. Mọi lượng token dùng số nguyên. Không quy đổi USD hoặc kết luận toàn bộ delta là tổn thất kinh tế duy nhất. Revert ở một/both nhánh -> output tương ứng và delta là null; báo status, vector số dư cuối horizon và phí riêng.

Tập suspect không xác định danh tính thực. Cùng sender chỉ là liên hệ on-chain; dùng chung router không chứng minh cùng chủ. Tiêu chí cuối về sandwich cần cấu trúc front/victim/back, chứng cứ liên kết, round-trip tài sản và lợi ích ròng có định giá chi phí trước khi cấp nhãn. Tiêu chí kinh tế này chưa được preregister/implement; không cấp SATISFIES_CRITERIA hoặc DOES_NOT_SATISFY_CRITERIA ở Task 00. Mọi output hiện INCONCLUSIVE, có thể kèm SYNTHETIC_CONDITIONAL_EFFECT.

## Giới hạn pool model v1

Fixture không giả làm chain mainnet: kind SYNTHETIC_POOL_MODEL; hardfork not-applicable-pool-model-v1. Pool math dùng phí 997/1000, chia lấy sàn, reserves dương, exact-input cố định. Accounts có nonce, balances và fee_raw cố định bằng NATIVE; đây không phải gas đo từ EVM. Không có signature, allowance, callback, token hooks, integer overflow, max reserve uint112, block gas accounting, fee market hoặc rollback call-stack EVM. Chỉ token standard được thực thi. Missing token balance phải khai báo, không tự điền zero. Revert mô hình giữ nguyên input/reserves nhưng tăng nonce và trừ phí. Không dùng kết quả này để đánh giá độ đúng Ethereum.

## Bằng chứng

Input case snapshot, source/version, config/code hashes, git commit/dirty, raw manifest/checksums và report riêng mỗi run. Thời gian ghi UTC; ngày tài liệu theo Asia/Saigon. Dữ liệu gốc không ghi đè. Không lưu RPC credentials. Ghi BLOCKED/PARTIAL thay vì gán nhãn âm nếu thiếu dữ liệu.

## Gate original-prefix EVM 0.3.0

Lệnh replay-actual không áp dụng can thiệp: chỉ thực thi lịch sử gốc trước. Signed type 0/1/2 phải khớp sender/hash, toàn bộ transaction trie phải khớp header; account/storage proof và bytecode phải khớp parent root. Kiểm tra status, gasUsed, cumulativeGasUsed và thứ tự log; quan sát balance/nonce/storage chỉ so khi có nguồn và horizon rõ ràng. Mismatch dừng ngay, thiếu proof không được điền zero.

Report tách replay_status khỏi verdict: ORIGINAL_REPLAY_MATCHED chỉ xác nhận các trường đã kiểm tra, không cấp nhãn sandwich. PoW/consensus, full end-of-block state root, token balance và output độc lập vẫn là các giới hạn riêng. Scope được đánh giá trong sidecar `data/manifests/<case>.scope.json` và phải ghép đúng block/parent trước khi chạy can thiệp.

## EVM remove-suspects-v1

`replay-counterfactual <bundle> <original-run>` chỉ chạy khi original run khớp đầy đủ các receipt được kiểm tra, đúng checksum bundle, và có scope sidecar đã xác nhận. Nhánh dùng lại parent-state witness, bỏ đúng suspect hashes, rồi áp dụng nguyên chữ ký, nonce, calldata, gas limit và thứ tự tương đối của mọi giao dịch còn lại. Không so receipt nhánh với receipt canonical vì can thiệp làm chúng thay đổi. Nonce gap hoặc thiếu upfront balance dừng với PROTOCOL_INVALID; không tự sửa.

Victim output được đọc từ ERC-20 Transfer log của victim và so với output log của original run khi cùng token, cả hai SUCCESS. Delta là hiệu ứng có điều kiện của tập giao dịch bị bỏ, không phải nhãn sandwich hay tổn thất/profit. Historical token/native balances tại prefix horizon vẫn chưa được đối chiếu độc lập nếu thiếu nguồn state chính xác tại horizon.

### Trạng thái balance quan sát tại victim horizon — 2026-10-28

Pilot 30 case đã bổ sung balance quan sát ngay trước và sau victim bằng `balanceOf` trong state của proof-backed EVM replay cùng native ETH balance từ state. Tất cả original và remove-suspects victim prefixes đều có observations; input/output delta, scoped log, transaction value và victim gas reconciled trong 30/30. Đây là quan sát độc lập với log arithmetic nhưng cùng execution client/state witness; chưa phải đối chiếu với client thứ hai. Một remove-suspects full block vẫn protocol-invalid do nonce gap sau victim, nên full-block counterfactual hợp lệ là 29/30. Xem [báo cáo balance/economics](pilot-victim-economics-20261028T132550546202Z.md). Các tiêu chí actor linkage, asset round trip và valued net benefit vẫn chưa được thỏa mãn hoặc preregistered; verdict vẫn `INCONCLUSIVE`.
