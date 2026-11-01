"""Audit the versioned GasTrace Figshare artifact without running its code."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import zipfile
from pathlib import Path


EXPECTED_SHA256 = "4fb56bc36679079b8e6e810b180260693eb99a498a2182c13ce5ee0c771f0b2a"
EXPECTED_MD5 = "d4a0815479f0997aa062c8055e71b5df"
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
EXPECTED_MEMBERS = {
    "GFCC/accuracy_barchart.pdf",
    "GFCC/Address_features.db",
    "GFCC/Attacker_addresses.json",
    "GFCC/Confusion_Matrices.pdf",
    "GFCC/First_round_of_classification.py",
    "GFCC/Normal_addresses.json",
    "GFCC/Pre_feature_extraction.py",
    "GFCC/R2 _without_validation_set.py",
    "GFCC/Second_round_of_classification.py",
    "GFCC/violin_plot_metrics.pdf",
}


def digest(path: Path, algorithm: str) -> str:
    hasher = hashlib.new(algorithm)
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    sha256 = digest(args.archive, "sha256")
    md5 = digest(args.archive, "md5")
    if sha256 != EXPECTED_SHA256 or md5 != EXPECTED_MD5:
        raise ValueError("Archive checksum does not match the pinned Figshare v1 file")

    with zipfile.ZipFile(args.archive) as archive:
        members = {item.filename: item.file_size for item in archive.infolist()
                   if not item.is_dir()}
        if set(members) != EXPECTED_MEMBERS:
            raise ValueError("Archive members differ from the pinned version 1 artifact")
        attackers = json.loads(archive.read("GFCC/Attacker_addresses.json"))
        normals = json.loads(archive.read("GFCC/Normal_addresses.json"))
        if not isinstance(attackers, list) or not isinstance(normals, list):
            raise ValueError("Expected JSON address arrays")
        attackers = [value.lower() for value in attackers]
        normals = [value.lower() for value in normals]
        if any(not ADDRESS_RE.fullmatch(value) for value in attackers + normals):
            raise ValueError("Invalid Ethereum address in source lists")
        if len(attackers) != len(set(attackers)) or len(normals) != len(set(normals)):
            raise ValueError("Duplicate address in source label lists")
        if set(attackers) & set(normals):
            raise ValueError("Positive and negative source labels overlap")

        database = sqlite3.connect(":memory:")
        database.deserialize(archive.read("GFCC/Address_features.db"))
        tables = [row[0] for row in database.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        if tables != ["Address"]:
            raise ValueError(f"Unexpected SQLite tables: {tables}")
        columns = [row[1] for row in database.execute('PRAGMA table_info("Address")')]
        rows = database.execute(
            'SELECT address, "Flag" FROM "Address"').fetchall()
        database.close()

    table_addresses = [str(address).lower() for address, _ in rows]
    if len(table_addresses) != len(set(table_addresses)):
        raise ValueError("Duplicate address in feature table")
    flags = {str(address).lower(): int(flag) for address, flag in rows}
    if set(flags) != set(attackers) | set(normals):
        raise ValueError("Address lists do not match the feature-table population")
    if any(flags[address] != 1 for address in attackers):
        raise ValueError("Attacker list disagrees with SQLite Flag labels")
    if any(flags[address] != 0 for address in normals):
        raise ValueError("Normal list disagrees with SQLite Flag labels")

    result = {
        "schema_version": "gastrace-account-dataset-audit-v1",
        "source_paper": "GasTrace: Detecting Sandwich Attack Malicious Accounts in Ethereum",
        "paper_url": "https://arxiv.org/abs/2405.19971",
        "figshare_article_id": 25142996,
        "figshare_version": 1,
        "figshare_doi": "10.6084/m9.figshare.25142996.v1",
        "figshare_file_id": 44403113,
        "figshare_file_name": "GFCC.zip",
        "figshare_download_url": "https://ndownloader.figshare.com/files/44403113",
        "figshare_license": "CC BY 4.0",
        "archive_path": str(args.archive).replace("\\", "/"),
        "archive_bytes": args.archive.stat().st_size,
        "archive_sha256": sha256,
        "archive_md5": md5,
        "members": members,
        "sqlite_table": "Address",
        "sqlite_row_count": len(rows),
        "sqlite_columns": columns,
        "source_positive_account_count": len(attackers),
        "source_negative_account_count": len(normals),
        "source_labels_match_feature_table": True,
        "transaction_hash_field_present": any(
            column.lower() in {"hash", "tx_hash", "transaction_hash"}
            for column in columns),
        "block_number_field_present": any("block" in column.lower()
                                           for column in columns),
        "label_unit": "ACCOUNT_ADDRESS",
        "independent_human_ground_truth": "NOT_DOCUMENTED",
        "candidate_case_pool_eligible": False,
        "decision": "ACCOUNT_LEVEL_ONLY_NO_TRANSACTION_OR_BLOCK_IDENTIFIERS",
        "limitations": [
            "The artifact provides account labels/features but no transaction hashes or block numbers.",
            "The paper frames the positive class as malicious sandwich accounts; it is not a human-adjudicated transaction-level case set.",
            "The feature database and address lists do not define a reproducible transaction sampling frame for the project's case-level holdout.",
            "The ZIP's supplied classification scripts were not executed.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "archive_sha256", "sqlite_row_count", "source_positive_account_count",
        "source_negative_account_count", "transaction_hash_field_present",
        "block_number_field_present", "decision")}, indent=2))
    print("manifest", args.out)


if __name__ == "__main__":
    main()
