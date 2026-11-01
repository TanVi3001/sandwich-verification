#!/usr/bin/env python3
"""Merge checksum-linked RPC retries into an ArbiNet lookup manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample_manifest", type=Path)
    parser.add_argument("--fallback-manifest", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sample = json.loads(args.sample_manifest.read_text(encoding="utf-8"))
    rows = sample.get("positive_lookup_results")
    if not isinstance(rows, list):
        parser.error("sample manifest lacks positive_lookup_results")
    lookup = {row["tx_hash"].lower(): row for row in rows}
    provenance = []
    for path in args.fallback_manifest:
        fallback = json.loads(path.read_text(encoding="utf-8"))
        if fallback.get("source_sample_sha256") != digest(args.sample_manifest):
            parser.error(f"fallback does not match source sample checksum: {path}")
        results = fallback.get("fallback_results")
        if not isinstance(results, list) or len(results) != fallback.get("input_hash_count"):
            parser.error(f"fallback result count mismatch: {path}")
        resolved = 0
        for result in results:
            key = result.get("tx_hash", "").lower()
            if key not in lookup or isinstance(lookup[key].get("block_number"), int):
                parser.error(f"fallback row is unknown or not unresolved: {key}")
            if isinstance(result.get("block_number"), int):
                lookup[key] = {**result, "lookup_provenance": fallback.get("endpoint")}
                resolved += 1
        provenance.append({"path": path.as_posix(), "sha256": digest(path),
                           "endpoint": fallback.get("endpoint"),
                           "input_hash_count": fallback.get("input_hash_count"),
                           "resolved_count": resolved})
    output = {**sample, "positive_lookup_results": [lookup[row["tx_hash"].lower()]
                                                     for row in rows],
              "fallback_manifests": provenance}
    output["resolved_lookup_count"] = sum(isinstance(row.get("block_number"), int)
                                          for row in output["positive_lookup_results"])
    output["unresolved_lookup_count"] = len(rows) - output["resolved_lookup_count"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"sample_size": len(rows), "resolved": output["resolved_lookup_count"],
                      "unresolved": output["unresolved_lookup_count"],
                      "manifest": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
