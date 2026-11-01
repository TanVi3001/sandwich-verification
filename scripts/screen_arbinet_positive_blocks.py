"""Screen a deterministic ArbiNet positive-hash sample for V2 Router02 victims.

This is a lead screen only. It does not establish a sandwich, scope, or label.
Every full block is fetched independently from a read-only Ethereum RPC and
source-positive transaction hashes are matched against the complete local
ArbiNet label file before positional candidates are emitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

from audit_arbinet_tensor_dataset import SOURCE_COMMIT, _read_rows, _digest


ROUTER02 = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
EXACT_INPUT_SELECTORS = {
    "0x38ed1739",  # swapExactTokensForTokens
    "0x7ff36ab5",  # swapExactETHForTokens
    "0x18cbafe5",  # swapExactTokensForETH
    "0x5c11d795",  # swapExactTokensForTokensSupportingFeeOnTransferTokens
    "0xb6f9de95",  # swapExactETHForTokensSupportingFeeOnTransferTokens
    "0x791ac947",  # swapExactTokensForETHSupportingFeeOnTransferTokens
}


def _rpc(url, method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request(
        url, data=payload,
        headers={"User-Agent": "research-audit/1.0", "Content-Type": "application/json"},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            time.sleep(2 ** attempt)
    if "error" in result:
        raise RuntimeError(f"{method} RPC error {result['error'].get('code')}")
    return result["result"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("sample_manifest", type=Path)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    root_name, rows, label_counts, _ = _read_rows(args.dataset)
    positive_hashes = {row["tx_hash"] for row in rows if row["source_label"] == 1}
    sample_manifest = json.loads(args.sample_manifest.read_text(encoding="utf-8"))
    block_numbers = sorted({row["block_number"] for row in sample_manifest["positive_lookup_results"]
                            if isinstance(row.get("block_number"), int)})
    checkpoint_path = args.out.with_suffix(args.out.suffix + ".checkpoint")
    if checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if checkpoint.get("sample_manifest_sha256") != _digest(args.sample_manifest):
            raise ValueError("Checkpoint belongs to a different sample manifest")
        blocks = checkpoint["blocks"]
    else:
        blocks = []
    completed = {row["block_number"] for row in blocks}
    source_block_matches = 0
    positional_candidates = []
    for block_row in blocks:
        source_block_matches += len(block_row["source_positive_transactions"])
        positional_candidates.extend(block_row["position_only_candidates"])
    for number in block_numbers:
        if number in completed:
            continue
        block = _rpc(args.rpc_url, "eth_getBlockByNumber", [hex(number), True])
        if int(block["number"], 16) != number:
            raise ValueError(f"RPC returned wrong block number for {number}")
        txs = block["transactions"]
        if not isinstance(txs, list) or not txs:
            raise ValueError(f"Full transaction list missing for block {number}")
        positive = []
        routers = []
        for index, tx in enumerate(txs):
            if int(tx["transactionIndex"], 16) != index:
                raise ValueError(f"Transaction index mismatch in block {number}")
            if tx["hash"].lower() in positive_hashes:
                positive.append({"index": index, "tx_hash": tx["hash"].lower(),
                                 "sender": tx["from"].lower(), "to": (tx.get("to") or "").lower()})
            tx_input = tx.get("input", "0x").lower()
            selector = tx_input[:10]
            if (tx.get("to") or "").lower() == ROUTER02 and selector in EXACT_INPUT_SELECTORS:
                routers.append({"index": index, "tx_hash": tx["hash"].lower(),
                                "sender": tx["from"].lower(), "selector": selector,
                                "input_bytes": max(0, (len(tx_input) - 2) // 2)})
        source_block_matches += len(positive)
        block_candidates = []
        for router_tx in routers:
            before = [tx for tx in positive if tx["index"] < router_tx["index"]]
            after = [tx for tx in positive if tx["index"] > router_tx["index"]]
            if before and after:
                block_candidates.append({
                    "block_number": number,
                    "block_hash": block["hash"].lower(),
                    "suspect_before_candidates": before,
                    "victim_candidate": router_tx,
                    "suspect_after_candidates": after,
                    "scope_verified": False,
                    "note": "Position-only lead; same-pool Swap, route, token behavior, and roles unchecked.",
                })
        blocks.append({"block_number": number, "block_hash": block["hash"].lower(),
                       "transaction_count": len(txs), "source_positive_transactions": positive,
                       "router02_exact_input_transactions": routers,
                       "position_only_candidates": block_candidates})
        positional_candidates.extend(block_candidates)
        checkpoint = {
            "sample_manifest_sha256": _digest(args.sample_manifest),
            "rpc_endpoint": args.rpc_url,
            "blocks": blocks,
        }
        checkpoint_path.write_text(json.dumps(checkpoint, indent=2) + "\n", encoding="utf-8")
        time.sleep(0.25)

    result = {
        "schema_version": "arbinet-positive-block-screen-v1",
        "source_repository": "https://github.com/etelpmoc/arbinet",
        "source_commit": SOURCE_COMMIT,
        "dataset_sha256": _digest(args.dataset),
        "dataset_archive_root": root_name,
        "dataset_record_count": len(rows),
        "source_label_counts": {str(k): label_counts[k] for k in sorted(label_counts)},
        "source_label_hash_count": len(positive_hashes),
        "sample_manifest": str(args.sample_manifest).replace("\\", "/"),
        "sample_manifest_sha256": _digest(args.sample_manifest),
        "rpc_endpoint": args.rpc_url,
        "sampled_block_count": len(blocks),
        "blocks": blocks,
        "matched_positive_transactions_in_sampled_blocks": source_block_matches,
        "position_only_router02_leads": positional_candidates,
        "scope_gate_run": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "confirmatory_eligible": False,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    checkpoint_path.unlink(missing_ok=True)
    print(json.dumps({k: result[k] for k in (
        "dataset_sha256", "sampled_block_count",
        "matched_positive_transactions_in_sampled_blocks",
    )}, indent=2))
    print("position_only_router02_leads", len(positional_candidates))
    print("manifest", args.out)


if __name__ == "__main__":
    main()
