# Project status — 2026-11-02

This is the current evidence-based status snapshot. It supersedes the 2026-11-01 snapshot; historical reports and manifests remain unchanged. “Complete” below refers only to the named, bounded work item, not completion of the research project or confirmation of sandwich labels.

## Research gates

| Gate | Status | Evidence and boundary |
|---|---|---|
| Phase 2: 30-case pilot and documented related-baseline reproduction | **DONE for this bounded scope** | The pilot's original replay and victim-boundary economics are recorded for 30/30 cases. The remove-suspects full-block branch is valid through the full block for 29 cases; the remaining case is nonce-invalid before the victim. The Remeasuring reproduction is documented, but it is not the same intervention as full retained-block transaction removal. This does not establish a same-intervention baseline failure. |
| Phase 3: establish a consequential research gap | **NO-GO** | The bounded literature review did not establish a consequential recurring limitation under the project's exact scope and intervention. The evidence is curated and exploratory; actor linkage, independent ground truth, complete net economics, and final criteria remain open. |
| Phase 4: propose/evaluate a new method | **NO-GO** | No sufficiently established gap or independent powered evaluation supports starting a novelty claim. |
| Primary and external holdouts | **INCOMPLETE** | The frozen targets are 385 primary and 291 external completed independent cases. Current acquisition audits have not produced those cohorts. Source detector labels and project nominations are not ground truth. |
| Pool-event comparison | **EXPLORATORY ONLY** | The 2026-11-02 inventory validates 20 proof-backed paired comparisons and all 143 recorded input digests. Results: 17 exact matches, 3 nonzero differences, 1 material difference at the registered 100 bps threshold, 2 effect-direction disagreements, and 0 `amountOutMin` status disagreements. All 20 are excluded from confirmatory inference. Three other cases have standalone parent proofs but no comparable paired victim output. |
| Human double-blind labels | **PENDING** | No completed independent labels or distinct reviewer identities are available. Two separate reviewers are required; none have been inferred or substituted. No agreement, precision/recall, adjudicated labels, or population nonce-dependency estimate can be reported. |

## Candidate acquisition and replay

