# Pre-London residual continuation - seed 20261211

## Run result

A checkpointed public-RPC scan completed 10,000 disjoint one-block windows in `[10,000,835, 12,965,000)`. It excluded the completed-window union through seed 20261210 and the same 30-pool exploratory exclusion list. The scanner used `--no-scope`.

| Seed | Run ID | Blocks | V2 `Swap` logs | RPC calls | Retries | Candidates | Scope/replay |
|---:|---|---:|---:|---:|---:|---:|---|
| `20261211` | `20261101T113039Z_public_rpc_v2_2248e970` | 10,000 | 131 | 10,891 | 1 | 0 | Not run |

No structural candidate was emitted. Therefore scope gating, original replay, counterfactual, and the comparator did not run.

## Updated cumulative result

The 15-run residual aggregate samples 120,000 distinct block positions, collects 4,879 canonical-pair `Swap` logs, and records 135,405 RPC calls. It still contains 688 candidate rows, all from the first two scans; those rows form one pool-linked component tainted by pilot/prior identity overlap and were excluded before scope. The thirteen subsequent pool-filtered scans cover 110,000 positions and produced zero candidates. This filtered sampling frame is exploratory, not a prevalence estimate or holdout.

The completed-window union covers **2,840,000 / 2,964,165** positions and leaves **124,165** positions in 78,378 intervals. Historical scanner and registry snapshots differ, so this is coverage accounting rather than a frozen-registry census.

No independent case, scope result, replay, counterfactual, comparator, holdout denominator, or human label was added. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two distinct blinded reviewers are still required; no labels are fabricated. Phase 4 remains **NO-GO**.

## Evidence

- [Machine-readable aggregate v8](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v8.json), SHA-256 `4021f05133ec1ff99b5ae2b43eb586f99d6a215039d01e9e3b684fa0cc2bfc9a`.
- [Compressed completed-window union](../data/manifests/rpc-prelondon-window-union-20261101-post-90k.json.gz), SHA-256 `e17ab99c2988abe98e21be95ae1352239f144958b65f922b8a7feb18205eba6a`.
- [Compressed seed 20261211 run manifest](../data/manifests/rpc-candidate-run-20261101T113631Z_2248e970.json.gz), SHA-256 `871b69be29bd721e357f82080c34153642a2b10abb58bdf85dfe1d418b8ebddb`.
- [Empty candidate pool](../data/manifests/rpc-candidate-pool-20261101T113631Z_2248e970.jsonl); SHA-256 is the empty-file digest `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- [Candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json) records the independent-source leads that did not yield an admissible pre-London holdout.

Continue only with a genuinely eligible independent candidate source or an unfiltered preregistered sampling design. Any emitted candidate must pass block/signer/pool/transaction component exclusion before scope; original replay must match before any counterfactual. The human-labeling gate remains an external requirement.
