"""Fetch a deterministic bounded set of GasTrace positive-account histories."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import sqlite3


DEFAULT_API = "https://eth.blockscout.com/api/v2/addresses/"
DEFAULT_SEED = "gastrace-account-history-probe-v1"


def write_json(path: Path, value: dict):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    temporary.replace(path)


def source_accounts(archive_path: Path):
    with zipfile.ZipFile(archive_path) as archive:
        addresses = json.loads(archive.read("GFCC/Attacker_addresses.json"))
        database = sqlite3.connect(":memory:")
        database.deserialize(archive.read("GFCC/Address_features.db"))
        counts = {row[0].lower(): int(row[1]) for row in database.execute(
            'SELECT address, transaction_count FROM "Address" WHERE "Flag"=1')}
        database.close()
    if set(address.lower() for address in addresses) != set(counts):
        raise ValueError("Source address list and feature database differ")
    return counts


def fetch_page(address: str, params: dict | None, api_base: str):
    query = urllib.parse.urlencode(params or {})
    url = api_base.rstrip("/") + "/" + address + "/transactions"
    if query:
        url += "?" + query
    for attempt in range(6):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "research-audit/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
            time.sleep(min(2 ** attempt, 20))


def collect_account(address: str, expected_count: int, api_base: str):
    transactions = {}
    cursor = None
    pages = 0
    while True:
        response = fetch_page(address, cursor, api_base)
        items = response.get("items")
        if not isinstance(items, list):
            raise ValueError("Blockscout response has no items list")
        pages += 1
        for item in items:
            tx_hash = (item.get("hash") or "").lower()
            if not tx_hash.startswith("0x") or len(tx_hash) != 66:
                raise ValueError("Invalid transaction hash in Blockscout response")
            from_obj, to_obj = item.get("from"), item.get("to")
            tx = {
                "tx_hash": tx_hash,
                "block_number": item.get("block_number"),
                "transaction_index": item.get("position"),
                "from": (from_obj or {}).get("hash", "").lower(),
                "to": (to_obj or {}).get("hash", "").lower() if to_obj else None,
                "input_selector": (item.get("raw_input") or "")[:10].lower(),
                "status": item.get("status"),
                "timestamp": item.get("timestamp"),
                "method": item.get("method"),
            }
            previous = transactions.get(tx_hash)
            if previous is not None and previous != tx:
                raise ValueError("Conflicting transaction repeated across API pages")
            transactions[tx_hash] = tx
        cursor = response.get("next_page_params")
        if not cursor:
            break
        if pages >= 250:
            raise ValueError("Pagination safety limit exceeded")
    rows = list(transactions.values())
    blocks = [row["block_number"] for row in rows if isinstance(row["block_number"], int)]
    return {
        "address": address,
        "source_transaction_count": expected_count,
        "fetched_unique_transaction_count": len(rows),
        "count_matches_source_feature": len(rows) == expected_count,
        "page_count": pages,
        "block_range": [min(blocks), max(blocks)] if blocks else None,
        "pre_merge_transaction_count": sum(block < 15537394 for block in blocks),
        "transactions": sorted(rows, key=lambda row: (
            row["block_number"] if isinstance(row["block_number"], int) else -1,
            row["transaction_index"] if isinstance(row["transaction_index"], int) else -1,
            row["tx_hash"])),
        "fetch_status": "COMPLETE",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sample-size", type=int, default=20)
    parser.add_argument("--max-source-transactions", type=int, default=100)
    parser.add_argument("--seed", default=DEFAULT_SEED)
    parser.add_argument("--exclude-history-manifest", type=Path, action="append", default=[],
                        help="Previously selected account-history manifest to exclude")
    parser.add_argument("--api-base", default=DEFAULT_API)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.sample_size < 1 or args.max_source_transactions < 1:
        parser.error("sample size and transaction cap must be positive")
    if not 1 <= args.workers <= 4:
        parser.error("workers must be between 1 and 4")

    counts = source_accounts(args.archive)
    excluded = set()
    excluded_manifests = []
    for path in args.exclude_history_manifest:
        prior = json.loads(path.read_text(encoding="utf-8"))
        prior_accounts = prior.get("accounts")
        if not isinstance(prior_accounts, list):
            parser.error(f"Invalid history manifest: {path}")
        prior_addresses = {str(row.get("address", "")).lower() for row in prior_accounts}
        if any(address not in counts for address in prior_addresses):
            parser.error(f"History manifest includes an address absent from source: {path}")
        excluded.update(prior_addresses)
        excluded_manifests.append({
            "path": str(path).replace("\\", "/"),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "address_count": len(prior_addresses),
        })
    eligible = [(address, count) for address, count in counts.items()
                if 0 < count <= args.max_source_transactions and address not in excluded]
    selected = sorted(eligible, key=lambda item: hashlib.sha256(
        (args.seed + item[0]).encode()).digest())[:args.sample_size]
    checkpoint_path = args.out.with_suffix(args.out.suffix + ".checkpoint")
    identity = {"archive_sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest(),
                "seed": args.seed, "sample_size": args.sample_size,
                "max_source_transactions": args.max_source_transactions,
                "api_base": args.api_base,
                "excluded_history_manifests": excluded_manifests}
    if checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if any(checkpoint.get(key) != value for key, value in identity.items()):
            raise ValueError("Checkpoint inputs differ from this collection run")
    else:
        checkpoint = {**identity, "accounts": {}}
    results = checkpoint["accounts"]
    remaining = [(address, count) for address, count in selected if address not in results]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(collect_account, address, count, args.api_base): address
                   for address, count in remaining}
        for future in concurrent.futures.as_completed(futures):
            address = futures[future]
            try:
                results[address] = future.result()
            except Exception as error:
                results[address] = {"address": address,
                                    "source_transaction_count": dict(selected)[address],
                                    "fetch_status": "ERROR",
                                    "error_type": type(error).__name__,
                                    "error": str(error)}
            checkpoint["accounts"] = results
            write_json(checkpoint_path, checkpoint)

    ordered = [results[address] for address, _ in selected if address in results]
    result = {
        "schema_version": "gastrace-account-history-sample-v1",
        "source_audit_manifest": "data/manifests/gastrace-figshare-v1-audit-20261102.json",
        **identity,
        "candidate_source_unit": "ACCOUNT_ADDRESS_NOT_TRANSACTION_CASE",
        "source_positive_account_count": len(counts),
        "excluded_positive_account_count": len(excluded),
        "eligible_positive_accounts_under_transaction_cap": len(eligible),
        "selected_account_count": len(selected),
        "complete_account_count": sum(row["fetch_status"] == "COMPLETE" for row in ordered),
        "source_count_match_account_count": sum(row.get("count_matches_source_feature", False)
                                                 for row in ordered),
        "accounts": ordered,
        "scope_gate_run": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "human_label_status": "NOT_PROVIDED_BY_THIS_ARTIFACT",
        "holdout_eligible": False,
        "limitations": [
            "Positive account labels do not label every account transaction as an attack role.",
            "This deterministic low-activity subset is exploratory and not a representative holdout sample.",
            "Blockscout API observations must be checked against full blocks before any case is admitted.",
        ],
    }
    write_json(args.out, result)
    checkpoint_path.unlink(missing_ok=True)
    print(json.dumps({key: result[key] for key in (
        "selected_account_count", "complete_account_count",
        "source_count_match_account_count", "scope_gate_run", "holdout_eligible")}, indent=2))
    print("manifest", args.out)


if __name__ == "__main__":
    main()
