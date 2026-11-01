"""Build and scope-screen a reproducible pre-Merge Uniswap V2 candidate pool.

The source is Ethereum's public execution history, not an MEV detector. A
three-swap bracket is only a candidate-generation rule; it does not establish
attack roles, ownership, intent, or ground truth.
"""
from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
import csv
import hashlib
from itertools import combinations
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
from sandwich_verification.replay.ethereum import fork_name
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
LONDON_FORK_BLOCK = 12_965_000
UNISWAP_V2_FACTORY_DEPLOYMENT_BLOCK = 10_000_835
USDC_IMPLEMENTATION_SLOT = "0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3"
USDC_PROXY_CODE_HASH = "0xd80d4b7c890cb9d6a4893e6b52bc34b56b25335cb13716e0d1d31383e6b41505"
USDC_IMPLEMENTATION = "0xb7277a6e95992041568d9391d09d0122023778a2"
USDC_IMPLEMENTATION_CODE_HASH = "0x6585b3e681cfbce2d13afdb0454af969e56e1bcc874f5445defd939a81d578d3"
PAIR_CODE_HASH_REFERENCE = "0x5b83bdbcc56b2e630f2807bbadd2b0c21619108066b92a58de081261089e9ce5"
TOKEN_SCOPE_REGISTRY_PATH = REPO / "data" / "manifests" / "token-scope-registry.json"


def sampling_cohort_for(lower_block: int, upper_block_exclusive: int) -> str:
    """Validate a V2-era pre-Merge interval and identify its fork cohort."""
    if (lower_block < UNISWAP_V2_FACTORY_DEPLOYMENT_BLOCK
            or upper_block_exclusive > FIRST_POS_BLOCK
            or lower_block >= upper_block_exclusive):
        raise ValueError(
            "The selected interval must start at/after the Uniswap V2 mainnet factory "
            "deployment and end before the first post-Merge block"
        )
    if lower_block < LONDON_FORK_BLOCK < upper_block_exclusive:
        raise ValueError("Keep pre-London and post-London scans in separate sampling cohorts")
    return "pre_london_exploratory" if lower_block < LONDON_FORK_BLOCK else "post_london"


def load_token_registry() -> dict[str, dict]:
    value = json.loads(TOKEN_SCOPE_REGISTRY_PATH.read_text(encoding="utf-8"))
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
HOLDOUT_SCOPE_EXCLUDED_TOKENS = {
    USDC: "TOKEN_HAS_ADMIN_PAUSE_AND_BLACKLIST_CONTROLS",
}
HOLDOUT_TOKENS = set(TOKEN_REGISTRY) - set(HOLDOUT_SCOPE_EXCLUDED_TOKENS)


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
        self.retries = 0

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
                transient = "(code 429)" in str(exc) or "transport or JSON error" in str(exc)
                if not transient or attempt == 4:
                    raise
                self.retries += 1
                time.sleep(min(2 ** attempt, 16))

    def call(self, method, params):
        return self._run(lambda: self.rpc.call(method, params))

    def call_batch(self, calls):
        return self._run(lambda: self.rpc.call_batch(calls))


