#!/usr/bin/env python3
"""Retry unresolved ArbiNet hash lookups with a read-only Ethereum JSON-RPC."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path

from audit_arbinet_tensor_dataset import _rpc_row


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample_manifest", type=Path)
    parser.add_argument("--rpc-url", default="https://ethereum.publicnode.com")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.workers <= 16:
        parser.error("--workers must be between 1 and 16")
    source = json.loads(args.sample_manifest.read_text(encoding="utf-8"))
    rows = source.get("positive_lookup_results")
    if not isinstance(rows, list):
        parser.error("sample manifest lacks positive_lookup_results")
    unresolved = [row["tx_hash"].lower() for row in rows
                  if not isinstance(row.get("block_number"), int)]
    if len(set(unresolved)) != len(unresolved):
        parser.error("sample manifest contains duplicate unresolved hashes")
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        results = list(executor.map(lambda tx: _rpc_row(tx, args.rpc_url), unresolved))
    payload = {
        "schema_version": "arbinet-lookup-fallback-v1",
        "source_sample_manifest": args.sample_manifest.as_posix(),
        "source_sample_sha256": sha256(args.sample_manifest),
        "lookup_source": "eth_getTransactionByHash",
        "endpoint": args.rpc_url,
        "input_hash_count": len(unresolved),
        "fallback_results": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    resolved = sum(isinstance(row.get("block_number"), int) for row in results)
    print(json.dumps({"input_hash_count": len(unresolved), "resolved": resolved,
                      "unresolved": len(results) - resolved, "manifest": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
