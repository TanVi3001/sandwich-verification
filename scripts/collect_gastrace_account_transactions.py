"""Collect public transaction-history leads for GasTrace-reported accounts.

Blockscout data is used only to nominate transactions. Every candidate must be
reconstructed from canonical Ethereum RPC and pass the project's existing
component, scope, proof, and original-replay gates before a counterfactual.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
import random
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from screen_public_rpc_candidates import decode_router_swap  # noqa: E402

DEFAULT_SOURCE = REPO / "data/research/candidate-sources/gastrace-figshare-v1/reported-attacker-accounts.json"
DEFAULT_OUT = REPO / "data/raw/gastrace-figshare-v1-blockscout"
TOKEN_REGISTRY = REPO / "data/manifests/token-scope-registry.json"
API_ROOT = "https://eth.blockscout.com/api/v2/addresses"
MIN_BLOCK = 10_000_835
MAX_BLOCK_EXCLUSIVE = 15_537_394
USER_AGENT = "sandwich-verification-research/0.3 (read-only public data collection)"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def atomic_write(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(raw)
    os.replace(temporary, path)


def atomic_json(path: Path, value: object) -> None:
    atomic_write(path, (json.dumps(value, indent=2, sort_keys=True) + "\n").encode())


def load_accounts(path: Path) -> tuple[list[str], str]:
    raw = path.read_bytes()
    payload = json.loads(raw)
    if not isinstance(payload, list) or not payload:
        raise ValueError("source must be a non-empty JSON array of addresses")
    accounts = []
    for item in payload:
        if not isinstance(item, str) or len(item) != 42 or not item.startswith("0x"):
            raise ValueError(f"invalid address entry: {item!r}")
        int(item[2:], 16)
        accounts.append(item.lower())
    if len(accounts) != len(set(accounts)):
        raise ValueError("source contains duplicate account addresses")
    return accounts, sha256(raw)


def int_value(value: object) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def request_page(account: str, cursor: dict | None, retries: int = 8) -> bytes:
    params = {"filter": "from"}
    if cursor:
        params.update({key: value for key, value in cursor.items() if value is not None})
    url = f"{API_ROOT}/{account}/transactions?{urlencode(params)}"
    for attempt in range(retries):
        request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urlopen(request, timeout=60) as response:
                raw = response.read()
                if response.status != 200:
                    raise RuntimeError(f"Blockscout HTTP {response.status}")
                return raw
        except HTTPError as exc:
            transient = exc.code == 429 or 500 <= exc.code < 600 or exc.code == 408
            if not transient or attempt + 1 == retries:
                raise RuntimeError(f"Blockscout HTTP {exc.code} for {account}") from exc
            retry_after = exc.headers.get("Retry-After")
            delay = min(60.0, float(retry_after)) if retry_after and retry_after.isdigit() else min(60.0, 2.0**attempt)
            time.sleep(delay + random.random() * 0.25)
        except (TimeoutError, URLError) as exc:
            if attempt + 1 == retries:
                raise RuntimeError(f"Blockscout request failed for {account}: {exc}") from exc
            time.sleep(min(60.0, 2.0**attempt) + random.random() * 0.25)
    raise AssertionError("unreachable retry loop")


def normalize_tx(item: dict) -> dict | None:
    block_number = int_value(item.get("block_number"))
    tx_hash = item.get("hash")
    sender = item.get("from")
    recipient = item.get("to")
    if not isinstance(tx_hash, str) or block_number is None or not isinstance(sender, dict):
        return None
    sender_hash = sender.get("hash")
    recipient_hash = recipient.get("hash") if isinstance(recipient, dict) else None
    if not isinstance(sender_hash, str):
        return None
    raw_input = item.get("raw_input") or item.get("input") or "0x"
    if not isinstance(raw_input, str) or not raw_input.startswith("0x"):
        return None
    value = item.get("value", "0")
    try:
        numeric_value = int(value, 16) if isinstance(value, str) and value.startswith("0x") else int(value or 0)
    except (TypeError, ValueError):
        return None
    position = int_value(item.get("position"))
    return {
        "hash": tx_hash.lower(),
        "block_number": block_number,
        "position": position,
        "from": sender_hash.lower(),
        "to": recipient_hash.lower() if isinstance(recipient_hash, str) else None,
        "input": raw_input,
        "value": hex(numeric_value),
    }


def collect_leads(out_dir: Path, accounts: list[str], state: dict, workers: int) -> tuple[list[dict], dict]:
    lead_by_hash: dict[str, dict] = {}
    page_hashes: dict[str, str] = {}
    state_lock = threading.Lock()
    progress_lock = threading.Lock()
    completed_accounts = sum(entry["status"] == "DONE" for entry in state["accounts"])

    def collect_account(account_index: int) -> None:
        nonlocal completed_accounts
        account = accounts[account_index]
        account_state = state["accounts"][account_index]
        if account_state["status"] != "IN_PROGRESS":
            return
        account_dir = out_dir / "pages" / account
        while True:
            page_no = account_state["pages"]
            page_path = account_dir / f"{page_no:06d}.json.gz"
            if page_path.exists():
                raw = gzip.decompress(page_path.read_bytes())
            else:
                raw = request_page(account, account_state.get("next_page_params"))
                # Validate before persisting a page that could poison a checkpoint.
                preview = json.loads(raw)
                if not isinstance(preview.get("items"), list):
                    raise RuntimeError(f"unexpected Blockscout response shape for {account}")
                atomic_write(page_path, gzip.compress(raw, mtime=0))
            page = json.loads(raw)
            if not isinstance(page.get("items"), list):
                raise RuntimeError(f"unexpected Blockscout response shape in cached page for {account}")
            items = page["items"]
            numbers = [int_value(item.get("block_number")) for item in items if isinstance(item, dict)]
            numbers = [number for number in numbers if number is not None]
            if any(left < right for left, right in zip(numbers, numbers[1:])):
                raise RuntimeError(f"transaction page is not newest-first for {account} page {page_no}")
            page_min = min(numbers) if numbers else None
            page_max = max(numbers) if numbers else None
            previous_min = account_state.get("last_page_min")
            if previous_min is not None and page_max is not None and page_max > previous_min:
                raise RuntimeError(f"pagination cursor moved forward for {account} page {page_no}")

            page_sha = sha256(raw)
            in_range = 0
            for item in items:
                if not isinstance(item, dict):
                    continue
                tx = normalize_tx(item)
                if tx is None or not (MIN_BLOCK <= tx["block_number"] < MAX_BLOCK_EXCLUSIVE):
                    continue
                if tx["from"] != account:
                    # Do not silently trust a malformed or differently filtered page.
                    continue
                in_range += 1

            cursor = page.get("next_page_params")
            if cursor is not None and not isinstance(cursor, dict):
                raise RuntimeError(f"invalid next_page_params for {account}")
            stop_at_boundary = page_min is not None and page_min < MIN_BLOCK
            if cursor is None or stop_at_boundary:
                with state_lock:
                    account_state.update(
                        status="DONE",
                        terminal_reason="PREMERGE_BOUNDARY" if stop_at_boundary else "API_END",
                        pages=page_no + 1,
                        rows_in_range=account_state.get("rows_in_range", 0) + in_range,
                        last_page_min=page_min,
                        min_block_seen=min(account_state.get("min_block_seen") or page_min or MAX_BLOCK_EXCLUSIVE,
                                           page_min or MAX_BLOCK_EXCLUSIVE),
                        max_block_seen=max(account_state.get("max_block_seen") or 0, page_max or 0),
                        last_page_sha256=page_sha,
                        next_page_params=None,
                    )
                    atomic_json(out_dir / "state.json", state)
                    completed_pages = sum(entry["pages"] for entry in state["accounts"])
                    completed_accounts = sum(entry["status"] == "DONE" for entry in state["accounts"])
                if completed_pages and completed_pages % 25 == 0:
                    with progress_lock:
                        print(f"accounts={completed_accounts}/{len(accounts)} pages={completed_pages} latest_block={page_max}", flush=True)
                time.sleep(state["request_delay_seconds"])
                break

            with state_lock:
                account_state.update(
                    pages=page_no + 1,
                    rows_in_range=account_state.get("rows_in_range", 0) + in_range,
                    last_page_min=page_min,
                    min_block_seen=min(account_state.get("min_block_seen") or page_min or MAX_BLOCK_EXCLUSIVE,
                                       page_min or MAX_BLOCK_EXCLUSIVE),
                    max_block_seen=max(account_state.get("max_block_seen") or 0, page_max or 0),
                    last_page_sha256=page_sha,
                    next_page_params=cursor,
                )
                atomic_json(out_dir / "state.json", state)
                completed_pages = sum(entry["pages"] for entry in state["accounts"])
                completed_accounts = sum(entry["status"] == "DONE" for entry in state["accounts"])
            if completed_pages and completed_pages % 25 == 0:
                with progress_lock:
                    print(f"accounts={completed_accounts}/{len(accounts)} pages={completed_pages} latest_block={page_max}", flush=True)
            time.sleep(state["request_delay_seconds"])
        with progress_lock:
            if completed_accounts % 10 == 0 or completed_accounts == len(accounts):
                print(f"accounts={completed_accounts}/{len(accounts)} pages={sum(entry['pages'] for entry in state['accounts'])}", flush=True)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        list(executor.map(collect_account, range(len(accounts))))

    # Reconstruct leads from every cached page so a resumed process emits the same frame.
    lead_by_hash.clear()
    total_in_range = 0
    for account in accounts:
        account_dir = out_dir / "pages" / account
        for page_path in sorted(account_dir.glob("*.json.gz")):
            raw = gzip.decompress(page_path.read_bytes())
            page = json.loads(raw)
            page_no = int(page_path.stem.split(".")[0])
            page_hashes[f"{account}/{page_no:06d}"] = sha256(raw)
            for item in page.get("items", []):
                tx = normalize_tx(item) if isinstance(item, dict) else None
                if tx is None or not (MIN_BLOCK <= tx["block_number"] < MAX_BLOCK_EXCLUSIVE) or tx["from"] != account:
                    continue
                total_in_range += 1
                decoded = decode_router_swap(tx)
                if decoded is None:
                    continue
                lead = {
                    "source_account": account,
                    "tx_hash": tx["hash"],
                    "block_number": tx["block_number"],
                    "transaction_index": tx["position"],
                    "to": tx["to"],
                    "method": decoded["method"],
                    "selector": decoded["selector"],
                    "path": decoded["path"],
                    "amount_in_raw": decoded["amount_in_raw"],
                    "source_role": "author-reported-account; not a transaction-level label",
                }
                if lead["tx_hash"] in lead_by_hash and lead_by_hash[lead["tx_hash"]] != lead:
                    raise RuntimeError(f"conflicting source records for transaction {lead['tx_hash']}")
                lead_by_hash[lead["tx_hash"]] = lead
    leads = sorted(lead_by_hash.values(), key=lambda row: (row["block_number"], row["transaction_index"] or -1, row["tx_hash"]))
    summary = {
        "schema_version": "gastrace-blockscout-collection-v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_accounts": len(accounts),
        "accounts_done": sum(entry["status"] == "DONE" for entry in state["accounts"]),
        "accounts_incomplete": sum(entry["status"] != "DONE" for entry in state["accounts"]),
        "total_pages": sum(entry["pages"] for entry in state["accounts"]),
        "api_rows_in_premerge_range": total_in_range,
        "router02_one_hop_in_scope_tx_leads": len(leads),
        "block_range": {"lower_inclusive": MIN_BLOCK, "upper_exclusive": MAX_BLOCK_EXCLUSIVE},
        "lead_counts_by_fork": {
            "pre_london": sum(lead["block_number"] < 12_965_000 for lead in leads),
            "post_london_pre_merge": sum(lead["block_number"] >= 12_965_000 for lead in leads),
        },
        "page_raw_sha256": page_hashes,
        "source_accounts_sha256": state["source_accounts_sha256"],
        "candidate_frame_sha256": None,
        "token_scope_registry_sha256": sha256(TOKEN_REGISTRY.read_bytes()),
        "collector_script_sha256": sha256(Path(__file__).read_bytes()),
        "warning": "Blockscout transaction history nominates leads only. It does not establish receipt status, canonical block membership, Uniswap pair behavior, independent components, attack roles, intent, or ground truth.",
    }
    lead_path = out_dir / "router-swap-leads.jsonl"
    lead_bytes = b"".join((json.dumps(lead, sort_keys=True, separators=(",", ":")) + "\n").encode() for lead in leads)
    atomic_write(lead_path, lead_bytes)
    summary["candidate_frame_sha256"] = sha256(lead_bytes)
    atomic_json(out_dir / "collection-summary.json", summary)
    state["last_collection_summary"] = {
        key: value for key, value in summary.items() if key != "page_raw_sha256"
    }
    atomic_json(out_dir / "state.json", state)
    return leads, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--delay-seconds", type=float, default=0.2)
    parser.add_argument("--workers", type=int, default=3, help="parallel accounts; keep at or below 3 for the public API")
    parser.add_argument("--limit-accounts", type=int, help="process only the first N source addresses; useful for a bounded continuation")
    args = parser.parse_args()
    if args.delay_seconds < 0:
        parser.error("--delay-seconds must be nonnegative")
    if not 1 <= args.workers <= 3:
        parser.error("--workers must be between 1 and 3")
    accounts, source_hash = load_accounts(args.source)
    if args.limit_accounts is not None:
        if args.limit_accounts < 1:
            parser.error("--limit-accounts must be positive")
        accounts = accounts[:args.limit_accounts]
    out_dir = args.out_dir.resolve()
    state_path = out_dir / "state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        if state.get("source_accounts_sha256") != source_hash or state.get("accounts_source_count") != len(accounts):
            raise SystemExit("checkpoint source differs; select another --out-dir")
        if state.get("min_block") != MIN_BLOCK or state.get("max_block_exclusive") != MAX_BLOCK_EXCLUSIVE:
            raise SystemExit("checkpoint block interval differs; select another --out-dir")
        state["request_delay_seconds"] = args.delay_seconds
        state["workers"] = args.workers
    else:
        out_dir.mkdir(parents=True, exist_ok=False)
        state = {
            "schema_version": "gastrace-blockscout-checkpoint-v1",
            "source_accounts_sha256": source_hash,
            "accounts_source_count": len(accounts),
            "api_root": API_ROOT,
            "query_filter": "from",
            "min_block": MIN_BLOCK,
            "max_block_exclusive": MAX_BLOCK_EXCLUSIVE,
            "request_delay_seconds": args.delay_seconds,
            "workers": args.workers,
            "accounts": [
                {"address": address, "status": "IN_PROGRESS", "pages": 0,
                 "next_page_params": None, "rows_in_range": 0, "min_block_seen": None,
                 "max_block_seen": None, "last_page_min": None}
                for address in accounts
            ],
        }
        atomic_json(state_path, state)
    leads, summary = collect_leads(out_dir, accounts, state, args.workers)
    print(json.dumps({
        "out_dir": str(out_dir),
        "accounts_done": summary["accounts_done"],
        "accounts_incomplete": summary["accounts_incomplete"],
        "pages": summary["total_pages"],
        "premerge_transaction_rows": summary["api_rows_in_premerge_range"],
        "router02_one_hop_in_scope_tx_leads": len(leads),
        "candidate_frame_sha256": summary["candidate_frame_sha256"],
    }, indent=2))
    return 0 if summary["accounts_incomplete"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
