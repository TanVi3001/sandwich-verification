# Lechner/T-RACE pilot reproduction — 2026-10-28

## Outcome

**DONE for this bounded reproduction: 30/30 selected front/victim pairs returned `TOD` under T-RACE's `overall` method.** Each case was run against its pinned historical block with the upstream T-RACE and `tod_checker` revisions listed below. The result is transaction-order dependence for the tested pair. It is not a sandwich label, proof of attacker ownership or intent, or an estimate of victim loss.

The experiment reverses the selected pair in T-RACE's state-delta checker. The project intervention `remove-suspects-v1` deletes selected transactions and keeps all remaining signed transactions in their original order. These are different questions; this run is a related published-baseline reproduction, not a same-intervention benchmark for the remove-suspects result.

## Method and pins

- Paper: [Lechner, *Using state changes to detect and simulate transaction order dependency* (TU Wien, 2024)](https://repositum.tuwien.at/handle/20.500.12708/202784).
- Driver: [T-RACE commit `0bab1e907c0c70a01473c0201fd460851cfeeea9`](https://github.com/TOD-theses/t_race/tree/0bab1e907c0c70a01473c0201fd460851cfeeea9).
- Checker: [`tod_checker` commit `94b9b4ebb37ad110a3befcf9776dc3abcc82a618`](https://github.com/TOD-theses/tod_checker/tree/94b9b4ebb37ad110a3befcf9776dc3abcc82a618).
- Transitive T-RACE pins: `tod_attack_miner@7f24f98107bb419e6decf9eb3a8aaa92513a0e76`, `t_race_stats@7cbbc3375d52de347933a155e11de679fbeabbe4`.
- Provider: public `https://eth.drpc.org`; no credential is stored in the repository.
- Method: one selected front (`tx_a`) and victim (`tx_b`) pair per case, `tod_method=overall`. The checker obtains block transaction state diffs with `debug_traceBlockByNumber`/`prestateTracer` diff mode, builds normal pair state changes, simulates the reversed pair with historical `debug_traceCall` state overrides, and compares the combined state deltas. This follows the [pinned checker implementation](https://github.com/TOD-theses/tod_checker/tree/94b9b4ebb37ad110a3befcf9776dc3abcc82a618), the [thesis description](https://repositum.tuwien.at/handle/20.500.12708/202784), and the [prestate tracer interface](https://geth.ethereum.org/docs/developers/evm-tracing/built-in-tracers); it is not a full-block reordering replay.

The selected pair was admitted only after the 30-case snapshot and structural result agreed on role hashes and bundled block indices, scope sidecars matched the block/parent anchors, and each original project replay matched its saved observations. The batch runner rechecked these gates before making any trace request.

## Reproduction commands

Run from the repository root with the pinned isolated T-RACE environment already installed. The runner refuses to overwrite existing artifact directories, so omit `--run-id` for a fresh UTC-based run or supply a new unique value. The audit command below checks the completed run preserved here:

```powershell
uv run --frozen python scripts/run_lechner_tod_batch.py

uv run --frozen python scripts/audit_lechner_tod_batch.py `
  --run-id lechner-tod-pilot-20261028T151700Z-fixedgas
```

The first command uses the default provider `https://eth.drpc.org`. The second rechecks input and output hashes, per-case original/scope/bundle links, full-block trace order against each saved bundle, pair trace block numbers and hashes, captured code-hash fields, per-case outputs, and stratum totals. It writes `PASS` only if every check succeeds.

## Results

| Pilot stratum | Cases | T-RACE `overall TOD` | Approximate TOD |
|---|---:|---:|---:|
| Adjacent | 10 | 10/10 | 10/10 |
| Background same-pool swap | 10 | 10/10 | 10/10 |
| Disagreement/revert ambiguous | 10 | 10/10 | 10/10 |
| **Total** | **30** | **30/30** | **30/30** |

T-RACE's additional pair properties were true in: `attacker_gain_and_victim_loss` 1/30; its approximation 0/30; `tod_transfer` 10/30; `tod_amount` 8/30; `tod_receiver` 0/30; and `erc20_approval` 0/30. These method-specific properties are reported as outputs of this pinned checker. They do not independently establish common ownership, intention, full portfolio economics, attacker net profit, or a sandwich under this project's criteria.

The traces yielded 30 complete block-level trace responses and 270 successful `debug_traceCall` responses. The audit matched all 30 block-trace transaction-hash sequences and orders to the saved full-block bundles, and confirmed all call traces targeted the selected pair at the expected block.

## Compatibility work and limits

The pinned upstream source checkouts were left unchanged; `scripts/run_lechner_t_race.py` applies narrowly scoped provider compatibility changes at runtime. It does not change T-RACE's normal/reverse state comparison rule. The adapter:

1. Drops the unsupported `codeHash` metadata after verifying its hash against the supplied bytecode when present. The captured responses contain 6,686 verified code-hash/bytecode pairs and nine all-zero `codeHash` fields without code bytes; there were no nonzero hash fields without bytecode. The nine zero placeholders are retained in the audit counts and are not claimed as independent bytecode verification.
2. Formats storage override values as 32-byte EVM words because the provider rejects the upstream checker's short `stateDiff` storage encoding.
3. Uses the transaction's sender balance delta from its canonical block trace for the checker's *normal-scenario affordability gate*. The provider's `debug_traceCall` sender balance deltas disagreed with block-trace deltas 29 times, because the simulated call omitted gas fees. Across the batch, the adapter used 56 canonical balance deltas for affordability. The pair state-delta comparison still comes from T-RACE's normal and reverse `debug_traceCall` outputs; sender/miner gas fields are excluded from those comparisons as in the pinned checker.

This is a pinned implementation run with an explicit compatibility layer and retained raw traces. The provider-specific fee behavior and the nine zero-hash placeholders are material reproduction limits; results should be described as an adapted T-RACE reproduction, not byte-for-byte reproduction on the authors' original infrastructure.

## Reproducibility artifacts

- Batch manifest: [`lechner-tod-pilot-20261028T151700Z-fixedgas.json`](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.json) — SHA-256 `f3e8111c64be31f0bb115a826f7de922b2fd4d2c907bf57b940854d0ff49d26d`.
- Per-case results: [`lechner-tod-pilot-20261028T151700Z-fixedgas.jsonl`](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.jsonl) — SHA-256 `482eff6f7a3b70b1275f1557d964e607988ced8681f7d6acb5a22f2ee10ab832`.
- Summary: [`lechner-tod-pilot-20261028T151700Z-fixedgas.csv`](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas.csv) — SHA-256 `0ed61d1b3d91a754d276955702df19ae5a4449691fb9c322508f50a4c1825068`.
- Audit: [`lechner-tod-pilot-20261028T151700Z-fixedgas-audit.json`](../data/manifests/lechner-tod-pilot-20261028T151700Z-fixedgas-audit.json) — `PASS`, 30 cases, 300 trace files, 240 output files, no failed checks.
- Runner and audit source: [`run_lechner_tod_batch.py`](../scripts/run_lechner_tod_batch.py), [`run_lechner_t_race.py`](../scripts/run_lechner_t_race.py), [`audit_lechner_tod_batch.py`](../scripts/audit_lechner_tod_batch.py).
- Raw gzip traces and per-case logs are under the ignored `data/raw/lechner-tod-pilot-20261028T151700Z-fixedgas/` and `artifacts/runs/lechner-tod-pilot-20261028T151700Z-fixedgas/` directories. Each case manifest records individual checksums.
- The earlier one-case `BLOCKED` attempt and the interrupted `145335Z` batch remain preserved as historical attempts; neither is overwritten by this completed run.

## Phase decision

Phase 2 is **DONE for the documented pilot and related-baseline reproduction scope**: the 30-case pilot, original replay gates, pinned published method, reproduction command, results, compatibility analysis, and checksummed case reports are complete. A published method using the same `remove-suspects-v1` intervention and victim-horizon outcome was not identified in the bounded review. The Lechner result is therefore a separate ordering-dependence result, not a direct comparison or a baseline failure. Phase 3 remains **NO-GO** for novelty or a new method until a reproducible limitation under aligned conditions, independent labels, and preregistered attribution/economic criteria are established. All project sandwich verdicts remain `INCONCLUSIVE`.
