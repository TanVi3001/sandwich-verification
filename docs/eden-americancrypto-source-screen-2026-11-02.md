# Eden and AmericanCrypto candidate-source screen — 2026-11-02

## Scope

This bounded check followed two public leads for Ethereum sandwich transaction records. The target remains the frozen pre-Merge cohort (canonical Uniswap V2, direct one-hop exact-input Router02 victim, and source/runtime-reviewed ordinary-transfer tokens). A source's own sandwich label is a nomination only; it is not human ground truth.

## Eden Network 2021 review and linked gist

Eden's 2021 review says its aggregate data came from a query of the public BigQuery Ethereum dataset and describes a restrictive detector predicate: three transactions, same attacker sender/recipient on the outer transactions, a different victim sender, a shared pool, a WETH-side swap, and reported attacker profitability. The public article links a dashboard, but following that link redirected to Google account login during this review. It does not expose a pinned full row export or query snapshot in the reviewed page.

The linked GitHub gist is fetchable without authentication. GitHub's gist API reports one file, `UniswapV2_sandwich.csv`, 549 bytes, no SPDX license identifier, and a last update of 2022-04-08. Its raw content has one header and exactly three transaction rows: front-run at block 11,908,528/index 2; victim at block 11,908,528/index 62; and back-run at block 11,908,530/index 56. The raw bytes returned HTTP 200 and had SHA-256 `dcb401997cc46aa3168b49cca31e943871c7347e8131000f80553e65d74860e4`.

This is a single illustrative triad, not the full 2021 candidate pool. The project's audited pre-London window union covers the entire interval `[10,000,835, 12,965,000)` and explicitly contains block 11,908,528; therefore the source example fails the frozen block-disjointness rule. Its back-run is also two blocks after the front/victim block, so it does not instantiate the current same-block structural candidate rule. No transaction was imported, scope-gated, replayed, or treated as a holdout. No attempt was made to infer actor ownership or intent from the source's role labels.

**Disposition:** `EXCLUDED_SINGLE_EXAMPLE_AND_PRIOR_BLOCK_OVERLAP`.

## AmericanCrypto MEV API and public demo

The public documentation describes a JSON API for Ethereum MEV events, including sandwich legs and transaction hashes. It states that direct API calls require an API key and an active paid plan. The unauthenticated `/api/v1/meta` preflight returned HTTP 401; the public OpenAPI schema was available. A publicly indexed event page shows block 26,303,754, which is post-Merge and outside this backend's supported study cohort.

Without credentials, the historical event range and a reproducible bulk export could not be checked. No account was created, no paid access was used, and no data was acquired. Provider classifications are not independent human labels.

**Disposition:** `EXCLUDED_ACCESS_RESTRICTED_AND_COHORT_UNVERIFIED`.

## Outcome

| Measure | Added |
|---|---:|
| Reproducible independent candidate-pool rows | 0 |
| Independent block-disjoint cases | 0 |
| Scope passes / matched original replays / counterfactuals | 0 / 0 / 0 |
| Holdout cases / independent human labels | 0 / 0 |

The machine-readable source observations and checksums are recorded in [the audit manifest](../data/manifests/eden-americancrypto-source-screen-20261102.json). The pre-London coverage claim was checked against the [saved window-union artifact](../data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz), whose SHA-256 is recorded in that manifest. This is a bounded lead audit, not evidence that no other source exists.
