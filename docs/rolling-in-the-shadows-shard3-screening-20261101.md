# Rolling in the Shadows shard 3 screen — 2026-11-01

## Result

Shard 3 produced **zero newly eligible scope cases** after preprocessing, token review, and overlap checks against the pilot and earlier selections. No case from this pass is added to the independent external holdout, no new original replay is admitted, and there is no new counterfactual or nonce-dependency observation.

One case (`RIS_0cb170020b04_4f97f0e4`) was selected in an earlier, incomplete leakage pass and was taken through an exploratory replay before the missing prior component audits were reconstructed. That replay is retained as feasibility evidence, but the case overlaps earlier selections by pool and signer and is **excluded from every holdout count**. The sequence and checks are recorded below so the earlier run is not misrepresented as independent.

## Source and preprocessing

The source is `mev_sandwich_results_3.json` from Rolling in the Shadows commit `79d31e0a07b702b5eabb849ac5d513863cad8bb3`. Its SHA-256 is `415276164c41cc7afc2ffbf4a4e5981cbf9d09dc1645f173ecb188e1027d6d69`; the source contains 5,000 rows spanning blocks 11,565,168–13,171,860. The deterministic importer retained 2,140 candidate rows and rejected 2,860 rows: 2,599 were not Router02 one-hop exact-input swaps, 251 were not canonical Uniswap V2, and 10 duplicated a victim event.

The shard is another part of the same published Rolling in the Shadows dataset used by previous feasibility work. It is not an independently collected source or independent ground truth. Detector role fields remain hypotheses and are not treated as human labels.

## Token source/runtime review

