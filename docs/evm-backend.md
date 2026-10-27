# Original EVM prefix backend — v0.3.0

## What is implemented

`replay-actual` executes original signed transactions using Py-EVM 0.12.1b1.
It supports Ethereum mainnet hardfork rules from Byzantium (block 4,370,000)
through the last pre-Merge block (15,537,393), with transaction types 0, 1 and 2.
Fork selection comes from the pinned block number, never the current network head.

`evm-demo` runs the same engine and proof-backed account database against the
versioned local fixture. This is EVM bytecode execution, distinct from the older
constant-product pool model, and labelled SYNTHETIC_EVM rather than mainnet.

## Trust boundary and source bundle

Source bundle files are immutable and covered by manifest.json checksums. Required:

- `data_kind`: SYNTHETIC_EVM or ETHEREUM_MAINNET_RPC; an unknown marker is rejected.
- `chain_id.json`, `block.json`, `parent.json` and `resolved_case.json`.
- Full signed transaction fields for the entire source block, plus receipts for
  every transaction from index 0 through the declared prefix horizon.
- Optional `raw_tx_NNNN.json`; reconstructed bytes must match original hash,
  signature/sender, chain ID and the full block transaction trie root.
- An EIP-1186 state witness or a read-only archive RPC that can supply it.

The backend reconstructs and checks header RLP hashes and parent linkage. Headers
and their state roots are **supplied trust anchors**, not independently validated
consensus data. It does not validate PoW, canonical consensus, final block roots
or the authenticity of an arbitrary external provider's claimed mainnet history.

Whole-block transaction root verification establishes the selected signed prefix
against the supplied header. Expected partial receipts are compared to the
checksum-covered source observations; a partial receipt trie proof is not supplied.

## Parent-state proof execution

Execution starts at the parent state root, index 0, with target block timestamp,
number, coinbase, difficulty/mix hash, gas limit, base fee and ancestor context.
It does not start from the end of the target block or from a guessed front-run state.

Account reads request `eth_getProof(address, slots, parentBlockHash)` using an
EIP-1898 hash selector with requireCanonical=true. Account/storage trie proofs are
verified against the pinned root, including nonce, balance, code hash, storage
root and slot values. Code is retrieved by parent hash and checked against its
proven code hash. Verified content-addressed trie nodes are inserted into the
execution database, preserving Py-EVM's transaction journals and rollback.

Absence/zero is accepted only when its proof verifies. Missing evidence, invalid
proof, inconsistent claims, missing bytecode, missing ancestors or an exhausted
RPC budget stops the run. No nonce/account balance is changed to make replay work.
Ancestor headers are loaded lazily for BLOCKHASH and checked for hash/number linkage.

Parent witness responses are cached as immutable evidence for future offline
execution. Cache records contain request method/params/result, not endpoint URLs,
credentials or provider error bodies. The maximum live witness request count is
configurable (0..5000, default 1000). Transport timeouts and response-size bounds
also apply. The source bundle remains unchanged during collection/replay.

This implementation customizes pinned AccountDB interfaces. Tests cover observed
mechanisms; they are not a formal proof of soundness. Partial trie witnesses may
still be insufficient for some state paths, including trie restructuring. Such
missing nodes must fail closed, not be treated as empty state.

## Original replay comparison

For each transaction, compare status, gasUsed, cumulativeGasUsed and ordered log
address/topics/data. A mismatch stops the prefix immediately. Invalid signed
transaction execution is PROTOCOL_INVALID; an EVM REVERT is a valid receipt with
status 0. A partial prefix is marked execution_complete=false, with validity left
unknown unless protocol invalidity was established.

Optional `expected-balances.json` can specify independent observations with a
source and exact after_transaction_index. Each account records balance/nonce and
optional storage slots. Only supplied observations are compared. Historical token
balances and victim token output are otherwise explicitly listed as unchecked.
Log equality alone is not described as independent validation of token behavior.

No counterfactual or economic effect is computed by this command. The research
verdict remains INCONCLUSIVE. `replay_status=ORIGINAL_REPLAY_MATCHED` reports the
separate fact that the checked original observations match; it is not a sandwich
certification or evidence of intent.

`replay-counterfactual <bundle> <original-run>` requires that exact matched
original run and a scope sidecar pinned to the same block, parent hash and state
root. It drops only the resolved suspect transaction hashes, retaining every
other signed transaction and its order. Branch receipts are not compared to
canonical receipts. Nonce gaps and insufficient upfront balances are not repaired.
Output delta is emitted only for successful victim runs with the same token and
is derived from reproduced Transfer logs; independent prefix token/native
balances are still unchecked unless separately observed.

## Explicitly unsupported

- Post-Merge blocks, withdrawals, beacon-root/system calls or later fork transitions.
- Pre-Byzantium receipts with intermediate state roots.
- Block finalization/rewards, PoW/consensus and full end-of-block state root validation.
- Nonce repair, selective replay beyond remove-suspects-v1, final sandwich labels.
- Generalized automatic scope discovery; verified scope is recorded per case in a sidecar.

## Commands and exit codes

```powershell
uv sync --frozen
uv run sandwich-verification evm-demo
uv run sandwich-verification replay-actual tests/fixtures/evm/bytecode-prefix --offline
uv run sandwich-verification replay-actual data/raw/<bundle> --max-rpc-calls 1000
uv run sandwich-verification replay-actual data/raw/<bundle> --offline --witness artifacts/runs/<previous>/state-witness.json
uv run sandwich-verification replay-counterfactual data/raw/<bundle> artifacts/runs/<matched-original>
```

`replay-actual` returns 0 only for ORIGINAL_REPLAY_MATCHED;
`replay-counterfactual` returns 0 only for COUNTERFACTUAL_REPLAYED. Missing
evidence, unsupported scope, protocol invalidity and mismatch return 2. `run` and the pool
`demo` retain their previous report-creation exit-code behavior. Read doctor for
separate capability and mainnet-validation flags.

Each EVM run stores case.json, report.json, state-witness.json and manifest.json.
The manifest includes source/input/report/witness hashes, configuration, source
code hashes, uv.lock hash, Py-EVM version, Git state, elapsed time and RPC count.

## Sources and version limits

- [Py-EVM documentation](https://py-evm.readthedocs.io/en/latest/) states that upstream
  is archived, with Prague as its last supported fork. This project pins 0.12.1b1
  for the deliberately bounded legacy replay path; it does not claim current-fork support.
- [AccountDB source](https://github.com/ethereum/py-evm/blob/v0.12.1-beta.1/eth/db/account.py)
  and [VM source](https://github.com/ethereum/py-evm/blob/v0.12.1-beta.1/eth/vm/base.py)
  inform integration; installed pinned source was inspected and exercised locally.
- [EIP-1186](https://eips.ethereum.org/EIPS/eip-1186) and
  [EIP-1898](https://eips.ethereum.org/EIPS/eip-1898) define the proof API and hash selector.

R0's explorer discovery is in data/manifests/R0.discovery.json. It is excluded from
the strict token scope because its historical pSAFEMOON proxy implementation uses
ERC-777 transfer hooks. R1 remains unqualified because the UNN source/runtime is
not verified. R2 is scope-qualified in data/manifests/R2_WETH_USDC_single_hop.scope.json.
Its full 194-transaction replay and the 192-transaction removal branch are
recorded as separate immutable runs. Scope evidence does not establish suspect
ownership, intent, independent prefix balances, or a final sandwich verdict.
