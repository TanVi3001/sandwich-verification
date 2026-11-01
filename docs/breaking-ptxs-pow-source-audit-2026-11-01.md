# BreakingPtxs PoW candidate source audit — 2026-11-01

## Decision

**Not admitted to the independent holdout.** The repository provides a sizeable, pre-Merge candidate nomination frame, but its README says the MEV rows come from ZeroMEV. It is therefore not an independent source of labels or ground truth. In a deterministic 240-block feasibility sample, only two victims had both one-hop path tokens in the project's reviewed token registry. One hit the frozen USDC exclusion; the other could not complete parent-state scope because the public RPC rejected an `eth_call`. No case passed scope, so no original replay or removal counterfactual was run.

The source may remain useful for exploratory feasibility checks if its provenance and limitations are retained. It cannot resolve the independent holdout or reviewer-label blockers.

## Source and integrity

- Upstream repository: [CCS2o23/BreakingPtxs](https://github.com/CCS2o23/BreakingPtxs), pinned at commit `c04c4b6c063b9f275cdf60d8a9449ed0218601ec`.
- The upstream README describes `sandwich` as a victim transaction and explicitly says the MEV data comes from the ZeroMEV API. These rows are nominations copied from a detector/source, not independent adjudications. [Upstream README](https://github.com/CCS2o23/BreakingPtxs#mev-data)
- The repository does not declare a license in its GitHub metadata. The downloaded CSV files remain in ignored local raw storage; this project does not redistribute them.
- Four `PoW_*.csv` shards contain 120,339 source rows. Their exact sizes and SHA-256 digests are recorded in [the machine audit](../data/manifests/breaking-ptxs-pow-audit-20261101.json). The local raw directory is `data/raw/breaking-ptxs-c04c4b6c/MEV/Sandwich/`.

## Preprocessing and chain checks

Each source row has 17 columns. The audit expands the two bracket transaction hashes/indices against victim hash/index/sender vectors. Some multi-victim rows repeat the first victim hash as a source formatting artifact; deduplicating those repeated hashes yielded 120,668 ordered role/victim rows, 120,665 unique tuples, and 3 duplicate tuples across shards. No malformed-vector or order rejection remained. The represented block range is 14,688,640–15,449,611, entirely before the first PoS block at 15,537,394.

A deterministic sample selected the lowest SHA-256-ranked nomination in each of 240 distinct blocks. Public Ethereum RPC matched the block and all 720 role transaction hashes and senders. In all 240 sample cases, column 7 matched the `to` address of both bracket transactions, consistent with its use as a candidate pool/contract address. This is a sample check only; canonical Uniswap V2 identity and victim-to-pool route were not established for the other rows.

Within the same sample, 16 victim transactions used canonical Uniswap Router02 with an exact-input one-hop path. Two had both path tokens in the current reviewed registry. The deterministic sample is a feasibility sample, not a preregistered random draw and not a holdout.

## Leakage and scope results

The bounded local-manifest comparison found 5,146 nominations with at least one recorded block, actor, transaction-hash, or pool-identity overlap; 115,519 were untainted under that local comparison. These figures do not establish independence from external/unrecorded data or latent ownership. Grouping this source frame by shared block, source-reported pool, role actor, or role transaction yields two connected identity components, sizes 120,664 and 1. This strong signer/component concentration prevents treating all rows as independent observations.

The two reviewed-registry sample cases were passed to the existing parent-state scope gate:

- `BPX14794648_5ddb626b`: rejected by the frozen USDC policy because USDC has admin pause/blacklist controls.
- `BPX14982694_1611f90d`: rejected because the source-reported target `0x46c4…9170` reverts on `factory()` at the parent block, so it does not establish a canonical V2 pair. The first scope attempt surfaced this as RPC execution error `-32003`; a focused getter probe identified the scope failure. A second public endpoint did not return the historical victim transaction, so it supplied no alternative proof.

Neither case passed scope. **Original replay: 0. Counterfactual: 0.** No sandwich label, victim loss, attacker profit, or intent claim is made.

The records are the [initial BlastAPI scope attempt](../data/manifests/breaking-ptxs-sample-scope-20261101T151505Z.json), the [PublicNode historical-data retry](../data/manifests/breaking-ptxs-sample-scope-20261101T151602Z.json), and the [final focused scope gate](../data/manifests/breaking-ptxs-sample-scope-20261101T151832Z.json).

## Singleton component follow-up

The source graph's one-row identity component was checked separately after the fixed feasibility sample. It nominates block 14,712,893 with front/victim/back hashes `0x9a5bf9b4514f7d040bc53e7981a866654c3ae1ca23e96ee4e4955a6dc1adf29d`, `0x2593e6c332bbce99d80bbf7ffd7103483f1d5d5a9b9c58a209ec6405f7a98489`, and `0x98aa3d6970ae745f3dc62082c477bd7614bad199fb1bd9b014bc34e2b3ceac0e`. The first endpoint (`ethereum.publicnode.com`) returned no historical transaction; retrying on `rpc.mevblocker.io` retrieved enough evidence for the scope gate, which rejected the row as `ROUTER02_PATH_RECHECK_MISMATCH`. The two attempts are recorded in [the PublicNode manifest](../data/manifests/breaking-ptxs-sample-scope-20261101T224244Z.json) and [the retry manifest](../data/manifests/breaking-ptxs-sample-scope-20261101T224257Z.json). Neither attempt ran original replay or counterfactual. This singleton is therefore not a new in-scope case, and the source still supplies no independent holdout or human label.

## Reproduction

The source files are not tracked and must already exist in ignored local storage. Run:

```powershell
uv run python scripts/audit_breaking_ptxs_pow.py
uv run python scripts/scope_breaking_ptxs_sample.py --limit 2
```

The first command rechecks shard digests, vectors, local overlap, and the fixed 240-block RPC sample. The second command repeats the parent-state scope feasibility check. It writes raw proof/witness data under ignored `data/raw/` and JSON/JSONL summaries under `data/manifests/`.

## Pipeline effect and next step

This source adds **zero eligible independent holdout cases** and zero replay/counterfactual results. Keep it out of the primary/external holdout denominators. Continue the search for a genuinely independent pre-Merge source with exportable candidate identities and auditable scope, and keep double-blind adjudication open until two distinct human reviewers are available. No reviewer identities or labels were fabricated.
