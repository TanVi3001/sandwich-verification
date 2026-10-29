"""Build and scope-screen a reproducible pre-Merge Uniswap V2 candidate pool.

The source is Ethereum's public execution history, not an MEV detector. A
three-swap bracket is only a candidate-generation rule; it does not establish
attack roles, ownership, intent, or ground truth.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from sandwich_verification.ingest.manifest import digest, write_json
from sandwich_verification.ingest.rpc import RpcClient, RpcError, RpcPool
from sandwich_verification.replay.witness import ReplayError, Witness, unhex
from sandwich_verification.schemas import SeedCase


SWAP_TOPIC = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"
TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
WETH_WITHDRAWAL_TOPIC = "0x7fcf532c15f0a6db0bd6d0e038bea71d30d808c7d98cb3bf7268a95bf5081b65"
ROUTER = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
FACTORY = "0x5c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
DAI = "0x6b175474e89094c44da98b954eedeac495271d0f"
UNI = "0x1f9840a85d5af5bf1d1762f925bdaddc4201f984"
WBTC = "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599"
FIRST_POS_BLOCK = 15_537_394
USDC_IMPLEMENTATION_SLOT = "0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3"
USDC_PROXY_CODE_HASH = "0xd80d4b7c890cb9d6a4893e6b52bc34b56b25335cb13716e0d1d31383e6b41505"
USDC_IMPLEMENTATION = "0xb7277a6e95992041568d9391d09d0122023778a2"
USDC_IMPLEMENTATION_CODE_HASH = "0x6585b3e681cfbce2d13afdb0454af969e56e1bcc874f5445defd939a81d578d3"
PAIR_CODE_HASH_REFERENCE = "0x5b83bdbcc56b2e630f2807bbadd2b0c21619108066b92a58de081261089e9ce5"
def load_token_registry() -> dict[str, dict]:
    path = REPO / "data" / "manifests" / "token-scope-registry.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    tokens = value.get("tokens")
    if not isinstance(tokens, list):
        raise ValueError("Token scope registry must contain a tokens list")
    registry = {item["address"].lower(): item for item in tokens}
    if len(registry) != len(tokens):
        raise ValueError("Token scope registry contains duplicate addresses")
    return registry


TOKEN_REGISTRY = load_token_registry()
KNOWN_TOKENS = set(TOKEN_REGISTRY)
TOKEN_SOURCES = {address: entry["source_url"] for address, entry in TOKEN_REGISTRY.items()}
TOKEN_CODE_HASHES = {
    address: entry["expected_runtime_code_hash"].lower()
    for address, entry in TOKEN_REGISTRY.items()
}


def rpc_pool(primary: str) -> RpcClient | RpcPool:
    clients = [RpcClient(primary, timeout=30)]
    fallback_urls = [u.strip() for u in os.environ.get("ETH_RPC_FALLBACK_URLS", "").split(";") if u.strip()]
    if not fallback_urls and primary.rstrip("/") == "https://eth-mainnet.public.blastapi.io":
        fallback_urls = ["https://rpc.mevblocker.io"]
    clients.extend(RpcClient(url, timeout=30) for url in fallback_urls)
    client = clients[0] if len(clients) == 1 else RpcPool(clients)
    return RetryingRpc(client)


class RetryingRpc:
    """Retry only transient rate-limit responses after endpoint failover."""
    def __init__(self, rpc):
        self.rpc = rpc

    @property
    def calls(self):
        return self.rpc.calls

    @property
    def bytes_received(self):
        return self.rpc.bytes_received

    @property
    def source(self):
        return self.rpc.source

    def _run(self, operation):
        for attempt in range(5):
            try:
                return operation()
            except RpcError as exc:
                if "(code 429)" not in str(exc) or attempt == 4:
                    raise
                time.sleep(min(2 ** attempt, 16))

    def call(self, method, params):
        return self._run(lambda: self.rpc.call(method, params))

    def call_batch(self, calls):
        return self._run(lambda: self.rpc.call_batch(calls))


def seeded_windows(seed: int, count: int, width: int, lower: int, upper_exclusive: int):
    rng = random.Random(seed)
    possible = upper_exclusive - lower - width
    if count < 1 or width < 1 or possible < 0:
        raise ValueError("Invalid sampling window bounds")
    starts: list[int] = []
    attempts = 0
    while len(starts) < count and attempts < count * 10000:
        attempts += 1
        candidate = rng.randrange(lower, upper_exclusive - width + 1)
        if all(candidate + width <= value or value + width <= candidate for value in starts):
            starts.append(candidate)
    if len(starts) != count:
        raise ValueError("Could not draw non-overlapping windows")
    return [(start, start + width - 1) for start in sorted(starts)]


def quantity(value: str) -> int:
    return int(value, 16)


def calldata_word(payload: bytes, index: int) -> int:
    start = 32 * index
    if start + 32 > len(payload):
        raise ValueError("truncated router calldata")
    return int.from_bytes(payload[start:start + 32], "big")


def decode_router_swap(tx: dict) -> dict | None:
    if (tx.get("to") or "").lower() != ROUTER:
        return None
    raw = tx.get("input", tx.get("data", "0x"))
    if not isinstance(raw, str) or not raw.startswith("0x"):
        return None
    try:
        encoded = bytes.fromhex(raw[2:])
        selector, payload = "0x" + raw[2:10].lower(), encoded[4:]
        if selector == "0x38ed1739":
            method, path_word, to_word, amount_in = "swapExactTokensForTokens", 2, 3, calldata_word(payload, 0)
        elif selector == "0x7ff36ab5":
            method, path_word, to_word = "swapExactETHForTokens", 1, 2
            amount_in = quantity(tx.get("value", "0x0"))
        elif selector == "0x18cbafe5":
            method, path_word, to_word, amount_in = "swapExactTokensForETH", 2, 3, calldata_word(payload, 0)
        else:
            return None
        offset = calldata_word(payload, path_word)
        if offset + 32 > len(payload):
            return None
        path_count = int.from_bytes(payload[offset:offset + 32], "big")
        path_start = offset + 32
        if path_count != 2 or path_start + 64 > len(payload):
            return None
        path = ["0x" + payload[path_start + 12:path_start + 32].hex(),
                "0x" + payload[path_start + 44:path_start + 64].hex()]
        recipient_word = calldata_word(payload, to_word)
        recipient = "0x" + recipient_word.to_bytes(32, "big")[-20:].hex()
        if amount_in <= 0 or path[0] not in KNOWN_TOKENS or path[1] not in KNOWN_TOKENS:
            return None
        return dict(selector=selector, method=method, path=path, token_in=path[0], token_out=path[1],
                    recipient=recipient, amount_in_raw=str(amount_in))
    except (ValueError, TypeError, OverflowError):
        return None


def known_transaction_hashes() -> set[str]:
    hashes: set[str] = set()
    for path in (REPO / "data" / "manifests").glob("*.seed.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for field in ("victim_tx",):
            if isinstance(record.get(field), str):
                hashes.add(record[field].lower())
        hashes.update(str(tx).lower() for tx in record.get("suspected_attacker_txs", []))
    return hashes


def candidates_from_block(block_no: int, pools: list, block: dict | None, exclusions: set[str],
                         source_hash: str, seen_victims: set[tuple[int, str]]) -> list[dict]:
    if not block or quantity(block.get("number", "0x0")) != block_no:
        return []
    block_hash = block["hash"].lower()
    parent_hash = block["parentHash"].lower()
    ordered = block.get("transactions", [])
    rows = []
    for pair, swaps in pools:
        for position in range(1, len(swaps) - 1):
            item = swaps[position]
            tx_hash, victim_index = item["tx_hash"], item["index"]
            if tx_hash in exclusions or (block_no, tx_hash) in seen_victims:
                continue
            if victim_index >= len(ordered) or ordered[victim_index].get("hash", "").lower() != tx_hash:
                continue
            victim_log = item["log"]
            if (victim_log.get("blockHash", "").lower() != block_hash
                    or quantity(victim_log.get("transactionIndex", "0x0")) != victim_index):
                continue
            victim = decode_router_swap(ordered[victim_index])
            if not victim or not set(victim["path"]).issubset(KNOWN_TOKENS):
                continue
            left, right = swaps[:position], swaps[position + 1:]
            if not left or not right:
                continue
            # Deterministic structural hypotheses: outermost same-pair swaps
            # bracketing the victim. They are not asserted attack legs.
            front, back = left[0], right[-1]
            if front["tx_hash"] in exclusions or back["tx_hash"] in exclusions:
                continue
            intervening = [x for x in swaps if front["index"] < x["index"] < back["index"]
                           and x["tx_hash"] != tx_hash]
            background_count = len(intervening)
            adjacent = front["index"] == victim_index - 1 and back["index"] == victim_index + 1
            if adjacent:
                stratum, subtype = "adjacent", "literal_transaction_neighbors"
            elif background_count:
                stratum, subtype = "background_same_pool_swap", "outer_bracket_has_other_pool_swaps"
            else:
                stratum, subtype = "disagreement_revert_ambiguous", "nonadjacent_no_intervening_pool_swap"
            case_id = f"RPC{block_no}_{tx_hash[2:10]}"
            case = SeedCase.model_validate(dict(
                case_id=case_id,
                kind="ETHEREUM_SEED",
                chain_id=1,
                candidate_source="Ethereum mainnet execution-layer Swap logs via public read-only JSON-RPC",
                source_commit=f"scanner_sha256:{source_hash}",
                sampling_group="outside_detector",
                intervention_spec_version="remove-suspects-v1",
                victim_tx=tx_hash,
                suspected_attacker_txs=[front["tx_hash"], back["tx_hash"]],
                block_hash=block_hash,
                block_number=block_no,
                parent_hash=parent_hash,
                hardfork="London pre-Merge (block below 15,537,394)",
                scope_verified=False,
                note=(f"Primary stratum {stratum} ({subtype}); candidate generated from three or more "+
                      "same-pair Swap events and a successful Uniswap V2 Router02 one-hop exact-input call. "+
                      "Front/back are deterministic outer-bracketing hypotheses, not attack labels, ownership, or intent."),
            ))
            seen_victims.add((block_no, tx_hash))
            rows.append(dict(case=case.model_dump(), metadata=dict(
                primary_stratum=stratum, stratum_subtype=subtype, pair=pair,
                front_index=front["index"], victim_index=victim_index, back_index=back["index"],
                background_same_pool_swap_count=background_count,
                background_same_pool_swap_hashes=[x["tx_hash"] for x in intervening],
                victim_method=victim["method"], victim_selector=victim["selector"],
                path=victim["path"], recipient=victim["recipient"], amount_in_raw=victim["amount_in_raw"],
                scan_block_hash=block_hash, parent_hash=parent_hash, swap_log_present=True,
                source_tx_index=victim_index)))
    return rows


def make_candidate_rows(rpc, logs: list[dict], source_hash: str, exclusions: set[str]):
    grouped: dict[tuple[int, str], dict[int, dict]] = defaultdict(dict)
    for log in logs:
        if not isinstance(log, dict) or not log.get("removed", False) is False:
            continue
        try:
            block_no = quantity(log["blockNumber"])
            tx_index = quantity(log["transactionIndex"])
            pair = log["address"].lower()
            tx_hash = log["transactionHash"].lower()
            if log.get("topics", [None])[0].lower() != SWAP_TOPIC:
                continue
        except (KeyError, AttributeError, TypeError, ValueError):
            continue
        grouped[(block_no, pair)][tx_index] = {"index": tx_index, "tx_hash": tx_hash, "log": log}

    by_block: dict[int, list[tuple[str, list[dict]]]] = defaultdict(list)
    for (block_no, pair), indexed in grouped.items():
        swaps = [indexed[key] for key in sorted(indexed)]
        if len(swaps) >= 3:
            by_block[block_no].append((pair, swaps))

    rows: list[dict] = []
    seen_victims: set[tuple[int, str]] = set()
    block_numbers = sorted(by_block)
    for offset in range(0, len(block_numbers), 10):
        batch = block_numbers[offset:offset + 10]
        results = rpc.call_batch([("eth_getBlockByNumber", [hex(block_no), True]) for block_no in batch])
        for block_no, block in zip(batch, results):
            rows.extend(candidates_from_block(block_no, by_block[block_no], block, exclusions,
                                              source_hash, seen_victims))
    return rows, len(block_numbers)


def word_address(result: str) -> str:
    return "0x" + result[-40:].lower()


def call_at_parent(rpc, to: str, data: str, witness: Witness) -> str:
    return rpc.call("eth_call", [{"to": to, "data": data}, witness.tag])


def run_scope_gate(rpc, row: dict, raw_dir: Path) -> dict:
    case = row["case"]
    meta = row["metadata"]
    block = rpc.call("eth_getBlockByHash", [case["block_hash"], False])
    parent = rpc.call("eth_getBlockByHash", [case["parent_hash"], False])
    if (not block or not parent or block.get("parentHash", "").lower() != case["parent_hash"]
            or quantity(block["number"]) != case["block_number"]
            or quantity(block.get("difficulty", "0x0")) == 0):
        return dict(case_id=case["case_id"], gate_status="REJECTED", reason_codes=["NOT_PREMERGE_OR_PARENT_MISMATCH"])
    root = parent.get("stateRoot")
    witness = Witness(case["parent_hash"], root, rpc=rpc, max_calls=80)
    token_in, token_out = meta["path"]
    checks: dict[str, object] = {}
    try:
        addresses = [ROUTER, FACTORY, meta["pair"], token_in, token_out]
        for address in set(addresses):
            witness.ensure_code(bytes.fromhex(address[2:]), {})
        router_factory = word_address(call_at_parent(rpc, ROUTER, "0xc45a0155", witness))
        router_weth = word_address(call_at_parent(rpc, ROUTER, "0xad5c4648", witness))
        pair_factory = word_address(call_at_parent(rpc, meta["pair"], "0xc45a0155", witness))
        pair_token0 = word_address(call_at_parent(rpc, meta["pair"], "0x0dfe1681", witness))
        pair_token1 = word_address(call_at_parent(rpc, meta["pair"], "0xd21220a7", witness))
        token0, token1 = sorted([token_in, token_out])
        get_pair_data = "0xe6a43905" + token0[2:].rjust(64, "0") + token1[2:].rjust(64, "0")
        factory_pair = word_address(call_at_parent(rpc, FACTORY, get_pair_data, witness))
        checks.update(router_factory=router_factory, router_weth=router_weth, pair_factory=pair_factory,
                      pair_token0=pair_token0, pair_token1=pair_token1, factory_get_pair=factory_pair,
                      parent_state_root=root, pair_code_hash="0x" + witness.proof(bytes.fromhex(meta["pair"][2:]), [])[0].code_hash.hex())
        if router_factory != FACTORY or router_weth != WETH or pair_factory != FACTORY or factory_pair != meta["pair"].lower():
            raise ValueError("canonical Router02/V2 factory-pair relation mismatch")
        if {pair_token0, pair_token1} != set([token_in, token_out]):
            raise ValueError("pair token set does not match one-hop path")
        if checks["pair_code_hash"] != PAIR_CODE_HASH_REFERENCE:
            raise ValueError("pair runtime code differs from reviewed canonical reference")

        token_hashes = {}
        for address in sorted({token_in, token_out}):
            acct, _ = witness.proof(bytes.fromhex(address[2:]), [])
            token_hashes[address] = "0x" + acct.code_hash.hex()
        checks["token_runtime_code_hashes"] = token_hashes
        checks["token_source_references"] = {address: TOKEN_SOURCES[address] for address in sorted({token_in, token_out})}
        checks["token_registry_review"] = {
            address: {
                "expected_runtime_code_hash": TOKEN_CODE_HASHES[address],
                "transfer_review": TOKEN_REGISTRY[address]["transfer_review"],
                "source_snapshot_sha256": TOKEN_REGISTRY[address].get("source_page_sha256", TOKEN_REGISTRY[address].get("source_snapshot_sha256")),
            }
            for address in sorted({token_in, token_out})
        }
        for address, actual_hash in token_hashes.items():
            if actual_hash.lower() != TOKEN_CODE_HASHES[address]:
                raise ValueError(f"token runtime differs from source-reviewed registry for {address}")

        if USDC in {token_in, token_out}:
            if token_hashes.get(USDC) != USDC_PROXY_CODE_HASH:
                raise ValueError("USDC proxy code differs from reviewed parent implementation")
            slot = int(USDC_IMPLEMENTATION_SLOT, 16)
            response = witness.request("eth_getProof", [USDC, [USDC_IMPLEMENTATION_SLOT], witness.tag])
            witness.proof(bytes.fromhex(USDC[2:]), [slot])
            impl_value = quantity(response["storageProof"][0]["value"])
            impl = "0x" + impl_value.to_bytes(32, "big")[-20:].hex()
            witness.ensure_code(bytes.fromhex(impl[2:]), {})
            impl_account, _ = witness.proof(bytes.fromhex(impl[2:]), [])
            checks["usdc_implementation"] = impl
            checks["usdc_implementation_code_hash"] = "0x" + impl_account.code_hash.hex()
            checks["usdc_implementation_storage_slot"] = USDC_IMPLEMENTATION_SLOT
            if impl != USDC_IMPLEMENTATION or checks["usdc_implementation_code_hash"] != USDC_IMPLEMENTATION_CODE_HASH:
                raise ValueError("USDC implementation is not the source-reviewed FiatTokenV2 implementation")

        receipt = rpc.call("eth_getTransactionReceipt", [case["victim_tx"]])
        if not receipt or quantity(receipt.get("status", "0x0")) != 1:
            raise ValueError("victim receipt is not successful")
        swap = next((log for log in receipt.get("logs", [])
                     if log.get("address", "").lower() == meta["pair"]
                     and log.get("topics", [None])[0].lower() == SWAP_TOPIC), None)
        if swap is None:
            raise ValueError("victim receipt lacks the screened pair Swap event")
        data = bytes.fromhex(swap["data"][2:])
        amounts = [int.from_bytes(data[i:i+32], "big") for i in range(0, 128, 32)]
        output_index = 1 if pair_token0 == token_in else 0
        # token0 is the output token when the path ends in token0; map by path.
        output_amount = amounts[2] if token_out == pair_token0 else amounts[3]
        if meta.get("victim_method") == "swapExactTokensForETH":
            if token_out != WETH:
                raise ValueError("swapExactTokensForETH path does not end in canonical WETH")
            weth_transfer = next((log for log in receipt.get("logs", [])
                if log.get("address", "").lower() == WETH
                and log.get("topics", [None])[0].lower() == TRANSFER_TOPIC
                and len(log.get("topics", [])) >= 3
                and word_address(log["topics"][1]) == meta["pair"].lower()
                and word_address(log["topics"][2]) == ROUTER), None)
            withdrawal = next((log for log in receipt.get("logs", [])
                if log.get("address", "").lower() == WETH
                and log.get("topics", [None])[0].lower() == WETH_WITHDRAWAL_TOPIC
                and len(log.get("topics", [])) >= 2
                and word_address(log["topics"][1]) == ROUTER), None)
            if weth_transfer is None or int(weth_transfer["data"], 16) != output_amount:
                raise ValueError("pair-to-Router WETH Transfer does not match pair Swap output")
            if withdrawal is None or int(withdrawal["data"], 16) != output_amount:
                raise ValueError("Router WETH Withdrawal does not match pair Swap output")
            checks.update(victim_output_kind="native_eth_via_weth_withdrawal",
                          weth_pair_transfer_matches_swap=True, weth_withdrawal_matches_swap=True,
                          transfer_matches_swap=True)
        else:
            transfer = next((log for log in receipt.get("logs", [])
                if log.get("address", "").lower() == token_out
                and log.get("topics", [None])[0].lower() == TRANSFER_TOPIC
                and len(log.get("topics", [])) >= 3
                and word_address(log["topics"][1]) == meta["pair"].lower()
                and word_address(log["topics"][2]) == meta["recipient"].lower()), None)
            if transfer is None or int(transfer["data"], 16) != output_amount:
                raise ValueError("victim output Transfer does not match pair Swap event")
            checks.update(victim_output_kind="erc20_transfer",
                          transfer_matches_swap=True)
        checks.update(victim_receipt_status=1, victim_output_raw=str(output_amount),
                      all_parent_code_proofs_verified=True)
        witness_path = raw_dir / f"{case['case_id']}.witness.json"
        write_json(witness_path, witness.export())
        checks["witness_path"] = str(witness_path.relative_to(REPO))
        checks["witness_sha256"] = digest(witness_path)
        return dict(case_id=case["case_id"], gate_status="SCOPE_VERIFIED", reason_codes=[],
                    primary_stratum=meta["primary_stratum"], evidence=checks,
                    note="Scope only; original full-block replay is still required before any counterfactual.")
    except (RpcError, ReplayError, KeyError, IndexError, TypeError, ValueError) as exc:
        # Error strings originate in local validation; RPC server payloads are sanitized by RpcClient.
        witness_path = raw_dir / f"{case['case_id']}.witness.partial.json"
        try:
            write_json(witness_path, witness.export())
            checks["partial_witness_path"] = str(witness_path.relative_to(REPO))
            checks["partial_witness_sha256"] = digest(witness_path)
        except (OSError, ValueError):
            pass
        return dict(case_id=case["case_id"], gate_status="SCOPE_UNVERIFIED",
                    reason_codes=["SCOPE_EVIDENCE_INCOMPLETE"], primary_stratum=meta["primary_stratum"],
                    evidence=checks, detail=str(exc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--windows", type=int, default=10)
    parser.add_argument("--window-size", type=int, default=1000)
    parser.add_argument("--log-chunk-size", type=int, default=10,
                        help="blocks per eth_getLogs request (1-1000); recorded in the manifest")
    parser.add_argument("--lower-block", type=int, default=14_000_000)
    parser.add_argument("--upper-block-exclusive", type=int, default=15_500_000)
    parser.add_argument("--scope-per-stratum", type=int, default=10)
    parser.add_argument("--from-raw", type=Path, help="resume preprocessing from a completed raw-log directory")
    parser.add_argument("--scan-source-sha256", help="scanner SHA-256 recorded for already-collected raw logs")
    parser.add_argument("--no-scope", action="store_true")
    args = parser.parse_args()
    if args.lower_block < 12_965_000 or args.upper_block_exclusive > 15_537_394:
        raise SystemExit("The selected interval must be post-London and strictly pre-Merge")
    if not 1 <= args.log_chunk_size <= 1000:
        raise SystemExit("--log-chunk-size must be between 1 and 1000")
    windows = seeded_windows(args.seed, args.windows, args.window_size,
                             args.lower_block, args.upper_block_exclusive)
    rpc = rpc_pool(args.rpc_url)
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    scan_source_hash = args.scan_source_sha256 or source_hash
    if len(scan_source_hash) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in scan_source_hash):
        raise SystemExit("--scan-source-sha256 must be a 64-character hexadecimal SHA-256")
    known = known_transaction_hashes()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_public_rpc_v2_" + scan_source_hash[:8]
    if args.from_raw:
        raw_dir = args.from_raw.resolve()
        if not raw_dir.is_dir() or not raw_dir.is_relative_to(REPO / "data" / "raw"):
            raise SystemExit("--from-raw must point to a directory inside data/raw")
        run_id = raw_dir.name
        logs, window_records = [], []
        for path in sorted(raw_dir.glob("swap_logs_*_*.json")):
            try:
                _, _, from_text, to_text = path.stem.split("_")
                start, end = int(from_text), int(to_text)
                segment = json.loads(path.read_text(encoding="utf-8"))
            except (ValueError, OSError, json.JSONDecodeError):
                raise SystemExit(f"Invalid saved raw log file: {path.name}")
            if not isinstance(segment, list):
                raise SystemExit(f"Saved raw log file is not a list: {path.name}")
            logs.extend(segment)
            window_records.append(dict(from_block=start, to_block=end, swap_log_count=len(segment),
                                       raw_file=path.name, sha256=digest(path)))
        if not window_records:
            raise SystemExit("No swap_logs_<from>_<to>.json files found under --from-raw")
        windows = [(item["from_block"], item["to_block"]) for item in window_records]
        args.windows = len(windows)
        widths = {end - start + 1 for start, end in windows}
        args.window_size = next(iter(widths)) if len(widths) == 1 else None
        raw_dir.mkdir(parents=True, exist_ok=True)
    else:
        raw_dir = REPO / "data" / "raw" / run_id
        raw_dir.mkdir(parents=True, exist_ok=False)
        logs, window_records = [], []
        for start, end in windows:
            segment = []
            for chunk_start in range(start, end + 1, args.log_chunk_size):
                chunk_end = min(chunk_start + args.log_chunk_size - 1, end)
                result = rpc.call("eth_getLogs", [{"fromBlock": hex(chunk_start), "toBlock": hex(chunk_end),
                                                    "topics": [SWAP_TOPIC]}])
                if not isinstance(result, list):
                    raise SystemExit("RPC returned a non-list eth_getLogs result")
                segment.extend(result)
            name = f"swap_logs_{start}_{end}.json"
            path = raw_dir / name
            write_json(path, segment)
            window_records.append(dict(from_block=start, to_block=end, swap_log_count=len(segment),
                                       raw_file=name, sha256=digest(path)))
            logs.extend(segment)
    rpc_calls_before_processing = rpc.calls
    rows, blocks = make_candidate_rows(rpc, logs, scan_source_hash, known)
    rows.sort(key=lambda row: (row["metadata"]["primary_stratum"], row["case"]["block_number"], row["case"]["case_id"]))

    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + source_hash[:8]
    manifests = REPO / "data" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    pool_path = manifests / f"rpc-candidate-pool-{run_tag}.jsonl"
    strata_path = manifests / f"rpc-candidate-strata-{run_tag}.csv"
    scope_path = manifests / f"rpc-candidate-scope-{run_tag}.jsonl"
    with pool_path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row["case"], sort_keys=True, separators=(",", ":")) + "\n")
    with strata_path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["case_id", "block_number", "block_hash", "pair",
            "front_index", "victim_index", "back_index", "primary_stratum", "stratum_subtype",
            "background_same_pool_swap_count", "victim_method", "path", "scope_gate_status"])
        writer.writeheader()
        for row in rows:
            m, c = row["metadata"], row["case"]
            writer.writerow(dict(case_id=c["case_id"], block_number=c["block_number"], block_hash=c["block_hash"],
                pair=m["pair"], front_index=m["front_index"], victim_index=m["victim_index"],
                back_index=m["back_index"], primary_stratum=m["primary_stratum"],
                stratum_subtype=m["stratum_subtype"],
                background_same_pool_swap_count=m["background_same_pool_swap_count"],
                victim_method=m["victim_method"], path="->".join(m["path"]), scope_gate_status="NOT_RUN"))

    scope_rows = []
    if not args.no_scope:
        groups: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            groups[row["metadata"]["primary_stratum"]].append(row)
        selected = []
        for stratum in ("adjacent", "background_same_pool_swap", "disagreement_revert_ambiguous"):
            ordered = sorted(groups.get(stratum, []), key=lambda row: hashlib.sha256(
                f"{args.seed}:{row['case']['case_id']}".encode()).digest())
            selected.extend(ordered[:args.scope_per_stratum])
        for row in selected:
            scope_rows.append(run_scope_gate(rpc, row, raw_dir))
        with scope_path.open("x", encoding="utf-8", newline="\n") as stream:
            for result in scope_rows:
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
        status_by_case = {result["case_id"]: result["gate_status"] for result in scope_rows}
        rows_by_case = {row["case"]["case_id"]: row for row in rows}
        # Update the screening CSV with results from the deterministic scope sample.
        with strata_path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["case_id", "block_number", "block_hash", "pair",
                "front_index", "victim_index", "back_index", "primary_stratum", "stratum_subtype",
                "background_same_pool_swap_count", "victim_method", "path", "scope_gate_status"])
            writer.writeheader()
            for row in rows:
                m, c = row["metadata"], row["case"]
                writer.writerow(dict(case_id=c["case_id"], block_number=c["block_number"], block_hash=c["block_hash"],
                    pair=m["pair"], front_index=m["front_index"], victim_index=m["victim_index"],
                    back_index=m["back_index"], primary_stratum=m["primary_stratum"],
                    stratum_subtype=m["stratum_subtype"], background_same_pool_swap_count=m["background_same_pool_swap_count"],
                    victim_method=m["victim_method"], path="->".join(m["path"]),
                    scope_gate_status=status_by_case.get(c["case_id"], "NOT_SELECTED_FOR_SCOPE_GATE")))

    counts = defaultdict(int)
    for row in rows:
        counts[row["metadata"]["primary_stratum"]] += 1
    scope_counts = defaultdict(int)
    for item in scope_rows:
        scope_counts[item["gate_status"]] += 1
    manifest = dict(
        run_id=run_id,
        source="Ethereum mainnet public execution-layer JSON-RPC eth_getLogs, eth_getBlockByNumber, eth_getTransactionReceipt",
        source_hosts=rpc.source,
        scanner_sha256=scan_source_hash,
        preprocessing_script_sha256=source_hash,
        block_window_sampling=dict(seed=args.seed, lower_block=args.lower_block,
            upper_block_exclusive=args.upper_block_exclusive, window_count=args.windows,
            window_size=args.window_size, windows=[dict(from_block=a, to_block=b) for a,b in windows]),
        log_filter=dict(topic0=SWAP_TOPIC, addresses="all; candidate victim must call canonical Router02 with a one-hop route over reviewed tokens",
                        chunk_size_blocks=args.log_chunk_size),
        source_labels_used=False,
        known_seed_role_hashes_excluded=sorted(known),
        logs_count=len(logs), blocks_with_three_same_pair_swap_transactions=blocks,
        candidate_count=len(rows), strata=dict(counts), scope_sample_seed=args.seed,
        scope_sample_limit_per_stratum=args.scope_per_stratum, scope_gate_counts=dict(scope_counts),
        scope_gate_executed=not args.no_scope, rpc_calls=rpc.calls-rpc_calls_before_processing,
        raw_dir=str(raw_dir.relative_to(REPO)), raw_window_files=window_records,
        candidate_pool_path=str(pool_path.relative_to(REPO)), candidate_pool_sha256=digest(pool_path),
        strata_path=str(strata_path.relative_to(REPO)), strata_sha256=digest(strata_path),
        scope_results_path=str(scope_path.relative_to(REPO)) if not args.no_scope else None,
        scope_results_sha256=digest(scope_path) if scope_path.exists() else None,
        limitations=["Swap-event/Router02 rule creates candidates, not ground truth labels.",
            "Roles are deterministic outer-bracketing hypotheses and do not identify common ownership or intent.",
            "Scope was checked only on a deterministic stratified subsample; no full-block original replay or counterfactual was run.",
            "A candidate outside the deterministic scope sample remains NOT_SELECTED_FOR_SCOPE_GATE.",
            "Public RPC responses can change availability; raw responses and parent-root proof witnesses are checksummed locally."],
    )
    manifest_path = manifests / f"rpc-candidate-run-{run_tag}.json"
    write_json(manifest_path, manifest)
    raw_manifest = raw_dir / "manifest.json"
    # A raw directory may be reprocessed several times (for example, once for
    # candidate extraction and later for scope). Keep its first manifest immutable.
    if not raw_manifest.exists():
        write_json(raw_manifest, dict(**manifest, manifest_file=str(manifest_path.relative_to(REPO)),
                                     manifest_sha256=digest(manifest_path)))
    print(json.dumps(dict(manifest= str(manifest_path.relative_to(REPO)),
        candidates=len(rows), strata=dict(counts), scope_results=dict(scope_counts),
        raw_data=raw_dir.relative_to(REPO).as_posix(), rpc_calls=manifest["rpc_calls"]), indent=2))


if __name__ == "__main__":
    main()
