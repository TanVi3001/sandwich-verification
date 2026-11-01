"""Ethereum header and signed transaction decoding for a bounded pre-Merge backend."""
import rlp
from eth.chains.mainnet import MainnetChain
from eth.rlp.headers import BlockHeader
from eth.vm.forks.london.blocks import LondonBlockHeader
from eth_hash.auto import keccak
from trie import HexaryTrie

from .witness import ReplayError, quantity, unhex


def header_from_rpc(data):
    kwargs = dict(parent_hash=unhex(data["parentHash"], 32),
        uncles_hash=unhex(data["sha3Uncles"], 32), coinbase=unhex(data["miner"], 20),
        state_root=unhex(data["stateRoot"], 32), transaction_root=unhex(data["transactionsRoot"], 32),
        receipt_root=unhex(data["receiptsRoot"], 32), bloom=int.from_bytes(unhex(data["logsBloom"], 256), "big"),
        difficulty=quantity(data["difficulty"]), block_number=quantity(data["number"]),
        gas_limit=quantity(data["gasLimit"]), gas_used=quantity(data["gasUsed"]),
        timestamp=quantity(data["timestamp"]), extra_data=unhex(data["extraData"]),
        mix_hash=unhex(data["mixHash"], 32), nonce=unhex(data["nonce"], 8))
    if "baseFeePerGas" in data:
        kwargs["base_fee_per_gas"] = quantity(data["baseFeePerGas"])
        header = LondonBlockHeader(**kwargs)
    else:
        header = BlockHeader(**kwargs)
    if "hash" in data and header.hash != unhex(data["hash"], 32):
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Block header RLP hash mismatch")
    return header


def vm_class(block_number):
    # Pre-Byzantium receipts contain intermediate state roots; post-Merge blocks
    # need separately audited system-transition/header handling. Reject both.
    if not 4_370_000 <= block_number < 15_537_394:
        raise ReplayError("OUT_OF_SCOPE", "EVM prefix backend supports Byzantium through pre-Merge only")
    return MainnetChain.get_vm_class_for_block_number(block_number)


def fork_name(block_number):
    """Return the configured Ethereum fork name for a supported block."""
    return vm_class(block_number).__name__.removesuffix("VM")


def transaction_from_rpc(data, builder):
    kind = quantity(data.get("type", "0x0"))
    common = dict(nonce=quantity(data["nonce"]), gas=quantity(data["gas"]),
        to=unhex(data["to"], 20) if data.get("to") else b"", value=quantity(data["value"]),
        data=unhex(data["input"]), r=quantity(data["r"]), s=quantity(data["s"]))
    if kind == 0:
        tx = builder.new_transaction(**common, gas_price=quantity(data["gasPrice"]), v=quantity(data["v"]))
    else:
        access_list = [(unhex(item["address"], 20), [quantity(key) for key in item["storageKeys"]])
                       for item in data["accessList"]]
        common.update(chain_id=quantity(data["chainId"]), access_list=access_list,
                      y_parity=quantity(data["yParity"] if "yParity" in data else data["v"]))
        if kind == 1:
            tx = builder.new_access_list_transaction(**common, gas_price=quantity(data["gasPrice"]))
        elif kind == 2:
            tx = builder.new_dynamic_fee_transaction(**common,
                max_priority_fee_per_gas=quantity(data["maxPriorityFeePerGas"]),
                max_fee_per_gas=quantity(data["maxFeePerGas"]))
        else:
            raise ReplayError("OUT_OF_SCOPE", "Unsupported transaction envelope type")
    tx.validate()
    if tx.hash != unhex(data["hash"], 32) or tx.sender != unhex(data["from"], 20):
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Signed transaction hash or sender mismatch")
    if tx.chain_id not in (None, 1):
        raise ReplayError("OUT_OF_SCOPE", "Signed transaction chain ID differs from Ethereum")
    return tx


def verified_block_transactions(block, header, builder):
    data = block["transactions"]
    if not isinstance(data, list) or not 1 <= len(data) <= 5000:
        raise ReplayError("OUT_OF_SCOPE", "Block transaction count is outside the supported bound")
    trie = HexaryTrie({})
    transactions = []
    for index, item in enumerate(data):
        if (quantity(item["transactionIndex"]) != index
            or unhex(item["blockHash"], 32) != header.hash
            or quantity(item["blockNumber"]) != header.block_number):
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Transaction block position mismatch")
        tx = transaction_from_rpc(item, builder)
        trie[rlp.encode(index)] = tx.encode()
        transactions.append(tx)
    if trie.root_hash != header.transaction_root:
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Full signed transaction trie root mismatch")
    return transactions


def normalized_logs(logs):
    return [{"address": "0x"+log.address.hex(),
             "topics": ["0x"+topic.to_bytes(32, "big").hex() for topic in log.topics],
             "data": "0x"+log.data.hex()} for log in logs]


def compare_receipt(tx_hash, index, block_hash, expected, actual):
    if (unhex(expected["transactionHash"], 32) != unhex(tx_hash, 32)
        or quantity(expected["transactionIndex"]) != index
        or unhex(expected["blockHash"], 32) != unhex(block_hash, 32)):
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Expected receipt block/hash/index mismatch")
    observed = dict(status=quantity(expected["status"]), gas_used=quantity(expected["gasUsed"]),
        cumulative_gas_used=quantity(expected["cumulativeGasUsed"]),
        logs=[{"address": "0x"+unhex(log["address"], 20).hex(),
               "topics": ["0x"+unhex(topic, 32).hex() for topic in log["topics"]],
               "data": "0x"+unhex(log["data"]).hex()} for log in expected["logs"]])
    return [{"tx_hash": tx_hash, "field": field, "expected": value, "actual": actual[field]}
            for field, value in observed.items() if actual[field] != value]
