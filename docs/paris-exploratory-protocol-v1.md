# Paris-era exploratory acquisition protocol v1

**Frozen before the next ArbiNet sample:** 2026-11-02
**Protocol class:** exploratory feasibility only; not preregistered confirmatory evaluation
**Version:** `paris-exploratory-v1`

## Cohort boundary

- Chain: Ethereum mainnet.
- Fork: Paris only, from block 15,537,394 through 17,034,869 inclusive. Shanghai begins at 17,034,870 and is excluded.
- This cohort is separate from the existing pre-Merge PoW study. Counts, metrics, and labels must never be pooled across the fork boundary.
- Candidate scope: canonical Uniswap V2 factory/pair; direct one-hop exact-input call to canonical Router02; token source and parent-root runtime evidence for ordinary transfer behavior; full block and receipts available.
- A detector's role labels nominate transactions only. They are not human ground truth, actor attribution, intent, or harm labels.

## Acquisition and leakage

1. Select positive transaction hashes by ascending `SHA256(seed || lowercase_tx_hash)` from the pinned ArbiNet artifact. Exclude every hash in the two previously selected sample manifests. Record the seed, source commit, source file SHA-256, both exclusion-manifest checksums, and all lookup failures.
2. Resolve each hash to its canonical block and index; fetch the full block and verify every transaction index. Emit positional leads only when a source-positive transaction brackets a Router02 exact-input transaction in the same block. This is a nomination prefilter, not the scope gate.
3. Reconcile candidate transactions and receipts against canonical block hash, transaction hash, index, sender, and status. Require same-pair canonical V2 `Swap` evidence for the candidate sequence before scope review.
4. Before selecting a case, exclude any block, signer identity, transaction, pool, or connected component already present in prior project cases or earlier Paris samples. Identity overlap is a leakage rule only; it does not prove common ownership.
5. Group all candidates connected through shared block, signer, pool, or transaction and preserve component boundaries. No row-level random split may divide a component.

## Execution gates

1. Run the existing canonical-scope checks, augmented with Paris activation and EIP-3675 post-Merge header-field checks. Keep the Shanghai boundary fail-closed. Parent-root code and reserve proofs must verify against the exact parent state root.
2. Collect the complete block and original receipts. Require original EVM replay to match all per-case required observations before any intervention. Record matched, mismatched, and unchecked fields separately.
3. Only after that match, remove exactly the registered suspect transaction hashes, preserve all remaining signed transaction bytes and relative order, and replay. Do not repair nonce, funding, calldata, or order. Distinguish victim-prefix comparability from full-block validity.
4. Run `pool-event-v1` only when original replay matched, the removal branch has a comparable successful victim output, and the exact-parent reserve/code proof passed. Retain every input checksum and report disagreement without treating either model as automatically correct.

## Interpretation and exclusions

- Every result in this cohort is exploratory; the existing 385-primary, 291-external, and 169-comparator targets do not transfer to this cohort.
- Do not compute confirmatory precision, prevalence, population nonce-dependency, or generality from ArbiNet nominations.
- Two distinct blind human reviewers remain required for any ground-truth claim. No reviewer may be inferred, and no machine or upstream detector label substitutes for one.
- Because the source and the initial Paris samples have already been inspected, this protocol does not retroactively make those observations confirmatory. The next sample also remains same-source exploratory evidence.
- No Paris case may be admitted to replay until the backend accepts only the Paris header semantics and an EIP-1186 proof is verified at the exact parent root.

The initial feasibility audit and its limitations are in [the Paris cohort audit](post-merge-paris-feasibility-2026-11-02.md). The next deterministic ArbiNet sample and every gate outcome will be linked from the project status and progress log.
