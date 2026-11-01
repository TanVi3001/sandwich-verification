# Frontrunner-Jones candidate-source audit — 2026-11-01

## Decision

The pinned Frontrunner-Jones artifact is a useful **external nomination source**, but it adds **zero independent holdout cases** under this project's frozen leakage rules. Do not run scope or replay for nominations that touch previously excluded pools. This source does not supply ground-truth labels.

The paper reports a large historical study of Ethereum frontrunning, including insertion attacks. The authors' source repository is pinned to commit [`84e98dae4ab37fad7629433fe3ad41967152431f`](https://github.com/christoftorres/Frontrunner-Jones/tree/84e98dae4ab37fad7629433fe3ad41967152431f); the USENIX proceedings identify the paper as a USENIX Security 2021 publication and make it open access ([paper page](https://www.usenix.org/conference/usenixsecurity21/presentation/torres), [PDF](https://www.usenix.org/system/files/sec21-torres.pdf)). The repository has no declared license in the inspected metadata. Its large source artifacts therefore remain local and ignored; this audit records their hashes and aggregate counts without copying their rows into tracked files.

## Reproducible source audit

Run `uv run python scripts/audit_frontrunner_jones_source.py` after placing the pinned artifacts in `data/raw/frontrunner-jones-84e98dae/`. The script stores an aggregate-only manifest at [`data/manifests/frontrunner-jones-source-audit-20261101.json`](../data/manifests/frontrunner-jones-source-audit-20261101.json). It records hashes for the source files, token registry, pilot identities, scan-window union, and pool-exclusion list.

The JSON Lines file contains 196,691 findings, of which 180,185 are tagged Uniswap V2. Their observed block range (10,103,460–11,299,998) falls inside the project's pre-London interval. Of these rows, 174,118 name canonical Router02 as the victim transaction target; 154,706 use one of the three supported exact-input selectors; and 128,224 decode to a two-token, one-hop path. Applying the project's frozen token registry reduces these to 1,838 nominations (1,735 unique victim hashes).

The project already has a recorded pre-London scan-window union and prior-pool exclusion list. Of the registry-eligible nominations, 1,754 rows fall inside previously sampled block windows. The remaining 84 rows reduce to 81 unique victim transactions after removing three duplicate nominations. The pilot identity audit mapped all 30 pilot cases. Twenty-two of the 81 nominations touch a pilot pool; 59 do not touch the pilot by block, pool, signer, or transaction hash. However, **all 81** use one of the 30 previously excluded pool identities. The 81 nominations also form a single connected component when joined by block, pool, signer, or transaction identity. Therefore none survives the full independence gate.

No Frontrunner-Jones row entered the scope gate, original replay, or counterfactual. This is the correct outcome for this source audit: those steps are reserved for cases that survive component and overlap exclusions. A public RPC capability probe returned a WETH account proof at one historical candidate parent block, which suggests proof acquisition may be possible if a future independent candidate survives; it does not constitute a case-level scope result or verify this source's transactions.

## Interpretation and next step

The dataset is detector-selected and inherits the upstream method's candidate construction. Its role names are hypotheses. This audit does not confirm transaction receipts for every upstream record, common ownership, intent, victim loss, attacker profit, precision, recall, or prevalence. It cannot be used to fill the primary random-block arm. It also does not meet the external-arm quota because the independent-component count is zero.

Continue the external-source search only with a source whose candidate identities survive the current block/signer/pool/transaction component exclusions. If none does, keep the external quota unmet and prioritize a new preregistered random-block acquisition. Human annotation remains open: two different reviewers must independently complete the blinded packets; no reviewer or label is inferred here.
