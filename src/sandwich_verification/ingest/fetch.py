"""Collect one bounded historical prefix; metadata is never called EVM replay."""
from pathlib import Path

from .manifest import digest, new_directory, timestamp, write_json
from ..schemas import SeedCase
from .rpc import RpcClient, RpcError


def _validate_bulk_receipts(receipts, block):
    txs = block["transactions"]
    if not isinstance(receipts, list) or len(receipts) != len(txs):
        raise RpcError("bulk receipt response does not cover the complete block")
    block_hash, block_number = block["hash"], block["number"]
    for index, (receipt, tx) in enumerate(zip(receipts, txs)):
        if not isinstance(receipt, dict):
            raise RpcError("bulk receipt response has an invalid entry")
        try:
            valid = (receipt.get("blockHash", "").lower() == block_hash.lower()
                and receipt.get("blockNumber", "").lower() == block_number.lower()
                and receipt.get("transactionHash", "").lower() == tx["hash"].lower()
                and int(receipt.get("transactionIndex", "-1"), 16) == index)
        except (AttributeError, TypeError, ValueError):
            valid = False
        if not valid:
            raise RpcError("bulk receipt response does not match block order")
    return receipts


def collect(seed: SeedCase, rpc: RpcClient, raw_root: Path, max_transactions: int = 200,
            include_raw_transactions: bool = True, full_block: bool = False):
    if not 1 <= max_transactions <= 1000:
        raise ValueError("max_transactions must be in 1..1000")
    directory = new_directory(raw_root, seed.case_id)
    files, issues = {}, []

    def save(name, value):
        path = directory / name
        write_json(path, value)
        files[name] = digest(path)
        return value

    archive_probe = False
    try:
        chain = save("chain_id.json", rpc.call("eth_chainId", []))
        if chain != "0x1":
            raise RpcError("chain ID is not Ethereum mainnet")
        save("client_version.json", rpc.call("web3_clientVersion", []))
        roles = [seed.victim_tx, *seed.suspected_attacker_txs]
        transactions, receipts = {}, {}
        for tx_hash in roles:
            tx = save(f"role_tx_{tx_hash}.json", rpc.call("eth_getTransactionByHash", [tx_hash]))
            receipt = save(f"role_receipt_{tx_hash}.json", rpc.call("eth_getTransactionReceipt", [tx_hash]))
            if tx.get("hash", "").lower() != tx_hash.lower() or receipt.get("transactionHash", "").lower() != tx_hash.lower():
                raise RpcError("transaction hash mismatch")
            transactions[tx_hash], receipts[tx_hash] = tx, receipt
        hashes = {tx.get("blockHash") for tx in transactions.values()}
        if len(hashes) != 1 or None in hashes:
            raise RpcError("roles are not mined in one block")
        block_hash = next(iter(hashes))
        block = save("block.json", rpc.call("eth_getBlockByHash", [block_hash, True]))
        if block.get("hash") != block_hash:
            raise RpcError("block hash mismatch")
        if seed.block_hash is not None and seed.block_hash.lower() != block_hash.lower():
            raise RpcError("block differs from pinned seed")
        if seed.block_number is not None and int(block["number"], 16) != seed.block_number:
            raise RpcError("block number differs from pinned seed")
        if seed.parent_hash is not None and seed.parent_hash.lower() != block["parentHash"].lower():
            raise RpcError("parent differs from pinned seed")
        parent = save("parent.json", rpc.call("eth_getBlockByHash", [block["parentHash"], False]))
        if parent.get("hash") != block["parentHash"] or int(parent["number"], 16) + 1 != int(block["number"], 16):
            raise RpcError("invalid parent linkage")
        indices = [int(tx["transactionIndex"], 16) for tx in transactions.values()]
        horizon = len(block["transactions"]) if full_block else max(indices) + 1
        if horizon > max_transactions:
            raise RpcError("prefix exceeds transaction limit; rerun with an explicit larger bound")
        for tx_hash, tx in transactions.items():
            i = int(tx["transactionIndex"], 16)
            receipt = receipts[tx_hash]
            if i >= len(block["transactions"]) or block["transactions"][i].get("hash") != tx_hash:
                raise RpcError("role does not match block position")
            if (receipt.get("blockHash") != block_hash
                or receipt.get("transactionIndex") != tx["transactionIndex"]
                or receipt.get("blockNumber") != block["number"]):
                raise RpcError("receipt is inconsistent with block")
        bulk_receipts = None
        try:
            bulk_receipts = _validate_bulk_receipts(rpc.call("eth_getBlockReceipts", [block_hash]), block)
        except RpcError:
            # Providers may omit this optional method; validated per-transaction reads remain the fallback.
            issues.append("bulk block receipts unavailable or inconsistent; used per-transaction receipt reads")
        for i, tx in enumerate(block["transactions"][:horizon]):
            if int(tx["transactionIndex"], 16) != i:
                raise RpcError("block transactions are not ordered")
            tx_hash = tx["hash"]
            receipt_value = bulk_receipts[i] if bulk_receipts is not None else rpc.call("eth_getTransactionReceipt", [tx_hash])
            receipt = save(f"prefix_receipt_{i:04d}.json", receipt_value)
            if (receipt.get("blockHash") != block_hash or receipt.get("transactionHash") != tx_hash
                or int(receipt.get("transactionIndex", "-1"), 16) != i):
                raise RpcError("prefix receipt does not match block position")
            if include_raw_transactions:
                try:
                    save(f"raw_tx_{i:04d}.json", rpc.call("eth_getRawTransactionByHash", [tx_hash]))
                except RpcError:
                    issues.append(f"raw signed transaction unavailable at index {i}")
        victim = transactions[seed.victim_tx]
        # This checks one historic state lookup, NOT completeness of archive state.
        try:
            tag = {"blockHash": block["parentHash"], "requireCanonical": True}
            balance = rpc.call("eth_getBalance", [victim["from"], tag])
            save("parent_balance_probe.json", {"address": victim["from"], "block": tag, "balance": balance})
            archive_probe = True
        except RpcError:
            issues.append("historical balance probe failed; archive state availability unconfirmed")
        save("resolved_case.json", {"case_id": seed.case_id, "chain_id": 1,
            "block_hash": block_hash, "block_number": int(block["number"], 16),
            "parent_hash": block["parentHash"], "prefix_length": horizon,
            "victim_tx": seed.victim_tx, "suspected_attacker_txs": seed.suspected_attacker_txs,
            "scope_verified": False, "hardfork": seed.hardfork,
            "full_block_requested": full_block})
        status = "PARTIAL"
    except RpcError as error:
        # RpcClient only emits sanitized, locally constructed error messages.
        issues.append(str(error))
        status = "BLOCKED"
    except (KeyError, TypeError, ValueError):
        issues.append("chain-data response has missing fields or invalid field types")
        status = "BLOCKED"
    manifest = dict(case_id=seed.case_id, data_kind="ETHEREUM_MAINNET_RPC", status=status, created_at_utc=timestamp(),
        source=rpc.source, rpc_calls=rpc.calls, bytes_received=rpc.bytes_received,
        historical_balance_probe_passed=archive_probe, files=files, issues=issues,
        original_replay_performed=False, scope_verified=False,
        raw_transactions_requested=include_raw_transactions, full_block_requested=full_block,
        blockers=["original EVM prefix replay has not been performed", "pool/factory/runtime/token-behavior scope evidence required",
                  "verified EIP-1186 parent-state witness and supported pre-Merge context required"],
        note="Receipts, signed transactions and one balance probe are not a standalone EVM state snapshot.")
    write_json(directory / "manifest.json", manifest)
    return directory, manifest
