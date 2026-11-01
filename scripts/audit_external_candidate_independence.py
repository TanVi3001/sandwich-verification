#!/usr/bin/env python3
"""Audit an external candidate against previously recorded selections."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIGNER_KEYS = {"signers", "signer_addresses", "actors", "actor_addresses", "sender_addresses"}
POOL_KEYS = {"pair", "pool", "pool_address", "exchange_address"}
HASH_KEYS = {"role_hashes", "role_transaction_hashes", "transaction_hashes", "suspected_attacker_txs",
             "victim_tx", "victim_transaction_hash", "front_tx", "back_tx"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope-input", type=Path, required=True,
                        help="JSONL with {case, metadata} candidate row")
    parser.add_argument("--exclude", type=Path, action="append", default=[],
                        help="Candidate discovery/source files containing the candidate itself")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    input_path = args.scope_input if args.scope_input.is_absolute() else ROOT / args.scope_input
    row = json.loads(input_path.read_text(encoding="utf-8-sig").splitlines()[0])
    case, meta = row["case"], row["metadata"]
    candidate_id = case["case_id"]
    pool = str(meta["pair"]).lower()
    block = int(case["block_number"])
    signers = {str(x).lower() for x in meta["source_role_signers"]}
    tx_hashes = {str(x).lower() for x in meta["source_role_hashes"]}
    tx_hashes.update(str(case["victim_tx"]).lower() for _ in (0,))
    hits = []
    windows = []
    files = []
    exclusions = {p.resolve() if p.is_absolute() else (ROOT / p).resolve() for p in args.exclude}
    exclusions.add(input_path.resolve())

    def walk(value, location=""):
        if isinstance(value, dict):
            for key, child in value.items():
                yield from walk(child, f"{location}/{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                yield from walk(child, f"{location}/{index}")
        else:
            yield location, value

    for path in sorted((ROOT / "data/manifests").glob("*")):
        if not path.is_file() or path.resolve() in exclusions or path.suffix not in {".json", ".jsonl"}:
            continue
        try:
            if path.suffix == ".jsonl":
                docs = (json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip())
            else:
                docs = iter((json.loads(path.read_text(encoding="utf-8-sig")),))
            for doc_index, doc in enumerate(docs):
                files.append(path.name)
                prior_id = doc.get("case_id") if isinstance(doc, dict) else None
                nested_case_id = ((doc.get("case") or {}).get("case_id")
                                  if isinstance(doc, dict) and isinstance(doc.get("case"), dict) else None)
                if candidate_id in {prior_id, nested_case_id}:
                    continue
                for location, value in walk(doc, str(doc_index)):
                    if not isinstance(value, str):
                        continue
                    val = value.lower()
                    if val == pool or val in signers or val in tx_hashes:
                        hits.append({"file": path.name, "case_id": prior_id, "location": location, "value": val})
                if isinstance(doc, dict):
                    if doc.get("block_number") is not None:
                        try:
                            prior_block = int(doc["block_number"], 16) if isinstance(doc["block_number"], str) and doc["block_number"].startswith("0x") else int(doc["block_number"])
                            if prior_block == block:
                                hits.append({"file": path.name, "case_id": prior_id, "location": f"{doc_index}/block_number", "value": block})
                        except (ValueError, TypeError):
                            pass
                    for index, window in enumerate((doc.get("block_window_sampling") or {}).get("windows", [])):
                        start, end = int(window["from_block"]), int(window["to_block"])
                        if start <= block <= end:
                            windows.append({"file": path.name, "window_index": index, "from_block": start, "to_block": end})
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            continue
    unique_files = sorted(set(files))
    unique_cases = sorted({hit["case_id"] for hit in hits if hit.get("case_id")})
    result = {
        "schema_version": 1,
        "case_id": candidate_id,
        "audit_scope": "Locally recorded top-level data/manifests JSON/JSONL; explicit candidate-source files excluded.",
        "manifest_file_count": len(unique_files),
        "candidate_block": block,
        "exact_identity_hits": hits,
        "candidate_block_window_overlaps": windows,
        "unique_prior_case_ids_with_identity_overlap": unique_cases,
        "selection_independent_under_this_bounded_audit": not hits and not windows,
        "limitations": "Does not test latent ownership or records unavailable locally; source detector roles are hypotheses.",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    out = args.output if args.output.is_absolute() else ROOT / args.output
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out.relative_to(ROOT)), "manifest_file_count": len(unique_files),
                      "identity_hits": len(hits), "window_overlaps": len(windows),
                      "selection_independent": result["selection_independent_under_this_bounded_audit"]}, indent=2))


if __name__ == "__main__":
    main()
