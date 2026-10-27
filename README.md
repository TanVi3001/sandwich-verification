# sandwich-verification

Repo GitHub **private**: [TanVi3001/sandwich-verification](https://github.com/TanVi3001/sandwich-verification). Nh?nh ch?nh: `main`.

Nghi?n c?u **ki?m ch?ng sandwich b?ng replay v? ??i ch?ng th?c thi** tr?n Ethereum L1. Repo theo c?u tr?c nghi?n c?u ???c y?u c?u; m? ?? ch?y hi?n h? tr? Task 00 v?i fixture synthetic, schema, ??c t? v? b? thu th?p metadata ch? ??c.

**Ch?a implement backend EVM replay l?ch s? ho?c b? ti?u ch? c?p nh?n sandwich ho?n ch?nh.** M?i verdict hi?n INCONCLUSIVE, k? c? khi ?? t?nh ???c t?c ??ng ??i ch?ng. ??y kh?ng ph?i k?t qu? accuracy, novelty ho?c replay mainnet.

Ngu?n: [PROJECT_BRIEF.md](PROJECT_BRIEF.md), [h??ng nghi?n c?u tr?n Notion](https://app.notion.com/p/40496678cf8c818a8e2be85860566571), [snapshot ?? ??c](docs/sources/notion-gap-2026-10-27.md).

## Ch?y nhanh

```powershell
Set-Location 'E:\BlockChain\sandwich-verification'
uv sync --frozen
uv run sandwich-verification doctor
uv run sandwich-verification demo
uv run python -m unittest discover -s tests -v
```

Python >=3.12; .python-version ghim m?i tr??ng ?? ki?m tra 3.13.5. uv.lock kh?a dependency. L?nh `nckh` v?n l? alias t??ng th?ch cho `sandwich-verification`. Package Python hi?n l? `sandwich_verification`.

## C?u tr?c

```text
sandwich-verification/
??? README.md, PROJECT_BRIEF.md, AGENTS.md
??? pyproject.toml, uv.lock, .gitignore, .env.example
??? configs/
?   ??? default.yaml
?   ??? experiments/pilot.yaml
??? docs/
?   ??? intervention-spec.md, data-schema.md, related-work.md
?   ??? decisions.md, progress.md
??? src/sandwich_verification/
?   ??? cli.py, config.py, schemas.py
?   ??? ingest/        # rpc, fetch, manifest
?   ??? candidates/    # importers, sampling
?   ??? replay/        # backend, actual, counterfactual, validation; pool model
?   ??? verification/  # scope, intervention, economics, verdict
?   ??? evaluation/    # metrics, compare, report
??? tests/
?   ??? unit/, integration/
?   ??? fixtures/README.md, synthetic/
??? scripts/README.md
??? data/README.md, manifests/, raw/, derived/
??? artifacts/README.md, runs/, reports/
```

JSON Schema n?m th?m trong `schemas/`; b?o c?o ki?m tra v? ngu?n ??c ???c gi? trong docs. K?t qu? local t? repo NCKH_BlockChain c? ?? ???c chuy?n sang th? m?c m?i, gi? nguy?n n?i dung c?c run l?ch s?. Th? m?c c? c? ghi ch? chuy?n ???ng d?n; h?y d?ng th? m?c m?i cho c?c l?nh sau n?y.

## L?nh th??ng d?ng

```powershell
uv run sandwich-verification validate tests/fixtures/synthetic/S02_background_sell.json
uv run sandwich-verification run tests/fixtures/synthetic/S02_background_sell.json
uv run sandwich-verification run data/manifests/R0.seed.json
uv run sandwich-verification --config configs/experiments/pilot.yaml config
uv run sandwich-verification --config configs/experiments/pilot.yaml sample data/manifests/R0.seed.json --limit 1
```

Config overlay g?p c?c m?c con v?i configs/default.yaml r?i validate ch?t; t? ch?i field l?, YAML key tr?ng ho?c object th?c thi. Pilot l? c?u h?nh k? ho?ch, ch?a c? 30 case th?t ???c ch?y. Candidate importer ??c JSON/JSONL ch?a manifest ??y ??, gi? provenance; sampler c? seed, ph?n t?ng theo sampling_group v? t? ch?i tr?ng victim event. Kh?ng t? g?n nh?n ??ng ho?c t?o split ??nh gi?.

M?i `run` t?o th? m?c m?i d??i artifacts/runs v?i case.json nguy?n b?n, report.json v? manifest.json: checksum, effective config, source hashes, Git state v? ph?m vi ?o th?i gian. `summarize <run...>` th?ng k? m?u s?/l? do. `compare <reference> <candidate>` y?u c?u c?ng input/can thi?p v? ki?m tra checksum; agreement kh?ng ph?i ground truth.

`run` tr? 0 khi t?o ???c b?o c?o, k? c? INCONCLUSIVE. L?i input/I/O tr? 2. `collect` tr? 2 khi b? ch?n, 0 khi thu th?p ???c metadata (v?n PARTIAL ??i v?i m?c ti?u replay). `check-bundle` tr? 2 khi checksum sai.

## H?nh vi ?? tri?n khai

- 13 fixture synthetic, 34 ki?m th? local: giao d?ch n?n ??c l?p/c?ng pool, ??i nh?nh, actor ??c l?p, nonce gap, funding dependency, revert, thi?u state, token ngo?i ph?m vi v? mismatch.
- Pool exact-input d?ng s? nguy?n, ph? 997/1000; m? h?nh account c? nonce, explicit balances, ph? native c? ??nh v? transfer. Kh?ng c? EVM, allowance/callback, uint overflow, gas market ho?c block transition.
- Ph?i kh?p m?i quan s?t g?c v? status/output/pool tr??c khi t?o ??i ch?ng. Thi?u quan s?t ho?c mismatch d?ng t?nh delta.
- Can thi?p remove-suspects-v1 b? ??ng t?p ch? ??nh v? gi? n?i dung/th? t? c?c giao d?ch c?n l?i. Kh?ng s?a nonce ho?c b? s? d?; nonce gap l? protocol-invalid, token transfer th?t b?i c? th? l? revert.
- Ch? t?nh delta output khi c? hai nh?nh victim th?nh c?ng. Revert cho delta null, b?o ri?ng tr?ng th?i v? vector s? d?/ph?.
- Verdict hi?n lu?n INCONCLUSIVE: t?c ??ng c? ?i?u ki?n kh?ng ch?ng minh li?n k?t, l?i ?ch r?ng hay ? ??nh t?n c?ng.

## D? li?u th?t v? gi?i h?n

R0 l? seed c? hash t? [test t?c gi? t?i commit c? ??nh](https://github.com/Troublor/erebus-redgiant/blob/4544163f0c6a369b35c3237851f482d240fa7bbd/dataset/attack_test.go#L123), ch?a x?c nh?n scope canonical V2 m?t hop ho?c replay l?ch s?. Collector ch? ??c, ki?m tra chain/block/parent/receipt/index, t?i prefix c? gi?i h?n v? l?u checksum; kh?ng g?i giao d?ch.

```powershell
$env:ETH_RPC_URL = 'https://your-archive-endpoint'
uv run sandwich-verification collect data/manifests/R0.seed.json --max-transactions 200
uv run sandwich-verification check-bundle data/raw/<thu-muc-vua-tao>
```

RPC URL ch? ??c t? bi?n m?i tr??ng ???c c?u h?nh; config kh?ng ch?a secret. Kh?ng commit .env, API key ho?c raw dataset. Source provenance b? userinfo/path/query. Kh?ng s?a ho?c ghi ?? raw/run c?. Probe m?t historical balance kh?ng ch?ng minh ?? archive state; receipts v? traces kh?ng t? t?o ???c EVM offline.

B??c ti?p theo: b? sung archive RPC, ch?ng c? ph?m vi v? backend EVM ??ng historical block/hardfork; replay g?c kh?p status/logs/output/balances r?i m?i ch?y ??i ch?ng th?t. Ch?a tri?n khai selective replay, baseline benchmark ho?c AI. Xem [??c t?](docs/intervention-spec.md), [schema](docs/data-schema.md) v? [ti?n ??](docs/progress.md).