def seeded_windows(seed: int, count: int, width: int, lower: int, upper_exclusive: int,
                   excluded_ranges: list[tuple[int, int]] | None = None):
    rng = random.Random(seed)
    max_start = upper_exclusive - width
    if count < 1 or width < 1 or max_start < lower:
        raise ValueError("Invalid sampling window bounds")

    def merge_ranges(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
        merged: list[tuple[int, int]] = []
        for start, end in sorted((int(a), int(b)) for a, b in ranges if int(a) <= int(b)):
            if merged and start <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], end))
            else:
                merged.append((start, end))
        return merged

    blocked = merge_ranges([
        (max(lower, start), min(upper_exclusive - 1, end))
        for start, end in (excluded_ranges or [])
        if end >= lower and start < upper_exclusive
    ])
    if width == 1:
        # For single-block windows, sequentially rebuilding every allowed
        # interval for each draw is quadratic when the range is fragmented by
        # many earlier scans. A uniform sample of integer offsets from the
        # remaining blocks has the same without-replacement distribution.
        available_ranges: list[tuple[int, int]] = []
        cursor = lower
        for start, end in blocked:
            start, end = max(lower, start), min(max_start, end)
            if cursor < start:
                available_ranges.append((cursor, start - 1))
            cursor = max(cursor, end + 1)
        if cursor <= max_start:
            available_ranges.append((cursor, max_start))
        cumulative_sizes: list[int] = []
        available_count = 0
        for start, end in available_ranges:
            available_count += end - start + 1
            cumulative_sizes.append(available_count)
        if count > available_count:
            raise ValueError("Could not draw non-overlapping windows")
        offsets = sorted(rng.sample(range(available_count), count))
        windows = []
        for offset in offsets:
            range_index = bisect_right(cumulative_sizes, offset)
            preceding = cumulative_sizes[range_index - 1] if range_index else 0
            start, _ = available_ranges[range_index]
            block = start + offset - preceding
            windows.append((block, block))
        return windows

    # A blocked block interval [a,b] forbids every window start in
    # [a-width+1,b]. Build the initial available-start ranges, then keep their
    # counts in a segment tree. A random rank selects uniformly among all
    # currently legal starts; clearing [start-width+1,start+width-1] removes
    # starts whose windows would overlap the selected one. This is the same
    # sequential distribution and consumes one rng.randrange draw per window,
    # while avoiding repeated sorting/merging of every prior interval.
    invalid_starts = merge_ranges([
        (max(lower, start - width + 1), min(max_start, end))
        for start, end in blocked
        if end >= lower and start <= max_start + width - 1
    ])
    allowed_starts: list[tuple[int, int]] = []
    cursor = lower
    for start, end in invalid_starts:
        if cursor < start:
            allowed_starts.append((cursor, start - 1))
        cursor = max(cursor, end + 1)
    if cursor <= max_start:
        allowed_starts.append((cursor, max_start))

    start_count = max_start - lower + 1
    tree_size = 1 << (start_count - 1).bit_length()
    tree = array("I", [0]) * (2 * tree_size)
    for start, end in allowed_starts:
        first = tree_size + start - lower
        last = tree_size + end - lower + 1
        for leaf in range(first, last):
            tree[leaf] = 1
    for node in range(tree_size - 1, 0, -1):
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def clear_start_range(node: int, left: int, right: int, query_left: int,
                          query_right: int) -> None:
        if query_right <= left or right <= query_left or tree[node] == 0:
            return
        if query_left <= left and right <= query_right:
            tree[node] = 0
            return
        middle = (left + right) // 2
        clear_start_range(node * 2, left, middle, query_left, query_right)
        clear_start_range(node * 2 + 1, middle, right, query_left, query_right)
        tree[node] = tree[node * 2] + tree[node * 2 + 1]

    def select_start(rank: int) -> int:
        node, left, right = 1, 0, tree_size
        while right - left > 1:
            middle = (left + right) // 2
            left_count = tree[node * 2]
            if rank < left_count:
                node, right = node * 2, middle
            else:
                rank -= left_count
                node, left = node * 2 + 1, middle
        return left

    selected: list[tuple[int, int]] = []
    for _ in range(count):
        available_count = tree[1]
        if available_count == 0:
            raise ValueError("Could not draw non-overlapping windows")
        start_index = select_start(rng.randrange(available_count))
        candidate = lower + start_index
        selected.append((candidate, candidate + width - 1))
        clear_start_range(
            1,
            0,
            tree_size,
            max(0, start_index - width + 1),
            min(start_count, start_index + width),
        )

    return sorted(selected)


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
        if amount_in <= 0 or path[0] not in HOLDOUT_TOKENS or path[1] not in HOLDOUT_TOKENS:
            return None
        return dict(selector=selector, method=method, path=path, token_in=path[0], token_out=path[1],
                    recipient=recipient, amount_in_raw=str(amount_in))
    except (ValueError, TypeError, OverflowError):
        return None


def reviewed_pair_catalog(rpc) -> dict[str, tuple[str, str]]:
    """Resolve canonical Uniswap V2 pairs for currently scope-eligible tokens.

    This is an early candidate-frame filter. The later scope gate still proves
    the factory/pair relation and code against each candidate's parent root.
    """
    tokens = sorted(HOLDOUT_TOKENS)
    pairs = list(combinations(tokens, 2))
    requests = []
    selector = "e6a43905"  # UniswapV2Factory.getPair(address,address)
    for token_a, token_b in pairs:
        calldata = "0x" + selector + token_a[2:].rjust(64, "0") + token_b[2:].rjust(64, "0")
        requests.append(("eth_call", [{"to": FACTORY, "data": calldata}, "latest"]))
    catalog: dict[str, tuple[str, str]] = {}
    for offset in range(0, len(requests), 100):
        results = rpc.call_batch(requests[offset:offset + 100])
        for token_pair, result in zip(pairs[offset:offset + 100], results):
            address = word_address(result)
            if address != "0x" + "0" * 40:
                catalog[address] = token_pair
    return catalog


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
                         pair_catalog: dict[str, tuple[str, str]], source_hash: str,
                         seen_victims: set[tuple[int, str]]) -> list[dict]:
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
            if not victim or set(victim["path"]) != set(pair_catalog.get(pair, ())):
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
                sampling_group=("pre_london_exploratory"
                                if block_no < LONDON_FORK_BLOCK else "outside_detector"),
                intervention_spec_version="remove-suspects-v1",
                victim_tx=tx_hash,
                suspected_attacker_txs=[front["tx_hash"], back["tx_hash"]],
                block_hash=block_hash,
                block_number=block_no,
                parent_hash=parent_hash,
                hardfork=f"{fork_name(block_no)} pre-Merge",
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


