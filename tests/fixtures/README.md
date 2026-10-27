# Fixture provenance

Pool-model fixtures are in `synthetic/`. They are explicitly marked
`SYNTHETIC_POOL_MODEL` and never stand in for Ethereum receipts or mainnet state.

Expected pool observations were constructed with an independent rational
arithmetic oracle in `scripts/build_fixtures.py`, not copied from the replay
engine. Tests also include small hand-calculated outputs and pool invariants.
The oracle and implementation still share the simplified model assumptions;
agreement does not validate EVM execution or real-world attack labels.

The real transaction seed is `data/manifests/R0.seed.json`. It is not executable
by the pool backend and is not labelled ground truth. Historical fixtures need
provenance, pinned metadata, raw checksums and original-replay validation before
they can be included as supported real cases.

Do not regenerate expected observations just to accept a mismatch. The maintainer
generator uses exclusive writes and refuses to overwrite existing JSON files.

Actual EVM bytecode fixtures are in `evm/`, explicitly SYNTHETIC_EVM. They contain
signed transactions and proof-backed state, with hand-derived gas/log/account
observations. They are not real mainnet history or final sandwich labels.
