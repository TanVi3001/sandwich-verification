"""Join source-level sandwich bundles to metadata and draw a block-stratified screen sample."""

from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import random
import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STUDY_START = 10_000_835
PREMERGE_END = 15_537_394
STRATUM_WIDTH = 500_000
HEX_ENTITY = re.compile(r"^0x[0-9a-fA-F]{40}$|^0x[0-9a-fA-F]{64}$")


def _block_number(value: object) -> int | None:
    if type(value) is int:
        return value
    if isinstance(value, str):
        try:
            return int(value, 16) if value.startswith("0x") else int(value)
        except ValueError:
            return None
    return None


def load_local_history(manifests_dir: Path) -> dict[str, object]:
    addresses: set[str] = set()
    hashes: set[str] = set()
    blocks: set[int] = set()
    intervals: list[tuple[int, int]] = []
    files: list[dict[str, object]] = []

    def visit(value: object) -> None:
        if isinstance(value, dict):
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
        elif isinstance(value, str) and HEX_ENTITY.fullmatch(value):
            item = value.lower()
            (addresses if len(item) == 42 else hashes).add(item)

    def observe(doc: object) -> None:
        if not isinstance(doc, dict):
            return
        visit(doc)
        number = _block_number(doc.get("block_number"))
        if number is not None:
            blocks.add(number)
        sampling = doc.get("block_window_sampling")
        if isinstance(sampling, dict):
            for window in sampling.get("windows", []):
                if isinstance(window, dict):
                    start = _block_number(window.get("from_block"))
                    end = _block_number(window.get("to_block"))
                    if start is not None and end is not None and start <= end:
                        intervals.append((start, end))

    row_count = 0
    for path in sorted(manifests_dir.glob("*")):
        if not path.is_file() or path.suffix not in {".json", ".jsonl"}:
            continue
        try:
            if path.suffix == ".jsonl":
                with path.open(encoding="utf-8-sig") as stream:
                    for line in stream:
                        if line.strip():
                            observe(json.loads(line))
                            row_count += 1
            else:
                observe(json.loads(path.read_text(encoding="utf-8-sig")))
                row_count += 1
            files.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            continue

    merged: list[tuple[int, int]] = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    starts = [start for start, _ in merged]
    return {
        "addresses": addresses,
        "hashes": hashes,
        "blocks": blocks,
        "intervals": merged,
        "interval_starts": starts,
        "files": files,
        "row_count": row_count,
    }


def block_in_history(block: int, history: dict[str, object]) -> bool:
    if block in history["blocks"]:
        return True
    starts = history["interval_starts"]
    position = bisect.bisect_right(starts, block) - 1
    if position < 0:
        return False
    return block <= history["intervals"][position][1]


def import_metadata(database_path: Path, nominations_path: Path) -> dict[str, int]:
    with sqlite3.connect(database_path) as database:
        database.execute("DROP TABLE IF EXISTS sandwich_tx_metadata")
        database.execute(
            "CREATE TABLE sandwich_tx_metadata ("
            "tx_hash TEXT PRIMARY KEY, block_number INTEGER NOT NULL, "
            "from_address TEXT, to_address TEXT, source_category TEXT NOT NULL)"
        )
        database.execute("CREATE INDEX idx_sandwich_tx_metadata_block ON sandwich_tx_metadata(block_number)")
        imported = 0
        batch: list[tuple[object, ...]] = []
        with nominations_path.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                batch.append((
                    str(row["tx_hash"]).lower(),
                    int(row["block_number"]),
                    str(row["from_address"]).lower() if row.get("from_address") else None,
                    str(row["to_address"]).lower() if row.get("to_address") else None,
                    str(row["source_category"]),
                ))
                if len(batch) >= 20_000:
                    database.executemany(
                        "INSERT OR REPLACE INTO sandwich_tx_metadata VALUES (?, ?, ?, ?, ?)", batch
                    )
                    imported += len(batch)
                    batch.clear()
                    database.commit()
                    print(f"metadata_rows_imported={imported:,}", flush=True)
        if batch:
            database.executemany("INSERT OR REPLACE INTO sandwich_tx_metadata VALUES (?, ?, ?, ?, ?)", batch)
            imported += len(batch)
            database.commit()
    return {"metadata_rows_imported": imported}