- **Pre-London residual discovery:** seeds 15–24 screened 94,165 remaining positions and recorded 11,552 nominations, 14 role-identity mismatches, and 45/45 components tainted by prior identities. Zero cases were selected for scope; therefore this batch adds no original replay or counterfactual.
- **Snapshot limitation:** that residual batch used token registry `2026-11-01.3` (29 tokens; SHA-256 `72f80bbfad371d6f46fb426c2375dc63c2e4f1d4c2856a560947391f08b7059a`). The current registry `2026-11-01.4` has 38 tokens (SHA-256 `04f59dd66c0053adadc91740603fcb39eac41630c544eeb41a69c1be224de8ba`), including nine tokens absent from that batch: CHI, TokenMintERC20Token, eXRD, FORTH, KIT, L2, onG, BUFO, and PowerfulERC20. Thus the aggregate 2,964,165/2,964,165 position coverage combines historical scanner/registry snapshots and is **not** a same-version census under registry .4. Re-screening old windows can be useful exploratory follow-up, but cannot be counted as a fresh independent or confirmatory holdout because those blocks have already been inspected.
- **Registry .4 follow-up:** reprocessing the same 94,165 seeds15–24 positions against current registry .4 increased nominations from 11,552 to 11,613 (+61); all 11,552 previous candidate IDs remained. The 61 new nominations involve seven newly registered tokens across 50 blocks and seven pools. Because they come from the same already inspected block windows, they add zero independent holdout cases and were excluded before scope. No proof, replay, counterfactual, or economics was run. See the [rescreen report](token-registry-rescreen-seeds15-24-2026-11-02.md) and [comparison manifest](../data/manifests/token-registry-rescreen-seeds15-24-20261102.json).
- **GasTrace v1:** the bounded 50-account history sample produced seven position-only combinations in one block. Receipt/pair-log checks rejected all seven at the prefilter. The account-history artifact has no eligible case-level labels; no scope or replay case was added.
- **ASE 2025 Industrial-Scale MEV data:** a local-history leakage check excluded all 1,455,181 eligible source pairs; the bounded 36-block RPC screen yielded 11 candidate-derived triads but zero independent components. No scope/replay/counterfactual was run. The source repository does not declare a data license, so the large raw archive remains local.
- **Geth 2025 multi-token detector archive:** 67,091 detector records (63,579 distinct event keys) cover post-Merge blocks 21,300,001–21,842,977. The release is detector output compared against EigenPhi, not independent adjudicated truth, and is outside the current pre-London replay backend.
- **libMEV dataset lead:** a 2026 paper describes 2,216,621 Ethereum MEV transaction rows from September 2024–August 2025, including 890,967 sandwich rows. The reviewed sources provide no pinned bulk row export or victim-role hashes; the data are post-Merge and provider-classified. It adds zero cases to the frozen cohort. See the [audit](libmev-candidate-source-audit-2026-11-02.md) and [manifest](../data/manifests/libmev-source-audit-20261102.json).
- **BCCC-DeFiFraudTrans:** the public page reports 1,026,867 Ethereum fraud/legitimate samples for 2017–2024, but the download is request-gated and no public rows or pre-Merge hash list are available. Its labels are broad Etherscan-tag-derived fraud labels, not sandwich roles. No request was sent; it adds zero cases. See the [audit](bccc-defifraudtrans-source-audit-2026-11-02.md) and [manifest](../data/manifests/bccc-defifraudtrans-source-audit-20261102.json).
- **Additional public-source screen:** an open Ethereum transaction-history archive stops at block 9,999,999, before the Uniswap V2 factory deployment at 10,000,835. Other new search results were synthetic/post-Merge or for BSC/Solana. None contributes a compatible candidate. See the [addendum](candidate-source-screen-addendum-2026-11-02.md) and [manifest](../data/manifests/candidate-source-screen-addendum-20261102.json).
- **Eden/AmericanCrypto lead screen:** the Eden-linked gist has only one three-transaction example, whose front/victim block is already in the complete pre-London scan-window union; the linked dashboard did not yield a pinned full export. AmericanCrypto requires a paid API key for event retrieval, and its public demo is post-Merge. No case was admitted to the project or replayed. See the [audit](eden-americancrypto-source-screen-2026-11-02.md) and [manifest](../data/manifests/eden-americancrypto-source-screen-20261102.json).
- **ArbiNet:** deterministic positive-hash samples produced same-pair triples only in a single WETH/STATE pool component. STATE is conditionally pausable/out of scope, parent proofs were unavailable, and the sampled blocks are Paris-era. No case entered replay.

These source-specific results are not interchangeable with a random holdout. Detailed methods, exclusions, hashes, and artifact limits are in the linked source reports and manifests below.

## Next work

1. Freeze and document one current source/runtime-reviewed token registry and scanner version for any further exploratory screen. Do not relabel the old mixed-snapshot union as current-registry coverage.
2. Seek a genuinely new, backend-compatible block population or independent source with enough component-disjoint candidates. Apply block, signer, pool, and transaction leakage filters before scope selection.
3. For each surviving case, require scope and a matching original replay before attempting the suspect-removal counterfactual. Keep proof-backed pool-event comparisons limited to cases with supported proof and comparable victim output.
4. Keep the 385/291/169 sampling targets and two-person labeling gate open. Do not report confirmatory results until sampling and labeling requirements are actually met.

## Machine-readable evidence and reports

- [Pre-London residual results, seeds 15–24](prelondon-residual-discovery-seeds15-24-results.md), [registry rescreen report](token-registry-rescreen-seeds15-24-2026-11-02.md), and [aggregate manifest](../data/manifests/token-registry-rescreen-seeds15-24-20261102.json)
- [Pool-event inventory report](parent-proof-pool-event-inventory-2026-11-02.md) and [inventory manifest](../data/manifests/pool-event-proof-backed-inventory-20261102.json)
- [GasTrace account source audit](gastrace-account-source-audit-2026-11-02.md), [position-lead receipt audit](../data/manifests/gastrace-position-lead-receipt-audit-20261102.json)
- [ASE 2025 dataset audit](industrial-scale-mev-source-audit-2026-11-02.md)
- [Geth multi-token Dataverse audit](geth-multitoken-dataverse-source-audit-2026-11-02.md)
- [ArbiNet candidate source audit](arbinet-candidate-source-audit-2026-11-02.md)
- [Paper feasibility draft](paper-draft-feasibility.md)
