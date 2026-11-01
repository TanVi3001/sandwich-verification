#!/usr/bin/env python3
"""Build a checksum-pinned exploratory pool exclusion union from prior audit evidence."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = re.compile(r"^0x[0-9a-fA-F]{40}$")
POOL_KEYS = {"pair", "pool", "pool_address", "pair_address"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def add_pools(value, output: set[str], key: str = "") -> None:
    if isinstance(value, dict):
        for child_key, child_value in value.items():
            add_pools(child_value, output, child_key.lower())
    elif isinstance(value, list):
        for child in value:
            add_pools(child, output, key)
    elif key in POOL_KEYS and isinstance(value, str) and POOL.fullmatch(value):
        output.add(value.lower())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-exclusions", type=Path, required=True)
    parser.add_argument("--direct-overlap-audit", type=Path, required=True)
    parser.add_argument("--candidate-pool", type=Path, action="append", required=True)
    parser.add_argument("--strata", type=Path, action="append", required=True,
                        help="strata CSVs in the same order as --candidate-pool")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    for name in ("base_exclusions", "direct_overlap_audit"):
        path = getattr(args, name)
        setattr(args, name, path if path.is_absolute() else ROOT / path)
    args.candidate_pool = [path if path.is_absolute() else ROOT / path for path in args.candidate_pool]
    args.strata = [path if path.is_absolute() else ROOT / path for path in args.strata]
    args.output = args.output if args.output.is_absolute() else ROOT / args.output
    if len(args.strata) != len(args.candidate_pool):
        parser.error("provide one --strata file for every --candidate-pool, in the same order")

    base = json.loads(args.base_exclusions.read_text(encoding="utf-8"))
    pools = {str(value).lower() for value in base.get("pool_addresses", []) if isinstance(value, str) and POOL.fullmatch(value)}
    inputs = [{"path": args.base_exclusions.relative_to(ROOT).as_posix(), "sha256": sha256(args.base_exclusions),
               "role": "frozen pilot/primary/external exclusion base"}]

    overlap = json.loads(args.direct_overlap_audit.read_text(encoding="utf-8"))
    inputs.append({"path": args.direct_overlap_audit.relative_to(ROOT).as_posix(), "sha256": sha256(args.direct_overlap_audit),
                   "role": "direct overlap audit used to locate previously observed pool identities"})
    for source in overlap.get("sources", []):
        path = ROOT / source["path"]
        if not path.is_file() or sha256(path) != source["sha256"]:
            raise SystemExit(f"prior manifest missing or checksum changed: {source['path']}")
        for row in read_jsonl(path):
            add_pools(row, pools)
        inputs.append({"path": source["path"], "sha256": source["sha256"], "role": "prior holdout identity source"})

    candidate_inputs = []
    for path, strata_path in zip(args.candidate_pool, args.strata, strict=True):
        candidate_inputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)})
        for row in read_jsonl(path):
            add_pools(row, pools)
        with strata_path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                pool = str(row.get("pair", "")).lower()
                if POOL.fullmatch(pool):
                    pools.add(pool)
        candidate_inputs.append({"path": strata_path.relative_to(ROOT).as_posix(), "sha256": sha256(strata_path),
                                 "role": "strata frame containing pair addresses"})
    inputs.extend({**item, "role": item.get("role", "pool observed in the excluded exploratory candidate component")} for item in candidate_inputs)

    payload = {
        "schema_version": "exploratory-pool-exclusion-union-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "EXPLORATORY_SCAN_FILTER_ONLY",
        "pool_addresses": sorted(pools),
        "pool_count": len(pools),
        "inputs": inputs,
        "limitations": [
            "This union is an efficiency/leakage filter for exploratory follow-up scans; it changes the scan frame and is not a frozen confirmatory sampling frame.",
            "Pools are excluded by address identity only; it does not establish attack labels, ownership, or economic relationships.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"output": args.output.relative_to(ROOT).as_posix(), "pool_count": len(pools),
                      "input_count": len(inputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
