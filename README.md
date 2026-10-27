# sandwich-verification

Repo GitHub **private**: [TanVi3001/sandwich-verification](https://github.com/TanVi3001/sandwich-verification), nhánh `main`.

Nghiên cứu kiểm chứng sandwich bằng replay và đối chứng thực thi. Phiên bản 0.3.0 có hai luồng riêng: mô hình pool synthetic và replay bytecode EVM từ witness trạng thái parent block.

**Backend đã replay khớp một case mainnet R2 và chạy được đối chứng loại giao dịch.** Kết luận nghiên cứu vẫn `INCONCLUSIVE`; chưa gán nhãn sandwich, ownership hoặc intent.

## Chạy nhanh

```powershell
Set-Location 'E:\BlockChain\sandwich-verification'
uv sync --frozen
uv run sandwich-verification doctor
uv run sandwich-verification evm-demo
uv run python -m unittest discover -s tests -v
```

`evm-demo` không cần RPC. Kết quả mong đợi: `replay_status: ORIGINAL_REPLAY_MATCHED`, so khớp 3 giao dịch ký với status, gas, logs và các quan sát balance/nonce/storage được tính trước. Các opcode SSTORE/SLOAD, LOG và REVERT được thực thi bởi Py-EVM. Fixture mang nhãn `SYNTHETIC_EVM`; đây không phải mainnet.

`verdict: INCONCLUSIVE` là nhãn nghiên cứu về sandwich, độc lập với trạng thái replay gốc. Vì chưa kiểm chứng scope/linkage/lợi ích ròng, replay gốc khớp vẫn không được cấp nhãn sandwich.

Mô hình pool 13 case trước đó vẫn chạy bằng `uv run sandwich-verification demo`. CLI `nckh` vẫn là alias. Python >=3.12; môi trường đã kiểm tra 3.13.5; dependency được khóa trong uv.lock.

## Replay EVM từ bundle

```powershell
uv run sandwich-verification replay-actual tests/fixtures/evm/bytecode-prefix --offline
```

Với dữ liệu thật, đặt RPC archive vào biến môi trường của shell hiện tại rồi thu thập một case:

```powershell
$env:ETH_RPC_URL = 'https://your-archive-endpoint'
# Optional: distribute proof reads across public endpoints and fail over on errors.
$env:ETH_RPC_FALLBACK_URLS = 'https://fallback-one;https://fallback-two'
uv run sandwich-verification collect data/manifests/R2_WETH_USDC_single_hop.seed.json --max-transactions 200 --full-block --skip-raw-transactions
uv run sandwich-verification replay-actual data/raw/<bundle-vua-tao> --max-rpc-calls 1000
```

Backend lấy `eth_getProof`/`eth_getCode` tại **parent hash** cố định, kiểm tra proof theo state root, kiểm tra code hash và ghi witness để chạy lại offline:

```powershell
uv run sandwich-verification replay-actual data/raw/<bundle> --offline --witness artifacts/runs/<run-truoc>/state-witness.json
```

Không cấp tiền, sửa nonce, đổi calldata hoặc gửi transaction qua RPC. Thiếu proof/code/ancestor phải dừng với MISSING_STATE, không tự điền zero. Sai receipt dừng trước mọi phép tính tác động.

Phạm vi backend hiện tại: original prefix từ index 0 và remove-suspects counterfactual; hardfork Byzantium đến trước Merge; signed transaction type 0/1/2. Không hỗ trợ post-Merge/system transitions, finalization/reward cuối block hoặc chứng nhận toàn bộ state root cuối block. Header/state root từ nguồn cung cấp là trust anchor; không xác thực PoW/consensus.

Đối chứng chỉ chạy sau original match và scope sidecar khớp block/parent. Nó bỏ đúng suspect hashes, giữ nguyên signed fields và thứ tự các giao dịch còn lại, không sửa nonce/balance. Ví dụ R2: bỏ index 120/182 tăng output log-derived của victim từ 38,776.710501 lên 38,781.067461 USDC (+4.356960 USDC). Đây là kết quả có điều kiện của intervention, không phải kết luận sandwich hay profit.

## Case R0, R1 và R2

Đã đọc trang explorer của victim R0 và định vị block 13,503,172, calldata `swapExactETHForTokens`, đường đi WETH đến token 0x1663…285c. Đây chỉ là discovery của victim: chưa chứng nhận factory/runtime, hành vi token hoặc replay.

R0 bị loại khỏi scope strict vì pSAFEMOON implementation có ERC-777 hooks. R1/UNN chưa xác minh được token source/runtime. R2 WETH/USDC được scope-qualified từ parent-pinned factory/pair/token evidence; xem [R2 scope](data/manifests/R2_WETH_USDC_single_hop.scope.json) và [tiến độ](docs/progress.md). Các suspect roles vẫn là giả thuyết, không phải ground truth.

## Cấu trúc và tài liệu

- `configs/`: default và pilot YAML; config được validate, secret chỉ tham chiếu bằng tên biến môi trường.
- `src/sandwich_verification/ingest/`: RPC chỉ đọc, fetch và integrity manifest.
- `candidates/`: import JSON/JSONL, sampling có seed và kiểm tra trùng victim event.
- `replay/`: pool model, EVM headers/transactions, proof witness, original prefix và remove-suspects runner.
- `verification/`: scope, removal intervention, conditional economics, verdict.
- `evaluation/`: mẫu số, checksum, so run cùng input/can thiệp và report.
- `tests/unit/`, `tests/integration/`, `tests/fixtures/synthetic/`, `tests/fixtures/evm/`.
- `data/manifests/`: seed/discovery nhỏ; raw và derived được gitignore.
- `artifacts/runs/`: input descriptor, report, state witness, config/code/lock hashes và Git state.
- `schemas/`: JSON Schema sinh từ model.

Xem [PROJECT_BRIEF](PROJECT_BRIEF.md), [hướng nghiên cứu Notion](https://app.notion.com/p/40496678cf8c818a8e2be85860566571), [đặc tả](docs/intervention-spec.md), [schema](docs/data-schema.md), [backend EVM](docs/evm-backend.md), [tiến độ](docs/progress.md) và [kiểm thử](docs/validation.json).

Kiểm thử local ghi trong [validation](docs/validation.json) gồm EVM thực thi legacy/access-list/dynamic-fee, gas/refund, fee, nonce gap, revert, BLOCKHASH, proof sai/thiếu, RPC failover, scope gate và remove-suspects replay. Đây là bằng chứng engineering, không thay thế kết quả nghiên cứu về ownership/intent hay economics.

Py-EVM được ghim 0.12.1b1 cho legacy replay; upstream đã archived. Giới hạn hardfork là chủ đích, không dùng engine này để tuyên bố hỗ trợ mọi fork hiện hành.

Không commit .env, API key, private key hay dữ liệu raw lớn. Không ghi đè raw/run cũ. Script dựng fixture dùng key tạm để ký rồi bỏ key; expected gas/state được tính trước, không lấy từ output engine.