The screen added SHIB to registry version `2026-11-01.1` (27 token addresses). Sourcify reports a full source and runtime match for SHIB at `0x95ad61b0a150d79219dcf64e1e6cc01f0b64c4ce`; the archived runtime code hash is `0xd0caa0f9bc744c523933d44e6d8d07f868803d10bf16c8129e12f670296175ad`. The reviewed transfer path moves exact balances without a fee, pause, blacklist, or transfer hook. The source/runtime snapshot, metadata, bytecode, and per-file checksums are under `data/research/token-sources/sourcify-shib-20261101T061025Z/` and indexed by `data/manifests/token-source-runtime-review-20261101T061025Z.json`. The [official SHIB developer page](https://shib.io/developers) also publishes the token contract address.

USDT was reviewed but excluded from the ordinary-transfer scope. Its verified source has configurable transfer fees, pause and blacklist checks, and a replaceable transfer path; the zero initial fee setting does not remove those behaviors. See the corresponding snapshot under `data/research/token-sources/sourcify-usdt-20261101T061025Z/` and the [Sourcify contract record](https://sourcify.dev/server/v2/contract/1/0xdac17f958d2ee523a2206206994597c13d831ec7?fields=all).

The source semantics are a registry screen, not an assertion that a research victim satisfies every scope condition. A candidate still requires its own parent-state proof and successful scope checks.

## Leakage and scope screen

The final manifest incorporates 40 prior selection inputs (108 direct selected rows and 151 audit-expanded rows), the frozen 27-pool exclusion registry, and connected-component checks over block, pool, signer, and transaction entities. Prior overlaps are nonexclusive: 1,654 rows shared a previously selected pool, 1,579 a signer, one a block, and 64 a registered excluded pool. Pilot overlap additionally excluded 52 pool-linked and 647 signer-linked rows. After the complete filters, 15 rows remained in 13 components, but none had a path admitted by the reviewed token scope, so zero rows reached the RPC scope gate. The final selected pool and scope files are correctly empty (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).

Several older selection files did not have their companion component-audit JSONL. The screen still loaded their exact selected entities, then reconstructed selected Rolling component membership from pinned shards 1 and 2. That reconstruction covered 2,991 candidate rows and resolved 16 of 17 prior `RIS_...` selection IDs; one ID remained unresolved and was directly entity-excluded. This is a documented residual limitation, not proof that those older files had complete component audits.

The corrected final checksummed summary is [`holdout-external-shard3-20261101-final-20261101T063108Z-summary.json`](../data/manifests/holdout-external-shard3-20261101-final-20261101T063108Z-summary.json). It records the fixed script hash, 40 prior selection inputs, all source hashes, and the final filter counts. Its linked pool, scope, and selection outputs are empty because the final screen selected no case. The preceding strict screen at `20261101T062603Z` is retained; a prior timestamped selection at `20261101T061149Z` is retained as the audit trail for the exploratory case described below and must not be used as the final shard result.

## Exploratory replay retained from the earlier screen

Before prior component reconstruction, `RIS_0cb170020b04_4f97f0e4` at block 12,260,945 passed the then-current SHIB/WETH scope check. Its complete source bundle contained the block and receipts. Original replay matched all 230 transactions and the checked transaction trie/header hashes, receipt status, gas, cumulative gas, ordered logs, and victim output. The original output was `60,023,840,141,042,606,812,625,424,899` raw SHIB. The detailed replay report notes that end-of-block state, historical balances, ownership, and economics were not checked by that stage.

The victim-boundary economics pass later reconciled the original input and output balances and gas: 51 ETH input, 108,796 gas at 162 gwei, and `0.017624952` ETH fee; the output exceeded `amountOutMin` by `15,847,819,250,070,470,476,459,887` raw SHIB. This is state-derived accounting from the same proof-backed EVM replay, without USD valuation or actor ownership.

Only after the original matched, the runner removed the predeclared suspect transactions. The retained branch stopped as protocol-invalid at transaction index 111: removal of sender nonce 96353 left a retained transaction signed at nonce 96354, while the parent nonce was 96353. At victim index 105 the removal-branch victim reverted, consuming 31,489 gas; the input and output transfers rolled back. Gas and native balance reconcile, but there is no paired victim output delta and no valid full-block counterfactual. The checksum-linked nonce report is `RIS_0cb170020b04_4f97f0e4.nonce-dependency.json`; the economic details are in `pilot-victim-economics-cases-20261101T062449709782Z.jsonl`.

After this replay, the stronger component audit found the case's pool (`0x811beed0119b4afce20d2583eb608c6f7af1954f`) shared with eight earlier selected external cases; two signers also overlapped selected components. This invalidates its independence as a holdout. The artifacts are preserved to document the analysis path, not to count a sample or claim sandwich classification, attacker profit, victim loss, ownership, or intent.

## Artifacts and current gates

- Final corrected strict screen: [`holdout-external-shard3-20261101-final-20261101T063108Z-summary.json`](../data/manifests/holdout-external-shard3-20261101-final-20261101T063108Z-summary.json).
- Initial exploratory case replay ledger: [`rpc-case-replay-run-20261101T062322Z-RIS_0cb170020b04_4f97f0e4.json`](../data/manifests/rpc-case-replay-run-20261101T062322Z-RIS_0cb170020b04_4f97f0e4.json).
- Victim balance/gas aggregate: [`pilot-victim-economics-aggregate-20261101T062449709782Z.json`](../data/manifests/pilot-victim-economics-aggregate-20261101T062449709782Z.json).
- Token registry update and source/runtime indexes: [`token-source-runtime-screening-shard3-20261101.json`](../data/manifests/token-source-runtime-screening-shard3-20261101.json) and [`token-source-runtime-review-20261101T061025Z.json`](../data/manifests/token-source-runtime-review-20261101T061025Z.json).
- Replayable block, witness, replay reports, and case sidecars: [exploratory evidence bundle](../data/manifests/rpc-case-shard3-RIS_0cb170020b04_4f97f0e4-exploratory-evidence.tar.gz) and [SHA-256 index](../data/manifests/rpc-case-shard3-RIS_0cb170020b04_4f97f0e4-exploratory-evidence-index.json).

The shard adds no independent holdout cases and no human labels. The 385 primary, 291 external-source, and 169 effective-comparator targets remain unmet. Two independent reviewers have not supplied annotations; no reviewer identities or labels are fabricated. Phase 3 remains **NO-GO** for a novelty claim and Phase 4 remains **NO-GO**. Further analysis requires an independent candidate source and two actual reviewers under the existing blind protocol.
