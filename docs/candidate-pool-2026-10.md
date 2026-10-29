# Candidate pool pre-Merge — 2026-10-28

## Kết quả

Đã dựng pool độc lập với các seed R0–R3 hiện có từ một shard công khai của [Rolling in the Shadows](https://github.com/christoftorres/Rolling-in-the-Shadows), nghiên cứu/dataset MEV trên Ethereum và các rollup. Bài báo mô tả phạm vi Ethereum từ block 11,565,019 đến 18,037,987; shard được chọn kết thúc ở block 13,171,666, trước Merge và tương thích với backend PoW/pre-Merge hiện tại. Dataset tổng trên Zenodo lớn 20.9 GB; để việc tái lập nhẹ, pipeline dùng một file JSONL 17,466,993 byte từ repo dữ liệu đã ghim commit. ([paper](https://ben-weintraub.com/files/rolling-in-the-shadows.pdf), [Zenodo record](https://zenodo.org/records/12786367))

Đây là pool độc lập với các case/hash đã biết trong repo, **không phải nhãn ground truth độc lập**: front/back là vai trò do detector nguồn đề xuất. Không suy luận common ownership, intent, lợi nhuận hay victim harm từ việc có mặt trong pool.

| Hạng mục | Kết quả |
|---|---:|
| JSONL rows nguồn | 5,000 |
| Candidate sau lọc và loại trùng victim | 2,234 |
| `adjacent` sau đối chiếu Swap logs | 1,211 |
| `background_same_pool_swap` | 206 |
| `disagreement_revert_ambiguous` | 817 |
| Cặp block/pool được truy vấn Swap logs | 2,225 |
| Mẫu scope gate | 36 |
| Scope verified / unverified | 7 / 29 |

At the initial scope screen, this pool had only 1 adjacent, 6 background-same-pool-swap, and 0 ambiguous scope-pass cases. The expanded token review and full-block replay results are recorded in the later section below.

## Nguồn và tái lập

- Repository: [christoftorres/Rolling-in-the-Shadows](https://github.com/christoftorres/Rolling-in-the-Shadows)
- Commit: `79d31e0a07b702b5eabb849ac5d513863cad8bb3`
- File: `data/mev/sandwiching/ethereum/mev_sandwich_results_1.json`
- Pinned raw URL: [mev_sandwich_results_1.json](https://raw.githubusercontent.com/christoftorres/Rolling-in-the-Shadows/79d31e0a07b702b5eabb849ac5d513863cad8bb3/data/mev/sandwiching/ethereum/mev_sandwich_results_1.json)
- File SHA-256: `10a64416d307c9eabe2fbf55bc1ddbd892011d873cb62ad5bedc56e99ea6942b`
- Shard block range: 11,565,022–13,171,666. Ethereum transitioned from PoW at the Merge; block 15,537,394 is the first PoS block. ([Ethereum Foundation](https://blog.ethereum.org/2022/08/24/mainnet-merge-announcement), [ethereum.org](https://ethereum.org/roadmap/merge/), [Reth mainnet chain spec](https://reth.rs/docs/reth/core/primitives/ethereum/mainnet/index.html))

Raw source remains local and ignored by Git at `data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json`. Fetch it and reproduce preprocessing, strata, the deterministic scope sample, and current on-chain gate with:

```powershell
uv run python scripts/import_rolling_shadows_candidates.py --download-source --seed 42 --scope-per-stratum 10
```

The script verifies the pinned source SHA-256 before parsing. It uses read-only Ethereum JSON-RPC (`eth_getLogs`, block metadata, receipt, `eth_getCode`, `eth_getProof`, and parent-state calls) through public BlastAPI with MEVblocker failover by default. Public endpoint availability can change; raw log responses, successful witnesses, and partial witnesses are retained locally for this run. The candidate selection itself is deterministic for the pinned source and seed.

## Tiền xử lý

Mỗi event có một hoặc nhiều victim hypotheses. Importer giữ các victim đáp ứng tất cả điều kiện:

1. `exchange_name` nguồn là `Uniswap V2`.
2. Victim gọi trực tiếp canonical Uniswap V2 Router02 `0x7a250d5630b4cf539739df2c5dacb4c659f2488d` ([official deployment list](https://developers.uniswap.org/docs/protocols/v2/deployments)).
3. Selector là exact-input `swapExactTokensForTokens`, `swapExactETHForTokens`, hoặc `swapExactTokensForETH`; ABI calldata giải mã được path có đúng hai token khác nhau và lượng vào dương.
4. Front, victim, back có transaction hash/index hợp lệ theo thứ tự trong block và địa chỉ pool hợp lệ.
5. Victim hash chưa xuất hiện ở event trước trong shard và các role hashes không trùng các seed R0–R3 đã biết.

Kết quả lọc: loại 228 victim không phải Uniswap V2, 2,525 victim không qua bộ lọc Router02 exact-input một hop, 13 event victim lặp; còn 2,234 candidate. Mỗi victim hash chỉ xuất hiện một lần.

## Phân tầng

Importer truy vấn `Swap` logs của đúng pool tại đúng block cho 2,225 cặp block/pool. Việc phân tầng không chỉ dựa trên index do detector cung cấp:

- `adjacent`: cả ba role transaction đều có Swap log từ pool đó và front/victim/back có index lần lượt kề nhau.
- `background_same_pool_swap`: cả ba role transaction đều có Swap log từ pool đó, nhưng có ít nhất một transaction khác phát Swap log từ cùng pool giữa front và back.
- `disagreement_revert_ambiguous`: các trường hợp còn lại, gồm role source không được Swap log ở pool xác nhận hoặc có khoảng cách transaction nhưng không có Swap cùng pool ở giữa. Tên tầng là nhóm bất định; bước này **không** xác định detector disagreement hay receipt revert.

Một primary stratum được gán cho mỗi victim. `stratum_subtype` và các cờ Swap-log nằm trong CSV để kiểm tra quy tắc chi tiết.

## Scope gate và mẫu

Lấy tối đa 10 candidate mỗi tầng bằng thứ tự SHA-256 tăng dần của `42:<case_id>`. Ngoài mẫu phân tầng, đưa toàn bộ 7 candidate có path nằm trong danh sách token đã rà source/runtime vào gate. Sau khi gộp trùng, scope gate chạy trên 36 victim: adjacent 11, background 15, ambiguous 10.

| Tầng | Được gate | Verified | Unverified |
|---|---:|---:|---:|
| `adjacent` | 11 | 1 | 10 |
| `background_same_pool_swap` | 15 | 6 | 9 |
| `disagreement_revert_ambiguous` | 10 | 0 | 10 |
| **Tổng** | **36** | **7** | **29** |

Gate kiểm tra parent block/root, canonical Router02/factory/pair getters, liên hệ `factory.getPair(path)`, pair runtime hash, proof/code token theo parent state, token source/runtime reference đã rà soát, victim receipt thành công, và Transfer output khớp Swap log. Bảy case qua gate gồm 5 WETH/DAI, 1 WETH/WBTC và 1 WETH/UNI. Mỗi case có witness đã xác minh theo parent root.

29 case còn lại giữ `SCOPE_UNVERIFIED`: pool/pair có các getter và code evidence phù hợp, nhưng path có token không nằm trong source/runtime review registry hiện tại. Đây là thiếu chứng cứ cho strict token behavior gate; không kết luận token đó có hành vi bất thường. Scope output ghi reason tổng quát `SCOPE_EVIDENCE_INCOMPLETE`; `detail` chỉ ra token address chưa có reference. Chưa đưa các case này vào sample đủ điều kiện.

Scope chỉ chạy trên mẫu 36, không chạy trên toàn bộ 2,234 candidate. Các case không được chọn ghi `NOT_SELECTED_FOR_SCOPE_GATE` trong CSV; chưa được coi là đã qualify.

## Pool bổ sung từ public RPC (không gộp)

Ngoài shard detector, một scanner độc lập đã lấy `Swap` logs từ 10 cửa sổ ngẫu nhiên, không chồng nhau, mỗi cửa sổ 1,000 block, seed 42, trong khoảng 14,000,000–15,499,999 (London đến trước Merge). Tiền xử lý tạo một candidate tại block 14,292,808: WETH→UNI, Router02 exact-input một hop, source `outside_detector`; scope gate đạt và có parent-root witness. Vai trò front/victim/back là các giả thuyết outer-bracketing tại index 4/5/158; tầng là `disagreement_revert_ambiguous` vì không có intervening same-pool Swap.

Không gộp case này với shard Rolling vì cơ chế tạo ứng viên và khung lấy mẫu khác nhau; cũng không dùng một case để tuyên bố phân bố hay lấp quota. Các candidate/scope manifests là [`rpc pool`](../data/manifests/rpc-candidate-pool-20261028T020744Z_596e6015.jsonl), [`strata`](../data/manifests/rpc-candidate-strata-20261028T020744Z_596e6015.csv), [`scope`](../data/manifests/rpc-candidate-scope-20261028T020744Z_596e6015.jsonl). Raw windows và checksum từng file ở `data/raw/20261028T014448Z_public_rpc_v2_ab306757/`; `scan-attempt.partial.json` ghi nhận một lần tiền xử lý sớm bị chặn do thiếu `eth_getBlockByNumber` trong allowlist. Sau khi bổ sung RPC method và xử lý fallback, các output candidate/strata/scope trên đã được tạo, nhưng run manifest tổng kết của lần sau chưa được ghi vì lỗi ở bước summary. Đây là artifact bổ sung đã qua scope, không phải nguồn chính cho thống kê 2,234 candidate ở trên.

## Artifacts và checksums

Timestamped run tag: `20261028T021341Z_rolling_10a64416`.

| Artifact | SHA-256 |
|---|---|
| [`candidate pool`](../data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl) | `0309c3afb00276ca9691fa643b8a64370fbed93c9e3d23bd08c235bec615ea3c` |
| [`strata CSV`](../data/manifests/rolling-shadows-strata-20261028T021341Z_rolling_10a64416.csv) | `83b1c4346e1428a68770ce7ec8995d55419dd8a089df377a42cfe3584e95dd86` |
| [`scope JSONL`](../data/manifests/rolling-shadows-scope-20261028T021341Z_rolling_10a64416.jsonl) | `e2bf26794f996f8c63d0f375a213cbcd0b0a9e07e5f4cc71811046bccf943da9` |
| [run manifest](../data/manifests/rolling-shadows-run-20261028T021341Z_rolling_10a64416.json) | recorded with the run; includes source and artifact hashes |
| same-pool Swap logs | `3eef7120680b36fc83e271a8efa807e34407a83a4e29a2b391291e05c7d60fdd` |

Raw source, log responses, and witnesses remain under the ignored `data/raw/rolling-shadows-79d31e0a/` and `data/raw/rolling-screen-20261028T021341Z_rolling_10a64416/` directories. Candidate pool, strata, scope results, and run manifest are small and versioned.

## Tiếp theo

1. Source-review additional tokens from the deterministic strata sample, then rerun parent-state scope gate. Aim to replace unverified cases while retaining the original run unchanged.
2. Select scope-qualified candidates by stratum, collect full block/parent/transactions/receipts and required proof material.
3. Run original replay first and record each matched/unverified field. Only after a matched original replay may the same-block remove-suspects counterfactual run.

The expanded 23-case sample has full-block bundles, but no candidate completed a matching original replay; counterfactual replay was therefore not run. No attack, common ownership, intent, attacker profit, or victim loss is established by this screening.


## Expanded token source/runtime rescope and replay

A pinned registry of 15 accepted tokens now includes ten additional source/runtime reviewed assets. Exact-match source information and Solidity source hashes are recorded in [`token-scope-registry.json`](../data/manifests/token-scope-registry.json); review decisions and exclusions are in [`token-source-review.md`](token-source-review.md).

The corrected deterministic sample contains 10 candidates per structural stratum. Scope passed 30/30 (10 adjacent, 10 background-same-pool-swap, and 10 disagreement/revert/ambiguous). The initial 23/30 result was a gate false negative for seven `swapExactTokensForETH` cases: Router02 unwraps WETH and transfers native ETH to the recipient. The corrected gate checks the pair-to-Router WETH transfer and matching WETH `Withdrawal` amount against the pair `Swap` output; see the [corrected scope manifest](../data/manifests/rolling-shadows-expanded-run-20261028T055740Z_token_scope.json) and [token source/runtime review](token-source-review.md).

Full blocks and receipts were collected for all 30 cases: 6,376 transactions across 30 checksum-valid bundles, with zero collection issues. Original replay was attempted for all 30 with a 1,000-call witness cap: 24 ended `INCONCLUSIVE / MISSING_STATE` after exhausting the `eth_getProof` budget, and 6 ended `INCONCLUSIVE / MISSING_STATE` on public-RPC transport/JSON errors. The reports contain 3,913 EVM replay steps before stopping; no case completed an original comparison, so no counterfactual ran. Pilot completion remains 0/30 until a reliable historical proof source is available.

See the [aggregate manifest](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T070519Z.json), [combined case results](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T070519Z.jsonl), [new seven-case replay manifest](../data/manifests/rolling-shadows-expanded-replay-run-20261028T060229Z_original_replay.json), and [new seven-case results](../data/manifests/rolling-shadows-expanded-replay-results-20261028T060229Z_original_replay.jsonl). The new run manifest was reconstructed after its runner completed all rows but failed during finalization on a relative-path conversion; aggregate RPC call counts and per-case outcomes are preserved, while the final aggregate `bytes_received` value was not persisted. The script now resolves the supplied scope-run path before writing a manifest.

## Follow-up: one cached case unblocked

The [current aggregate](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T095235Z.json) supersedes the all-inconclusive snapshot above. Resuming `RIS_54e54944d6ca_f11ebe5e` from its existing witness with a 5,000-new-request cap required 208 additional requests and matched all 170 original transactions. An offline original reproduction matched 170/170, then an offline remove-suspects branch executed all 168 retained signed transactions. One case has completed the replay stage; 29 original replays remain inconclusive. The conditional log-output delta is +4.9844122%; independent balances and final sandwich criteria remain uncertified. See the [single-case report](pilot-case-resume-2026-10.md) for checksums, limitations, and reproduction commands.

## Follow-up: full 30-case replay sample

The remaining 29 cases have now been processed using their existing bundles and witnesses. All 30 original full-block transaction sequences match and reproduce offline, covering 6,376 source transactions. Complete offline remove-suspects branches exist for 29 cases; the ambiguous stratum contains one protocol-invalid nonce gap at index 107. The per-stratum results are adjacent 10/10 complete branches, background-same-pool-swap 10/10, and ambiguous 9/10 plus one invalid branch. Invalid execution is retained as a result, with no nonce repair and no certified output delta.

The remaining-case batch used 19,177 new logical witness requests, with a maximum of 1,406 per case under the shared 5,000 cap. Checkpointed retries resolved ten transient RPC failure stages, and a serial offline retry resolved one setup MemoryError without additional RPC. Scoped log postprocessing yields comparable routed output in all 29 valid branches (22 ERC-20, seven ETH), while preserving the backend's original reports. This does not certify independent balances, economic loss/profit, attack ownership/intent, or final sandwich criteria.

See the [final batch report](pilot-batch-20261028T120700493441Z.md), [current aggregate](../data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T120700493441Z.json), [case snapshot](../data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl), and [CSV](../data/manifests/pilot-replay-summary-20261028T120700493441Z.csv). The 30-case sample and source pool are unchanged; all earlier evidence remains preserved.
