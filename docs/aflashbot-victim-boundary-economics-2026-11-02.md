# A Flashbot feasibility cases: victim-boundary balance reconciliation — 2026-11-02

## Result

Replayed the saved, checksum-verified original and remove-suspects branches for both A Flashbot feasibility cases through the victim. The replay added no RPC calls. Both original and counterfactual victim-boundary observations are complete; token input/output, output logs, native value and gas, and `amountOutMin` reconcile on both branches for both cases.

| Case | Original output | Remove-suspects output | Difference | Victim gas, original → branch | Independence |
|---|---:|---:|---:|---:|---|
| API3, block 11,548,270 | 4,534.340148166844515829 API3 | 4,534.289089947645731857 API3 | −0.051058219198783972 API3 (−0.001126034164%) | 0.011124036 → 0.011124036 ETH | Bounded local identity check passed; not a random holdout |
| StarLink, block 12,739,371 | 50,219,473,287.970676273460878419 StarLink | 52,705,034,033.914402153133343389 StarLink | +2,485,560,745.943725879672464970 StarLink (+4.949396286359%) | 0.009167004 → 0.010198188 ETH | Fails: front signer overlaps `RPC14098872_fdf474cb` |

Both branches remain above the victim's `amountOutMin`. API3's output margin is 0.070344000934745893 API3 in the original and 0.019285781735961921 API3 after removal. StarLink's margins are 24,202,779.480769460952932335 and 2,509,763,525.424495340625397305 StarLink, respectively.

## Interpretation

These observations strengthen the exact replay accounting: state-derived recipient token-balance changes equal the matching replayed transfer logs, input debits equal signed input, and native balance changes equal transaction value plus victim gas. The API3 removal branch yields slightly less API3; the StarLink branch yields more StarLink but incurs 0.001031184 ETH additional victim gas. Without a justified common-numeraire valuation, these token and gas deltas cannot be combined into a net economic impact.

The balance reads use the same proof-backed EVM state as the replay, not an independent second client. The selected detector roles do not establish ownership, intent, attacker net profit, realized victim loss, or a sandwich label. Both cases remain post-hoc feasibility and contribute zero to the 385-primary, 291-external, or 169-effective-comparator targets. StarLink fails the independence gate; API3's local identity pass is bounded and does not establish a probability-sampled independent case.

## Reproduction artifacts

- Combined checksummed summary: [`aflashbot-victim-boundary-economics-20261102.json`](../data/manifests/aflashbot-victim-boundary-economics-20261102.json)
- API3 case snapshot: [`aflashbot-api3-economics-case-snapshot-20261102.jsonl`](../data/manifests/aflashbot-api3-economics-case-snapshot-20261102.jsonl), result: [`pilot-victim-economics-cases-20261102T000754822354Z.jsonl`](../data/manifests/pilot-victim-economics-cases-20261102T000754822354Z.jsonl), aggregate: [`pilot-victim-economics-aggregate-20261102T000754822354Z.json`](../data/manifests/pilot-victim-economics-aggregate-20261102T000754822354Z.json)
- StarLink case snapshot: [`aflashbot-starlink-economics-case-snapshot-20261102.jsonl`](../data/manifests/aflashbot-starlink-economics-case-snapshot-20261102.jsonl), result: [`pilot-victim-economics-cases-20261102T000822272507Z.jsonl`](../data/manifests/pilot-victim-economics-cases-20261102T000822272507Z.jsonl), aggregate: [`pilot-victim-economics-aggregate-20261102T000822272507Z.json`](../data/manifests/pilot-victim-economics-aggregate-20261102T000822272507Z.json)
- The raw proof/replay cache stays in ignored `data/raw/`; raw source data is not committed.
