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

## Additional non-overlapping hash sample

A second deterministic sample selected 1,000 positive hashes after excluding all 500 hashes in the first sample manifest. All 1,000 resolved through Ethereum RPC to 940 blocks; the 940-block screen found 834 position-only leads. A block-level comparison against the first ArbiNet screen removed 37 overlapping blocks, leaving 903 blocks and 792 leads for receipt enrichment.

- Receipt enrichment covered all 792 retained leads. Six one-hop triples shared a `Swap` pair across the before, victim, and after receipts; all three transactions succeeded in each triple. They span three blocks and six distinct victim hashes, but every candidate uses the same pair and WETH/STATE token set as the first sample's component. This is a repeated same-source, same-pool component, not an independent holdout component.
- Parent-block RPC getters and historical code hashes matched the canonical factory/pair and pinned token runtime observations at all three blocks. The RPC again refused every `eth_getProof` request with `distance to target block exceeds maximum proof window`; no cryptographic parent-state proof was produced.
- The same verified STATE source allows the owner to pause ordinary transfers, so all six candidates fail the frozen token-behavior scope. They did not enter original replay, counterfactual, or comparator.
- A bounded local scan of 1,071 manifests per candidate block found exact signer overlaps with seven prior case IDs and zero local block-window overlaps. The signer matches are identity leakage only; they do not establish common ownership or intent. The same-pool overlap with the first ArbiNet sample is independently sufficient to exclude this component from holdout.

This second sample extends exploration within the same detector-labeled dataset; it is neither an independent data source nor independent ground truth. The full block interval is post-Merge Paris, which the current original-replay backend rejects.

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
- [First-sample block 15561275 leakage audit](../data/manifests/arbinet-state-component-leakage-audit-15561275-20261102.json)
- [First-sample block 15561589 leakage audit](../data/manifests/arbinet-state-component-leakage-audit-15561589-20261102.json)
- [First-sample block 15561726 leakage audit](../data/manifests/arbinet-state-component-leakage-audit-15561726-20261102.json)
- [First-sample block 15562855 leakage audit](../data/manifests/arbinet-state-component-leakage-audit-15562855-20261102.json)
- [Dataset audit script](../scripts/audit_arbinet_tensor_dataset.py)
- [Full-block screening script](../scripts/screen_arbinet_positive_blocks.py)
- [Lead enrichment script](../scripts/enrich_arbinet_position_leads.py)
- [Parent-pool audit script](../scripts/audit_arbinet_parent_pool.py)
- [Block-overlap filter](../scripts/filter_arbinet_screen_block_overlap.py)
- [Non-overlapping 1,000-hash sample](../data/manifests/arbinet-training-positive-sample1000-v3-20261102.json), SHA-256 `8792e0bd7a46bb6432a5f2646ce809204528993dd32be8e7de0cc24e4a7f1234`
- [940-block screen](../data/manifests/arbinet-training-positive-sample1000-v3-block-screen-20261102.json), SHA-256 `f1eb07dd123a83522047336cf41a552637e7372473dfd6ab59d259a316976599`
- [903-block overlap-filtered screen](../data/manifests/arbinet-training-positive-sample1000-v3-block-independent-20261102.json), SHA-256 `da16034481e139bc16039c62ba22244d880d2ba8a0d1a23ff1a0b558dfc2f15a`
- [792-lead receipt enrichment](../data/manifests/arbinet-training-positive-sample1000-v3-enriched-20261102.json), SHA-256 `4999339efde045f8c31d6498db8ed33dfa318cb3f1b4b715cc553cd1f80f8049`
- [Three-block parent probe](../data/manifests/arbinet-training-positive-sample1000-v3-parent-pool-probe-20261102.json), SHA-256 `44cdb55e9c956eb24f666849c55b11b441fa6ad060d6c83551330db35dd7a611`
- [Second-sample block 15561606 leakage audit](../data/manifests/arbinet-v3-state-component-leakage-audit-15561606-20261102.json)
- [Second-sample block 15561920 leakage audit](../data/manifests/arbinet-v3-state-component-leakage-audit-15561920-20261102.json)
- [Second-sample block 15562840 leakage audit](../data/manifests/arbinet-v3-state-component-leakage-audit-15562840-20261102.json)

The recorded sample and screen can be reproduced with the local ignored `.pt` file using:

