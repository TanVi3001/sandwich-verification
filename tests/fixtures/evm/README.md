# Synthetic EVM fixture

`bytecode-prefix/` contains 3 actual signed transactions, complete RPC-shaped
headers/body/receipts and EIP-1186 parent-state account/storage proofs plus bytecode.
All data is locally constructed and labelled SYNTHETIC_EVM; the chosen block
height selects London rules but does not identify real Ethereum history.

The hand-written runtime performs calldata-to-storage, storage read, memory write
and LOG0. A separate runtime reverts. Expected gas is derived independently:

| Transaction | Derivation | Gas used |
|---|---|---|
| Nonzero storage update + log | 21140 intrinsic + 5758 execution | 26898 |
| Storage clear + log | 21128 + 5758 - 4800 London refund | 22086 |
| Revert | 21000 + two PUSH1 (6) | 21006 |

Expected cumulative gas: 26898, 48984, 69990. Gas price is 10, base fee 1; total
sender gas cost is 699900 and coinbase receives 629910. The reverted value 123 is
not transferred. Sender nonce reaches 3. Contract storage starts at 7 and ends at 0.

The target header deliberately has no asserted final-state observation; end-block
state root and PoW are not validation targets. Gas/log/status and explicitly
supplied account observations are. No key is saved: the maintainer generator
uses an ephemeral signing key and preserves only public signed transactions.

`scripts/build_evm_fixture.py` builds proofs/state and signs transactions but never
executes them to calculate expected outcomes. It uses exclusive directory/file
creation. Existing checked-in observations must not be regenerated to accept a
mismatch. Integration tests also build transient variants for type 1/type 2 fees,
nonce invalidity, BLOCKHASH context and missing-ancestor behavior.
