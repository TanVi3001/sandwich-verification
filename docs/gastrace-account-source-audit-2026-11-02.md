# GasTrace artifact audit — 2026-11-02

## Source and version pin

The GasTrace paper describes an account-classification task with 464 positive and 1,370 negative account examples and links its experimental data to Figshare. The linked Figshare item is versioned; this audit pins **version 1**, DOI `10.6084/m9.figshare.25142996.v1`, file ID `44403113`, `GFCC.zip`, under CC BY 4.0. The public archive is 4,883,466 bytes, SHA-256 `4fb56bc36679079b8e6e810b180260693eb99a498a2182c13ce5ee0c771f0b2a`, and MD5 `d4a0815479f0997aa062c8055e71b5df`.

The unversioned Figshare record has since changed: its current version 4 has a different title and archive, while version 1 still contains the GasTrace file. Version 2 retains the same bytes with Apache 2.0 metadata; versions 3 and 4 also change the record metadata. We pin v1 and its checksum to make the source precise. This metadata history does not alter the archive contents audited here.

## Artifact findings

The ZIP contains ten files: two JSON address lists, an SQLite feature table, three Python classification/feature scripts, and three PDFs. The SQLite database has one `Address` table with 1,834 rows. Its labels match 464 addresses in `Attacker_addresses.json` (`Flag=1`) and 1,370 in `Normal_addresses.json` (`Flag=0`), with no duplicates or overlap.

The table contains address-level aggregate features such as gas-price statistics, transaction counts, failure ratio, and predicted class probabilities. It contains **no transaction hashes and no block-number column**. The paper likewise describes the examples as account addresses and reports account-classification metrics; it does not specify human adjudication of the positive list or a transaction-level sampling frame. The archive's feature extraction code queries an address history from block 0 to an open-ended upper bound, but the raw query results are not included in the artifact. The supplied scripts were read as data provenance only and were not executed.

## Bounded on-chain follow-up

To test whether the account list can nominate on-chain leads, a deterministic SHA-256 seeded sample of 50 positive accounts with at most 100 recorded transactions was fetched from Blockscout v2 in two disjoint batches. Histories completed for 50/50 accounts; 45/50 returned transaction counts equal to the dataset aggregate. Because five counts differ and the paper does not define the exact counting semantics, this remains an exploratory source check. The sampled histories contained 20 canonical Router02 exact-input transactions across 20 unique blocks. Full block bodies were fetched from Ethereum public RPC and transaction indices checked. A positional scan found seven combinations with a positive-list sender before and after a Router02 exact-input transaction; all seven are in the same block (11,909,326), so they represent one block cluster, not seven independent cases.

These are **position-only leads**. The account-level positive label does not identify an attack transaction or establish victim/attacker roles. Pair identity, receipts, one-hop route, token behavior, parent-state evidence, leakage, and scope have not been verified. No scope gate or replay was run. The scan manifest and both history manifests are included for reproducibility; the account history archive itself remains in ignored `data/raw` storage.

The next receipt gate examined all nine unique role transactions in those seven combinations against canonical Ethereum RPC. All transaction/receipt identities, block hashes, and ordering matched the full-block observation. Six combinations had status-1 receipts; one victim transaction reverted. Only one victim decoded as a one-hop route through two tokens in the project's current discovery registry. Its canonical parent-state factory pair did not emit a `Swap` log in either positive-account outer transaction. **Zero of seven combinations therefore passed the receipt-plus-same-pair prefilter.** The other victim transactions did not decode under the supported one-hop/registered-token rule. No lead reached leakage review, the full scope gate, original replay, or counterfactual. This rejects these seven combinations as current project cases, without asserting that the accounts are not attackers elsewhere.

## Decision

This artifact is useful for reproducing an account-classification experiment, not for building the registered case-level sandwich holdout. The positive labels do not identify which transactions should be grouped into a case, the block range and sampling procedure are not recoverable from the released archive, and human-label provenance is not documented. **No candidate cases, scope results, replays, counterfactuals, or holdout labels are added.** Do not treat the reported account-classification precision as transaction-level sandwich precision.

The archive remains in ignored `data/raw` storage. A checksum/schema audit can be reproduced with:

```powershell
uv run python scripts/audit_gastrace_account_dataset.py data/raw/gastrace-figshare-v1-GFCC.zip --out data/manifests/gastrace-figshare-v1-audit-20261102.json
```

The bounded follow-up can be reproduced with the two saved history manifests and a public Ethereum RPC endpoint:

```powershell
uv run python scripts/screen_gastrace_positive_blocks.py data/raw/gastrace-figshare-v1-GFCC.zip data/manifests/gastrace-positive-address-history-probe-20261102.json data/manifests/gastrace-positive-address-history-probe2-20261102.json --rpc-url https://eth-mainnet.public.blastapi.io --out data/manifests/gastrace-positive-block-screen-20261102.json
uv run python scripts/audit_gastrace_position_lead_receipts.py data/manifests/gastrace-positive-block-screen-20261102.json --rpc-url https://eth-mainnet.public.blastapi.io --out data/manifests/gastrace-position-lead-receipt-audit-20261102.json
```

## Evidence

- [GasTrace paper](https://arxiv.org/abs/2405.19971)
- [Pinned Figshare version 1](https://figshare.com/articles/online_resource/Gas_Features_and_Cascade_Classification_A_New_Approach_for_Detecting_Sandwich_Attack_Malicious/25142996/1)
- [Versioned Figshare API record](https://api.figshare.com/v2/articles/25142996/versions/1)
- [Audit manifest](../data/manifests/gastrace-figshare-v1-audit-20261102.json)
- [History probe 1](../data/manifests/gastrace-positive-address-history-probe-20261102.json), [history probe 2](../data/manifests/gastrace-positive-address-history-probe2-20261102.json), and [full-block screen](../data/manifests/gastrace-positive-block-screen-20261102.json)
- [Receipt and same-pair prefilter audit](../data/manifests/gastrace-position-lead-receipt-audit-20261102.json) and [audit script](../scripts/audit_gastrace_position_lead_receipts.py)
- [Audit script](../scripts/audit_gastrace_account_dataset.py)
