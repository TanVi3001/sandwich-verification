# Pre-London residual continuation - seed 20261210

## Run result

A checkpointed public-RPC scan completed 10,000 disjoint one-block windows in `[10,000,835, 12,965,000)`. It excluded the completed-window union through seed 20261209 and the same 30-pool exploratory exclusion list. The scanner used `--no-scope`.

| Seed | Run ID | Blocks | V2 `Swap` logs | RPC calls | Retries | Candidates | Scope/replay |
|---:|---|---:|---:|---:|---:|---:|---|
| `20261210` | `20261101T112321Z_public_rpc_v2_2248e970` | 10,000 | 110 | 10,846 | 0 | 0 | Not run |

No structural candidate was emitted. Therefore scope gating, original replay, counterfactual, and the comparator did not run.

## Updated cumulative result

The 14-run residual aggregate samples 110,000 distinct block positions, collects 4,748 canonical-pair `Swap` logs, and records 124,514 RPC calls. It still contains 688 candidate rows, all from the first two scans; those rows form one pool-linked component tainted by pilot/prior identity overlap and were excluded before scope. The twelve subsequent pool-filtered scans cover 100,000 positions and produced zero candidates. This filtered sampling frame is exploratory, not a prevalence estimate or holdout.

The completed-window union covers **2,830,000 / 2,964,165** positions and leaves **134,165** positions in 80,796 intervals. Historical scanner and registry snapshots differ, so this is coverage accounting rather than a frozen-registry census.

No independent case, scope result, replay, counterfactual, comparator, holdout denominator, or human label was added. The 385-primary, 291-external, and 169-effective-comparator targets remain unmet. Two distinct blinded reviewers are still required; no labels are fabricated. Phase 4 remains **NO-GO**.

## Evidence

- [Machine-readable aggregate v7](../data/manifests/rpc-prelondon-residual-candidate-screen-20261101-v7.json), SHA-256 `273dee6a01caf7efa0e64ca53d8a3dbdac6fffa9d25bf08600d0ad2eeac75190`.
- [Compressed completed-window union](../data/manifests/rpc-prelondon-window-union-20261101-post-80k.json.gz), SHA-256 `8a8aa77d12919587451f37aa92a02355a96d20bda88c8ddf6f787721be2460b4`.
- [Compressed seed 20261210 run manifest](../data/manifests/rpc-candidate-run-20261101T112833Z_2248e970.json.gz), SHA-256 `613304b16fc37fab16e50d6fe6cd80eec4226d6f7f96450332dc44b160260eb1`.
- [Empty candidate pool](../data/manifests/rpc-candidate-pool-20261101T112833Z_2248e970.jsonl); SHA-256 is the empty-file digest `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- [Candidate-source access manifest](../data/research/candidate-sources/candidate-source-access-audit-20261101.json) records the independent-source leads that did not yield an admissible pre-London holdout.

Continue only with a genuinely eligible independent candidate source or an unfiltered preregistered sampling design. Any emitted candidate must pass block/signer/pool/transaction component exclusion before scope; original replay must match before any counterfactual. The human-labeling gate remains an external requirement.
