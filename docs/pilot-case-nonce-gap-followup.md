# Follow-up: protocol-invalid branch victim prefix

Status: `DONE` for a prefix-level victim-output check. The full `remove-suspects-v1` branch remains protocol-invalid, so the complete-branch count stays **29/30**, including **9/10** in `disagreement_revert_ambiguous`.

Case `RIS_cbc566ae5cb2_f9382bce` is block 11,603,106. Its original 238-transaction replay matched. The counterfactual removes the suspected transactions at original indices 11 and 100. The branch executed 105 retained transactions through original index 106, including the victim at index 99, which succeeded. At index 107, a retained transaction from the sender of the removed index-11 transaction has signed nonce 12160 while the parent nonce is 12159. Since the transaction consuming nonce 12159 was removed, the retained sequence cannot continue as a valid Ethereum block. Rewriting its nonce, injecting a replacement, reordering transactions, or dropping additional transactions would change the intervention and is not done.

Because the nonce failure occurs after the victim, the already executed prefix provides a separate victim-only observation. The strict scoped log decoder found:

- Original victim output: `46774175169520579356824` raw token units.
- Output in the replayed removal prefix: `46758249672644371896103` raw token units.
- Prefix-only delta: `-15925496876207460721` raw units (`-0.034047627389450964%`).

Both outputs come from the victim's scoped pair `Swap` and matching pair-to-calldata-recipient `Transfer` logs. The original amount matches scope receipt evidence. This is a **prefix-only** victim result; the full removal branch is not protocol-valid or complete. It is therefore not added to the 29 complete-branch aggregate or counted as a valid full-block counterfactual. Balances were not independently checked, and this output delta is not a loss or attack finding.

The calculation reused saved original/counterfactual reports and the already collected witness; it made no new RPC calls and changed no transaction. The machine-readable record pins input hashes in [the sidecar](../data/manifests/RIS_cbc566ae5cb2_f9382bce-partial-victim-prefix-20261028.json) (SHA-256 `ed9ad7aa417ca223597b0a5e9effdf8b2dc737ee19c5bed978d79a1b7572fb23`). Source reports: [matched original](../artifacts/runs/20261028T113023376233Z_evm_original_28d34078/report.json) and [protocol-invalid branch](../artifacts/runs/20261028T113412543966Z_evm_remove_suspects_7f1ed92a/report.json). See also the [case scope evidence](../data/manifests/RIS_cbc566ae5cb2_f9382bce.scope.json).



## Victim-output horizon coverage

The research protocol specifies the victim-output horizon as transactions from the parent state through the victim (`docs/intervention-spec.md`, ?Tr?ng th?i v? horizon?). The nonce gap at index 107 is after this case's successful victim at index 99. Therefore its output can be compared on the executed, valid prefix through the victim while the full-block branch remains invalid.

| Stratum | Full removal branch valid | Scoped victim output comparable through victim |
|---|---:|---:|
| adjacent | 10/10 | 10/10 |
| background_same_pool_swap | 10/10 | 10/10 |
| disagreement_revert_ambiguous | 9/10 | 10/10 |
| Total | 29/30 | 30/30 |

The 30/30 figure describes victim-output observations under the specified horizon; it does not change the full-block validity count. The supplemental [case CSV](../data/manifests/pilot-victim-output-prefix-summary-20261028.csv) and [aggregate](../data/manifests/pilot-victim-output-prefix-aggregate-20261028.json) preserve that distinction and pin their input hashes.
