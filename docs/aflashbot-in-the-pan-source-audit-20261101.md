# A Flash(bot) in the Pan candidate-source audit — 2026-11-01

## Decision

The ACM IMC 2022 artifact is reproducible enough to audit and is suitable only as an **external candidate nomination source**. It contributes **zero independent holdout cases** under the frozen block/pool/component exclusions. No nomination entered scope or replay. The source also uses sandwich heuristics from the earlier Frontrunner-Jones work, so its detections are not independent ground truth.

The paper describes analysis over Ethereum blocks 10,000,000–14,444,725 and says the collection code/data are public. Its repository's pinned `master` commit is [`c94ac4b70c5e2cc0683dee31062cb0468810898a`](https://github.com/a-flashbot-in-the-pan/a-flashbot-in-the-pan/tree/c94ac4b70c5e2cc0683dee31062cb0468810898a). At that commit, the download script links `sandwich_results.zip` on Google Drive. The paper says its sandwich detector applies heuristics from Torres et al. (2021), so the candidate labels are methodologically related to Frontrunner-Jones ([IMC paper](https://orbilu.uni.lu/bitstream/10993/52579/1/A_Flash%28Bot%29_In_The_Pan_IMC22.pdf), [pinned download script](https://github.com/a-flashbot-in-the-pan/a-flashbot-in-the-pan/blob/c94ac4b70c5e2cc0683dee31062cb0468810898a/data-collection/download_and_import_data.sh)). The repository metadata has no declared license; the archive remains local and ignored.

## Reproduction

The archive was downloaded from the pinned Google Drive file ID recorded in [`data/manifests/aflashbot-imc22-source-audit-20261101.json`](../data/manifests/aflashbot-imc22-source-audit-20261101.json). Its ZIP is 835,757,517 bytes with SHA-256 `6df936b9853b5c4e63de61910a03c5dae0311f43cfe3731f4af6666f69c9f5c0`; ZIP integrity passed. It contains one `sandwich_results.json` JSON Lines member of 4,219,800,083 uncompressed bytes. The file was streamed directly from the ZIP; upstream code was not run and no candidate rows were copied into tracked artifacts.

Reproduce the aggregate audit with `uv run python scripts/audit_aflashbot_dataset.py`. The script pins/checksums the archive and every leakage-control input, applies the frozen Router02 exact-input one-hop parser and token registry, and writes aggregate counts only.

## Screening results

The JSONL has 1,020,044 rows, including 864,274 tagged Uniswap V2 in blocks 10,103,460–14,444,667. Of the V2 rows, 709,075 victim transactions target canonical Router02; 440,162 decode to supported one-hop exact-input calls; 10,304 use the project's frozen token registry.

The prior scan-window union covers 9,897 of those registry nominations; 407 are outside the union. Five duplicate victim nominations leave 402 unique candidates. Of these, 207 touch a pilot pool and 97 touch a pilot signer (nonexclusive counts); 163 are disjoint from the 30-case pilot under block, pool, signer, and role-transaction checks. All 402 candidates nevertheless touch a pool in the prior exploratory exclusion list. The 402 rows form one connected component under the frozen block/signer/pool/transaction rule; after applying the pool exclusion, zero candidates and zero components remain. Eighty-one victim hashes also appear in the separately audited Frontrunner-Jones artifact.

No candidate passed the independence gate. Consequently the scope gate, original replay, and counterfactual were correctly not run. The external holdout denominator and all precision/power estimates remain unchanged.

## Interpretation and next step

This artifact is large and reproducible, but it cannot supply a confirmatory label set: its rows were detector-selected using heuristics related to another inspected source, its repository does not declare a data license, and its eligible identities overlap previously screened pools/components. Do not relax the frozen exclusions to increase the count. The next data step is to find candidates on new, source/runtime-reviewable pools in blocks outside the allocated scan frame, or preregister a redesigned block partition before another acquisition.

Two different human reviewers are still required to label the blind packets. Their annotations cannot be generated from either detector source or inferred from replay outcomes.
