# Project status - 2026-11-01


## Latest residual scan update

Seed 20261211 sampled 10,000 disjoint pre-London blocks, collected 131 Swap logs, and emitted zero candidates (10,891 RPC calls, one retry). It used the 30-pool exploratory exclusion and `--no-scope`; no scope or replay ran. Across the 15-run residual aggregate, coverage is 2,840,000/2,964,165 block positions, leaving 124,165 in 78,378 intervals. The aggregate records 120,000 sampled positions, 4,879 logs, and 135,405 RPC calls since the 2,720,000-block historical union. These exploratory scans add no holdout cases or labels. See the [continuation report](pre-london-residual-continuation-20261101-seed11.md), [aggregate v8](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v8.json), and [coverage union](../data/manifests/rpc-prelondon-window-union-20261101-post-90k.json.gz). The 385-primary, 291-external, 169-effective-comparator, and two-reviewer gates remain unmet; Phase 4 remains **NO-GO**.

## Current result

Two additional pre-London feasibility cases have completed scope, full-block replay, proof-backed parent reserve verification, victim-boundary balance reconciliation, and the pool-event comparison. The original replay was matched before each removal branch ran.

| Case | Original replay | Removal branch | Victim output delta | Pool-event v1 | Confirmatory |
|---|---:|---|---:|---|---|
| `RPC11594733_208ad30e` | 214/214 matched | Full block valid | +6.7032% raw output | Material difference: 3,419.62 bps | Excluded; post-hoc |
| `RPC11111425_265f9924` | 385/385 matched | Full block valid | +1.9818% raw output | Exact match: 0 bps | Excluded; post-hoc |

The refreshed descriptive aggregate covers 12 proof-backed exploratory comparisons: 10 exact matches and 2 nonzero differences, one of which exceeds the 100 bps materiality threshold. There is one effect-direction disagreement, no `amountOutMin` status disagreement, and **zero confirmatory effective cases**. These post-hoc observations cannot establish a population error rate, validate either model generally, or establish sandwich labels, victim loss, attacker profit, ownership, or intent. See the [aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261101.json) and the [seed 20261107 case](pre-london-case-20261107.md) / [seed 20261108 case](pre-london-case-20261108.md) reports.

## External candidate continuation — Rolling in the Shadows shard 3

The third pinned shard from the same publication was preprocessed and checked against prior component selections. Source/runtime review added SHIB to the 27-address registry and excluded USDT under the ordinary-transfer rule. After pilot/prior block, signer, pool, and transaction exclusions, 15 rows remained in 13 components; none had a registry-eligible path, so the scope gate selected zero cases. This source is not independent of prior Rolling feasibility samples and does not supply independent labels. See the [full screening report](rolling-in-the-shadows-shard3-screening-20261101.md) and [corrected final summary](../data/manifests/holdout-external-shard3-20261101-final-20261101T063108Z-summary.json).

An earlier, less complete leakage pass selected one SHIB/WETH case and triggered an exploratory replay. Original replay matched 230/230 transactions; victim-boundary balances and gas reconciled. The remove-suspects branch hit a nonce gap at transaction 111 and the victim reverted, so no victim output comparison exists. The later complete component audit found its pool and signers overlap earlier selections; it is excluded from holdout counts. This audit history is preserved in the screening report. No sample target or reviewer label was added.

## Data and labeling gates

The GasTrace account-level nomination list was fully screened: 123 Router02 one-hop leads were extracted from 464 accounts. Canonical RPC matched 111 transaction/receipt pairs; 110 successful leads hit prior-excluded pools, and the single nonexcluded lead had only one same-block Swap. No same-pool bracket or structural case remained, so scope and replay did not run. This source adds no holdout cases; see the [source follow-up](gastrace-candidate-source-followup-20261101.md) and [canonical lead audit](../data/research/candidate-sources/gastrace-figshare-v1/canonical-lead-audit.json).

The recorded pre-London exploratory scan union covers **2,750,000 of 2,964,165 block positions**, leaving **214,165** unscanned. Six residual samples added 30,000 disjoint blocks and 3,745 Swap logs. The first two generated 688 raw structural rows, all in one pool-linked component that overlaps a pilot signer and prior candidate identities; component-wide filtering left zero scope selections. Four follow-up scans using a 30-pool exploratory exclusion union yielded zero candidates. Historical scans used different scanner/registry snapshots, so this is block-coverage accounting rather than a frozen-registry census. This search coverage does not count toward the frozen holdout denominators. See the [residual scan report](pre-london-residual-screening-20261101.md), [machine-readable aggregate](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v2.json), [compressed coverage union](../data/manifests/rpc-prelondon-window-union-20261101-final.json.gz), [supplemental scan report](pre-london-supplemental-scans-20261101.md), and audits [20261114](../data/manifests/rpc-candidate-window-overlap-audit-seed20261114.json), [20261115](../data/manifests/rpc-candidate-window-overlap-audit-seed20261115.json), [20261116](../data/manifests/rpc-candidate-window-overlap-audit-seed20261116.json), and [20261117](../data/manifests/rpc-candidate-window-overlap-audit-seed20261117.json).

The registered targets remain unmet: 385 primary cases, 291 external-source cases, and 169 effective comparator cases. The project has no returned annotations from two distinct human reviewers. Existing blind packets are prepared but blank. No labels will be inferred from scanner role hypotheses, replay deltas, or economics.

The machine-readable [seed 20261107-08 final audit](../data/manifests/rpc-prelondon-seeds20261107-08-final-audit.json) passes all automated integrity checks for window independence, component/direct overlap, scope, ordered replay, reserve proofs, economics, comparator exclusion, aggregate checksums, and the evidence bundle. It records the still-open sample and human-label gates.

The documented 30-case pilot and related-work reproduction remain the scope of Phase 2 completion. Phase 3 remains **NO-GO** for a novelty claim; Phase 4 remains **NO-GO**. The evidence is suitable for a feasibility discussion and a limitations section, not a confirmatory paper claim.

## Next work

1. Acquire an independently sourced, backend-compatible candidate frame or run a powered, preregistered sample under a frozen registry and protocol. Further opportunistic scans are exploratory only.
2. Recruit two independent reviewers, distribute distinct blinded packets, and collect their annotations without exposing case identifiers or outcomes.
3. Reassess precision/power, nonce-dependency rates, and comparator performance only after the sample, source independence, and blind-label gates are satisfied.
