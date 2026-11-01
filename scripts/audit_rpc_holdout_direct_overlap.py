#!/usr/bin/env python3
"""Audit exact block/pool/signer/transaction overlap against archived holdout JSONL."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEX_ENTITY = re.compile(r"^0x[0-9a-fA-F]{40}$|^0x[0-9a-fA-F]{64}$")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL at {path}:{line_number}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Expected object at {path}:{line_number}")
        rows.append(row)
    return rows


def collect_candidate_entities(rows: list[dict]) -> dict[str, set[str]]:
    entities = {"pool": set(), "signer": set(), "transaction": set(), "block": set()}
    for row in rows:
        if row.get("block_number") is not None:
            entities["block"].add(str(int(row["block_number"])))
        for field in ("pair", "pool", "pool_address", "pair_address"):
            value = row.get(field)
            if isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]{40}", value):
                entities["pool"].add(value.lower())
        for field in ("signers", "signer_addresses"):
            values = row.get(field, [])
            if isinstance(values, str):
                values = [values]
            for value in values if isinstance(values, list) else []:
                if isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]{40}", value):
                    entities["signer"].add(value.lower())
        for field in ("role_hashes", "role_transaction_hashes", "victim_transaction_hash"):
            values = row.get(field, [])
            if isinstance(values, str):
                values = [values]
            for value in values if isinstance(values, list) else []:
                if isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]{64}", value):
                    entities["transaction"].add(value.lower())
    if not any(entities.values()):
        raise ValueError("Candidate frame has no recognized block/pool/signer/transaction identities")
    return entities


def values_in_row(row: dict) -> tuple[set[str], set[str]]:
    hex_values: set[str] = set()
    blocks: set[str] = set()

    def visit(value, key=""):
        if isinstance(value, dict):
            for child_key, child in value.items():
                visit(child, child_key)
        elif isinstance(value, list):
            for child in value:
                visit(child, key)
        elif isinstance(value, str) and HEX_ENTITY.fullmatch(value):
            hex_values.add(value.lower())
            if key in {"block_number", "block", "number"}:
                try:
                    blocks.add(str(int(value, 16) if value.startswith("0x") else int(value)))
                except ValueError:
                    pass
        elif type(value) is int and key in {"block_number", "block", "number"}:
            blocks.add(str(value))

    visit(row)
    return hex_values, blocks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-frame", type=Path, required=True, help="selected candidate JSONL")
    parser.add_argument("--manifests-dir", type=Path, default=ROOT / "data/manifests")
    parser.add_argument("--exclude-prefix", action="append", default=[],
                        help="prior-artifact filename prefix to omit; repeatable")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidate_path = args.candidate_frame if args.candidate_frame.is_absolute() else ROOT / args.candidate_frame
    manifests_dir = args.manifests_dir if args.manifests_dir.is_absolute() else ROOT / args.manifests_dir
    output_path = args.output if args.output.is_absolute() else ROOT / args.output
    rows = read_jsonl(candidate_path)
    entities = collect_candidate_entities(rows)
    candidate_refs = {
        "pool": entities["pool"], "signer": entities["signer"], "transaction": entities["transaction"]
    }
    sources, matches, row_count = [], [], 0
    excluded = [candidate_path.resolve()]
    for path in sorted(manifests_dir.glob("rpc-holdout-*.jsonl")):
        if path.resolve() in excluded or any(path.name.startswith(prefix) for prefix in args.exclude_prefix):
            continue
        prior_rows = read_jsonl(path)
        source = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path), "rows": len(prior_rows)}
        sources.append(source)
        row_count += len(prior_rows)
        for line_number, row in enumerate(prior_rows, 1):
            hex_values, blocks = values_in_row(row)
            for kind, wanted in candidate_refs.items():
                overlap = sorted(wanted & hex_values)
                for value in overlap:
                    matches.append({"entity_type": kind, "value": value, "source": source["path"],
                                    "line": line_number, "case_id": row.get("case_id") or row.get("blind_id")})
            overlap_blocks = sorted(entities["block"] & blocks)
            for value in overlap_blocks:
                matches.append({"entity_type": "block", "value": int(value), "source": source["path"],
                                "line": line_number, "case_id": row.get("case_id") or row.get("blind_id")})

    report = {
        "schema_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "candidate_frame": candidate_path.relative_to(ROOT).as_posix(),
        "candidate_frame_sha256": sha256(candidate_path),
        "candidate_rows": len(rows),
        "candidate_entity_counts": {key: len(value) for key, value in entities.items()},
        "prior_manifest_glob": "data/manifests/rpc-holdout-*.jsonl",
        "excluded_prefixes": args.exclude_prefix,
        "sources": sources,
        "source_file_count": len(sources),
        "source_row_count": row_count,
        "direct_overlap_count": len(matches),
        "matches": matches,
        "rule": "Exact identity intersection for block number, pair/pool address, signer address, and role transaction hash across all archived matching JSONL rows.",
        "limitations": [
            "This proves no exact overlap in the listed, checksum-pinned manifests; it cannot detect omitted records or identity aliases not represented in the candidate frame.",
            "The associated selection-frame audit remains the authority for pilot exclusions and connected-component membership in its supplied prior selection inputs.",
        ],
    }
    if not output_path.is_absolute():
        output_path = ROOT / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"output": output_path.relative_to(ROOT).as_posix(),
                      "source_file_count": len(sources), "source_row_count": row_count,
                      "direct_overlap_count": len(matches)}, indent=2))
    return 0 if not matches else 2


if __name__ == "__main__":
    raise SystemExit(main())
