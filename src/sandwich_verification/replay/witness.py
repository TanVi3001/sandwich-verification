"""Parent-root-verified EIP-1186 witnesses, with bounded read-only acquisition.

Missing evidence is an exception, never an implicit empty account or zero slot.
The supplied block header/state root is the trust anchor; consensus is not checked.
Long replays can atomically checkpoint verified RPC responses for resumption.
"""
import json
import os
from pathlib import Path
import time
import uuid

import rlp
from eth.constants import BLANK_ROOT_HASH, EMPTY_SHA3
from eth.db.account import AccountDB
from eth.rlp.accounts import Account
from eth_hash.auto import keccak
from trie import HexaryTrie

from ..ingest.rpc import RpcClient, RpcError


class ReplayError(Exception):
    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code


def unhex(value: str, length: int | None = None) -> bytes:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) % 2:
        raise ValueError("Expected even-length 0x-prefixed hex data")
    result = bytes.fromhex(value[2:])
    if length is not None and len(result) != length:
        raise ValueError("Unexpected hex data length")
    return result


def quantity(value: str) -> int:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) < 3:
        raise ValueError("Expected RPC hex quantity")
    result = int(value[2:], 16)
    if result < 0 or result >= 2**256:
        raise ValueError("RPC quantity outside uint256")
    return result


