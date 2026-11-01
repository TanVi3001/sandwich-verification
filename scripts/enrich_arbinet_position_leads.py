"""Enrich ArbiNet positional leads with exact routes and same-pair Swap logs.

This remains a candidate screen: source labels are detector nominations, and
the output does not establish scope, ownership, a sandwich, or harm.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import time
import uuid
import urllib.error
import urllib.request
from pathlib import Path

from audit_arbinet_tensor_dataset import _digest


DEFAULT_RPC = "https://ethereum.publicnode.com"
ROUTER02 = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
SWAP_TOPIC = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"
PATH_ARGUMENT = {
    "0x38ed1739": 2,
    "0x7ff36ab5": 1,
    "0x18cbafe5": 2,
    "0x5c11d795": 2,
    "0xb6f9de95": 1,
    "0x791ac947": 2,
}
MIN_OUT_ARGUMENT = {
    "0x38ed1739": 1,
    "0x7ff36ab5": 0,
    "0x18cbafe5": 1,
    "0x5c11d795": 1,
    "0xb6f9de95": 0,
    "0x791ac947": 1,
}
LEGACY_REVIEWED_CORE_TOKENS = {
    "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2":
        "0xd0a06b12ac47863b5c7be4185c2deaad1c61557033f56c7d4ea74429cbb25e23",
}


def _token_review_basis(row: dict):
    if row.get("source_verified") and row.get("parent_latest_runtime_matches"):
        return "explicit_source_and_parent_runtime_flags"
    address = row.get("address", "").lower()
    source_evidence = (row.get("source_evidence") or "").lower()
    if (address in LEGACY_REVIEWED_CORE_TOKENS
            and row.get("expected_runtime_code_hash", "").lower()
            == LEGACY_REVIEWED_CORE_TOKENS[address]
            and "existing reviewed core-token source registry" in source_evidence
            and "parent-state code proofs" in source_evidence
            and row.get("transfer_review")):
        return "legacy_core_registry_transfer_review_and_parent_proof_record"
    return None


def _write_json(path: Path, value: dict):
    temporary = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_text(json.dumps(value) + "\n", encoding="utf-8")
        for attempt in range(6):
            try:
                temporary.replace(path)
                break
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        temporary.unlink(missing_ok=True)


def _rpc(url: str, method: str, params: list):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "method": method, "params": params}).encode()
    request = urllib.request.Request(
        url, data=payload,
        headers={"User-Agent": "research-audit/1.0", "Content-Type": "application/json"},
    )
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                envelope = json.load(response)
            if envelope.get("error"):
                raise RuntimeError(f"{method} RPC error {envelope['error'].get('code')}")
            return envelope["result"]
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
            time.sleep(2 ** attempt)


def _block(block_number: int, url: str):
    result = _rpc(url, "eth_getBlockByNumber", [hex(block_number), True])
    if result is None or int(result["number"], 16) != block_number:
        raise ValueError(f"Full block not found or wrong number: {block_number}")
    return result


def _receipt(tx_hash: str, url: str):
    result = _rpc(url, "eth_getTransactionReceipt", [tx_hash])
    if result is None:
        raise ValueError(f"Receipt not found: {tx_hash}")
    return result


def _decode_route(tx_input: str):
    try:
        raw = bytes.fromhex(tx_input.removeprefix("0x"))
        selector = "0x" + raw[:4].hex()
        if selector not in PATH_ARGUMENT:
            return {"selector": selector, "route_decoded": False}
        args = raw[4:]
        min_arg = MIN_OUT_ARGUMENT[selector]
        if len(args) < 32 * (min_arg + 1):
            raise ValueError("Truncated amountOutMin argument")
        offset_start = 32 * PATH_ARGUMENT[selector]
        if len(args) < offset_start + 32:
            raise ValueError("Truncated path offset")
        path_offset = int.from_bytes(args[offset_start:offset_start + 32], "big")
        if path_offset % 32 or len(args) < path_offset + 32:
            raise ValueError("Invalid or truncated path offset")
        length = int.from_bytes(args[path_offset:path_offset + 32], "big")
        if not 2 <= length <= 8:
            raise ValueError(f"Unexpected Router02 path length {length}")
        path = []
        for index in range(length):
            start = path_offset + 32 * (index + 1)
            word = args[start:start + 32]
            if len(word) != 32 or word[:12] != bytes(12):
                raise ValueError("Truncated or non-canonical address in path")
            path.append("0x" + word[-20:].hex())
        minimum = int.from_bytes(args[32 * min_arg:32 * (min_arg + 1)], "big")
        return {"selector": selector, "route_decoded": True, "path": path,
                "hop_count": len(path) - 1, "amount_out_min_raw": minimum}
    except (ValueError, IndexError) as error:
        return {"selector": "0x" + (tx_input[2:10] if tx_input.startswith("0x") else "")[:8].lower(),
                "route_decoded": False, "route_decode_error": str(error)}


def _swap_pairs(receipt: dict):
    pairs = []
    for log in receipt.get("logs", []):
        topics = [topic.lower() for topic in log.get("topics", [])]
        if topics and topics[0] == SWAP_TOPIC:
            pairs.append(log["address"].lower())
    return sorted(set(pairs))


def _validated_tx(tx: dict, tx_hash: str, block_number: int):
    if tx["hash"].lower() != tx_hash.lower() or int(tx["blockNumber"], 16) != block_number:
        raise ValueError("Transaction hash/block mismatch")
    return int(tx["transactionIndex"], 16)


def _validated_receipt(receipt: dict, tx: dict, block_number: int):
    if (receipt["transactionHash"].lower() != tx["hash"].lower()
            or int(receipt["blockNumber"], 16) != block_number
            or receipt["blockHash"].lower() != tx["blockHash"].lower()
            or int(receipt["transactionIndex"], 16) != int(tx["transactionIndex"], 16)):
        raise ValueError("Receipt transaction/block/index mismatch")
    return {"status": int(receipt["status"], 16), "swap_pairs": _swap_pairs(receipt)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample_manifest", type=Path)
    parser.add_argument("block_screen_manifest", type=Path)
    parser.add_argument("--rpc-url", default=DEFAULT_RPC)
    parser.add_argument("--block-rpc-url", default="https://ethereum.publicnode.com")
    parser.add_argument("--registry", type=Path,
                        default=Path("data/manifests/token-scope-registry-2026-11-01.4.json"))
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--selection", choices=("all", "nearest-same-target"), default="all",
                        help="Enrich every position lead or only those whose nearest source-positive neighbors share a destination")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.workers <= 12:
        parser.error("--workers must be between 1 and 12")

    sample = json.loads(args.sample_manifest.read_text(encoding="utf-8"))
    screen = json.loads(args.block_screen_manifest.read_text(encoding="utf-8"))
    registry = json.loads(args.registry.read_text(encoding="utf-8"))
    if (screen.get("sample_manifest_sha256") != _digest(args.sample_manifest)
            or screen.get("dataset_sha256") != sample.get("dataset_sha256")):
        raise ValueError("Sample and full-block screen manifests do not match")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    reviewed_tokens = {}
    for row in registry.get("tokens", []):
        basis = _token_review_basis(row)
        if basis:
            reviewed_tokens[row["address"].lower()] = basis
    selected = []
    same_target_count = 0
    for lead in screen["position_only_router02_leads"]:
        before = lead["suspect_before_candidates"][-1]
        after = lead["suspect_after_candidates"][0]
        same_target = bool(before.get("to") and before["to"].lower() == after.get("to", "").lower())
        same_target_count += same_target
        if args.selection == "all" or same_target:
            selected.append({"lead": lead, "before": before, "after": after,
                             "nearest_source_transactions_same_target": same_target})

    requested_hashes = sorted({row[key]["tx_hash"].lower()
                               for row in selected for key in ("before", "after")}
                              | {row["lead"]["victim_candidate"]["tx_hash"].lower() for row in selected})
    needed_blocks = sorted({row["lead"]["block_number"] for row in selected})
    checkpoint_path = args.out.with_suffix(args.out.suffix + ".checkpoint")
    checkpoint_identity = {
        "sample_manifest_sha256": _digest(args.sample_manifest),
        "block_screen_manifest_sha256": _digest(args.block_screen_manifest),
        "token_registry_sha256": _digest(args.registry),
    }
    if checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if any(checkpoint.get(key) != value for key, value in checkpoint_identity.items()):
            raise ValueError("Checkpoint inputs differ from current manifests")
    else:
        checkpoint = {**checkpoint_identity, "transactions": {}, "receipts": {}}

    tx_by_hash = {key.lower(): value for key, value in checkpoint["transactions"].items()}
    found_blocks = {int(tx["blockNumber"], 16) for tx in tx_by_hash.values()}
    missing_blocks = [number for number in needed_blocks if number not in found_blocks]
    if missing_blocks:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(_block, number, args.block_rpc_url): number
                       for number in missing_blocks}
            for future in concurrent.futures.as_completed(futures):
                number, block = futures[future], future.result()
                expected_hashes = {row["lead"]["block_hash"].lower() for row in selected
                                   if row["lead"]["block_number"] == number}
                if expected_hashes != {block["hash"].lower()}:
                    raise ValueError(f"Block hash mismatch at {number}")
                for tx in block["transactions"]:
                    if tx["hash"].lower() in requested_hashes:
                        tx_by_hash[tx["hash"].lower()] = tx
                checkpoint["transactions"] = tx_by_hash
                _write_json(checkpoint_path, checkpoint)
    if set(requested_hashes) != set(tx_by_hash):
        raise ValueError("One or more lead transactions were absent from their checked full block")
    receipt_by_hash = {key.lower(): value for key, value in checkpoint["receipts"].items()}
    missing_receipts = [tx_hash for tx_hash in requested_hashes if tx_hash not in receipt_by_hash]
    if missing_receipts:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(_receipt, tx_hash, args.rpc_url): tx_hash
                       for tx_hash in missing_receipts}
            for future in concurrent.futures.as_completed(futures):
                tx_hash, receipt = futures[future], future.result()
                receipt_by_hash[tx_hash] = receipt
                checkpoint["receipts"] = receipt_by_hash
                _write_json(checkpoint_path, checkpoint)

    results = []
    for item in selected:
        lead, before, after = item["lead"], item["before"], item["after"]
        number = lead["block_number"]
        victim_hash = lead["victim_candidate"]["tx_hash"].lower()
        role_records = {"before": before, "victim": lead["victim_candidate"], "after": after}
        group = {role: tx_by_hash[record["tx_hash"].lower()]
                 for role, record in role_records.items()}
        indexes = {role: _validated_tx(tx, role_records[role]["tx_hash"], number)
                   for role, tx in group.items()}
        for role, tx in group.items():
            expected_sender = role_records[role].get("sender")
            expected_to = role_records[role].get("to")
            if expected_sender and tx["from"].lower() != expected_sender.lower():
                raise ValueError(f"Source sender mismatch for {role} transaction")
            if expected_to and (tx.get("to") or "").lower() != expected_to.lower():
                raise ValueError(f"Source destination mismatch for {role} transaction")
        if not indexes["before"] < indexes["victim"] < indexes["after"]:
            raise ValueError(f"Lead ordering mismatch at block {number}")
        route = _decode_route(group["victim"].get("input", "0x"))
        if group["victim"].get("to", "").lower() != ROUTER02:
            raise ValueError("Victim candidate no longer targets canonical Router02")
        observations = {role: _validated_receipt(receipt_by_hash[tx["hash"].lower()], tx, number)
                        for role, tx in group.items()}
        same_pool = sorted(set(observations["before"]["swap_pairs"])
                           & set(observations["victim"]["swap_pairs"])
                           & set(observations["after"]["swap_pairs"]))
        route_tokens = route.get("path", [])
        token_review = {token: token in reviewed_tokens for token in route_tokens}
        token_review_basis = {token: reviewed_tokens.get(token) for token in route_tokens}
        results.append({
            "block_number": number,
            "block_hash": lead["block_hash"],
            "source_positive_before": {"tx_hash": before["tx_hash"], "index": indexes["before"],
                                       "sender": before["sender"], "to": before["to"]},
            "victim": {"tx_hash": victim_hash, "index": indexes["victim"],
                       "sender": group["victim"]["from"].lower(), "to": ROUTER02,
                       **route},
            "source_positive_after": {"tx_hash": after["tx_hash"], "index": indexes["after"],
                                      "sender": after["sender"], "to": after["to"]},
            "nearest_source_transactions_same_target": item["nearest_source_transactions_same_target"],
            "receipt_observations": observations,
            "same_pair_swap_addresses": same_pool,
            "route_tokens_source_runtime_reviewed": token_review,
            "route_token_review_basis": token_review_basis,
            "all_route_tokens_source_runtime_reviewed": bool(route_tokens) and all(token_review.values()),
            "same_pair_swap_pattern": bool(same_pool),
            "scope_gate_passed": False,
            "scope_gate_note": "Pair factory/runtime proof and transaction original replay still required.",
        })

    result = {
        "schema_version": "arbinet-router-lead-enrichment-v1",
        "source_repository": screen["source_repository"],
        "source_commit": screen["source_commit"],
        "dataset_sha256": screen["dataset_sha256"],
        "selection_seed": sample["selection_seed"],
        "enrichment_selection_rule": args.selection,
        "sample_manifest_sha256": _digest(args.sample_manifest),
        "block_screen_manifest_sha256": _digest(args.block_screen_manifest),
        "token_registry_path": str(args.registry).replace("\\", "/"),
        "token_registry_sha256": _digest(args.registry),
        "enrichment_script_sha256": _digest(Path(__file__)),
        "rpc_endpoint": args.rpc_url,
        "block_rpc_endpoint": args.block_rpc_url,
        "position_lead_count": len(screen["position_only_router02_leads"]),
        "nearest_same_target_lead_count": same_target_count,
        "enriched_lead_count": len(results),
        "same_pair_swap_pattern_count": sum(row["same_pair_swap_pattern"] for row in results),
        "same_target_same_pair_swap_pattern_count": sum(row["same_pair_swap_pattern"] and row["nearest_source_transactions_same_target"] for row in results),
        "one_hop_same_pair_swap_pattern_count": sum(row["same_pair_swap_pattern"] and row["victim"].get("hop_count") == 1 for row in results),
        "one_hop_same_pair_with_reviewed_tokens_count": sum(row["same_pair_swap_pattern"] and row["victim"].get("hop_count") == 1 and row["all_route_tokens_source_runtime_reviewed"] for row in results),
        "scope_prefilter_run": True,
        "scope_gate_run": False,
        "scope_gate_pass_count": 0,
        "original_replay_run": False,
        "counterfactual_run": False,
        "human_label_status": "PENDING_TWO_INDEPENDENT_REVIEWERS",
        "confirmatory_eligible": False,
        "leads": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    checkpoint_path.unlink(missing_ok=True)
    print(json.dumps({key: result[key] for key in (
        "enriched_lead_count", "nearest_same_target_lead_count", "same_pair_swap_pattern_count",
        "one_hop_same_pair_swap_pattern_count", "one_hop_same_pair_with_reviewed_tokens_count",
        "scope_gate_pass_count")}, indent=2))
    print("manifest", args.out)


if __name__ == "__main__":
    main()
