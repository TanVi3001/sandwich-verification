# Preregistered pre-London residual discovery ? seed 20261214

Before requesting new RPC data for this batch, freeze a same-sized continuation sample: 10,000 distinct block positions uniformly drawn without replacement from the 104,165 positions remaining in the checksummed post-seed13 coverage union. The chain/range is Ethereum mainnet `[10,000,835, 12,965,000)`, pre-London. Seed `20261214`, sample size, exact coverage-union hash, scanner and registry hashes, and decision gates are recorded in the [machine-readable specification](../data/manifests/preregistered-prelondon-residual-discovery-20261214.json).

No exploratory pool-exclusion list is applied, and scope is deferred. Leakage review includes earlier seed-20261212 and seed-20261213 artifacts. Any component touched by a block, signer, pool, or transaction overlap is excluded before scope. Original replay must match before any remove-suspects branch.

This remains a conditional discovery continuation, not a full-chain random holdout, prevalence estimate, or confirmatory sample. All outputs remain exploratory and unlabeled by humans.
