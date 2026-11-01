# Pre-London residual continuation - seeds 20261207-20261208

## Run results

Two further checkpointed scans sampled 10,000 disjoint one-block windows each from the residual interval `[10,000,835, 12,965,000)`. Both excluded the completed scan union and used the existing 30-pool exploratory exclusion list. Both ran with `--no-scope`.

| Seed | Run ID | Blocks | V2 `Swap` logs | RPC calls | Retries | Candidates | Scope/replay |
|---:|---|---:|---:|---:|---:|---:|---|
| `20261207` | `20261101T081643Z_public_rpc_v2_2248e970` | 10,000 | 112 | 10,966 | 0 | 0 | Not run |
| `20261208` | `20261101T111026Z_public_rpc_v2_2248e970` | 10,000 | 137 | 10,986 | 1 | 0 | Not run |
| **Total** |  | **20,000** | **249** | **21,952** | **1** | **0** | **0 scope, 0 original replay, 0 counterfactual** |

Both completed all 10,000 windows and recorded zero blocks with three same-pair `Swap` transactions. With no candidate rows, no scope gate or original replay ran. No counterfactual ran.

## Updated cumulative result

The 12-run aggregate now records 90,000 distinct sampled positions, 4,501 `Swap` logs, 102,842 RPC calls, and the same 688 structural rows from the initial two runs. Those rows remain one component tainted by pilot and prior-identity overlap and were excluded before scope. The ten later pool-filtered runs cover 80,000 blocks and yielded zero candidates. Because the pool list intentionally changes the sampling frame, those follow-ups do not estimate prevalence or add holdout observations.

The completed-window union covers **2,810,000 / 2,964,165** block positions, leaving **154,165** positions in 83,785 intervals. It combines historical scanner/registry snapshots and is coverage accounting, not a frozen-registry census.

The primary/external/effective-comparator targets remain 385/291/169. No reviewer annotations, case, scope result, replay, or comparator were added. Phase 4 remains **NO-GO**; no sandwich, intent, ownership, victim-loss, or attacker-profit conclusion follows from these scans.

## Evidence

- [Machine-readable aggregate v5](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v5.json), SHA-256 `a1bf6249f7984813f418c3a92bf8dc55b5459a450016597c5ad8a545529da4c1`.
- [Compressed union after 60,000 follow-up blocks](../data/manifests/rpc-prelondon-window-union-20261101-post-60k.json.gz), SHA-256 `6e7c552eb71294a053f7d22b93d9c32235db0af1d88f9aa668bc9f88392798d4`.
- [Seed 20261207 manifest](../data/manifests/rpc-candidate-run-20261101T082132Z_2248e970.json.gz) and [seed 20261208 manifest](../data/manifests/rpc-candidate-run-20261101T111648Z_2248e970.json.gz). The aggregate pins compressed and uncompressed manifests plus candidate/strata checksums.
- [Candidate-source access audit](../data/research/candidate-sources/candidate-source-access-audit-20261101.json) records the SandWatch repository revision and the current empty-version response for the Geth detector's Dataverse DOI.

The next step remains a disjoint residual scan. New candidates still require block/signer/pool/transaction component leakage checks before scope and an exactly matched original replay before any counterfactual. Independent holdout sampling and two distinct human reviewers remain unmet.
