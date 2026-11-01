# Project status — 2026-10-30

## Decision

The machine feasibility workflow is implemented. The recorded post-London pre-Merge block complement has been screened, and a separate 20,000-block pre-London exploratory sample found no structural candidates. The research project is **not complete as a confirmatory sandwich study**: the independent holdout, two-person human adjudication, population estimates, and evidence needed for a sandwich/economic-harm conclusion are still missing. Phase 3 remains **NO-GO for a novelty claim** and Phase 4 remains **NO-GO**.

The repository can support an artifact-centered feasibility paper now. It cannot support detector precision/recall, a population nonce-dependency estimate, a confirmed research gap, or claims of sandwich intent, common ownership, attacker profit, or realized victim loss.

## Work completed and current gates

| Pipeline stage | Status | Evidence and boundary |
|---|---|---|
| Software and reproducible artifacts | Implemented | Python package, pre-Merge EVM replay, scope checks, manifests, checksums, and synthetic fixtures are present. Synthetic execution remains separate from historical Ethereum evidence. |
| Bounded related-work reproduction | DONE within documented scope | The curated 30-case pilot's original replays matched 30/30; selected published-method outputs were reproduced under their own definitions. Those methods use different interventions, so no same-condition baseline failure is established. See [Phase 2/3 decision](research-gap-decision-2026-10.md). |
| Candidate discovery | Exploratory coverage complete for the recorded frame | The audited union covers 2,572,394 block positions in `[12,965,000, 15,537,394)`. Seed126 screened the last 14,319 previously uncovered positions with the current reviewed registry and found 49 Swap logs and zero candidates. Historical scans used different registry/scanner snapshots, so the union is coverage accounting, not a frozen-registry census. See [residual scan report](seed-20261126-residual-frame-closure.md). |
| Scope and original replay | DONE for the documented pilot; feasibility-only additions exist | The 30-case pilot matched all originals. Seed101 added three scope-passed cases whose originals matched 244/244, 302/302, and 66/66 transactions. These post-hoc cases do not enter confirmatory denominators. See [seed101 report](seed-20261101-screening-and-feasibility-report.md) and [completion manifest](../data/manifests/rpc-seed101-completion-20261030.json). |
| Remove-suspects counterfactual | Feasibility only | In the pilot, 29/30 branches were valid through the full block; one became nonce-invalid after a successful victim. In seed101, one branch was full-block valid, one reached a successful victim before a later nonce gap, and one hit a nonce gap before the victim. Invalid full-block branches are not silently repaired. |
| Victim-boundary accounting | DONE for the pilot; case-specific feasibility evidence beyond it | Pilot balances, gas, scoped outputs, and `amountOutMin` reconciled for all 30. The observations are from the same proof-backed replay state, not an independent second EVM client. Cross-asset common-numeraire economics and complete attacker asset flow are not established. |
| Pool-event comparison | 10 proof-backed exploratory paired cases; 0 confirmatory effective cases | Nine outputs match exactly; one differs by 46.4579 bps and disagrees on effect direction. None exceeds the 100 bps materiality threshold or disagrees on `amountOutMin`. The cases are post-hoc and span full-block and victim-prefix horizons. See the [refreshed aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261030.json). |
| Research gap / Phase 3 | NO-GO for novelty | The bounded major-venue and adjacent-work review did not establish a consequential limitation under an aligned intervention and outcome. General novelty for remove-and-replay is unsupported. |
| Pre-London candidate acquisition | DONE for exploratory sample | A seeded 20,000-block sample found 327 reviewed-registry Swap logs and zero structural candidates; its raw/checksum/overlap audit passed. No scope or replay case was available. This does not change holdout estimates. |
| Confirmatory holdout and labels | BLOCKED / NOT COMPLETE | Targets remain 385 primary, 291 external, and 169 effective comparator cases. No independent reviewer annotations have been returned. The protocol requires two different reviewers; machine-generated labels cannot substitute. |
| Final sandwich and economic conclusion | NOT ESTABLISHED | No validated actor/entity linkage, complete asset flow, common-numeraire net profit, independently verified victim harm, or composite sandwich label exists. |

## Additional feasibility evidence

The seed101 frame selected one case from each of three connected components after overlap removal. All three passed the scope gate and original replay. Their removal results are distinct: `RPC12993417_0be89a58` has a successful victim prefix followed by a nonce gap; `RPC12996087_215240f9` has a valid full-block branch; `RPC13124205_09fe49b9` has a nonce gap before the victim and no paired victim effect. The first two have proof-backed pool-event comparisons; both are exact matches, and both remain exploratory.

An independent checksum pass also found that the earlier eight-case pool-event aggregate had a stale recorded checksum for `RPC13588008_c59a833e` and omitted the two proof-backed seed101 comparisons. The previous aggregate's recorded numeric summary matches the current case artifact, but the cause of the stale byte checksum is unknown. The historical aggregate is preserved; the refreshed ten-case aggregate records the current checksums, the two added cases, and the correction transparently.

## What can and cannot finish autonomously

The recorded post-London residual block frame is closed for coverage accounting. The new pre-London sample also yielded no case, and repeating the same narrow scan over the same reviewed registry will not resolve the open research gates. The current machine artifacts cannot supply independent human judgments. Do not fill the blank forms or present generated labels as reviewers' results.

The next research-critical action is to recruit two independent reviewers, distribute the existing blind packets separately, and collect their locked annotations. The holdout must then be expanded under its frozen sampling and deduplication rules until the powered targets are met. If reviewers cannot be recruited, the honest endpoint is a feasibility/software paper with all confirmatory claims removed.

## Key artifacts

- [Seed126 residual scan and coverage audit](seed-20261126-residual-frame-closure.md)
- [Pre-London exploratory acquisition and audit](pre-london-extension-2026-10.md)
- [Pre-London raw reproduction bundle](../data/manifests/rpc-candidate-prelondon-seed20261030-bundle.tar.gz)
- [Seed101 replay and feasibility report](seed-20261101-screening-and-feasibility-report.md)
- [Refreshed proof-backed pool-event aggregate](../data/manifests/pool-event-v1-feasibility-aggregate-refresh-20261030.json)
- [Working feasibility manuscript](paper-draft-feasibility.md)
- [Frozen labeling protocol](labeling-protocol-2026-10.md)
- [Phase 2/3 research-gap decision](research-gap-decision-2026-10.md)
