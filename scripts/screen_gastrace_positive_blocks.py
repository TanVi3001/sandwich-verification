"""Screen sampled GasTrace-positive account blocks for within-block leads."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from audit_arbinet_tensor_dataset import _digest


ROUTER02 = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
EXACT_INPUT_SELECTORS = {
    "0x38ed1739", "0x7ff36ab5", "0x18cbafe5",
    "0x5c11d795", "0xb6f9de95", "0x791ac947",
}


def rpc(url: str, method: str, params: list):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "method": method, "params": params}).encode()
    request = urllib.request.Request(
        url, data=payload,
        headers={"User-Agent": "research-audit/1.0", "Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                envelope = json.load(response)
            if envelope.get("error"):
                raise RuntimeError(f"{method} RPC error {envelope['error'].get('code')}")
            return envelope["result"]
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            time.sleep(min(2 ** attempt, 16))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("history_manifests", type=Path, nargs="+")
    parser.add_argument("--rpc-url", default="https://ethereum.publicnode.com")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    archive_hash = _digest(args.archive)
    with zipfile.ZipFile(args.archive) as archive:
        positives = {address.lower() for address in json.loads(
            archive.read("GFCC/Attacker_addresses.json"))}
    sampled_transactions = []
    inputs = []
    for path in args.history_manifests:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("archive_sha256") != archive_hash:
            raise ValueError(f"History sample/archive checksum mismatch: {path}")
        inputs.append({"path": str(path).replace("\\", "/"), "sha256": _digest(path)})
        for account in manifest.get("accounts", []):
            if account.get("fetch_status") != "COMPLETE":
                continue
            for tx in account.get("transactions", []):
                if ((tx.get("to") or "").lower() == ROUTER02
                        and tx.get("input_selector") in EXACT_INPUT_SELECTORS
                        and isinstance(tx.get("block_number"), int)):
                    sampled_transactions.append({"sampled_account": account["address"], **tx})
    block_numbers = sorted({tx["block_number"] for tx in sampled_transactions})
    if not block_numbers:
        raise ValueError("No sampled exact-input Router02 transaction blocks")

    blocks = []
    leads = []
    for number in block_numbers:
        block = rpc(args.rpc_url, "eth_getBlockByNumber", [hex(number), True])
        if not block or int(block["number"], 16) != number:
            raise ValueError(f"Wrong or missing full block {number}")
        transactions = block.get("transactions")
        if not isinstance(transactions, list) or not transactions:
            raise ValueError(f"Missing full transaction list for block {number}")
        matches = []
        routers = []
        for index, tx in enumerate(transactions):
            if int(tx["transactionIndex"], 16) != index:
                raise ValueError(f"Transaction index mismatch in block {number}")
            sender = tx["from"].lower()
            tx_hash = tx["hash"].lower()
            to = (tx.get("to") or "").lower()
            if sender in positives:
                matches.append({"index": index, "tx_hash": tx_hash, "sender": sender,
                                "to": to or None})
            selector = (tx.get("input") or "0x")[:10].lower()
            if to == ROUTER02 and selector in EXACT_INPUT_SELECTORS:
                routers.append({"index": index, "tx_hash": tx_hash, "sender": sender,
                                "selector": selector, "source_positive": sender in positives})
        for victim in routers:
            before = [row for row in matches if row["index"] < victim["index"]]
            after = [row for row in matches if row["index"] > victim["index"]]
            if before and after:
                leads.append({"block_number": number, "block_hash": block["hash"].lower(),
                              "source_positive_before": before,
                              "victim_candidate": victim,
                              "source_positive_after": after,
                              "scope_verified": False})
        blocks.append({"block_number": number, "block_hash": block["hash"].lower(),
                       "transaction_count": len(transactions),
                       "source_positive_transactions": matches,
                       "router02_exact_input_transactions": routers})

    result = {
        "schema_version": "gastrace-positive-block-screen-v1",
        "source_archive_sha256": archive_hash,
        "source_audit_manifest": "data/manifests/gastrace-figshare-v1-audit-20261102.json",
        "source_positive_account_count": len(positives),
        "history_sample_manifests": inputs,
        "rpc_endpoint": args.rpc_url,
        "sampled_account_router02_transaction_count": len(sampled_transactions),
        "sampled_router02_unique_block_count": len(block_numbers),
        "blocks": blocks,
        "within_block_position_lead_count": len(leads),
        "position_only_leads": leads,
        "scope_gate_run": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "holdout_eligible": False,
        "note": "Positive account labels nominate possible actors; they do not label all transactions or establish victim/attacker roles.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps({"sampled_transactions": len(sampled_transactions),
                      "sampled_blocks": len(block_numbers),
                      "source_positive_transactions_in_blocks": sum(
                          len(row["source_positive_transactions"]) for row in blocks),
                      "within_block_position_leads": len(leads),
                      "manifest": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
