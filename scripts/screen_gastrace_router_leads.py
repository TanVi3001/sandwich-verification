"""Canonical-RPC screen for GasTrace Router02 transaction nominations.

This script turns explorer leads into source-nominated structural candidates
only. It does not run a scope gate, original replay, counterfactual, or label.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

import screen_public_rpc_candidates as scanner  # noqa: E402
from sandwich_verification.ingest.manifest import write_json  # noqa: E402
from sandwich_verification.ingest.rpc import RpcError  # noqa: E402

DEFAULT_LEADS = REPO / "data/research/candidate-sources/gastrace-figshare-v1/router-swap-leads.jsonl"
DEFAULT_POOL_EXCLUSIONS = REPO / "data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261101-v8.json"
ZERO_ADDRESS = "0x" + "0" * 40


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantity(value: str | int | None) -> int:
    if isinstance(value, int):
        return value
    if not isinstance(value, str):
        raise ValueError(f"not an RPC quantity: {value!r}")
    return int(value, 16)


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"expected a JSON object at {path}:{line_number}")
        rows.append(row)
    return rows


def batched(rpc, calls: list[tuple[str, list]], size: int) -> list:
    results = []
    for offset in range(0, len(calls), size):
        batch = calls[offset:offset + size]
        try:
            current = rpc.call_batch(batch)
        except RpcError:
            current = [rpc.call(method, params) for method, params in batch]
        if len(current) != len(batch):
            raise RuntimeError("RPC batch returned an unexpected result count")
        results.extend(current)
    return results


def get_pair_calldata(token_a: str, token_b: str) -> str:
    first, second = sorted((token_a.lower(), token_b.lower()))
    return "0xe6a43905" + first[2:].rjust(64, "0") + second[2:].rjust(64, "0")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--lead-frame", type=Path, default=DEFAULT_LEADS)
    parser.add_argument("--pool-exclusions", type=Path, default=DEFAULT_POOL_EXCLUSIONS)
    parser.add_argument("--rpc-batch-size", type=int, default=20)
    parser.add_argument("--out-dir", type=Path, help="new output directory; defaults to a timestamped data/raw directory")
    args = parser.parse_args()
    if not 1 <= args.rpc_batch_size <= 50:
        parser.error("--rpc-batch-size must be between 1 and 50")

    leads_path = args.lead_frame.resolve()
    exclusions_path = args.pool_exclusions.resolve()
    leads = read_jsonl(leads_path)
    if not leads:
        raise SystemExit("lead frame is empty")
    source_accounts = {row["source_account"].lower() for row in leads}
    lead_by_hash = {row["tx_hash"].lower(): row for row in leads}
    if len(lead_by_hash) != len(leads):
        raise SystemExit("lead frame has duplicate transaction hashes")

    exclusion_doc = json.loads(exclusions_path.read_text(encoding="utf-8"))
    excluded_pools = {address.lower() for address in exclusion_doc.get("pool_addresses", [])}
    rpc = scanner.rpc_pool(args.rpc_url)
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")
    rpc_calls_start = rpc.calls

    # Verify explorer-nominated transaction hashes and receipts against mainnet.
    lookup_calls: list[tuple[str, list]] = []
    lookup_order: list[tuple[str, str]] = []
    for tx_hash in sorted(lead_by_hash):
        lookup_calls.extend([
            ("eth_getTransactionByHash", [tx_hash]),
            ("eth_getTransactionReceipt", [tx_hash]),
        ])
        lookup_order.extend(((tx_hash, "transaction"), (tx_hash, "receipt")))
    lookup_results = batched(rpc, lookup_calls, args.rpc_batch_size)
    observations: dict[str, dict] = {tx_hash: {} for tx_hash in lead_by_hash}
    for (tx_hash, kind), result in zip(lookup_order, lookup_results, strict=True):
        observations[tx_hash][kind] = result

    canonical_leads: dict[str, dict] = {}
    lead_status_counts: dict[str, int] = defaultdict(int)
    for tx_hash, nomination in lead_by_hash.items():
        tx, receipt = observations[tx_hash].get("transaction"), observations[tx_hash].get("receipt")
        status = "CANONICAL_MATCHED"
        reasons = []
        if not isinstance(tx, dict) or not isinstance(receipt, dict):
            status = "RPC_LOOKUP_INCOMPLETE"
            reasons.append("TRANSACTION_OR_RECEIPT_MISSING")
        else:
            try:
                canonical_number = quantity(tx.get("blockNumber"))
                canonical_index = quantity(tx.get("transactionIndex"))
                receipt_number = quantity(receipt.get("blockNumber"))
                receipt_index = quantity(receipt.get("transactionIndex"))
                receipt_status = quantity(receipt.get("status", "0x0"))
                decoded = scanner.decode_router_swap(tx)
            except (TypeError, ValueError, OverflowError):
                canonical_number = canonical_index = receipt_number = receipt_index = -1
                receipt_status = -1
                decoded = None
            comparisons = {
                "hash_match": tx.get("hash", "").lower() == tx_hash,
                "block_match": canonical_number == nomination["block_number"],
                "index_match": canonical_index == nomination["transaction_index"],
                "sender_match": tx.get("from", "").lower() == nomination["source_account"].lower(),
                "receipt_block_match": receipt_number == canonical_number,
                "receipt_index_match": receipt_index == canonical_index,
                "receipt_hash_match": receipt.get("transactionHash", "").lower() == tx_hash,
                "receipt_block_hash_match": receipt.get("blockHash", "").lower() == tx.get("blockHash", "").lower(),
                "router_match": tx.get("to", "").lower() == scanner.ROUTER,
                "decoded_method_match": bool(decoded and decoded["method"] == nomination["method"]),
                "decoded_path_match": bool(decoded and decoded["path"] == nomination["path"]),
                "decoded_amount_match": bool(decoded and decoded["amount_in_raw"] == nomination["amount_in_raw"]),
            }
            reasons.extend(key.upper() for key, value in comparisons.items() if not value)
            if reasons:
                status = "CANONICAL_MISMATCH"
            elif receipt_status != 1:
                status = "ORIGINAL_REVERTED"
                reasons.append("CANONICAL_RECEIPT_STATUS_NOT_SUCCESS")
            observations[tx_hash]["comparisons"] = comparisons
            observations[tx_hash]["receipt_status"] = receipt_status
            observations[tx_hash]["block_hash"] = tx.get("blockHash")
            observations[tx_hash]["canonical_transaction_index"] = canonical_index
            observations[tx_hash]["canonical_block_number"] = canonical_number
            observations[tx_hash]["canonical_pair_path"] = decoded["path"] if decoded else None
        observations[tx_hash]["status"] = status
        observations[tx_hash]["reason_codes"] = reasons
        lead_status_counts[status] += 1
        if status == "CANONICAL_MATCHED":
            canonical_leads[tx_hash] = observations[tx_hash]

    # Resolve the canonical V2 pair at each candidate block's parent state.
    pair_requests = []
    pair_keys = []
    for tx_hash, nomination in canonical_leads.items():
        block_number = nomination["canonical_block_number"]
        token_a, token_b = sorted(nomination["canonical_pair_path"])
        key = (block_number - 1, token_a, token_b)
        if key not in pair_keys:
            pair_keys.append(key)
            pair_requests.append(("eth_call", [{"to": scanner.FACTORY, "data": get_pair_calldata(token_a, token_b)}, hex(block_number - 1)]))
    pair_results = batched(rpc, pair_requests, args.rpc_batch_size)
    pair_by_parent_and_tokens = {
        key: scanner.word_address(result).lower()
        for key, result in zip(pair_keys, pair_results, strict=True)
    }
    pair_for_lead = {}
    for tx_hash, nomination in canonical_leads.items():
        block_number = nomination["canonical_block_number"]
        token_a, token_b = sorted(nomination["canonical_pair_path"])
        pair_for_lead[tx_hash] = pair_by_parent_and_tokens[(block_number - 1, token_a, token_b)]

    # Read pool Swap logs only for canonical, successful source nominations.
    log_keys = sorted({
        (canonical_leads[tx_hash]["canonical_block_number"], pair_for_lead[tx_hash])
        for tx_hash in canonical_leads
        if pair_for_lead[tx_hash] != ZERO_ADDRESS and pair_for_lead[tx_hash] not in excluded_pools
    })
    log_calls = [(
        "eth_getLogs",
        [{"fromBlock": hex(block_number), "toBlock": hex(block_number), "address": pair,
          "topics": [scanner.SWAP_TOPIC]}],
    ) for block_number, pair in log_keys]
    log_results = batched(rpc, log_calls, args.rpc_batch_size)
    pools_by_block: dict[int, list[tuple[str, list[dict]]]] = defaultdict(list)
    pool_log_counts = {}
    for key, result in zip(log_keys, log_results, strict=True):
        block_number, pair = key
        valid_logs = [log for log in result if isinstance(log, dict)
                      and log.get("address", "").lower() == pair
                      and isinstance(log.get("topics"), list) and log["topics"]
                      and log["topics"][0].lower() == scanner.SWAP_TOPIC
                      and quantity(log.get("blockNumber", "0x0")) == block_number]
        swaps = []
        for log in valid_logs:
            index = quantity(log.get("transactionIndex", "0x0"))
            swaps.append({"index": index, "tx_hash": log["transactionHash"].lower(), "log": log})
        swaps.sort(key=lambda entry: entry["index"])
        pool_log_counts[f"{block_number}:{pair}"] = len(swaps)
        if len(swaps) >= 3:
            pools_by_block[block_number].append((pair, swaps))

    for tx_hash, pair in pair_for_lead.items():
        nomination = lead_by_hash[tx_hash]
        block_number = canonical_leads[tx_hash]["canonical_block_number"]
        observations[tx_hash]["canonical_pair_address"] = pair
        observations[tx_hash]["pool_excluded_by_prior_manifest"] = pair in excluded_pools
        observations[tx_hash]["same_pair_swap_log_count_in_block"] = pool_log_counts.get(
            f"{block_number}:{pair}", 0
        )

    # Full block inputs are fetched only where a nominated pair has a possible bracket.
    block_numbers = sorted(pools_by_block)
    block_calls = [("eth_getBlockByNumber", [hex(number), True]) for number in block_numbers]
    block_results = batched(rpc, block_calls, args.rpc_batch_size)
    block_by_number = {}
    for number, block in zip(block_numbers, block_results, strict=True):
        if not isinstance(block, dict) or quantity(block.get("number", "0x0")) != number:
            continue
        block_by_number[number] = block

    known = scanner.known_transaction_hashes()
    scanner_hash = hashlib.sha256(Path(scanner.__file__).read_bytes()).hexdigest()
    candidate_rows = []
    structural_rows = []
    seen_victims: set[tuple[int, str]] = set()
    for block_number, pools in sorted(pools_by_block.items()):
        block = block_by_number.get(block_number)
        if not block:
            continue
        pair_catalog = {
            pair: next(tuple(sorted(canonical_leads[tx_hash]["canonical_pair_path"]))
                       for tx_hash in canonical_leads if pair_for_lead[tx_hash] == pair)
            for pair, _ in pools
        }
        rows = scanner.candidates_from_block(block_number, pools, block, known, pair_catalog,
                                             scanner_hash, seen_victims)
        ordered = block.get("transactions", [])
        for row in rows:
            case, metadata = row["case"], row["metadata"]
            suspect_hashes = [value.lower() for value in case["suspected_attacker_txs"]]
            source_suspects = [value for value in suspect_hashes if value in lead_by_hash]
            if not source_suspects:
                continue
            if metadata["pair"] in excluded_pools:
                continue
            front_tx = ordered[metadata["front_index"]]
            victim_tx = ordered[metadata["victim_index"]]
            back_tx = ordered[metadata["back_index"]]
            signers = [front_tx["from"].lower(), victim_tx["from"].lower(), back_tx["from"].lower()]
            source_accounts_for_case = sorted({lead_by_hash[value]["source_account"].lower()
                                               for value in source_suspects})
            case["candidate_source"] = "GasTrace Figshare v1 account nomination plus canonical Ethereum Router02/V2 Swap-log structure"
            case["note"] += " At least one deterministic outer-leg transaction hash was nominated by a GasTrace-reported account; this is a role hypothesis, not ground truth."
            flat = {
                "case_id": case["case_id"],
                "block_number": case["block_number"],
                "block_hash": case["block_hash"],
                "parent_hash": case["parent_hash"],
                "pair": metadata["pair"],
                "signers": signers,
                "role_hashes": [suspect_hashes[0], case["victim_tx"].lower(), suspect_hashes[1]],
                "victim_transaction_hash": case["victim_tx"].lower(),
                "gastrace_suspect_hashes": source_suspects,
                "gastrace_reported_accounts": source_accounts_for_case,
                "case": case,
                "metadata": metadata,
                "scope_gate_status": "NOT_RUN",
                "original_replay_status": "NOT_RUN",
            }
            structural_rows.append(flat)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_gastrace_rpc_screen"
    out_dir = args.out_dir.resolve() if args.out_dir else REPO / "data/raw" / run_id
    out_dir.mkdir(parents=True, exist_ok=False)
    lead_audit = {
        "schema_version": "gastrace-canonical-lead-audit-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "lead_frame_path": leads_path.relative_to(REPO).as_posix(),
        "lead_frame_sha256": sha256(leads_path),
        "pool_exclusions_path": exclusions_path.relative_to(REPO).as_posix(),
        "pool_exclusions_sha256": sha256(exclusions_path),
        "rpc_source": rpc.source,
        "chain_id": 1,
        "lead_count": len(leads),
        "lead_status_counts": dict(sorted(lead_status_counts.items())),
        "per_lead": observations,
        "pair_resolution_counts": {
            "canonical_pair_nonzero": sum(value != ZERO_ADDRESS for value in pair_for_lead.values()),
            "prior_pool_excluded": sum(value in excluded_pools for value in pair_for_lead.values()),
            "zero_at_parent": sum(value == ZERO_ADDRESS for value in pair_for_lead.values()),
        },
        "pair_log_counts": pool_log_counts,
        "blocks_with_at_least_three_same_pair_swaps": len(pools_by_block),
        "structural_candidate_count_with_gastrace_outer_leg": len(structural_rows),
        "rpc_calls": rpc.calls - rpc_calls_start,
        "rpc_bytes_received": rpc.bytes_received,
        "scanner_sha256": scanner_hash,
        "screen_script_sha256": sha256(Path(__file__).resolve()),
        "warning": "Canonical identity and receipt checks do not establish canonical pair/runtime scope, connected-component independence, replay match, victim harm, attacker profit, intent, or labels. No original replay or counterfactual was run by this script.",
    }
    lead_audit_path = out_dir / "canonical-lead-audit.json"
    candidate_path = out_dir / "structural-candidates.jsonl"
    write_json(lead_audit_path, lead_audit)
    with candidate_path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in structural_rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "schema_version": "gastrace-canonical-screen-summary-v1",
        "lead_audit_path": lead_audit_path.relative_to(REPO).as_posix(),
        "lead_audit_sha256": sha256(lead_audit_path),
        "structural_candidate_frame_path": candidate_path.relative_to(REPO).as_posix(),
        "structural_candidate_frame_sha256": sha256(candidate_path),
        "structural_candidate_count": len(structural_rows),
        "unique_source_accounts_in_leads": len(source_accounts),
        "scope_gate_status": "NOT_RUN",
        "original_replay_status": "NOT_RUN",
        "counterfactual_status": "NOT_RUN",
    }
    write_json(out_dir / "screen-summary.json", summary)
    print(json.dumps({"output_dir": out_dir.relative_to(REPO).as_posix(), **summary,
                      "lead_status_counts": dict(sorted(lead_status_counts.items())),
                      "blocks_with_three_swaps": len(pools_by_block),
                      "rpc_calls": lead_audit["rpc_calls"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
