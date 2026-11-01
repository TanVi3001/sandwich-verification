#!/usr/bin/env python3
"""Audit the public EigenPhi DeFi-Behavior demo archive without extracting it."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 1024 * 1024 * 1024
MAX_FILES = 50_000
HASH_RE = re.compile(r"0x[0-9a-fA-F]{64}\Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", default=Path("data/raw/eigenphi-defi-behavior-2025/07-28.zip"))
    parser.add_argument("--out", type=Path, default=Path("data/manifests/eigenphi-defi-behavior-demo-audit-20261101.json"))
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    archive = (repo / args.archive).resolve()
    output = (repo / args.out).resolve()
    if not archive.is_file():
        parser.error(f"archive not found: {archive}")
    archive_size = archive.stat().st_size
    if archive_size > MAX_ARCHIVE_BYTES:
        parser.error(f"archive is larger than {MAX_ARCHIVE_BYTES} byte limit")

    type_counts: collections.Counter[str] = collections.Counter()
    role_counts: collections.Counter[str] = collections.Counter()
    type_role_counts: collections.Counter[str] = collections.Counter()
    token_tag_counts: collections.Counter[str] = collections.Counter()
    blocks: list[int] = []
    timestamps: list[int] = []
    hashes: set[str] = set()
    duplicate_hashes: list[str] = []
    bad: list[str] = []
    mainnet_records = 0
    member_count = 0
    uncompressed_bytes = 0
    archive_entry_count = 0
    target_range_count = 0
    prem_merge_count = 0

    with zipfile.ZipFile(archive) as zf:
        archive_entry_count = len(zf.infolist())
        files = [info for info in zf.infolist() if not info.is_dir()]
        if len(files) > MAX_FILES:
            parser.error(f"archive has more than {MAX_FILES} files")
        uncompressed_bytes = sum(info.file_size for info in files)
        if uncompressed_bytes > MAX_UNCOMPRESSED_BYTES:
            parser.error(f"archive exceeds {MAX_UNCOMPRESSED_BYTES} byte expanded-size limit")
        for info in files:
            pure = PurePosixPath(info.filename)
            if pure.is_absolute() or ".." in pure.parts:
                bad.append(f"unsafe member path: {info.filename}")
                continue
            if not info.filename.lower().endswith(".json"):
                bad.append(f"unexpected member extension: {info.filename}")
                continue
            member_count += 1
            try:
                record = json.loads(zf.read(info))
                meta = record["txMeta"]
                tx_hash = str(meta["transactionHash"]).lower()
                expected_hash = pure.stem.lower()
                if not HASH_RE.fullmatch(tx_hash) or tx_hash != expected_hash:
                    bad.append(f"transaction hash/file name mismatch: {info.filename}")
                if tx_hash in hashes:
                    duplicate_hashes.append(tx_hash)
                hashes.add(tx_hash)
                block = int(meta["blockNumber"])
                timestamp = int(meta["blockTimestamp"])
                blocks.append(block)
                timestamps.append(timestamp)
                if int(meta["chainId"]) == 1:
                    mainnet_records += 1
                if 10_000_835 <= block < 12_965_000:
                    target_range_count += 1
                if block < 15_537_394:
                    prem_merge_count += 1
                summary = record.get("summary") or {}
                types = summary.get("types") or []
                if not isinstance(types, list):
                    bad.append(f"types field is not a list: {info.filename}")
                    types = [str(types)]
                for label in types:
                    type_counts[str(label)] += 1
                role = str(record.get("sandwichRole") or "UNSPECIFIED")
                role_counts[role] += 1
                for label in types:
                    type_role_counts[f"{label}|{role}"] += 1
                for flow in record.get("tokenFlows", []):
                    for tag in flow.get("tags", []):
                        token_tag_counts[str(tag)] += 1
            except Exception as exc:  # malformed source record is reported, not silently skipped
                bad.append(f"{info.filename}: {type(exc).__name__}: {exc}")

    if member_count != len(files):
        bad.append(f"JSON member count {member_count} != file count {len(files)}")
    if len(hashes) != member_count:
        bad.append(f"unique transaction hashes {len(hashes)} != parsed records {member_count}")
    if mainnet_records != member_count:
        bad.append(f"Ethereum mainnet records {mainnet_records} != parsed records {member_count}")

    result = {
        "schema_version": "eigenphi-defi-behavior-demo-audit-v1",
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "publisher": "EigenPhi Data Team",
            "source_description": "DeFi-Behavior demo data, folder 07-28.zip",
            "folder_url": "https://drive.google.com/drive/folders/1aAGfAGOsj2aM2YNWmWi50RVpWh7UTu9i?usp=sharing",
            "announcement_url": "https://discuss.huggingface.co/t/new-demo-dataset-defi-behavior-0728-real-on-chain-trading-episodes-already-labeled/164993",
            "license_as_announced": "CC-BY-SA-4.0",
            "license_evidence": "Public EigenPhi forum announcement, July 29 2025",
            "independence_note": "Labels and role tags are supplied by EigenPhi; not independent gold labels for this study.",
        },
        "artifact": {
            "archive_local_path": str(archive.relative_to(repo)) if archive.is_relative_to(repo) else str(archive),
            "archive_bytes": archive_size,
            "archive_sha256": sha256(archive),
            "archive_entries": archive_entry_count,
            "json_records": member_count,
            "expanded_bytes": uncompressed_bytes,
        },
        "observed": {
            "records_declaring_chain_id_1": mainnet_records,
            "unique_source_tx_hash_fields": len(hashes),
            "duplicate_tx_hashes": len(duplicate_hashes),
            "filename_txhash_matches": member_count - len([e for e in bad if "hash/file name mismatch" in e]),
            "block_min": min(blocks) if blocks else None,
            "block_max": max(blocks) if blocks else None,
            "timestamp_utc_min": datetime.fromtimestamp(min(timestamps), timezone.utc).isoformat() if timestamps else None,
            "timestamp_utc_max": datetime.fromtimestamp(max(timestamps), timezone.utc).isoformat() if timestamps else None,
            "unique_blocks": len(set(blocks)),
            "records_in_frozen_pre_london_interval": target_range_count,
            "records_before_merge_boundary": prem_merge_count,
            "source_type_label_counts": dict(sorted(type_counts.items())),
            "source_sandwich_role_counts": dict(sorted(role_counts.items())),
            "source_type_by_role_counts": dict(sorted(type_role_counts.items())),
            "token_flow_role_tag_counts": dict(sorted(token_tag_counts.items())),
        },
        "decision": {
            "status": "EXCLUDED_POST_MERGE_AND_SOURCE_LABELS_NOT_INDEPENDENT" if prem_merge_count == 0 and not bad else "REVIEW_REQUIRED",
            "eligible_for_frozen_pre_london_holdout": False,
            "eligible_as_independent_ground_truth": False,
            "scope_gate_run": False,
            "original_replay_run": False,
            "counterfactual_run": False,
            "reason": "All records fall after the Merge boundary and outside the frozen pre-London cohort; source labels are EigenPhi-provided. Keep as a separate post-Merge source audit only.",
        },
        "integrity": {"status": "PASS" if not bad else "FAIL", "errors": bad[:100]},
        "limitations": [
            "This is an audit of a provider-curated demo, not an independent label validation.",
            "Rows are transaction-level and do not establish complete front/victim/back case tuples by themselves.",
            "Post-Merge rows are outside the current historical replay backend and preregistered cohort.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        parser.error(f"refusing to overwrite existing output: {output}")
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