```powershell
python scripts/audit_arbinet_tensor_dataset.py data/raw/external-arbinet-test_dataset.pt --sample-positive 500 --workers 12 --seed arbinet-paris-probe-v2 --lookup-source rpc --out data/manifests/arbinet-training-positive-sample500-20261102.json
python scripts/screen_arbinet_positive_blocks.py data/raw/external-arbinet-test_dataset.pt data/manifests/arbinet-training-positive-sample500-20261102.json --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample500-20261102.json data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --rpc-url https://rpc.mevblocker.io --block-rpc-url https://ethereum.publicnode.com --selection nearest-same-target --out data/manifests/arbinet-training-positive-sample500-enriched-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample500-20261102.json data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --rpc-url https://mainnet.gateway.tenderly.co --block-rpc-url https://ethereum.publicnode.com --selection all --out data/manifests/arbinet-training-positive-sample500-enriched-all-20261102.json
python scripts/audit_arbinet_tensor_dataset.py data/raw/external-arbinet-test_dataset.pt --sample-positive 1000 --workers 12 --seed arbinet-paris-probe-v3 --exclude-sample-manifest data/manifests/arbinet-training-positive-sample500-20261102.json --lookup-source rpc --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample1000-v3-20261102.json
python scripts/screen_arbinet_positive_blocks.py data/raw/external-arbinet-test_dataset.pt data/manifests/arbinet-training-positive-sample1000-v3-20261102.json --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample1000-v3-block-screen-20261102.json
python scripts/filter_arbinet_screen_block_overlap.py data/manifests/arbinet-training-positive-sample1000-v3-block-screen-20261102.json --exclude-block-screen data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --out data/manifests/arbinet-training-positive-sample1000-v3-block-independent-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample1000-v3-20261102.json data/manifests/arbinet-training-positive-sample1000-v3-block-independent-20261102.json --rpc-url https://mainnet.gateway.tenderly.co --block-rpc-url https://ethereum.publicnode.com --workers 12 --selection all --out data/manifests/arbinet-training-positive-sample1000-v3-enriched-20261102.json
python scripts/audit_arbinet_parent_pool.py data/manifests/arbinet-training-positive-sample1000-v3-enriched-20261102.json --token-source-manifest data/research/token-sources/sourcify-candidate-00c2999c-20261101T203106Z/manifest.json --rpc-url https://mainnet.gateway.tenderly.co --out data/manifests/arbinet-training-positive-sample1000-v3-parent-pool-probe-20261102.json
```

The all-lead manifest was produced from the same deterministic sample and block-screen manifests listed above. The local leakage scan examined 1,066-1,069 locally available manifests per block; all exact identity hits were the single signer listed in the findings, and the four scanned blocks had zero local block-window overlaps. This bounded scan cannot establish ownership or cover records absent from the local repository.

## Status and next gate

ArbiNet source ingestion, the initial 500-hash sample, and its 439-lead enrichment are **DONE**. A second 1,000-hash sample and 792-lead enrichment are also **DONE** after removing repeated transaction hashes and 37 repeated blocks. It found six additional same-pair triples, but all join the earlier STATE/WETH pool component, fail the token scope because STATE is owner-pausable, and overlap signer identities with prior cases. No ArbiNet candidate entered original replay or counterfactual. ArbiNet has added zero cases toward the 385-primary or 291-external holdout targets.

Next, continue independent source discovery outside overlapping blocks, signers, pools, and transactions, and assess a separately validated Paris execution path as its own cohort. Only scope-qualified candidates may enter that path; original replay must match before any removal counterfactual. The two-reviewer gate remains open.

## Third sample and archive-proof preflight - 2026-11-02

A third deterministic sample of 1,000 positive transaction hashes was selected after excluding the prior 1,500 hashes. All 1,000 resolved (748 via Blockscout and 252 via a public RPC fallback). The block screen covered 945 unique blocks; filtering blocks seen in the two earlier screens left 837 blocks and 672 position-only leads. Receipt enrichment found six same-pair one-hop triples: five join the existing WETH/STATE component, and one uses USDC/PROS. The former fails the already-established pool and token gates; USDC/PROS fails the frozen USDC token gate and has a signer identity overlap. No lead passed full scope, and none entered original replay. No parent proof, comparator, holdout case, or human label was added.

Separately, read-only proof preflight targeted the already matched pre-Merge pilot at block 12,584,666, requesting the pair account and reserve slot 8 at the pinned parent root. PublicNode, dRPC, and Cloudflare returned errors or proofs that did not verify against that root; a fourth public endpoint was unavailable. Thus no endpoint passed the cryptographic proof check. See the [v4 screen report](arbinet-paris-sample-v4-screening-report-2026-11-02.md), [machine summary](../data/manifests/arbinet-paris-sample-v4-summary-20261102.json), [endpoint audit](archive-proof-endpoint-audit-2026-11-02.md), and [machine audit](../data/manifests/archive-proof-endpoint-audit-20261102.json). The separate [Paris exploratory protocol](paris-exploratory-protocol-v1.md) was frozen before this sample; the cohort remains exploratory and outside the current replay backend.
