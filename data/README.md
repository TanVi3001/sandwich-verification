# Research data

| Directory | Purpose | Git policy |
|---|---|---|
| `manifests/` | Small sourced candidate/seed manifests, including R0 | Versioned; no credentials |
| `raw/` | Immutable read-only RPC snapshots with file checksums | Ignored except .gitkeep |
| `derived/` | Rebuildable intermediate data | Ignored except .gitkeep |

The initial R0 manifest contains real transaction hashes checked against the
author's pinned source. Its block/parent/hardfork metadata are unresolved and
`scope_verified` is false. No historical replay or ground-truth sandwich label
is implied by its presence.

Collector snapshots are stored in a new timestamped directory on every attempt.
Even a partial failure preserves obtained files and records issues. Validate a
snapshot with `sandwich-verification check-bundle <directory>`. One historical
balance probe, receipts, or traces do not establish complete archive state.

Keep RPC URLs in the environment variable named by config (default ETH_RPC_URL).
Do not commit endpoint credentials, private keys, .env, or large raw datasets.

R0.discovery.json records explorer-derived victim block/calldata metadata and
source HTML checksum. It is not an executable candidate schema, signed transaction
validation, archive witness or canonical/token scope certification. The original
R0.seed.json remains unchanged. Discovery HTML and RPC attempts are preserved
locally under raw/ with checksum manifests; only the small metadata is versioned.
