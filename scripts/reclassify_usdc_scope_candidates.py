"""Apply the frozen ordinary-token rule to candidates using the exact USDC V2.1 runtime."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE_FILES = [
    ROOT / "data/manifests/rpc-candidate-scope-20261028T173623Z_fe363d1d.jsonl",
    ROOT / "data/manifests/rpc-candidate-scope-20261028T184857Z_fe363d1d.jsonl",
    ROOT / "data/manifests/rpc-candidate-scope-20261028T190433Z_a869051f.jsonl",
]
SOURCE_MANIFEST = ROOT / "data/research/token-sources/usdc-implementation-a232/manifest.json"
OUTPUT = ROOT / "data/manifests/rpc-holdout-scope-disposition-20261029-v2.jsonl"
SUMMARY = ROOT / "data/manifests/rpc-holdout-scope-disposition-20261029-v2.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists() or SUMMARY.exists():
        raise SystemExit("Refusing to overwrite an existing disposition artifact")
    source = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    rows = []
    for path in SCOPE_FILES:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            evidence = row.get("evidence", {})
            if evidence.get("usdc_implementation", "").lower() != source["implementation_address"]:
                continue
            if evidence.get("usdc_implementation_code_hash", "").lower() != source["implementation_code_hash"]:
                raise ValueError(f"Unexpected USDC implementation for {row['case_id']}")
            rows.append({
                "case_id": row["case_id"],
                "prior_scope_gate_status": row["gate_status"],
                "disposition": "OUT_OF_SCOPE",
                "reason_code": "TOKEN_HAS_ADMIN_PAUSE_AND_BLACKLIST_CONTROLS",
                "implementation_address": source["implementation_address"],
                "implementation_code_hash": source["implementation_code_hash"],
                "parent_state_root": evidence.get("parent_state_root"),
                "scope_manifest": path.relative_to(ROOT).as_posix(),
                "source_review_manifest": SOURCE_MANIFEST.relative_to(ROOT).as_posix(),
                "rule": "Frozen protocol requires ordinary-transfer token source behavior; USDC V2.1 transfer/transferFrom are guarded by whenNotPaused and notBlacklisted.",
                "attacker_or_sandwich_label": "NOT_ASSESSED",
            })
    rows.sort(key=lambda row: row["case_id"])
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "SCOPE_DISPOSITION_ONLY_NO_REPLAY",
        "inputs": {path.relative_to(ROOT).as_posix(): sha256(path) for path in [*SCOPE_FILES, SOURCE_MANIFEST]},
        "candidate_count": len(rows),
        "disposition_counts": {"OUT_OF_SCOPE": len(rows)},
        "reason_code": "TOKEN_HAS_ADMIN_PAUSE_AND_BLACKLIST_CONTROLS",
        "source_runtime_exactly_matches_parent_witness": source["parent_and_sourcify_runtime_byte_equal"],
        "disposition_file": OUTPUT.relative_to(ROOT).as_posix(),
        "disposition_sha256": sha256(OUTPUT),
        "interpretation": "Candidates remain in the discovery flow ledger but are not eligible for original replay, counterfactual, holdout denominator, or sandwich classification under the frozen ordinary-transfer scope rule.",
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": SUMMARY.relative_to(ROOT).as_posix(), "dispositions": len(rows), "status": summary["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
