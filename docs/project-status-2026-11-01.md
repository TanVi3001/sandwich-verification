# Project status - 2026-11-01

## Current result

Two additional pre-London feasibility cases have completed scope, full-block replay, proof-backed parent reserve verification, victim-boundary balance reconciliation, and the pool-event comparison. The original replay was matched before each removal branch ran.

| Case | Original replay | Removal branch | Victim output delta | Pool-event v1 | Confirmatory |
|---|---:|---|---:|---|---|
| `RPC11594733_208ad30e` | 214/214 matched | Full block valid | +6.7032% raw output | Material difference: 3,419.62 bps | Excluded; post-hoc |
| `RPC11111425_265f9924` | 385/385 matched | Full block valid | +1.9818% raw output | Exact match: 0 bps | Excluded; post-hoc |

The refreshed descriptive aggregate covers 12 proof-backed exploratory comparisons: 10 exact matches and 2 nonzero differences, one of which exceeds the 100 bps materiality threshold. There is one effect-direction disagreement, no `amountOutMin` status disagreement, and **zero confirmatory effective cases**. These post-hoc observations cannot establish a population error rate, validate either model generally, or establish sandwich labels, victim loss, attacker profit, ownership, or intent. See the [aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json) and the [seed 20261107 case](pre-london-case-20261107.md) / [seed 20261108 case](pre-london-case-20261108.md) reports.

## Data and labeling gates

The pre-London exploratory scan union covers **2,420,000 of 2,964,165 blocks** under the current registry and candidate rule, leaving **544,165** unsampled. Seeds 20261109-20261113 added 450,000 blocks, 5,318 Swap logs, and zero candidates; all five independent audits passed with no cross-scan overlap. This search coverage does not count toward the frozen holdout denominators. See the [latest scan report](pre-london-case-20261109-13-screening-report.md) and [final audit](../data/manifests/rpc-prelondon-seeds20261109-13-final-audit.json).

The registered targets remain unmet: 385 primary cases, 291 external-source cases, and 169 effective comparator cases. The project has no returned annotations from two distinct human reviewers. Existing blind packets are prepared but blank. No labels will be inferred from scanner role hypotheses, replay deltas, or economics.

The machine-readable [seed 20261107-08 final audit](../data/manifests/rpc-prelondon-seeds20261107-08-final-audit.json) passes all automated integrity checks for window independence, component/direct overlap, scope, ordered replay, reserve proofs, economics, comparator exclusion, aggregate checksums, and the evidence bundle. It records the still-open sample and human-label gates.

The documented 30-case pilot and related-work reproduction remain the scope of Phase 2 completion. Phase 3 remains **NO-GO** for a novelty claim; Phase 4 remains **NO-GO**. The evidence is suitable for a feasibility discussion and a limitations section, not a confirmatory paper claim.

## Next work

1. Acquire an independently sourced, backend-compatible candidate frame or run a powered, preregistered sample under a frozen registry and protocol. Further opportunistic scans are exploratory only.
2. Recruit two independent reviewers, distribute distinct blinded packets, and collect their annotations without exposing case identifiers or outcomes.
3. Reassess precision/power, nonce-dependency rates, and comparator performance only after the sample, source independence, and blind-label gates are satisfied.