def screen_groups(
    database_path: Path, per_stratum: int, seed: int,
    history: dict[str, object] | None = None,
) -> tuple[dict[str, object], list[dict[str, object]]]:
    pair_counts: Counter[str] = Counter()
    block_counts: Counter[str] = Counter()
    exclusion_counts: Counter[str] = Counter()
    stratum_samples: dict[str, list[dict[str, object]]] = defaultdict(list)
    rng = random.Random(seed)
    with sqlite3.connect(database_path) as database:
        database.row_factory = sqlite3.Row
        query = """
            SELECT g.group_id, g.source_category, g.member_count,
                   m0.tx_hash AS tx0, m1.tx_hash AS tx1,
                   m0.block_number AS block_number,
                   m0.from_address AS from0, m1.from_address AS from1,
                   m0.to_address AS to0, m1.to_address AS to1
            FROM sandwich_source_groups g
            JOIN sandwich_source_group_members s0
              ON s0.group_id = g.group_id AND s0.member_ordinal = 0
            JOIN sandwich_source_group_members s1
              ON s1.group_id = g.group_id AND s1.member_ordinal = 1
            JOIN sandwich_tx_metadata m0 ON m0.tx_hash = s0.tx_hash
            JOIN sandwich_tx_metadata m1 ON m1.tx_hash = s1.tx_hash
            WHERE g.member_count = 2
              AND m0.block_number = m1.block_number
              AND ((m0.from_address IS NOT NULL AND m0.from_address = m1.from_address)
                   OR (m0.to_address IS NOT NULL AND m0.to_address = m1.to_address))
            ORDER BY m0.block_number, g.group_id
        """
        current_block: int | None = None
        current_block_candidate: dict[str, object] | None = None
        pairs_in_block = 0

        def admit_block(candidate: dict[str, object]) -> None:
            block = int(candidate["block_number"])
            stratum = f"{STUDY_START + ((block - STUDY_START) // STRATUM_WIDTH) * STRATUM_WIDTH}-{min(STUDY_START + ((block - STUDY_START) // STRATUM_WIDTH + 1) * STRATUM_WIDTH, PREMERGE_END)}"
            block_counts[stratum] += 1
            sample = stratum_samples[stratum]
            n = block_counts[stratum]
            if len(sample) < per_stratum:
                sample.append(candidate)
            else:
                index = rng.randrange(n)
                if index < per_stratum:
                    sample[index] = candidate

        for row in database.execute(query):
            block = int(row["block_number"])
            stratum = f"{STUDY_START + ((block - STUDY_START) // STRATUM_WIDTH) * STRATUM_WIDTH}-{min(STUDY_START + ((block - STUDY_START) // STRATUM_WIDTH + 1) * STRATUM_WIDTH, PREMERGE_END)}"
            if history is not None and block_in_history(block, history):
                exclusion_counts["prior_block_or_window"] += 1
                continue
            if history is not None and ({str(row["tx0"]).lower(), str(row["tx1"]).lower()} & history["hashes"]):
                exclusion_counts["prior_transaction_identity"] += 1
                continue
            if history is not None and any(
                value and str(value).lower() in history["addresses"]
                for value in (row["from0"], row["from1"], row["to0"], row["to1"])
            ):
                exclusion_counts["prior_actor_or_contract_identity"] += 1
                continue
            pair_counts[stratum] += 1
            if current_block is not None and block != current_block:
                assert current_block_candidate is not None
                admit_block(current_block_candidate)
                current_block_candidate = None
                pairs_in_block = 0
            current_block = block
            candidate = {
                "case_id": f"ISMEV_{block}_{str(row['group_id'])[:12]}",
                "block_number": block,
                "source_group_id": str(row["group_id"]),
                "source_category": str(row["source_category"]),
                "source_front_hash_candidate": str(row["tx0"]),
                "source_back_hash_candidate": str(row["tx1"]),
                "source_front_sender": row["from0"],
                "source_back_sender": row["from1"],
                "source_front_to": row["to0"],
                "source_back_to": row["to1"],
                "same_sender": bool(row["from0"] and row["from0"] == row["from1"]),
                "same_to": bool(row["to0"] and row["to0"] == row["to1"]),
            }
            pairs_in_block += 1
            if rng.randrange(pairs_in_block) == 0:
                current_block_candidate = candidate
        if current_block is not None and current_block_candidate is not None:
            admit_block(current_block_candidate)

    flat = [row for stratum in sorted(stratum_samples) for row in stratum_samples[stratum]]
    summary = {
        "schema_version": "industrial-scale-mev-pair-screen-v1",
        "candidate_definition": "Two source-labeled transaction hashes in one indexed source group, both present in the selected Uniswap-V2/pre-Merge metadata frame, same block, and same sender or same recipient.",
        "screen_is_not_scope_or_attack_verification": True,
        "stratum_width_blocks": STRATUM_WIDTH,
        "study_block_range": {"from_inclusive": STUDY_START, "to_exclusive": PREMERGE_END},
        "eligible_source_pairs": sum(pair_counts.values()),
        "eligible_pair_counts_by_block_stratum": dict(sorted(pair_counts.items())),
        "eligible_unique_blocks_by_block_stratum": dict(sorted(block_counts.items())),
        "local_history_prefilter_exclusions": dict(exclusion_counts),
        "sample_seed": seed,
        "sample_per_stratum": per_stratum,
        "selected_sample_rows": len(flat),
        "sample_counts_by_block_stratum": {key: len(value) for key, value in sorted(stratum_samples.items())},
        "randomization": "First uniformly reservoir-sample one eligible pair within each block; then reservoir-sample unique blocks within each 500,000-block stratum. Actor/pool leakage audits and canonical RPC checks remain required.",
    }
    return summary, flat


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite", type=Path, required=True)
    parser.add_argument("--nominations", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--per-stratum", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261102)
    parser.add_argument("--reuse-metadata", action="store_true")
    parser.add_argument("--exclude-local-history", action="store_true",
                        help="exclude prior manifest block windows, block identities, transaction hashes, and addresses")
    parser.add_argument("--manifests-dir", type=Path, default=Path("data/manifests"))
    args = parser.parse_args()
    started = time.monotonic()

    database_path = args.sqlite.resolve()
    nominations_path = args.nominations.resolve()
    metadata = {"metadata_rows_imported": "reused"} if args.reuse_metadata else import_metadata(database_path, nominations_path)
    manifests_dir = args.manifests_dir if args.manifests_dir.is_absolute() else ROOT / args.manifests_dir
    history = load_local_history(manifests_dir.resolve()) if args.exclude_local_history else None
    summary, sample = screen_groups(database_path, args.per_stratum, args.seed, history)
    summary["metadata_import"] = metadata
    if history is not None:
        summary["local_history_prefilter"] = {
            "manifest_file_count": len(history["files"]),
            "manifest_row_count": history["row_count"],
            "address_identity_count": len(history["addresses"]),
            "hash_identity_count": len(history["hashes"]),
            "exact_block_count": len(history["blocks"]),
            "merged_block_window_count": len(history["intervals"]),
            "merged_block_window_intervals_inclusive": [
                {"from_block": start, "to_block": end}
                for start, end in history["intervals"]
            ],
            "exact_block_min": min(history["blocks"]) if history["blocks"] else None,
            "exact_block_max": max(history["blocks"]) if history["blocks"] else None,
            "manifest_file_list_sha256": hashlib.sha256(
                json.dumps(history["files"], sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            "method": "Conservative local JSON/JSONL manifest scan; matches any 20-byte address in source sender/recipient fields and any 32-byte tx hash, plus exact blocks and declared block windows. Pool confirmation remains RPC-dependent.",
        }
    summary["elapsed_seconds"] = round(time.monotonic() - started, 1)

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "source-pair-screen-summary.json"
    sample_path = out_dir / "source-pair-screen-sample.jsonl"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with sample_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in sample:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(json.dumps({**summary, "summary_path": str(summary_path), "sample_path": str(sample_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
