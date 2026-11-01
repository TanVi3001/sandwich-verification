"""Safely inspect the public Industrial-Scale MEV pickle archive.

The script reads pickle opcodes through ``pickletools`` and never calls
``pickle.load``. It understands only the primitive dictionary layout present in
the published artifact and writes only sandwich-labeled transaction records
whose metadata places them on Ethereum before the Merge.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pickletools
import re
import sqlite3
import time
import zipfile
from collections import Counter
from pathlib import Path
from typing import BinaryIO, Iterator


TX_HASH = re.compile(r"^0x[0-9a-fA-F]{64}$")
TX_HASH_FIND = re.compile(r"0x[0-9a-fA-F]{64}")
PREMERGE_BLOCK_EXCLUSIVE = 15_537_394
UNISWAP_V2_DEPLOYMENT_BLOCK = 10_000_835
STRING_OPS = {"BINUNICODE", "BINUNICODE8", "SHORT_BINUNICODE", "UNICODE", "STRING"}
INTEGER_OPS = {"BININT", "BININT1", "BININT2", "INT", "LONG", "LONG1", "LONG4"}
GET_OPS = {"BINGET", "LONG_BINGET", "GET"}
PUT_OPS = {"BINPUT", "LONG_BINPUT", "PUT"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def primitive_pickle_values(stream: BinaryIO) -> Iterator[tuple[str, object]]:
    """Yield primitive values and resolve safe memo references; never execute pickle globals."""
    memo: dict[int, object] = {}
    memoized_strings: set[str] = set()
    next_memo_index = 0
    last_primitive: object = None

    for opcode, argument, _position in pickletools.genops(stream):
        name = opcode.name
        if name in STRING_OPS or name in INTEGER_OPS:
            value: object = argument
            last_primitive = value
            yield name, value
        elif name in GET_OPS:
            memo_index = int(argument)
            value = memo.get(memo_index)
            last_primitive = value
            if value is not None:
                yield name, value
        elif name == "MEMOIZE":
            if isinstance(last_primitive, (str, int)):
                memo_value(memo, memoized_strings, next_memo_index, last_primitive)
            next_memo_index += 1
        elif name in PUT_OPS:
            memo_index = int(argument)
            if isinstance(last_primitive, (str, int)):
                memo_value(memo, memoized_strings, memo_index, last_primitive)
            next_memo_index = max(next_memo_index, memo_index + 1)
        elif name in {"PROTO", "FRAME"}:
            continue
        else:
            last_primitive = None
            if name == "SETITEMS":
                yield name, None
            if name == "STOP":
                break


def memo_value(memo: dict[int, object], strings_seen: set[str], index: int, value: object) -> None:
    if isinstance(value, str):
        # Transaction hashes and hash bundles are only keys, never needed by GET references.
        if TX_HASH_FIND.search(value):
            return
        # Retain one memo index per repeated string; source GETs refer to the first index.
        if value in strings_seen:
            return
        strings_seen.add(value)
    memo[index] = value


def discover_sandwich_hashes(archive: Path, database_path: Path) -> tuple[Counter[str], int]:
    counts: Counter[str] = Counter()
    selected = 0
    pending_key: str | None = None

    with sqlite3.connect(database_path) as database:
        database.execute("DROP TABLE IF EXISTS sandwich_candidates")
        database.execute("CREATE TABLE sandwich_candidates (tx_hash TEXT PRIMARY KEY, source_category TEXT NOT NULL)")
    with zipfile.ZipFile(archive) as zipped, zipped.open("MEV_transactions.pkl") as stream:
        with sqlite3.connect(database_path) as database:
            for _opcode, value in primitive_pickle_values(stream):
                if not isinstance(value, str):
                    continue
                if pending_key is None:
                    if TX_HASH_FIND.search(value):
                        pending_key = value
                    continue

                category = value
                counts[category] += 1
                if "sandwich" in category.lower():
                    for tx_hash in sorted({h.lower() for h in TX_HASH_FIND.findall(pending_key)}):
                        cursor = database.execute(
                            "INSERT OR IGNORE INTO sandwich_candidates(tx_hash, source_category) VALUES (?, ?)",
                            (tx_hash, category),
                        )
                        selected += cursor.rowcount
                pending_key = None
            database.commit()

    return counts, selected


def attach_transaction_metadata(
    archive: Path,
    database_path: Path,
    output_path: Path,
) -> dict[str, object]:
    matched = 0
    missing_metadata = 0
    out_of_study_range = 0
    block_counts: Counter[int] = Counter()
    min_block: int | None = None
    max_block: int | None = None
    current_hash: str | None = None
    current_field: str | None = None
    fields: dict[str, object] = {}
    current_category: str | None = None
    is_candidate = False
    records_seen = 0
    started_at = time.monotonic()

    with zipfile.ZipFile(archive) as zipped, zipped.open("tx_data.pkl") as stream:
        with sqlite3.connect(database_path) as database, output_path.open("w", encoding="utf-8", newline="\n") as output:
            for opcode, value in primitive_pickle_values(stream):
                if opcode == "SETITEMS" and current_hash is not None:
                    records_seen += 1
                    block = fields.get("BlockNumber")
                    if is_candidate and isinstance(block, int):
                        if block < UNISWAP_V2_DEPLOYMENT_BLOCK or block >= PREMERGE_BLOCK_EXCLUSIVE:
                            out_of_study_range += 1
                        else:
                            row = {
                                "tx_hash": current_hash,
                                "block_number": block,
                                "from_address": fields.get("FromAddress"),
                                "to_address": fields.get("ToAddress"),
                                "source_category": current_category,
                            }
                            output.write(json.dumps(row, separators=(",", ":")) + "\n")
                            matched += 1
                            block_counts[block] += 1
                            min_block = block if min_block is None else min(min_block, block)
                            max_block = block if max_block is None else max(max_block, block)
                    elif is_candidate:
                        missing_metadata += 1
                    current_hash = None
                    current_category = None
                    current_field = None
                    fields = {}
                    is_candidate = False
                    if records_seen % 250_000 == 0:
                        elapsed = time.monotonic() - started_at
                        print(
                            f"metadata records={records_seen:,} matched={matched:,} "
                            f"missing={missing_metadata:,} elapsed_seconds={elapsed:.1f}",
                            flush=True,
                        )
                    continue

                if isinstance(value, str) and current_hash is None and TX_HASH.fullmatch(value):
                    current_hash = value.lower()
                    result = database.execute(
                        "SELECT source_category FROM sandwich_candidates WHERE tx_hash = ?",
                        (current_hash,),
                    ).fetchone()
                    current_category = result[0] if result else None
                    is_candidate = current_category is not None
                    continue

                if current_hash is not None:
                    if current_field is None:
                        current_field = value if isinstance(value, str) else None
                    else:
                        if is_candidate:
                            fields[current_field] = value
                        current_field = None

    return {
        "candidate_hashes": _count_sqlite_candidates(database_path),
        "metadata_matched_in_study_range": matched,
        "metadata_missing_or_unparsed": missing_metadata,
        "outside_uniswapv2_premerge_study_range": out_of_study_range,
        "block_min": min_block,
        "block_max": max_block,
        "unique_blocks": len(block_counts),
        "rows_path": output_path.as_posix(),
        "rows_sha256": sha256(output_path),
    }


def _count_sqlite_candidates(database_path: Path) -> int:
    with sqlite3.connect(database_path) as database:
        return int(database.execute("SELECT COUNT(*) FROM sandwich_candidates").fetchone()[0])


def _count_sqlite_categories(database_path: Path) -> Counter[str]:
    with sqlite3.connect(database_path) as database:
        rows = database.execute(
            "SELECT source_category, COUNT(*) FROM sandwich_candidates GROUP BY source_category"
        )
        return Counter({str(category): int(count) for category, count in rows})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--lfs-oid", required=True)
    parser.add_argument(
        "--reuse-index",
        action="store_true",
        help="Reuse an existing candidate SQLite index instead of rescanning MEV_transactions.pkl",
    )
    args = parser.parse_args()

    archive = args.archive.resolve()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if sha256(archive) != args.lfs_oid.lower():
        raise SystemExit("Archive SHA-256 does not match the pinned Git LFS object ID")

    database_path = out_dir / "sandwich-candidate-index.sqlite"
    candidate_rows_path = out_dir / "sandwich-nominations-premerge.jsonl"
    if args.reuse_index:
        if not database_path.is_file():
            raise SystemExit(f"Candidate index not found: {database_path}")
        counts = _count_sqlite_categories(database_path)
        sandwich_hash_rows = sum(counts.values())
    else:
        counts, sandwich_hash_rows = discover_sandwich_hashes(archive, database_path)
    metadata = attach_transaction_metadata(archive, database_path, candidate_rows_path)

    with zipfile.ZipFile(archive) as zipped:
        members = [
            {"name": entry.filename, "size": entry.file_size, "compressed_size": entry.compress_size}
            for entry in zipped.infolist()
        ]

    manifest = {
        "schema_version": "industrial-scale-mev-source-audit-v1",
        "source_repository": "https://github.com/OntheEvolutionOfMEVData/Industrial-Scale-MEV-Detection-and-Analysis-in-Ethereum",
        "source_commit": args.source_commit,
        "source_lfs_oid_sha256": args.lfs_oid.lower(),
        "source_license": "UNDECLARED_IN_REPOSITORY",
        "archive_size_bytes": archive.stat().st_size,
        "archive_sha256": sha256(archive),
        "archive_members": members,
        "pickle_handling": "pickletools opcode parsing only; no pickle deserialization or upstream code execution",
        "mev_transaction_label_counts": dict(sorted(counts.items())),
        "sandwich_category_hash_rows": sandwich_hash_rows,
        "metadata_screen": metadata,
        "interpretation": "External detector nominations only; no label is treated as ground truth. Candidate rows require RPC block/receipt validation, overlap grouping, scope gate, and exact original replay before counterfactual.",
    }
    manifest_path = out_dir / "source-audit-summary.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
