# Baseline reproduction: Remeasuring structural stage — 2026-10-28

## Decision and scope

This is a **partial reproduction** of Algorithm 4 from [Remeasuring the Arbitrage and Sandwich Attacks of Maximal Extractable Value in Ethereum (arXiv v2)](https://arxiv.org/abs/2405.17944v2). It checks the published structural predicates on the already selected front/victim/back triple in each of the 30 pilot cases. It is not a full run of the paper's detector, a profitability reproduction, or a same-intervention replay baseline.

For each selected triple, the script checks that (1) the front transaction precedes the victim and the victim precedes the back transaction, (2) the front and back transactions share a sender or recipient, and (3) the front and victim swaps have the same token direction while the back swap reverses that direction. Swap direction is decoded from the original replay's pair-scoped Uniswap V2 `Swap` events. Inputs are the checksum-pinned 30-case snapshot, full-block bundles, matched original replay reports, and verified scope evidence.

## Reproduction procedure

Run from the repository root:

```powershell
uv run python scripts/reproduce_remeasuring_structure.py
```

The script is read-only with respect to source bundles and replay reports. It writes new timestamped JSONL, CSV, and aggregate artifacts under `data/manifests/` and records SHA-256 digests for the case snapshot, output files, and script. It refuses to assess a case unless scope evidence and its original replay report are verified and matched.

## Result

| Measure | Result |
|---|---:|
| Selected pilot triples checked | 30 |
| Chronological front < victim < back | 30/30 |
| Shared sender or recipient | 30/30 |
| Same-direction front/victim and reverse-direction back | 30/30 |
| All three structural predicates | 30/30 |
| Same sender | 29/30 |
| Same recipient | 30/30 |
| Paper profitability stage reproduced | 0/30 |

The shared-recipient condition does not establish common ownership: recipients may be public routers. The 30/30 structural result is conditioned on triples selected by the existing pilot. It therefore gives no precision, recall, false-positive rate, or independent validation of the paper's detector.

## What remains unreproduced

The paper's profitability stage needs a fuller account of per-address token balance changes, transaction execution traces, address filtering, and cross-token valuation through swap paths. The checked-in case bundles include full blocks and receipts but not the traces and complete valuation inputs/configuration needed to reproduce that stage. The pilot's victim-boundary measurements do not replace transaction-wide per-address accounting or ownership evidence. Accordingly, all profitability rows are explicitly `NOT_REPRODUCED`.

Algorithm 4 classifies structural sandwich patterns; it does not perform this project's intervention of removing selected suspect transactions and replaying the remaining signed transactions in their original order. Thus the reproduced predicates cannot be compared to the project's remove-suspects branch as competing replay outcomes.

Other reviewed work has a different intervention or task. [Lechner's TU Wien thesis](https://repositum.tuwien.at/handle/20.500.12708/202784) studies transaction-order dependency through a reverse-order transaction pair and state changes. [Quantifying Blockchain Extractable Value](https://arxiv.org/abs/2101.05511) describes cloning/replacing an unconfirmed transaction to front-run it. [The Origins of MEV](https://arxiv.org/abs/2604.27979) attributes atomic-arbitrage opportunity creation by replaying the arbitrage transaction at alternative historical positions. [Combatting Front-Running](https://arxiv.org/abs/2212.12110v4) mines front-running attacks and vulnerabilities. These are related prior work, but the operations and outcomes differ from removing already-included sandwich suspects and measuring the victim horizon. The bounded comparison and separate ordering experiment are documented in [comparison-question-2026-10.md](comparison-question-2026-10.md) and [reorder-v1-protocol.md](reorder-v1-protocol.md).

## Artifacts

This run is pinned to the 30-case snapshot `rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl` (SHA-256 `51262bed4361efd2cc90cbb9737f7331914b7706fab209c81e3d514ed49f141f`).

- [Aggregate and input/output checksums](../data/manifests/remeasuring-structural-aggregate-20261028T140317778696Z.json)
- [Per-case JSONL](../data/manifests/remeasuring-structural-pilot-20261028T140317778696Z.jsonl)
- [Summary CSV](../data/manifests/remeasuring-structural-pilot-20261028T140317778696Z.csv)
- [Reproduction script](../scripts/reproduce_remeasuring_structure.py)
- [Pilot replay and scope report](pilot-batch-20261028T120700493441Z.md)
- [Victim-boundary balance and economics report](pilot-victim-economics-20261028T132550546202Z.md)

## Interpretation

This partial reproduction confirms that the selected pilot triples satisfy the three reproduced structural conditions. It does not establish that all are true sandwiches, that the common endpoint is an attacker, that any attacker made a net profit, or that a victim suffered economic loss. Research verdicts remain `INCONCLUSIVE`.
