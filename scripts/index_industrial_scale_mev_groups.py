"""Index source-level sandwich transaction bundles without unpickling them."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import time
import zipfile
from collections import Counter
from pathlib import Path

from audit_industrial_scale_mev_dataset import TX_HASH_FIND, primitive_pickle_values


def index_groups(archive: Path, database_path: Path, checkpoint_groups: int = 25_000) -> dict[str, object]:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as database:
        database.execute("DROP TABLE IF EXISTS sandwich_source_group_members")
        database.execute("DROP TABLE IF EXISTS sandwich_source_groups")
        database.execute(
            "CREATE TABLE sandwich_source_groups ("
            "group_id TEXT PRIMARY KEY, source_category TEXT NOT NULL, member_count INTEGER NOT NULL)"
        )
        database.execute(
            "CREATE TABLE sandwich_source_group_members ("
            "group_id TEXT NOT NULL, member_ordinal INTEGER NOT NULL, tx_hash TEXT NOT NULL, "
            "PRIMARY KEY(group_id, member_ordinal))"
        )
        database.execute("CREATE INDEX idx_sandwich_group_member_hash ON sandwich_source_group_members(tx_hash)")

    category_counts: Counter[str] = Counter()
    member_count = 0
    group_count = 0
    pending_key: str | None = None
    started_at = time.monotonic()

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
                if "sandwich" in category.lower():
                    hashes = list(dict.fromkeys(h.lower() for h in TX_HASH_FIND.findall(pending_key)))
                    if hashes:
                        group_id = hashlib.sha256(
                            category.encode("utf-8") + b"\0" + " ".join(hashes).encode("ascii")
                        ).hexdigest()
                        database.execute(
                            "INSERT OR IGNORE INTO sandwich_source_groups(group_id, source_category, member_count) "
                            "VALUES (?, ?, ?)",
                            (group_id, category, len(hashes)),
                        )
                        database.executemany(
                            "INSERT OR IGNORE INTO sandwich_source_group_members(group_id, member_ordinal, tx_hash) "
                            "VALUES (?, ?, ?)",
                            [(group_id, index, tx_hash) for index, tx_hash in enumerate(hashes)],
                        )
                        group_count += 1
                        member_count += len(hashes)
                        category_counts[category] += 1
                        if group_count % checkpoint_groups == 0:
                            database.commit()
                            print(
                                f"groups={group_count:,} members={member_count:,} "
                                f"categories={dict(category_counts)} "
                                f"elapsed_seconds={time.monotonic() - started_at:.1f}",
                                flush=True,
                            )
                pending_key = None
            database.commit()

    with sqlite3.connect(database_path) as database:
        unique_groups = int(database.execute("SELECT COUNT(*) FROM sandwich_source_groups").fetchone()[0])
        unique_members = int(database.execute("SELECT COUNT(*) FROM sandwich_source_group_members").fetchone()[0])
        member_histogram = {
            str(count): int(groups)
            for count, groups in database.execute(
                "SELECT member_count, COUNT(*) FROM sandwich_source_groups GROUP BY member_count ORDER BY member_count"
            )
        }

    return {
        "source_member": "MEV_transactions.pkl",
        "pickle_handling": "pickletools opcode parsing only; no pickle deserialization",
        "groups_encountered": group_count,
        "groups_unique": unique_groups,
        "members_encountered": member_count,
        "members_unique": unique_members,
        "group_member_count_histogram": member_histogram,
        "categories": dict(sorted(category_counts.items())),
        "sqlite_index": database_path.as_posix(),
        "sqlite_size_bytes": database_path.stat().st_size,
        "elapsed_seconds": round(time.monotonic() - started_at, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--sqlite", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    result = index_groups(args.archive.resolve(), args.sqlite.resolve())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