def make_candidate_rows(rpc, logs: list[dict], source_hash: str, exclusions: set[str],
                        reviewed_catalog: dict[str, tuple[str, str]], excluded_pools: set[str]):
    pair_catalog = {address: pair for address, pair in reviewed_catalog.items()
                    if address not in excluded_pools}
    grouped: dict[tuple[int, str], dict[int, dict]] = defaultdict(dict)
    for log in logs:
        if not isinstance(log, dict) or not log.get("removed", False) is False:
            continue
        try:
            block_no = quantity(log["blockNumber"])
            tx_index = quantity(log["transactionIndex"])
            pair = log["address"].lower()
            if pair not in pair_catalog:
                continue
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
                                              pair_catalog, source_hash, seen_victims))
    return rows, len(block_numbers), reviewed_catalog, pair_catalog


def word_address(result: str) -> str:
    return "0x" + result[-40:].lower()


def call_at_parent(rpc, to: str, data: str, witness: Witness) -> str:
    return rpc.call("eth_call", [{"to": to, "data": data}, witness.tag])


def persist_witness(path: Path, payload: dict) -> Path:
    """Preserve prior witness files and reuse an identical parent-root cache."""
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if existing == payload:
            return path
        cache_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()[:12]
        path = path.with_name(f"{path.stem}-{cache_hash}{path.suffix}")
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if existing != payload:
            raise ValueError(f"Witness cache name collision: {path.name}")
        return path
    write_json(path, payload)
    return path


