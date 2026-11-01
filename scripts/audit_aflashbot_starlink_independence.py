#!/usr/bin/env python3
"""Check one feasibility candidate against locally recorded selections/windows.

This bounded identity audit is not a latent-ownership test and does not make an
opportunistically selected case a random or confirmatory holdout observation.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASE = "AF_IMC22_STARLINK_12739371_896f7fc6"
BLOCK = 12_739_371
TARGETS = {
    "pool": "0xa5e9c917b4b821e4e0a5bbefce078ab6540d6b5e",
    "front_signer": "0x83b4f74296738d8c2e15bd7c1f4a19df122354f5",
    "victim_signer": "0x9b0726e95e72eb6f305b472828b88d2d2bdd41c7",
    "router_executor": "0x0000000000d41c96294ccdac8612bdfe29c641af",
    "front_tx": "0x1e3d68d47b288c6dcadb80e82d518a88526b749cdfcac93038fd63b6ebb9a851",
    "victim_tx": "0x896f7fc6b16fe82e514549e524fbdfc6cebea8e35d40adf85bf1b97ea9a8dd53",
    "back_tx": "0x3f32e2c9a6ec050c4adaa0c7a9b7e674c513e2279f318b128a5b4ca26c10ded0",
}
NEW_CASE_PREFIXES = (
    "aflashbot-starlink-", "rpc-case-replay-", "rpc-case-counterfactual-",
)
NEW_CASE_NAMES = {f"{CASE}.scope.json"}


def walk(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk(child, f"{path}/{index}")
    else:
        yield path, value


def main() -> None:
    base = ROOT / "data/manifests"
    files = sorted((*base.glob("*.json"), *base.glob("*.jsonl")))
    identities = []
    window_count = 0
    window_overlaps = []
    scanned_files = []
    for path in files:
        if path.name in NEW_CASE_NAMES or path.name.startswith(NEW_CASE_PREFIXES):
            continue
        try:
            if path.suffix == ".jsonl":
                documents = (json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()
                             if line.strip())
            else:
                documents = iter((json.loads(path.read_text(encoding="utf-8-sig")),))
            count_for_file = 0
            for document_index, document in enumerate(documents):
                prior_case_id = document.get("case_id") if isinstance(document, dict) else None
                for location, value in walk(document, str(document_index)):
                    if isinstance(value, str) and value.lower() in TARGETS.values():
                        identities.append({"file": path.name, "prior_case_id": prior_case_id,
                                           "location": location, "value": value.lower()})
                if isinstance(document, dict):
                    windows = (document.get("block_window_sampling") or {}).get("windows", [])
                    for window_index, window in enumerate(windows):
                        count_for_file += 1
                        start, end = int(window["from_block"]), int(window["to_block"])
                        if start <= BLOCK <= end:
                            window_overlaps.append({"file": path.name, "window_index": window_index,
                                                    "from_block": start, "to_block": end})
            window_count += count_for_file
            scanned_files.append(path.name)
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
            # Non-manifest JSON files are not silently admitted as evidence.
            continue

    pool_exclusion_path = base / "rpc-prelondon-exploratory-pool-exclusions-20261101.json"
    exclusions = json.loads(pool_exclusion_path.read_text(encoding="utf-8"))
    excluded_pools = {str(value).lower() for value in exclusions.get("pool_addresses", [])}
    payload = {
        "schema_version": 1,
        "case_id": CASE,
        "audit_scope": "Top-level JSON/JSONL files in data/manifests, excluding this case's own derived files.",
        "scanned_manifest_file_count": len(scanned_files),
        "recorded_block_window_count": window_count,
        "candidate_block": BLOCK,
        "candidate_block_window_overlaps": window_overlaps,
        "exact_identity_hits": identities,
        "unique_prior_case_ids_with_identity_overlap": sorted({
            hit["prior_case_id"] for hit in identities if hit.get("prior_case_id")
        }),
        "candidate_pool_in_exploratory_exclusion_set": TARGETS["pool"] in excluded_pools,
        "selection_eligible_under_this_bounded_audit": not identities and not window_overlaps
            and TARGETS["pool"] not in excluded_pools,
        "limitation": "No inference about latent ownership, unavailable datasets, or source-level detector independence.",
        "scanned_files": scanned_files,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    output = base / "aflashbot-starlink-independence-audit-20261101.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output.relative_to(ROOT)),
                      "scanned_manifest_file_count": len(scanned_files),
                      "recorded_block_window_count": window_count,
                      "identity_hits": len(identities),
                      "window_overlaps": len(window_overlaps),
                      "pool_excluded": payload["candidate_pool_in_exploratory_exclusion_set"],
                      "selection_eligible_under_this_bounded_audit": payload["selection_eligible_under_this_bounded_audit"]},
                     indent=2))


if __name__ == "__main__":
    main()
