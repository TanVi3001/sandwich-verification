"""Audit the paper's Geth multi-token sandwich detector Dataverse archive.

The code and text logs are inspected as bytes/text only. This script never
extracts binaries or runs upstream code and never treats the detector output as
independent ground truth.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path


EXPECTED_MD5 = "5666e637fd13e021e26624b84e9acad9"
EXPECTED_SHA256 = "8fc0050f2f9ff61cd6ef4d7a4eb4f93c7afffe149e607c5494c551d0c418255b"
DATASET_DOI = "10.7910/DVN/CISBL7"
METADATA_API_SHA256 = "21614fc268cc035c476884a7b9f3bb922b2532993bb9d25808d6ffa636f7252c"
ARCHIVE_MEMBER = "go-ethereum-release-1.14.zip"
PREFIX = "go-ethereum-release-1.14/sanwichlog/"
EVENT_START = "===== Sandwich Attack Detected ====="
BLOCK_RE = re.compile(r"^Block Number\s*:\s*(\d+)\s*$")
HASH_RE = re.compile(r"^\s*Hash\s*:\s*(0x[0-9a-fA-F]{64})\s*$")


def file_digests(path: Path) -> tuple[str, str, int]:
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            md5.update(chunk)
            sha256.update(chunk)
            size += len(chunk)
    return md5.hexdigest(), sha256.hexdigest(), size


def audit_log(archive: zipfile.ZipFile, member: str) -> dict:
    events = 0
    missing_block = 0
    hashes: Counter[str] = Counter()
    blocks: set[int] = set()
    block_min = None
    block_max = None
    current_block = None
    current_hashes: list[str] = []
    event_keys: Counter[tuple[int | None, tuple[str, ...]]] = Counter()
    in_event = False
    with archive.open(member, "r") as raw, io.TextIOWrapper(raw, encoding="utf-8", errors="replace") as stream:
        for line in stream:
            line = line.rstrip("\r\n")
            if line.startswith(EVENT_START):
                if in_event:
                    if current_block is None:
                        missing_block += 1
                    event_keys[(current_block, tuple(current_hashes))] += 1
                events += 1
                current_block = None
                current_hashes = []
                in_event = True
                continue
            if not in_event:
                continue
            block_match = BLOCK_RE.match(line)
            if block_match:
                current_block = int(block_match.group(1))
                blocks.add(current_block)
                block_min = current_block if block_min is None else min(block_min, current_block)
                block_max = current_block if block_max is None else max(block_max, current_block)
            hash_match = HASH_RE.match(line)
            if hash_match:
                tx_hash = hash_match.group(1).lower()
                hashes[tx_hash] += 1
                current_hashes.append(tx_hash)
        if in_event and current_block is None:
            missing_block += 1
        if in_event:
            event_keys[(current_block, tuple(current_hashes))] += 1
    return {
        "member": member,
        "bytes": archive.getinfo(member).file_size,
        "event_records": events,
        "unique_block_count": len(blocks),
        "min_block": block_min,
        "max_block": block_max,
        "hash_occurrences": sum(hashes.values()),
        "unique_transaction_hash_count": len(hashes),
        "duplicate_hash_occurrences": sum(count - 1 for count in hashes.values() if count > 1),
        "event_records_missing_block": missing_block,
        "unique_event_key_count_in_log": len(event_keys),
        "duplicate_event_key_occurrences_in_log": sum(count - 1 for count in event_keys.values() if count > 1),
        "_block_numbers": blocks,
        "_hashes": set(hashes),
        "_event_keys": event_keys,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    md5, sha256, size = file_digests(args.archive)
    if md5 != EXPECTED_MD5 or sha256 != EXPECTED_SHA256:
        raise SystemExit("Archive checksum does not match the pinned Dataverse file")

    with zipfile.ZipFile(args.archive) as archive:
        infos = archive.infolist()
        corrupt_member = archive.testzip()
        if corrupt_member is not None:
            raise SystemExit(f"ZIP CRC failure in member: {corrupt_member}")
        files = [info for info in infos if not info.is_dir()]
        logs = sorted(info.filename for info in files
                      if info.filename.startswith(PREFIX) and info.filename.lower().endswith(".log"))
        log_audits = [audit_log(archive, member) for member in logs]
        all_blocks = set().union(*(row["_block_numbers"] for row in log_audits)) if log_audits else set()
        all_hashes = set().union(*(row["_hashes"] for row in log_audits)) if log_audits else set()
        all_event_keys: Counter[tuple[int | None, tuple[str, ...]]] = Counter()
        for row in log_audits:
            all_event_keys.update(row["_event_keys"])
        total = {
            "event_records": sum(row["event_records"] for row in log_audits),
            "unique_event_key_count_across_logs": len(all_event_keys),
            "duplicate_event_key_occurrences_across_logs": sum(
                count - 1 for count in all_event_keys.values() if count > 1),
            "unique_block_count": len(all_blocks),
            "hash_occurrences": sum(row["hash_occurrences"] for row in log_audits),
            "unique_transaction_hash_count_across_logs": len(all_hashes),
            "event_records_missing_block": sum(row["event_records_missing_block"] for row in log_audits),
        }
        total["min_block"] = min((row["min_block"] for row in log_audits if row["min_block"] is not None), default=None)
        total["max_block"] = max((row["max_block"] for row in log_audits if row["max_block"] is not None), default=None)
        prefix_counts = Counter(info.filename.split("/", 1)[1].split("/", 1)[0]
                                for info in files if "/" in info.filename)
        manifest = {
            "schema_version": "geth-multitoken-dataverse-audit-v1",
            "audit_script_sha256": file_digests(Path(__file__))[1],
            "source": {
                "paper_doi": "10.1007/s10791-025-09694-z",
                "dataset_doi": DATASET_DOI,
                "metadata_api_url": "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/CISBL7",
                "metadata_api_response_sha256": METADATA_API_SHA256,
                "dataverse_dataset_id": 11028450,
                "dataverse_file_id": 11028451,
                "version": "1.0",
                "released_at": "2025-03-25T14:39:26Z",
                "license": "CC0-1.0 (Dataverse metadata)",
                "file_name": ARCHIVE_MEMBER,
                "file_bytes": size,
                "file_md5": md5,
                "file_sha256": sha256,
            },
            "archive": {
                "member_count_including_directories": len(infos),
                "file_count": len(files),
                "uncompressed_bytes": sum(info.file_size for info in infos),
                "top_level_directory_file_counts": dict(sorted(prefix_counts.items())),
                "detector_log_member_count": len(logs),
                "all_member_crc_check": "PASS",
            },
            "parsed_detector_logs": [{key: value for key, value in row.items()
                                      if not key.startswith("_")} for row in log_audits],
            "totals": total,
            "limitations": [
                "Logs are outputs of the paper's detector; the paper evaluates against EigenPhi, so these are not independent ground-truth labels.",
                "The paper's evaluated block range is post-Merge and outside the project's current pre-London backend cohort.",
                "This audit parses hashes and block numbers only; it does not verify transactions/receipts against canonical RPC or run the detector code.",
                "The archive contains a full Geth source tree and compiled binaries; none were extracted or executed.",
            ],
            "disposition": "REPRODUCIBLE_POST_MERGE_DETECTOR_OUTPUTS_NOT_ELIGIBLE_FOR_PRELONDON_HOLDOUT",
        }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"logs": len(log_audits), **total, "manifest": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
