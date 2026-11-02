# MIP 2025 sandwich dataset source audit — 2026-11-02

## Source and dataset claims

Cherkas and Batiuk's 2025 article, *Methodology for Comparative Analysis of Maximal Extractable Value (MEV) in Decentralized Exchange Protocols*, reports an Ethereum dataset collected from May 13 through May 19, 2024. The paper reports 50,041 blocks, 1,707,482 swap-method calls, 46,762,510 classified transaction traces, 66,125 sandwich detections, and 35 DEXs. It describes a collection pipeline that fetches blocks, traces, and receipts by RPC, classifies calls with ABIs, and applies pattern matching. The detections come from a modified MEV Inspect Py framework, so they are detector nominations rather than independent human labels.

The article says its modified framework is publicly available at `https://github.com/ncherkas/mev-inspect-py` and describes CSV/PDF/HTML as export formats for analysis results. It does not link a row-level sandwich export, candidate manifest, or immutable dataset release. On 2026-11-02, the cited GitHub page returned 404; the GitHub API returned 404, and `git ls-remote` reported “Repository not found.” No code commit or data artifact could be pinned. These checks are bounded to the cited repository and paper; a private or relocated copy may exist.

## Admission decision

**NOT ELIGIBLE for the current pre-Merge holdout.** The published observation window is in 2024, after Ethereum's Merge, and is outside this project’s frozen pre-London replay cohort. Separately, the cited code/data trail does not expose a reproducible transaction-level export, and the sandwich classifications are method-derived. Even if a row export is later recovered, it must first pass the project’s block, signer, pool, transaction, and component leakage checks; its detector roles cannot be used as adjudicated ground truth.

This audit added zero transaction hashes, candidates, scope results, original replays, counterfactuals, comparator rows, holdout cases, or reviewer labels. No access request or contact was made.

## Primary sources and reproducibility

- Cherkas and Batiuk, [2025 article](https://doi.org/10.23939/ujit2025.01.108) and [publisher PDF](https://science.lpnu.ua/sites/default/files/journal-paper/2025/jun/39610/12108-116_0.pdf).
- The article's [cited modified MIP repository](https://github.com/ncherkas/mev-inspect-py) was checked by browser, GitHub REST, and `git ls-remote`; all returned not found on the audit date.
- The [Ethereum fork timeline](https://ethereum.org/ethereum-forks) places the Merge in September 2022, confirming that the 2024 dataset is post-Merge.
- Machine evidence: [source audit manifest](../data/manifests/mip-2025-source-audit-20261102.json).
