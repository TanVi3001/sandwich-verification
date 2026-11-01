# Pre-London residual continuation - seed 20261209

## Run result

A checkpointed scan sampled 10,000 disjoint one-block windows in `[10,000,835, 12,965,000)`, excluding the completed-window union and the same 30-pool exploratory exclusion list. It completed all windows and ran with `--no-scope`.

| Seed | Run ID | Blocks | V2 `Swap` logs | RPC calls | Retries | Candidates | Scope/replay |
|---:|---|---:|---:|---:|---:|---:|---|
| `20261209` | `20261101T111734Z_public_rpc_v2_2248e970` | 10,000 | 137 | 10,826 | 0 | 0 | Not run |

The manifest records zero blocks with three same-pair `Swap` transactions and `scope_gate_executed=false`. No scope gate, original replay, or counterfactual ran because the scan emitted no candidate.

## Updated cumulative result

The 13-run aggregate covers 100,000 distinct sampled block positions, collects 4,638 `Swap` logs using 113,668 RPC calls, and retains 688 structural rows from the first two scans. Those rows remain one component tainted by pilot/prior identity overlap and were excluded before scope. The eleven later pool-filtered scans total 90,000 blocks and yielded no candidates; that altered sampling frame is not a prevalence estimate and adds no holdout cases.

The completed-window union covers **2,820,000 / 2,964,165** block positions and leaves **144,165** positions in 82,583 intervals. Historical scanner and registry snapshots differ, so this remains coverage accounting rather than a frozen-registry census.

No scope result, replay, comparator, case, or human label was added. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two distinct blinded reviewers are still required; no labels are fabricated. Phase 4 remains **NO-GO**.

## Evidence

- [Machine-readable aggregate v6](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v6.json), SHA-256 `ce8535fefa4ca5054dc209e93d49c1cf680c53e3fa7d8c4418dd772cbba82b05`.
- [Compressed completed-window union](../data/manifests/rpc-prelondon-window-union-20261101-post-70k.json.gz), SHA-256 `d7bef7629da8dc9b27f967ce8ed67473867994dcd7694480b7856f3b989fe0e1`.
- [Seed 20261209 run manifest](../data/manifests/rpc-candidate-run-20261101T112244Z_2248e970.json.gz); the aggregate pins compressed and uncompressed checksums, candidate/strata checksums, and the preprocessing snapshot.
- [Candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json) records three leads that did not yield an admissible independent pre-London holdout.

Continue with a disjoint residual scan. Any emitted candidate must pass block/signer/pool/transaction component exclusion before scope; original replay must match before any counterfactual. Independent holdout acquisition and two-person labeling remain unmet.
