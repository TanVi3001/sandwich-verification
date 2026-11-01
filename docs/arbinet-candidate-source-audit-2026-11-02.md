# ArbiNet candidate-source audit — 2026-11-02

## Scope and provenance

This is an exploratory source audit of the public [ArbiNet repository](https://github.com/etelpmoc/arbinet), pinned to commit `214e20d396e540fd4295c43c7875afbc3511c120`. The public [dataset folder](https://drive.google.com/drive/folders/1M36tcAqObNo1gPzJ5_Z_QtNrqprj6V1s?usp=sharing) is linked from the README. At this pinned commit, its downloader constructs both train and test URLs from the same Dropbox share identifier; the acquired file was `https://dl.dropboxusercontent.com/s/to8wfuwc0y8z72d/test_dataset.pt`. Its internal archive root is `train_dataset_45000`, so the published file name and payload disagree. The file SHA-256 is `4186e11d3808c369621b6ef2c0cc3478a0027ab0b03aea82694a61eb87753569`. The restricted parser read 91,393 graph rows with 91,393 unique transaction hashes and source labels `{0: 45,689, 1: 45,704}`. It does not import or execute arbitrary pickle globals. The source file itself is ignored and remains local.

The labels are upstream detector-generated nominations, not independent human ground truth. The graph rows do not include block numbers. The downloader/file-name mismatch and detector provenance make this source useful for lead discovery only; it does not supply a confirmatory holdout or precision labels.

## Deterministic sample and block screen

The script selected 500 positive-labeled hashes by sorting `SHA256(seed || lowercase_tx_hash)`, with seed `arbinet-paris-probe-v2`. Public Ethereum JSON-RPC resolved all 500 hashes to 489 distinct blocks, from block 15,540,047 through 15,584,922. Full block bodies were fetched and each transaction index checked. Across those blocks, 2,528 local source-positive hashes were found.

The lead screen emitted 439 position-only leads: a Router02 exact-input transaction had at least one ArbiNet-positive transaction before and after it in the same block. This rule does not establish attacker/victim roles, a shared pool, common ownership, or a sandwich. It is an exploratory prefilter, not the study's scope gate.

## Bounded receipt and route enrichment

A deterministic subset of 32 leads was chosen where the nearest source-positive transaction before and after the Router02 transaction had the same `to` address. Full transaction and receipt observations were fetched for all three positions and cross-checked against block hash, transaction hash, and transaction index.

- All 32 Router02 calldata paths decoded: 29 were one-hop and 3 were two-hop.
- The victim transaction succeeded in 27 cases and reverted in 5.
- No Uniswap V2 `Swap` event address was common to the before, victim, and after receipts in any of the 32 triples.
- Zero of the 32 routes had every token present in the pinned source/runtime-reviewed registry.
- No case passed the canonical factory, parent code, token-behavior, and replay scope gate.

This subset does not establish that all 439 positional leads lack a same-pool pattern. The remaining leads were not receipt-enriched. A later attempt to enrich all 439 was stopped after public RPC providers began returning HTTP 429/403; no partial batch was published as complete.

## Fork and replay boundary

The sampled interval starts after the Ethereum Merge block (`15,537,394`) and ends before Shanghai (`17,034,870`). It is a Paris-era post-Merge cohort. The current historical EVM backend deliberately rejects block numbers at or after the Merge boundary. Therefore no ArbiNet lead was submitted to original replay, no counterfactual ran, and no pool-event comparator was run on this source.

The existing proof-backed pool-event inventory remains separate exploratory evidence and does not change these ArbiNet outcomes. Human double-blind labels remain pending because two independent reviewers are not available.

## Reproduction artifacts

- [Restricted dataset audit](../data/manifests/arbinet-training-dataset-audit-20261102.json)
- [Deterministic 500-positive lookup](../data/manifests/arbinet-training-positive-sample500-20261102.json), SHA-256 `899288936fdb2b6209695e58afaac73e1af9f41023d3a5940f84db275e8e7fae`
- [489-block full-body screen](../data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json), SHA-256 `03003b3ba669d7ae13aa0d7bdc291c9572643c2be66a710048275491960a8f15`
- [32-lead receipt and route prefilter](../data/manifests/arbinet-training-positive-sample500-enriched-20261102.json), SHA-256 `eba5960b12090fc38dcae10be57159504842731305d148fc2f5f2091db463c40`
- [Dataset audit script](../scripts/audit_arbinet_tensor_dataset.py)
- [Full-block screening script](../scripts/screen_arbinet_positive_blocks.py)
- [Lead enrichment script](../scripts/enrich_arbinet_position_leads.py)

The recorded sample and screen can be reproduced with the local ignored `.pt` file using:

```powershell
python scripts/audit_arbinet_tensor_dataset.py data/raw/external-arbinet-test_dataset.pt --sample-positive 500 --workers 12 --seed arbinet-paris-probe-v2 --lookup-source rpc --out data/manifests/arbinet-training-positive-sample500-20261102.json
python scripts/screen_arbinet_positive_blocks.py data/raw/external-arbinet-test_dataset.pt data/manifests/arbinet-training-positive-sample500-20261102.json --rpc-url https://ethereum.publicnode.com --out data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json
python scripts/enrich_arbinet_position_leads.py data/manifests/arbinet-training-positive-sample500-20261102.json data/manifests/arbinet-training-positive-sample500-block-screen-20261102.json --rpc-url https://rpc.mevblocker.io --block-rpc-url https://ethereum.publicnode.com --selection nearest-same-target --out data/manifests/arbinet-training-positive-sample500-enriched-20261102.json
```

## Status and next gate

ArbiNet source ingestion and the 500-hash exploratory block screen are **DONE**. Receipt enrichment is **PARTIAL** (32/439 positional leads); canonical scope, original replay, and counterfactual are **NOT STARTED** for this source. This source has not been counted toward the 385-primary or 291-external holdout targets.

Next, finish same-pool receipt screening with a stable historical RPC, perform block/signer/pool/transaction component leakage checks, and decide whether to add a separately validated Paris execution path. Only scope-qualified candidates may enter that path; original replay must match before any removal counterfactual. The reviewer gate remains open.