def run_scope_gate(rpc, row: dict, raw_dir: Path) -> dict:
    case = row["case"]
    meta = row["metadata"]
    excluded_tokens = sorted(set(meta.get("path", [])) & set(HOLDOUT_SCOPE_EXCLUDED_TOKENS))
    if excluded_tokens:
        return dict(case_id=case["case_id"], gate_status="REJECTED",
                    reason_codes=["TOKEN_OUTSIDE_FROZEN_SCOPE"],
                    primary_stratum=meta["primary_stratum"],
                    evidence={"excluded_tokens": excluded_tokens,
                              "exclusion_reasons": {address: HOLDOUT_SCOPE_EXCLUDED_TOKENS[address]
                                                    for address in excluded_tokens}})
    block = rpc.call("eth_getBlockByHash", [case["block_hash"], False])
    parent = rpc.call("eth_getBlockByHash", [case["parent_hash"], False])
    if (not block or not parent or block.get("parentHash", "").lower() != case["parent_hash"]
            or quantity(block["number"]) != case["block_number"]
            or quantity(block.get("difficulty", "0x0")) == 0):
        return dict(case_id=case["case_id"], gate_status="REJECTED", reason_codes=["NOT_PREMERGE_OR_PARENT_MISMATCH"])
    root = parent.get("stateRoot")
    full_witness_path = raw_dir / f"{case['case_id']}.witness.json"
    partial_witness_path = raw_dir / f"{case['case_id']}.witness.partial.json"
    cache_path = full_witness_path if full_witness_path.exists() else partial_witness_path
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else None
    witness = Witness(case["parent_hash"], root, cache=cache, rpc=rpc, max_calls=80)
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
        witness_path = persist_witness(full_witness_path, witness.export())
        checks["witness_path"] = str(witness_path.relative_to(REPO))
        checks["witness_sha256"] = digest(witness_path)
        return dict(case_id=case["case_id"], gate_status="SCOPE_VERIFIED", reason_codes=[],
                    primary_stratum=meta["primary_stratum"], evidence=checks,
                    note="Scope only; original full-block replay is still required before any counterfactual.")
    except (RpcError, ReplayError, KeyError, IndexError, TypeError, ValueError) as exc:
        # Error strings originate in local validation; RPC server payloads are sanitized by RpcClient.
        witness_path = partial_witness_path
        try:
            witness_path = persist_witness(witness_path, witness.export())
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
    parser.add_argument("--rpc-batch-size", type=int,
                        help="read-only JSON-RPC requests per batch (1-100); on resume, overrides the saved size")
    parser.add_argument("--lower-block", type=int, default=14_000_000)
    parser.add_argument("--upper-block-exclusive", type=int, default=15_500_000)
    parser.add_argument("--scope-per-stratum", type=int, default=10)
    parser.add_argument("--from-raw", type=Path, help="resume preprocessing from a completed raw-log directory")
    parser.add_argument("--resume-raw", type=Path,
                        help="complete missing seeded windows in an existing checkpoint directory")
    parser.add_argument("--scan-source-sha256", help="scanner SHA-256 recorded for already-collected raw logs")
    parser.add_argument("--scope-case-ids", type=Path,
                        help="JSONL selection key; scope-gate only these post-leakage selected cases")
    parser.add_argument("--exclude-pools-file", type=Path,
                        help="JSON manifest with a pool_addresses list to exclude before fetching full blocks")
    parser.add_argument("--exclude-scan-manifest", type=Path, action="append", default=[],
                        help="prior candidate-run manifest whose sampled block windows must be avoided; repeatable")
    parser.add_argument("--no-scope", action="store_true")
    args = parser.parse_args()
    requested_rpc_batch_size = args.rpc_batch_size
    if args.rpc_batch_size is None:
        args.rpc_batch_size = 20
    rpc_batch_size_history = [args.rpc_batch_size]
    if args.from_raw and args.resume_raw:
        raise SystemExit("Use only one of --from-raw or --resume-raw")
    if args.no_scope and args.scope_case_ids:
        raise SystemExit("--no-scope cannot be combined with --scope-case-ids")
    try:
        sampling_cohort = sampling_cohort_for(args.lower_block, args.upper_block_exclusive)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    if not 1 <= args.log_chunk_size <= 1000:
        raise SystemExit("--log-chunk-size must be between 1 and 1000")
    if not 1 <= args.rpc_batch_size <= 100:
        raise SystemExit("--rpc-batch-size must be between 1 and 100")
    if args.exclude_scan_manifest and (args.from_raw or args.resume_raw):
        raise SystemExit("--exclude-scan-manifest is only valid for a new raw scan")
    excluded_scan_inputs = []
    excluded_ranges = []
    for manifest_path in args.exclude_scan_manifest:
        resolved = manifest_path.resolve()
        if not resolved.is_file():
            raise SystemExit(f"--exclude-scan-manifest does not exist: {manifest_path}")
        try:
            prior = json.loads(resolved.read_text(encoding="utf-8"))
            prior_windows = prior["block_window_sampling"]["windows"]
            parsed_ranges = [(int(item["from_block"]), int(item["to_block"])) for item in prior_windows]
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Invalid prior scan manifest {manifest_path}: {exc}")
        parsed_ranges = [(max(start, args.lower_block), min(end, args.upper_block_exclusive - 1))
                         for start, end in parsed_ranges
                         if end >= args.lower_block and start < args.upper_block_exclusive and end >= start]
        excluded_ranges.extend(parsed_ranges)
        excluded_scan_inputs.append(dict(path=str(resolved.relative_to(REPO)), sha256=digest(resolved),
                                         window_count=len(parsed_ranges)))
    merged_excluded_ranges: list[tuple[int, int]] = []
    for start, end in sorted(set(excluded_ranges)):
        if merged_excluded_ranges and start <= merged_excluded_ranges[-1][1] + 1:
            previous_start, previous_end = merged_excluded_ranges[-1]
            merged_excluded_ranges[-1] = (previous_start, max(previous_end, end))
        else:
            merged_excluded_ranges.append((start, end))
    excluded_ranges = merged_excluded_ranges
    windows = seeded_windows(args.seed, args.windows, args.window_size,
                             args.lower_block, args.upper_block_exclusive, excluded_ranges)
    rpc = rpc_pool(args.rpc_url)
    rpc_calls_at_start = rpc.calls
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    scan_source_hash = args.scan_source_sha256 or source_hash
    if len(scan_source_hash) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in scan_source_hash):
        raise SystemExit("--scan-source-sha256 must be a 64-character hexadecimal SHA-256")
    known = known_transaction_hashes()
    excluded_pools = set()
    if args.exclude_pools_file:
        exclusion_path = args.exclude_pools_file.resolve()
        if not exclusion_path.is_file():
            raise SystemExit("--exclude-pools-file must point to an existing JSON manifest")
        exclusion_manifest = json.loads(exclusion_path.read_text(encoding="utf-8"))
        pool_addresses = exclusion_manifest.get("pool_addresses") if isinstance(exclusion_manifest, dict) else None
        if not isinstance(pool_addresses, list) or any(not isinstance(value, str) for value in pool_addresses):
            raise SystemExit("Pool exclusion manifest must contain a pool_addresses string list")
        excluded_pools = {value.lower() for value in pool_addresses}
        if any(len(value) != 42 or not value.startswith("0x") for value in excluded_pools):
            raise SystemExit("Pool exclusions contain a malformed address")
    reviewed_catalog = reviewed_pair_catalog(rpc)
    pair_catalog = {address: pair for address, pair in reviewed_catalog.items()
                    if address not in excluded_pools}
    raw_address_filter = sorted(pair_catalog) if args.exclude_pools_file else None
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_public_rpc_v2_" + scan_source_hash[:8]

    def fetch_window_segments(batch_windows: list[tuple[int, int]]) -> list[list[dict]]:
        segments: list[list[dict]] = [[] for _ in batch_windows]
        requests: list[tuple[str, list]] = []
        references: list[tuple[int, int, int]] = []
        for window_index, (start, end) in enumerate(batch_windows):
            for chunk_start in range(start, end + 1, args.log_chunk_size):
                chunk_end = min(chunk_start + args.log_chunk_size - 1, end)
                request = {"fromBlock": hex(chunk_start), "toBlock": hex(chunk_end),
                           "topics": [SWAP_TOPIC]}
                if raw_address_filter is not None:
                    request["address"] = raw_address_filter
                requests.append(("eth_getLogs", [request]))
                references.append((window_index, chunk_start, chunk_end))
        for offset in range(0, len(requests), args.rpc_batch_size):
            call_batch = requests[offset:offset + args.rpc_batch_size]
            try:
                if len(call_batch) == 1:
                    results = [rpc.call(*call_batch[0])]
                else:
                    results = rpc.call_batch(call_batch)
            except RpcError:
                # Some public endpoints reject a batch or impose a smaller
                # limit. Individual read-only retries preserve the same sample.
                results = [rpc.call(method, params) for method, params in call_batch]
            for reference, result in zip(references[offset:offset + len(call_batch)], results, strict=True):
                if not isinstance(result, list):
                    raise SystemExit("RPC returned a non-list eth_getLogs result")
                window_index, _, _ = reference
                segments[window_index].extend(result)
        return segments

    current_fetch_address_filter = raw_address_filter if raw_address_filter is not None else "all"

    def write_raw_checkpoint(records: list[dict], status: str = "RAW_SCAN_IN_PROGRESS") -> None:
        checkpoint_path = raw_dir / "checkpoint.json"
        current_sampling_cohort = sampling_cohort_for(args.lower_block, args.upper_block_exclusive)
        checkpoint_path.write_text(json.dumps(dict(
            status=status, run_id=run_id,
            block_window_sampling=dict(seed=args.seed, lower_block=args.lower_block,
                upper_block_exclusive=args.upper_block_exclusive, window_count=args.windows,
                window_size=args.window_size, sampling_cohort=current_sampling_cohort,
                windows=[dict(from_block=a, to_block=b) for a, b in windows]),
            excluded_scan_manifests=excluded_scan_inputs,
            log_filter=dict(topic0=SWAP_TOPIC, addresses=current_fetch_address_filter,
                requested_chunk_size_blocks=args.log_chunk_size,
                rpc_batch_size=args.rpc_batch_size,
                rpc_batch_size_history=rpc_batch_size_history,
                actual_chunk_sizes_blocks=sorted({item["fetch_chunk_size_blocks"] for item in records
                                                  if item.get("fetch_chunk_size_blocks") is not None})),
            raw_dir=str(raw_dir.relative_to(REPO)), raw_window_files=records,
            completed_window_count=len(records), total_window_count=len(windows)),
            indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.from_raw:
        raw_dir = args.from_raw.resolve()
        if not raw_dir.is_dir() or not raw_dir.is_relative_to(REPO / "data" / "raw"):
            raise SystemExit("--from-raw must point to a directory inside data/raw")
        run_id = raw_dir.name
        logs, window_records = [], []
        prior_manifest = raw_dir / "manifest.json"
        if not prior_manifest.exists():
            prior_manifest = raw_dir / "checkpoint.json"
        prior_chunk_size = None
        prior_window_filters = {}
        saved_windows = None
        if prior_manifest.exists():
            try:
                prior_raw = json.loads(prior_manifest.read_text(encoding="utf-8"))
                sampling = prior_raw.get("block_window_sampling", {})
                saved_windows = sampling.get("windows")
                if isinstance(saved_windows, list) and saved_windows:
                    args.seed = int(sampling["seed"])
                    args.lower_block = int(sampling["lower_block"])
                    args.upper_block_exclusive = int(sampling["upper_block_exclusive"])
                    sampling_cohort = sampling_cohort_for(args.lower_block, args.upper_block_exclusive)
                    args.windows = int(sampling.get("window_count", len(saved_windows)))
                    args.window_size = sampling.get("window_size")
                    excluded_scan_inputs = prior_raw.get("excluded_scan_manifests", [])
                prior_chunk_size = (prior_raw.get("log_filter", {}).get("chunk_size_blocks")
                                    or prior_raw.get("log_filter", {}).get("requested_chunk_size_blocks"))
                saved_batch_size = int(prior_raw.get("log_filter", {}).get("rpc_batch_size", 1))
                if requested_rpc_batch_size is None:
                    args.rpc_batch_size = saved_batch_size
                rpc_batch_size_history = list(prior_raw.get("log_filter", {}).get(
                    "rpc_batch_size_history", [saved_batch_size]))
                if not rpc_batch_size_history or rpc_batch_size_history[-1] != args.rpc_batch_size:
                    rpc_batch_size_history.append(args.rpc_batch_size)
                prior_window_filters.update({item["raw_file"]: item.get("fetch_address_filter", "all")
                    for item in prior_raw.get("raw_window_files", []) if item.get("raw_file")})
            except (OSError, json.JSONDecodeError):
                prior_chunk_size = None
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
                                       fetch_chunk_size_blocks=prior_chunk_size,
                                       fetch_address_filter=prior_window_filters.get(path.name, "all"),
                                       raw_file=path.name, sha256=digest(path)))
        if not window_records:
            raise SystemExit("No swap_logs_<from>_<to>.json files found under --from-raw")
        windows = [(item["from_block"], item["to_block"]) for item in window_records]
        if isinstance(saved_windows, list) and saved_windows:
            saved_ranges = [(int(item["from_block"]), int(item["to_block"])) for item in saved_windows]
            if windows != saved_ranges:
                raise SystemExit("Saved raw log files do not match the original sampled-window plan")
        args.windows = len(windows)
        if args.window_size is None:
            widths = {end - start + 1 for start, end in windows}
            args.window_size = next(iter(widths)) if len(widths) == 1 else None
        raw_dir.mkdir(parents=True, exist_ok=True)
    elif args.resume_raw:
        raw_dir = args.resume_raw.resolve()
        if not raw_dir.is_dir() or not raw_dir.is_relative_to(REPO / "data" / "raw"):
            raise SystemExit("--resume-raw must point to a directory inside data/raw")
        run_id = raw_dir.name
        prior_manifest_path = raw_dir / "manifest.json"
        if not prior_manifest_path.exists():
            prior_manifest_path = raw_dir / "checkpoint.json"
        prior_chunk_size = None
        prior_window_sizes = {}
        prior_window_filters = {}
        if prior_manifest_path.exists():
            try:
                prior_manifest = json.loads(prior_manifest_path.read_text(encoding="utf-8"))
                sampling = prior_manifest.get("block_window_sampling", {})
                saved_windows = sampling.get("windows")
                if not isinstance(saved_windows, list) or not saved_windows:
                    raise SystemExit("Resume checkpoint has no saved sampled-window plan")
                windows = [(int(item["from_block"]), int(item["to_block"])) for item in saved_windows]
                args.seed = int(sampling["seed"])
                args.lower_block = int(sampling["lower_block"])
                args.upper_block_exclusive = int(sampling["upper_block_exclusive"])
                sampling_cohort = sampling_cohort_for(args.lower_block, args.upper_block_exclusive)
                args.windows = len(windows)
                widths = {end - start + 1 for start, end in windows}
                args.window_size = next(iter(widths)) if len(widths) == 1 else None
                excluded_scan_inputs = prior_manifest.get("excluded_scan_manifests", [])
                prior_chunk_size = (prior_manifest.get("log_filter", {}).get("chunk_size_blocks")
                                    or prior_manifest.get("log_filter", {}).get("requested_chunk_size_blocks"))
                saved_batch_size = int(prior_manifest.get("log_filter", {}).get("rpc_batch_size", 1))
                if requested_rpc_batch_size is None:
                    args.rpc_batch_size = saved_batch_size
                rpc_batch_size_history = list(prior_manifest.get("log_filter", {}).get(
                    "rpc_batch_size_history", [saved_batch_size]))
                if not rpc_batch_size_history or rpc_batch_size_history[-1] != args.rpc_batch_size:
                    rpc_batch_size_history.append(args.rpc_batch_size)
                prior_filter = prior_manifest.get("log_filter", {}).get("addresses", "all")
                if prior_filter != current_fetch_address_filter:
                    raise SystemExit("Resume pool/address filter differs from the saved raw checkpoint")
                prior_window_sizes.update({item["raw_file"]: item.get("fetch_chunk_size_blocks")
                    for item in prior_manifest.get("raw_window_files", []) if item.get("raw_file")})
                prior_window_filters.update({item["raw_file"]: item.get("fetch_address_filter", "all")
                    for item in prior_manifest.get("raw_window_files", []) if item.get("raw_file")})
            except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                raise SystemExit(f"Cannot resume from an invalid sampled-window checkpoint: {exc}")
        for manifest_path in sorted((REPO / "data" / "manifests").glob("rpc-candidate-run-*.json")):
            try:
                prior_run = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if prior_run.get("raw_dir") != str(raw_dir.relative_to(REPO)):
                continue
            prior_window_sizes.update({item["raw_file"]: item.get("fetch_chunk_size_blocks")
                for item in prior_run.get("raw_window_files", []) if item.get("raw_file")})
            prior_window_filters.update({item["raw_file"]: item.get("fetch_address_filter", "all")
                for item in prior_run.get("raw_window_files", []) if item.get("raw_file")})
        expected_names = {f"swap_logs_{start}_{end}.json" for start, end in windows}
        present_names = {path.name for path in raw_dir.glob("swap_logs_*_*.json")}
        if not present_names.issubset(expected_names):
            raise SystemExit("Checkpoint contains windows that do not match the requested seed/bounds")
        logs, window_records = [], []
        record_by_name = {}
        missing_windows = []
        for start, end in windows:
            name = f"swap_logs_{start}_{end}.json"
            path = raw_dir / name
            if path.exists():
                try:
                    segment = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    raise SystemExit(f"Invalid saved raw log file: {name}")
                if not isinstance(segment, list):
                    raise SystemExit(f"Saved raw log file is not a list: {name}")
                fetch_chunk_size = prior_window_sizes.get(name, prior_chunk_size)
                fetch_address_filter = prior_window_filters.get(name, "UNKNOWN_CHECKPOINT_METADATA")
                record_by_name[name] = dict(from_block=start, to_block=end, swap_log_count=len(segment),
                    fetch_chunk_size_blocks=fetch_chunk_size, fetch_address_filter=fetch_address_filter,
                    raw_file=name, sha256=digest(path))
                logs.extend(segment)
            else:
                missing_windows.append((start, end, name))
        for offset in range(0, len(missing_windows), args.rpc_batch_size):
            batch = missing_windows[offset:offset + args.rpc_batch_size]
            segments = fetch_window_segments([(start, end) for start, end, _ in batch])
            for (start, end, name), segment in zip(batch, segments, strict=True):
                path = raw_dir / name
                write_json(path, segment)
                record_by_name[name] = dict(from_block=start, to_block=end, swap_log_count=len(segment),
                    fetch_chunk_size_blocks=args.log_chunk_size,
                    fetch_address_filter=current_fetch_address_filter, raw_file=name, sha256=digest(path))
                logs.extend(segment)
            window_records = [record_by_name[f"swap_logs_{start}_{end}.json"]
                              for start, end in windows if f"swap_logs_{start}_{end}.json" in record_by_name]
            write_raw_checkpoint(window_records)
        window_records = [record_by_name[f"swap_logs_{start}_{end}.json"] for start, end in windows]
        args.windows = len(windows)
    else:
        raw_dir = REPO / "data" / "raw" / run_id
        raw_dir.mkdir(parents=True, exist_ok=False)
        logs, window_records = [], []
        write_raw_checkpoint(window_records)
        for offset in range(0, len(windows), args.rpc_batch_size):
            batch = windows[offset:offset + args.rpc_batch_size]
            segments = fetch_window_segments(batch)
            for (start, end), segment in zip(batch, segments, strict=True):
                name = f"swap_logs_{start}_{end}.json"
                path = raw_dir / name
                write_json(path, segment)
                window_records.append(dict(from_block=start, to_block=end, swap_log_count=len(segment),
                    fetch_chunk_size_blocks=args.log_chunk_size,
                    fetch_address_filter=current_fetch_address_filter,
                    raw_file=name, sha256=digest(path)))
                logs.extend(segment)
            write_raw_checkpoint(window_records)
    write_raw_checkpoint(window_records, status="RAW_SCAN_COMPLETE")
    rows, blocks, _, pair_catalog = make_candidate_rows(
        rpc, logs, scan_source_hash, known, reviewed_catalog, excluded_pools)
    rows.sort(key=lambda row: (row["metadata"]["primary_stratum"], row["case"]["block_number"], row["case"]["case_id"]))

    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + source_hash[:8]
    manifests = REPO / "data" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    scanner_snapshot_path = REPO / "data" / "research" / "scanner-source-snapshots" / f"screen_public_rpc_candidates_{run_tag}.py"
    scanner_snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    scanner_snapshot_path.write_bytes(Path(__file__).read_bytes())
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
        if args.scope_case_ids:
            selection_path = args.scope_case_ids.resolve()
            if not selection_path.is_file():
                raise SystemExit("--scope-case-ids must point to a JSONL selection file")
            selected_ids = {
                json.loads(line)["case_id"] for line in selection_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
            rows_by_id = {row["case"]["case_id"]: row for row in rows}
            missing_ids = selected_ids - set(rows_by_id)
            if missing_ids:
                raise SystemExit("Selection contains cases missing from candidate frame: " + ", ".join(sorted(missing_ids)))
            selected = [rows_by_id[case_id] for case_id in sorted(selected_ids)]
        else:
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
    token_registry_document = json.loads(TOKEN_SCOPE_REGISTRY_PATH.read_text(encoding="utf-8"))
    sampling_cohort = sampling_cohort_for(args.lower_block, args.upper_block_exclusive)
    manifest = dict(
        run_id=run_id,
        source="Ethereum mainnet public execution-layer JSON-RPC eth_getLogs, eth_getBlockByNumber, eth_getTransactionReceipt",
        source_hosts=rpc.source,
        scanner_sha256=scan_source_hash,
        preprocessing_script_sha256=source_hash,
        preprocessing_script_snapshot=dict(path=scanner_snapshot_path.relative_to(REPO).as_posix(),
            sha256=digest(scanner_snapshot_path)),
        token_scope_registry=dict(path=TOKEN_SCOPE_REGISTRY_PATH.relative_to(REPO).as_posix(),
            sha256=digest(TOKEN_SCOPE_REGISTRY_PATH),
            registry_version=token_registry_document.get("registry_version"),
            token_count=len(TOKEN_REGISTRY)),
        block_window_sampling=dict(seed=args.seed, lower_block=args.lower_block,
            upper_block_exclusive=args.upper_block_exclusive, window_count=args.windows,
            window_size=args.window_size, sampling_cohort=sampling_cohort,
            windows=[dict(from_block=a, to_block=b) for a,b in windows]),
        excluded_scan_manifests=excluded_scan_inputs,
        log_filter=dict(topic0=SWAP_TOPIC, addresses=current_fetch_address_filter,
                        address_filter_applies_to="newly fetched windows; each raw_window_files entry records its actual filter",
                        requested_chunk_size_blocks=args.log_chunk_size,
            rpc_batch_size=args.rpc_batch_size,
            rpc_batch_size_history=rpc_batch_size_history,
                        actual_chunk_sizes_blocks=sorted({item["fetch_chunk_size_blocks"] for item in window_records
                                                          if item.get("fetch_chunk_size_blocks") is not None})),
        pair_prefilter=dict(factory=FACTORY, method="getPair(address,address) at latest state",
            eligible_tokens=sorted(HOLDOUT_TOKENS), excluded_tokens=HOLDOUT_SCOPE_EXCLUDED_TOKENS,
            reviewed_pair_count=len(reviewed_catalog),
            excluded_pilot_pool_count=len(set(reviewed_catalog) & excluded_pools),
            excluded_pilot_pool_addresses=sorted(set(reviewed_catalog) & excluded_pools),
            candidate_pair_count=len(pair_catalog),
            pair_catalog=[dict(pair=pair, token_a=token_pair[0], token_b=token_pair[1])
                          for pair, token_pair in sorted(pair_catalog.items())]),
        pilot_pool_exclusion=dict(path=str(args.exclude_pools_file.resolve().relative_to(REPO))
                                  if args.exclude_pools_file else None,
                                  sha256=digest(args.exclude_pools_file) if args.exclude_pools_file else None,
                                  requested_pool_count=len(excluded_pools)),
        source_labels_used=False,
        known_seed_role_hashes_excluded=sorted(known),
        logs_count=len(logs), blocks_with_three_same_pair_swap_transactions=blocks,
        candidate_count=len(rows), strata=dict(counts), scope_sample_seed=args.seed,
        scope_sample_limit_per_stratum=args.scope_per_stratum, scope_gate_counts=dict(scope_counts),
        scope_case_ids_file=str(args.scope_case_ids.resolve().relative_to(REPO)) if args.scope_case_ids else None,
        scope_gate_executed=not args.no_scope, rpc_calls=rpc.calls-rpc_calls_at_start,
        rpc_retries=rpc.retries,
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
