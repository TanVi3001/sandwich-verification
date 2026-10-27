# Ti?n ?? c? b?ng ch?ng ? 27/10/2026

| H?ng m?c | Tr?ng th?i | B?ng ch?ng / gi?i h?n |
|---|---|---|
| ??c brief, Notion hub v? trang gap | DONE | PROJECT_BRIEF.md v? docs/sources/ |
| ??i t?n v? t? ch?c repo theo m?u ng??i d?ng | DONE | sandwich-verification; package src/sandwich_verification; d? li?u/run c? ???c gi? |
| AGENTS, YAML config, t?i li?u schema | DONE | AGENTS.md, configs/, docs/data-schema.md; config d?ng trong CLI v? run manifest |
| Import/sampling ?ng vi?n | DONE | JSON/JSONL, seed c? ??nh, ph?n t?ng v? ki?m tra tr?ng victim; ch?a tuy?n pilot th?t |
| Backend boundary v? t?ch pipeline | DONE | replay backend/actual/counterfactual/validation; scope/intervention/economics/verdict |
| Synthetic demo | DONE | 13 fixture trong tests/fixtures/synthetic; docs/demo-results.json |
| Ki?m th? local | DONE | 34/34 PASS, Windows/Python 3.13.5; c?u h?nh, sampling, pool/account v? RPC gi? l?p |
| Metrics/compare/report | DONE | M?u s? v? reason counts; so run c?ng input/can thi?p c? checksum; kh?ng accuracy claim |
| Seed R0 c? ngu?n | DONE | data/manifests/R0.seed.json; hash t? test t?c gi? ? commit pin |
| Thu th?p l?ch s? | PARTIAL | Implement collector; ki?m th? mocked RPC; ch?a g?i archive RPC th?t |
| Phase 0 | DONE | Inventory, ph?m vi, schema, ??c t?, c?u h?i m? |
| Task 00 / Phase 1 mainnet replay | BLOCKED | Ch?a c? ETH_RPC_URL v? ch?a implement historical EVM backend/state witness |
| Related work v? baseline replication | PARTIAL | Metadata P1 v? test R0 ?? ki?m tra; ch?a survey/t?i l?p baseline ??y ?? |
| Pilot, gap decision, selective replay, AI | NOT_STARTED | Ch? original replay th?t v? c?c gate nghi?n c?u |
| GitHub private | DONE | https://github.com/TanVi3001/sandwich-verification; API x?c nh?n private, nh?nh main ?? push v? 87 file kh?p remote |

??y l? refactor v? ho?n thi?n khung engineering theo m?u, kh?ng ph?i ??ng g?p nghi?n c?u ?? x?c nh?n. Verdict v?n lu?n INCONCLUSIVE; c?c case c? ? l?i ph?i d?ng ? ??ng gate. Synthetic positive delta kh?ng ch?ng minh sandwich, prevalence, accuracy hay novelty.

L?nh ki?m tra: `uv sync`, `uv run python -m unittest discover -s tests -v`, `uv run sandwich-verification demo`, `uv run nckh doctor`, config overlay, sample v? checksum/compare. B?o c?o l?n ??u ???c gi? trong docs/history; c?c run local c? v?n nguy?n n?i dung v? c? th? mang ???ng d?n/phi?n b?n c?. GitHub Actions ?? ho?n t?t SUCCESS cho commit tri?n khai 396243d tr?n Ubuntu: c?i lock v? b??c ki?m th? ??u pass; run 40496092254.

B??c ti?p theo v? nghi?n c?u: c?u h?nh archive RPC, ki?m tra scope R0 v? ch?n/implement backend EVM h? tr? ??ng block/hardfork; d?ng ??ng parent-to-prefix state; ??i chi?u original status/logs/output/balances tr??c m?i k?t lu?n ??i ch?ng. C? RPC ch?a ??ng ngh?a Phase 1 ho?n t?t.

GitHub: ?? t?o remote v?i private=true, x?c minh l?i visibility=private tr??c khi push. Commit ??u `396243da5771b9d66a2662edd542b1ffac77fbf0` v? 87 file tr?n remote kh?p local. Git identity ch? ??t trong repo theo t?i kho?n GitHub ?? x?c th?c; email GitHub noreply, kh?ng thay config global.

CI ?? x?c minh: https://github.com/TanVi3001/sandwich-verification/actions/runs/40496092254 (completed/success, commit tri?n khai 396243d). Commit c?p nh?t t?i li?u sau ?? kh?ng thay ??i source ho?c tests.
