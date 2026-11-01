# ArbiNet candidate-source audit — 2026-11-02

## Scope and provenance

This is an exploratory source audit of the public [ArbiNet repository](https://github.com/etelpmoc/arbinet), pinned to commit `214e20d396e540fd4295c43c7875afbc3511c120`. The public [dataset folder](https://drive.google.com/drive/folders/1M36tcAqObNo1gPzJ5_Z_QtNrqprj6V1s?usp=sharing) is linked from the README. At this pinned commit, its downloader constructs both train and test URLs from the same Dropbox share identifier; the acquired file was `https://dl.dropboxusercontent.com/s/to8wfuwc0y8z72d/test_dataset.pt`. Its internal archive root is `train_dataset_45000`, so the published file name and payload disagree. The file SHA-256 is `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`. The restricted parser read 91,393 graph rows with 91,393 unique transaction hashes and source labels `{0: 45,689, 1: 45,704}`. It does not import or execute arbitrary pickle globals. The source file itself is ignored and remains local.

The labels are upstream detector-generated nominations, not independent human ground truth. The graph rows do not include block numbers. The downloader/file-name mismatch and detector provenance make this source useful for lead discovery only; it does not supply a confirmatory holdout or precision labels.

## Deterministic sample and block screen

The script selected 500 positive-labeled hashes by sorting `SHA256(seed || lowercase_tx_hash)`, with seed `arbinet-paris-probe-v2`. Public Ethereum JSON-RPC resolved all 500 hashes to 489 distinct blocks, from block 15,540,047 through 15,584,922. Full block bodies were fetched and each transaction index checked. Across those blocks, 2,528 local source-positive hashes were found.

The lead screen emitted 439 position-only leads: a Router02 exact-input transaction had at least one ArbiNet-positive transaction before and after it in the same block. This rule does not establish attacker/victim roles, a shared pool, common ownership, or a sandwich. It is an exploratory prefilter, not the study's scope gate.

## Full receipt and route enrichment

A deterministic subset of 32 leads was first enriched where the nearest source-positive transaction before and after the Router02 transaction had the same `to` address. A later all-lead run fetched transaction and receipt observations for all 439 positional leads and cross-checked them against block hash, transaction hash, and transaction index.

- All 32 Router02 calldata paths decoded: 29 were one-hop and 3 were two-hop.
- The victim transaction succeeded in 27 cases and reverted in 5.
- Across all 439 leads, seven one-hop triples had a common Uniswap V2 `Swap` event address in the before, victim, and after receipts. These seven nominations are in four blocks but form one pool-connected component: pair `0xd34d4916440dba56a5719af981e646d69c9cec0d`, route WETH/STATE, seven distinct victim hashes. All three receipts in each triple have status 1.
- Parent-block RPC calls returned the canonical Uniswap V2 factory mapping and pair token/factory getters for all four blocks. Historical `eth_getCode` hashes for the pair and tokens matched the recorded Sourcify/runtime observations. These are provider observations, not verified EIP-1186 proofs.
- The STATE token has an exact Sourcify source/runtime match. Its owner-only `pause()` function gates ordinary transfers with `whenNotPaused`; it is excluded by the frozen ordinary-transfer scope rule. WETH has a prior reviewed core-token source record; the route still fails because STATE is out of scope.
- The public RPC refused all four parent-state proof requests with `distance to target block exceeds maximum proof window`. Thus no cryptographic parent-state proof was obtained and no candidate passed the complete scope gate.
- A bounded local leakage audit found exact role-identity overlap with 34 prior case IDs, all hits resolving to the same signer `0x0197abe48f0a9826d10f44dad7050f26586eb9ba`; it found no candidate block-window overlap. The connected component is not independent for holdout use. This is an identity overlap only and does not establish common ownership or intent.
- No original replay, counterfactual, or comparator was run for these candidates.

The all-lead enrichment is a candidate prefilter only. It does not establish attacker/victim roles, ownership, intent, sandwich classification, or economic harm.

## Fork and replay boundary

The sampled interval starts after the Ethereum Merge block (`15,537,394`) and ends before Shanghai (`17,034,870`). It is a Paris-era post-Merge cohort. The current historical EVM backend deliberately rejects block numbers at or after the Merge boundary. Therefore no ArbiNet lead was submitted to original replay, no counterfactual ran, and no pool-event comparator was run on this source.

The existing proof-backed pool-event inventory remains separate exploratory evidence and does not change these ArbiNet outcomes. Human double-blind labels remain pending because two independent reviewers are not available.

## Reproduction artifacts

- [Restricted dataset audit](../data/manifests/arbinet-training-dataset-audit-20261102.json)
- [Deterministic 500-positive lookup](../data/manifests/arbinet-training-positive-sample500-20261102.json), SHA-256 `899288936fdb2b6209695e58afaac73e1af9f41023d3a5940f84db275e8e7fae`
- [489-block full-body screen](../data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json), SHA-256 `03003b3ba669d7ae13aa0d7bdc291c9572643c2be66a710048275491960a8f15`
- [32-lead receipt and route prefilter](../data/manifests/arbinet-training-positive-sample500-enriched-20261102.json), SHA-256 `eba5960b12090fc38dcae10be57159504842731305d148fc2f5f2091db463c40`
- [All 439 receipt and route enrichment](../data/manifests/arbinet-training-positive-sample500-enriched-all-20261102.json), SHA-256 `be69239605aa7c95a5b5cafe0c86d6a384c370fa8fa841cc0cc0be0dff1c0e2b`
- [Parent-pool and state-proof probe](../data/manifests/arbinet-state-pool-parent-probe-20261102.json), SHA-256 `91f6742be3cb1e67eaf7e4b2468e642659931181b261ba8ac82ab91e7edf7ede`
- [STATE source/runtime review](../data/manifests/token-source-runtime-review-20261101T203106Z.json), SHA-256 `814d302629869d90ddb1511ff877eb17dd55e9373795b726a96472d45d1589a6`, and [pinned source snapshot](../data/research/token-sources/sourcify-candidate-00c2999c-20261101T203106Z/)
- [Four per-block leakage audit manifests](../data/manifests/)
- [Dataset audit script](../scripts/audit_arbinet_tensor_dataset.py)
- [Full-block screening script](../scripts/screen_arbinet_positive_blocks.py)
- [Lead enrichment script](../scripts/enrich_arbinet_position_leads.py)
- [Parent-pool audit script](../scripts/audit_arbinet_parent_pool.py)

The recorded sample and screen can be reproduced with the local ignored `.pt` file using:

```powershell
python scripts/audit_arbinet_tensor_dataset.py data/raw/external-arbinet-test_dataset.pt --sample-positive 500 --workers 12 --seed arbinet-paris-probe-v2 --lookup-source rpc --out data/manifests/arbinet-training-positive-sample500-20261102.json
python scripts/screen_arbinet_positive_blocks.py data/raw/external-arbinet-test_dataset.pt data/manifests/arbinet-training-positive-sample500-20261102.json --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample500-20261102.json data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --rpc-url https://rpc.mevblocker.io --block-rpc-url https://ethereum.publicnode.com --selection nearest-same-target --out data/manifests/arbinet-training-positive-sample500-enriched-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample500-20261102.json data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --rpc-url https://mainnet.gateway.tenderly.co --block-rpc-url https://ethereum.publicnode.com --selection all --out data/manifests/arbinet-training-positive-sample500-enriched-all-20261102.json
```

The all-lead manifest was produced from the same deterministic sample and block-screen manifests listed above. The local leakage scan examined 1,066-1,069 locally available manifests per block; all exact identity hits were the single signer listed in the findings, and the four scanned blocks had zero local block-window overlaps. This bounded scan cannot establish ownership or cover records absent from the local repository.

## Status and next gate

ArbiNet source ingestion, the 500-hash exploratory block screen, and receipt enrichment are **DONE** (439/439 positional leads). The all-lead scan found one pool-connected, seven-victim-hash component, which is **EXCLUDED** from the frozen scope because STATE transfers can be paused by its owner; parent-state proofs are also unavailable from the queried RPC, and local leakage screening found signer overlap with prior cases. No ArbiNet candidate entered original replay or counterfactual. This source has added zero cases toward the 385-primary or 291-external holdout targets.

Next, continue independent source discovery outside overlapping blocks, signers, pools, and transactions, and assess a separately validated Paris execution path as its own cohort. Only scope-qualified candidates may enter that path; original replay must match before any removal counterfactual. The two-reviewer gate remains open.
