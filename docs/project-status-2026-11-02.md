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

## Literature update

The review now explicitly includes Patrick Züst's 2021 ETH Zürich thesis, which reports a year-long, overlapping-period sandwich analysis with 480,276 same-block front/back pairs. This rules out broad novelty claims about large-scale sandwich detection or economics. Its linked thesis material did not yield a versioned row-level case export or scan-code repository, so it adds no replay candidate. The only plausible gap remains a narrower, still unproven measurement-validity comparison. See the [source audit](zust-2021-sandwich-study-audit-2026-11-02.md), [related work](related-work.md), and [manifest](../data/manifests/zust-2021-sandwich-study-audit-20261102.json).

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
- **Mizrach–Yoshida MEV-reordering paper:** the 2026 revision attributes its sandwich data to EigenPhi and reports post-Merge analyses, but links no public row-level hash export or code release. No authenticated provider data were accessed; this source adds zero candidates, replays, or labels. It remains related-work context only. See the [source audit](marginal-effects-mev-source-audit-2026-11-02.md) and [manifest](../data/manifests/marginal-effects-mev-source-audit-20261102.json).
- **Probabilistic attack-sizing paper:** the 2025 preprint reports Uniswap V2/V3 observations from November 2022, but its reviewed public PDF has no row-level transaction-hash export; its reported period and example block are post-Merge. It adds related-work context, zero replay candidates. See the [source audit](probabilistic-sandwich-source-audit-2026-11-02.md) and [manifest](../data/manifests/probabilistic-sandwich-source-audit-20261102.json).
- **Eden/AmericanCrypto lead screen:** the Eden-linked gist has only one three-transaction example, whose front/victim block is already in the complete pre-London scan-window union; the linked dashboard did not yield a pinned full export. AmericanCrypto requires a paid API key for event retrieval, and its public demo is post-Merge. No case was admitted to the project or replayed. See the [audit](eden-americancrypto-source-screen-2026-11-02.md) and [manifest](../data/manifests/eden-americancrypto-source-screen-20261102.json).
- **ArbiNet:** the snapshot's first three deterministic samples cover 2,500 source-positive hashes; after removing prior screened blocks, the third yielded 672 position-only leads and six same-pair one-hop triples. Five extend the excluded WETH/STATE component; the remaining USDC/PROS lead fails token scope and has a signer identity overlap. No case passed full scope or entered replay. The separate Paris protocol is frozen, but the backend remains unsupported. **Correction from the later 2026-11-02 continuation:** public Alchemy returned parent-root-verified EIP-1186 proofs for one pre-Merge account and one Paris account; this clears only those specific account/root proof probes and does not add an eligible case or establish full archive coverage. See [the updated endpoint audit](archive-proof-endpoint-audit-2026-11-02.md) and [v5 follow-up](arbinet-paris-sample-v5-screening-report-2026-11-02.md).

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
- [Mizrach–Yoshida/EigenPhi source audit](marginal-effects-mev-source-audit-2026-11-02.md)
- [Geth multi-token Dataverse audit](geth-multitoken-dataverse-source-audit-2026-11-02.md)
- [ArbiNet candidate source audit](arbinet-candidate-source-audit-2026-11-02.md)
- [ArbiNet third-sample report](arbinet-paris-sample-v4-screening-report-2026-11-02.md), [frozen Paris exploratory protocol](paris-exploratory-protocol-v1.md), and [archive proof endpoint audit](archive-proof-endpoint-audit-2026-11-02.md)
- [Paper feasibility draft](paper-draft-feasibility.md)

## Latest replay-economics update - 2026-11-02

API3 and StarLink feasibility cases were replayed offline through the victim with saved witnesses. Both branches for both cases have complete input/output/gas balance reconciliation and clear `amountOutMin`. This adds no independent holdout case: API3 has only a bounded local identity pass and StarLink fails signer independence. No common-numeraire loss/profit estimate is supported. See the [report](aflashbot-victim-boundary-economics-2026-11-02.md) and [manifest](../data/manifests/aflashbot-victim-boundary-economics-20261102.json).

## Additional candidate-source review - 2026-11-02

The 2025 MIP comparative-MEV article reports 66,125 sandwich detections for May 2024. Its cited modified MEV-Inspect repository could not be retrieved (browser/API/git checks returned not found), and no row-level export or immutable dataset release was located. The dataset is post-Merge and its labels are detector-derived, so it adds zero cases to the frozen pre-London cohort. See the [audit](mip-2025-sandwich-source-audit-2026-11-02.md) and [manifest](../data/manifests/mip-2025-source-audit-20261102.json).

## Protected-order-flow paper and artifact review - 2026-11-02

Reviewed [*No Place to Hide*](no-place-to-hide-source-audit-2026-11-02.md) and its pinned public pipeline. This materially expands adjacent-work coverage, especially for public-mempool sandwich measurements, but its 2023–2026 collection is post-Merge and its public repo has code rather than a released Ethereum case table. It adds zero cases to the frozen cohort. Primary/external holdout counts and the separate-reviewer labeling gate are unchanged.

The additional [LiFi/Relay gist and Bitquery screen](mev-gist-bitquery-source-screen-2026-11-02.md) also adds zero cases: the gist lacks the CSVs it names and uses EigenPhi-derived flags, while the full-history Bitquery product is commercially priced and was not acquired.

## HOUSTON incident-index source audit - 2026-11-02

Pinned and parsed the public HOUSTON incident PDF: 115 attack hashes, 41 in the pre-Merge interval and 19 in the pre-London interval. The source lists one DeFi exploit transaction per incident, not sandwich front/victim/back roles; these hashes also fall in previously reviewed block windows. It adds no block-disjoint holdout, scope pass, or replay. See the [audit](houston-defi-incidents-source-audit-2026-11-02.md) and [manifest](../data/manifests/houston-defi-incidents-source-audit-20261102.json).

## Additional public-data endpoint and schema screen - 2026-11-02

Rechecked FairOnChain's advertised V2 CSV endpoints; both returned HTTP 404 despite the public/no-auth claim. A separate GitHub repository's sampled V2 pool files are balance snapshots every 100 blocks, not swap rows; its Box event archive documents Uniswap V3 only. SandWatch links public artifacts, but its documented Jan–May 2024 real-world sample is post-Merge and the benchmark period/hash export was not verified. These sources add zero candidate rows or cases. See [follow-up source audit](candidate-source-screen-followup-2026-11-02.md) and [manifest](../data/manifests/candidate-source-screen-followup-20261102.json).
