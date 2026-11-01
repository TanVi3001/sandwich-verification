# Historical EIP-1186 endpoint preflight — 2026-11-02

## Method

To test whether an openly accessible RPC could remove the parent-proof blocker, the project retried a proof already anchored by a matched pilot case. The probe used case `RPC12584666_bbe41768`, block 12,584,666, parent block 12,584,665, and its pinned parent state root. It requested the pair account proof and reserve storage slot 8, then passed any returned response to the project's `Witness.proof` verifier, which checks the Merkle-Patricia account and storage proofs against that exact root and checks the expected pair runtime hash. No transaction was sent and no credential was used.

## Initial results (superseded by bounded successful probes below)

Ethereum PublicNode, dRPC, and Cloudflare each confirmed chain ID 1, but none returned a proof that passed the pinned-root verifier. The EIP-1898 parent-hash request received provider errors (`-32602`, `-32000`, and `-32602`, respectively). A retry using the explicit parent block number also failed (`transport/JSON error`, `transport/JSON error`, and `-32046`). The advertised no-key `rpcfree.com/ethereum-rpc` endpoint failed before returning `eth_chainId`; its own page stated that the RPC service was paused at the time checked. No proof artifact was produced.

This initial provider set was a bounded preflight, not an exhaustive endpoint survey. A method error does not imply the underlying chain data is absent; it means those unauthenticated endpoints did not supply a verifiable historical proof in the tested request forms.

## Follow-up: successful public Alchemy proofs

On 2026-11-02, the no-key endpoint `https://eth-mainnet.g.alchemy.com/public` returned EIP-1186 proof responses that passed the repository's `Witness.proof` verification against two independently pinned historical parent roots:

| Context | Parent block | Account | Slot | Result |
|---|---:|---|---:|---|
| Pre-Merge pilot case `RPC12584666_bbe41768` | 12,584,665 | `0x231b7589426ffe1b75405526fc32ac09d44364c4` | 8 | Account and storage proof verified; 11,293 code bytes matched the proven runtime hash. |
| Paris exploratory lead | 15,561,274 | `0xd34d4916440dba56a5719af981e646d69c9cec0d` | 8 | Account and storage proof verified; 11,293 code bytes matched the proven runtime hash. |

Both saved witness caches were then reloaded offline: their SHA-256 values matched the manifests, proofs verified again against the saved parent roots, and code bytes again matched the proven code hashes. Machine records are [pre-Merge](../data/manifests/rpc12584666-alchemy-public.historical-proof-probe.json) and [Paris](../data/manifests/arbinet-paris-v5-state-pool.historical-proof-probe.json). The raw proof caches live under ignored `data/raw/`; the manifests record paths and checksums. Recreate them with `scripts/probe_parent_eip1186.py` using the exact block/root/account parameters in each manifest.

This demonstrates that the public endpoint can supply these two exact historical proofs. It does **not** establish a general archive-service guarantee, successful proof retrieval for every account/slot, or successful full-block EVM replay. The Paris lead that motivated the second probe fails the frozen token/pool independence gates, so no case replay follows from this provider test.

## Operational implication

The official Geth archive documentation distinguishes historical flat-state access from historical trie proofs: proof support requires retaining historical trie nodes with `history.trienode`, and the documentation estimates substantially higher disk use when trie history is retained. The public Alchemy endpoint clears the narrow proof-access preflight for the two recorded accounts/roots; each replay still needs its complete witness and a verified original execution. The initial provider results remain in the [initial machine manifest](../data/manifests/archive-proof-endpoint-audit-20261102.json); successful probes are recorded separately above.

## Primary sources

- [Geth archive mode documentation](https://geth.ethereum.org/docs/fundamentals/archive) describes the historical trie-node retention needed for old `eth_getProof` requests.
- [Ethereum community historical-data registry](https://eth-clients.github.io/history-endpoints/) lists execution-history archives; block/receipt history alone does not establish that an endpoint can provide historical state proofs.
- [PublicNode RPC page](https://ethereum.publicnode.com/) distinguishes its public endpoint from archive access.
