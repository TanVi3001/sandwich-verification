# Preregistered pre-London residual discovery scan ? seed 20261212

## Frozen design

Before requesting any new RPC result, the project freezes a sample of 10,000 individual blocks drawn uniformly without replacement from the 124,165 positions not covered by the recorded pre-London block-window union. The interval is `[10,000,835, 12,965,000)`, Ethereum mainnet, pre-London. Seed `20261212`, window width 1, scanner SHA-256, registry SHA-256, and coverage-union SHA-256 are recorded in the [machine-readable specification](../data/manifests/preregistered-prelondon-residual-discovery-20261212.json).

The scan does not use the exploratory pool-exclusion list and runs with `--no-scope`. It still uses the frozen token registry and the scanner's structural candidate rules. Nominations will be leakage-audited for block, signer, pool, and transaction component overlap before scope. A scope-passed case must complete and match original full-block replay before any remove-suspects branch is run.

## Inference boundary

This is a discovery continuation over previously unscanned block positions, not a random sample of all pre-London blocks: prior coverage combined historical scanner and registry versions, and this registry includes post-hoc source-review additions. All outputs remain exploratory and contribute zero confirmatory or powered holdout cases. A candidate nomination is not an attack label, ownership link, intent, loss, or profit finding. The two-reviewer annotation gate remains external and pending.

The run uses read-only public Ethereum RPC. Its raw checkpoint directory and manifests will be recorded after completion; if interrupted, resume from the recorded checkpoint and do not redraw the sample.
