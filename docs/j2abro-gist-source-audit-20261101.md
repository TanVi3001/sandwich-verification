# j2abro Uniswap V2 Gist source audit - 2026-11-01

## Source and reproducibility

The public [Gist](https://gist.github.com/j2abro/5e2570952b051e4058ff4d23f248a7bb) contains one three-row example labeled as attacker front-run, victim, and attacker back-run. The file is pinned to revision `50983e7fc34e40a0e7d0f3115319e30df469a7d9` and its UTF-8 content SHA-256 is `dcb401997cc46aa3168b49cca31e943871c7347e8131000f80553e65d74860e4`. The Gist is an illustrative tuple, not an independent candidate pool or adjudicated label set.

## Canonical identity and scope gate

Read-only transaction and receipt lookups at `https://cloudflare-eth.com` returned the following canonical metadata:

| Hypothesized role | Source block / RPC block | Index | Receipt | Key observation |
|---|---:|---:|---|---|
| Front | 11,908,528 / 11,908,528 | 2 | success; 4 logs | Sender `0xdd0724?6dee7`; destination is not Router02 |
| Victim | 11,908,528 / 11,908,528 | 62 | success; 5 logs | Router02 destination; selector `0x7ff36ab5` (`swapExactETHForTokens`) |
| Back | 11,908,530 / 11,908,530 | 56 | success; 4 logs | Same sender as the hypothesized front transaction |

The Gist itself places the back-run two blocks after the front-run and victim. That fails the study's frozen same-block bracket requirement. The candidate is **rejected as cross-block/out of scope**; original replay and counterfactual were not run. No role, ownership, intent, or harm is inferred beyond recording the source's hypotheses. The public RPC returned transaction and receipt metadata but `null` for full block-body lookups at these heights, so no full block bundle was acquired.

The complete machine record is [here](../data/manifests/j2abro-gist-source-audit-20261101.json). This lead adds zero scope-passed candidates, holdout rows, replays, comparators, or human labels.
