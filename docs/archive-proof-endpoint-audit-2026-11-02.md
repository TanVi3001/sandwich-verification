# Historical EIP-1186 endpoint preflight — 2026-11-02

## Method

To test whether an openly accessible RPC could remove the parent-proof blocker, the project retried a proof already anchored by a matched pilot case. The probe used case `RPC12584666_bbe41768`, block 12,584,666, parent block 12,584,665, and its pinned parent state root. It requested the pair account proof and reserve storage slot 8, then passed any returned response to the project's `Witness.proof` verifier, which checks the Merkle-Patricia account and storage proofs against that exact root and checks the expected pair runtime hash. No transaction was sent and no credential was used.

## Results

Ethereum PublicNode, dRPC, and Cloudflare each confirmed chain ID 1, but none returned a proof that passed the pinned-root verifier. The EIP-1898 parent-hash request received provider errors (`-32602`, `-32000`, and `-32602`, respectively). A retry using the explicit parent block number also failed (`transport/JSON error`, `transport/JSON error`, and `-32046`). The advertised no-key `rpcfree.com/ethereum-rpc` endpoint failed before returning `eth_chainId`; its own page stated that the RPC service was paused at the time checked. No proof artifact was produced.

This was a bounded provider preflight, not an exhaustive endpoint survey. A method error does not imply the underlying chain data is absent; it means these unauthenticated endpoints did not supply a verifiable historical proof in the tested request forms.

## Operational implication

The official Geth archive documentation distinguishes historical flat-state access from historical trie proofs: proof support requires retaining historical trie nodes with `history.trienode`, and the documentation estimates substantially higher disk use when trie history is retained. A future replay can proceed only after a specific endpoint or local node demonstrates an EIP-1186 proof that verifies against the exact parent root. The reproducible probe record is in the [machine manifest](../data/manifests/archive-proof-endpoint-audit-20261102.json).

## Primary sources

- [Geth archive mode documentation](https://geth.ethereum.org/docs/fundamentals/archive) describes the historical trie-node retention needed for old `eth_getProof` requests.
- [Ethereum community historical-data registry](https://eth-clients.github.io/history-endpoints/) lists execution-history archives; block/receipt history alone does not establish that an endpoint can provide historical state proofs.
- [PublicNode RPC page](https://ethereum.publicnode.com/) distinguishes its public endpoint from archive access.