class Witness:
    def __init__(self, parent_hash: str, state_root: str, cache: dict | None = None,
                 rpc: RpcClient | None = None, max_calls: int = 1000,
                 checkpoint_path: Path | None = None, checkpoint_interval: int = 100):
        unhex(parent_hash, 32)
        unhex(state_root, 32)
        if type(max_calls) is not int or not 0 <= max_calls <= 5000:
            raise ValueError("Witness request budget must be 0..5000")
        if type(checkpoint_interval) is not int or checkpoint_interval < 1:
            raise ValueError("Witness checkpoint interval must be a positive integer")
        self.parent_hash, self.state_root = parent_hash.lower(), unhex(state_root, 32)
        self.rpc, self.max_calls, self.calls = rpc, max_calls, 0
        self.checkpoint_path = checkpoint_path
        self.checkpoint_interval = checkpoint_interval
        self.entries = {}
        self.accounts, self.slots, self.codes = set(), set(), set()
        if cache is not None:
            if (cache.get("format") != "eip1186-cache-v1"
                or cache.get("parent_hash", "").lower() != self.parent_hash
                or unhex(cache.get("parent_state_root", ""), 32) != self.state_root):
                raise ReplayError("MISSING_STATE", "Witness does not match pinned parent hash/root")
            for entry in cache["entries"]:
                key = self.key(entry["method"], entry["params"])
                if key in self.entries and self.entries[key] != entry:
                    raise ReplayError("MISSING_STATE", "Conflicting witness responses")
                self.entries[key] = entry

    @property
    def tag(self):
        return {"blockHash": self.parent_hash, "requireCanonical": True}

    @staticmethod
    def key(method, params):
        return json.dumps([method, params], sort_keys=True, separators=(",", ":"))

    def request(self, method, params):
        if method not in {"eth_getProof", "eth_getCode", "eth_getBlockByHash"}:
            raise ValueError("Unsupported witness request")
        key = self.key(method, params)
        if key not in self.entries:
            if self.rpc is None:
                raise ReplayError("MISSING_STATE", f"Offline witness missing {method}")
            if self.calls >= self.max_calls:
                raise ReplayError("MISSING_STATE", "Witness RPC request budget exhausted")
            self.calls += 1
            try:
                result = self.rpc.call(method, params)
            except RpcError as error:
                raise ReplayError("MISSING_STATE", str(error)) from None
            self.entries[key] = {"method": method, "params": params, "result": result}
            if self.calls % self.checkpoint_interval == 0:
                self.save_checkpoint()
        return self.entries[key]["result"]

    def export(self):
        return dict(format="eip1186-cache-v1", parent_hash=self.parent_hash,
                    parent_state_root="0x"+self.state_root.hex(),
                    entries=[self.entries[key] for key in sorted(self.entries)])

    def save_checkpoint(self):
        if self.checkpoint_path is None:
            return
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.checkpoint_path.with_name(
            f"{self.checkpoint_path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
        temporary.write_text(json.dumps(self.export(), sort_keys=True, indent=2) + "\n", encoding="utf-8")
        try:
            for attempt in range(6):
                try:
                    temporary.replace(self.checkpoint_path)
                    break
                except PermissionError:
                    if attempt == 5:
                        raise
                    time.sleep(0.05 * (attempt + 1))
        finally:
            temporary.unlink(missing_ok=True)

    def proof(self, address: bytes, slots: list[int]):
        response = self.request("eth_getProof", ["0x"+address.hex(), [hex(slot) for slot in slots], self.tag])
        try:
            if unhex(response["address"], 20) != address:
                raise ValueError("Account address mismatch")
            nodes = [rlp.decode(unhex(node)) for node in response["accountProof"]]
            encoded = HexaryTrie.get_from_proof(self.state_root, keccak(address), nodes)
            account_exists = bool(encoded)
            account = rlp.decode(encoded, sedes=Account) if account_exists else Account()
            claimed_code_hash = unhex(response["codeHash"], 32)
            claimed_storage_root = unhex(response["storageHash"], 32)
            # Some clients encode a proven absent account with zero hashes;
            # the state trie absence proof is the evidence, not those fields.
            allowed_absent_code_hashes = {account.code_hash, bytes(32)}
            allowed_absent_storage_roots = {account.storage_root, bytes(32)}
            if (account.balance != quantity(response["balance"])
                or account.nonce != quantity(response["nonce"])
                or (claimed_code_hash != account.code_hash if account_exists
                    else claimed_code_hash not in allowed_absent_code_hashes)
                or (claimed_storage_root != account.storage_root if account_exists
                    else claimed_storage_root not in allowed_absent_storage_roots)):
                raise ValueError("Account fields do not match proof")
            storage_nodes = []
            supplied = {quantity(item["key"]): item for item in response["storageProof"]}
            if len(supplied) != len(response["storageProof"]) or set(supplied) != set(slots):
                raise ValueError("Storage proof keys mismatch")
            for slot in slots:
                item = supplied[slot]
                proof_nodes = [rlp.decode(unhex(node)) for node in item["proof"]]
                value = HexaryTrie.get_from_proof(account.storage_root, keccak(slot.to_bytes(32, "big")), proof_nodes)
                decoded = int.from_bytes(rlp.decode(value), "big") if value else 0
                if decoded != quantity(item["value"]):
                    raise ValueError("Storage value does not match proof")
                storage_nodes.extend(proof_nodes)
            return account, nodes + storage_nodes
        except Exception as error:
            # Proof-library exception strings can contain large untrusted inputs.
            raise ReplayError("MISSING_STATE", "Invalid EIP-1186 proof or inconsistent claimed state") from None

    @staticmethod
    def put_nodes(db, nodes):
        for node in nodes:
            encoded = rlp.encode(node)
            db[keccak(encoded)] = encoded

    def ensure_account(self, address, db):
        if address not in self.accounts:
            _, nodes = self.proof(address, [])
            self.put_nodes(db, nodes)
            self.accounts.add(address)

    def ensure_slot(self, address, slot, db):
        if (address, slot) not in self.slots:
            _, nodes = self.proof(address, [slot])
            self.put_nodes(db, nodes)
            self.accounts.add(address)
            self.slots.add((address, slot))

    def ensure_code(self, address, db):
        if address not in self.codes:
            account, nodes = self.proof(address, [])
            self.put_nodes(db, nodes)
            if account.code_hash != EMPTY_SHA3:
                code = unhex(self.request("eth_getCode", ["0x"+address.hex(), self.tag]))
                if keccak(code) != account.code_hash:
                    raise ReplayError("MISSING_STATE", "Bytecode does not match proven code hash")
                db[account.code_hash] = code
            self.accounts.add(address)
            self.codes.add(address)


def account_db_class(witness: Witness):
    class ProvenAccountDB(AccountDB):
        def __init__(self, db, state_root=BLANK_ROOT_HASH):
            self.witness_db = db
            super().__init__(db, state_root)

        def _get_encoded_account(self, address, from_journal=True):
            witness.ensure_account(address, self.witness_db)
            return super()._get_encoded_account(address, from_journal)

        def get_storage(self, address, slot, from_journal=True):
            witness.ensure_slot(address, slot, self.witness_db)
            return super().get_storage(address, slot, from_journal)

        def set_storage(self, address, slot, value):
            witness.ensure_slot(address, slot, self.witness_db)
            return super().set_storage(address, slot, value)

        def get_code(self, address):
            witness.ensure_code(address, self.witness_db)
            return super().get_code(address)

    return ProvenAccountDB
