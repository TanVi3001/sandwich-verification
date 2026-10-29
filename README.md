# sandwich-verification

## Current research status — 2026-10-28

Phase 2 is **DONE for the documented 30-case pilot and related-baseline reproduction scope**. The bounded Phase 3 review is complete, but the decision remains **NO-GO for a novelty claim or Phase 4 method work**: a similar removal/replay concept exists in a product specification, no runnable same-intervention published baseline or baseline failure was established, no independent gold labels exist, and one nonce-gap case does not establish a recurring subgroup. The current 30 cases remain exploratory and `INCONCLUSIVE` for final sandwich classification. See the [Phase 3 review](docs/phase3-gap-review-20261028.md), [frozen labeling protocol](docs/labeling-protocol-2026-10.md), and [research decision](docs/research-gap-decision-2026-10.md).

**Holdout collection (2026-10-29): PARTIAL; 0 scope-qualified independent random-block components from the current scan.** Across 25,000 sampled blocks and 372,798 Swap logs, 19 candidate rows formed one independent component after pilot exclusion; 18 USDC cases are outside the frozen ordinary-transfer scope, and the one ordinary-token scope-pass case shares a pool with the pilot. No original replay, counterfactual, or new labels were opened. See the [holdout feasibility audit](docs/holdout-feasibility-audit-20261029.md). The powered target remains 385 primary and 291 external completed independent cases, and Phase 4 remains **NO-GO**.

Repo GitHub **private**: [TanVi3001/sandwich-verification](https://github.com/TanVi3001/sandwich-verification), nhánh `main`.

Nghiên cứu kiểm chứng sandwich bằng replay và đối chứng thực thi. Phiên bản 0.3.0 có hai luồng riêng: mô hình pool synthetic và replay bytecode EVM từ witness trạng thái parent block.

**Pilot mainnet:** original replay khớp 30/30 case; exact `remove-suspects-v1` full-block branch hợp lệ ở 29/30; victim horizon có quan sát ở 30/30. Kết quả này chưa chứng minh sandwich, ownership, intent, victim loss hay attacker profit.

## Tiến độ nghiên cứu

**Phase 2: DONE trong phạm vi pilot 30 case và baseline liên quan đã tái lập.** T-RACE `overall` trả `TOD` cho 30/30 cặp front/victim; trace, đầu vào và kết quả đã qua audit checksum. T-RACE đảo thứ tự một cặp, còn `remove-suspects-v1` bỏ giao dịch nghi vấn, nên đây là hai câu hỏi khác nhau và không được xem như baseline trực tiếp của nhau. Chưa xác định được published baseline cùng can thiệp trong phạm vi rà soát hiện tại. **Phase 3 vẫn NO-GO** cho tuyên bố novelty; mọi verdict sandwich vẫn `INCONCLUSIVE`.

Chi tiết và artifacts: [T-RACE reproduction](docs/lechner-tod-pilot-20261028.md), [Phase 2/3 decision](docs/research-gap-decision-2026-10.md), và [research progress](docs/progress.md).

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

Candidate pool pre-Merge độc lập với seed R0–R3 có 2,234 ứng viên đã phân tầng. Pilot đã scope-gate và replay 30 case: cả 30 original replay khớp; remove-suspects có 29/30 full-block branch hợp lệ và một nonce gap. Số dư tại victim boundary đã được đo, nhưng chưa có ownership, net economics chung một numeraire hay nhãn sandwich. Xem [candidate pool](docs/candidate-pool-2026-10.md), [pilot report](docs/pilot-batch-20261028T120700493441Z.md) và [economics report](docs/pilot-victim-economics-20261028T132550546202Z.md).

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


## Expanded pilot screening

The pinned token source/runtime registry and corrected 30-case scope sample are documented in [`docs/token-source-review.md`](docs/token-source-review.md). All 30 originals now match all 6,376 source transaction receipts and reproduce offline. Removal replay completes offline for 29 cases; one branch is protocol-invalid because removing a transaction leaves a signed nonce gap. Scoped log output is comparable for all 29 valid complete branches, including native ETH and a Router recipient different from the sender. The remaining 29-case batch reused saved witnesses and used 19,177 new logical requests in total, with at most 1,406 per case under the shared 5,000 cap. Independent balances, full economics and final sandwich criteria remain unverified. See the [batch report](docs/pilot-batch-20261028T120700493441Z.md), [`docs/progress.md`](docs/progress.md), and the [current aggregate manifest](data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json).

The partial published baseline reproduction checks Remeasuring Algorithm 4's structural predicates on the 30 pilot-selected triples (30/30 pass); profitability was not reproduced, and this is not a same-intervention replay baseline. Phase 2 is **DONE within the documented scope**; Phase 3 is **NO-GO** for a novelty claim or new Phase 4 method until independent evidence establishes a reproducible limitation or meaningful recurring group. See the [baseline report](docs/baseline-reproduction-20261028.md) and [research-gap decision](docs/research-gap-decision-2026-10.md).

The remove-suspects comparison question is now locked, and a separate `reorder-v1` protocol is specified but not implemented or run. Neither an order-reordering result nor a method comparison has been added to the pilot. See [comparison protocol](docs/comparison-question-2026-10.md) and [reorder-v1 protocol](docs/reorder-v1-protocol.md).

## Independent holdout feasibility — 2026-10-29

The exact precision/power plan calls for 281 independent candidate cases to test precision 0.90 against 0.85 (one-sided alpha 0.05, power 0.80), and 385 effective cases to estimate nonce dependency within a 95% Wilson margin of ±5 percentage points. The separate external arm targets 97 cases per stratum. These are planning targets, not achieved sample sizes.

The registered random-block scan found five candidates, but none is both pilot-independent and scope-verified. Two external feasibility cases passed scope; one original replay matched and its remove-suspects branch exposed a nonce gap after the successful victim. The second original replay remains `MISSING_STATE`, so no counterfactual was run. This gives one descriptive nonce-dependency observation, not a rate. Blinded packet templates are prepared, but no human reviews have been submitted. **Phase 4 remains NO-GO.** See the [holdout report](docs/holdout-design-20261029.md), [progress ledger](docs/progress.md), and [separate reviewer packets](data/research/holdout-2026-10/review-packets-20261029-v1/).
