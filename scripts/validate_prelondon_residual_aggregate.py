#!/usr/bin/env python3
"""Validate hashes, arithmetic, and coverage packaging for a residual aggregate."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--aggregate",
        type=Path,
        default=Path("data/manifests/prelondon-residual-discovery-seeds15-24-aggregate.json"),
    )
    parser.add_argument(
        "--coverage-json",
        type=Path,
        default=Path("data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json"),
    )
    parser.add_argument(
        "--coverage-gzip",
        type=Path,
        default=Path("data/manifests/rpc-prelondon-window-union-20261101-post-seed24.json.gz"),
    )
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    aggregate_path = (repo / args.aggregate).resolve()
    coverage_json_path = (repo / args.coverage_json).resolve()
    coverage_gzip_path = (repo / args.coverage_gzip).resolve()
    aggregate = read_json(aggregate_path)
    errors: list[str] = []

    field_map = {
        "positions_scanned": ("scan", "completed_windows"),
        "swap_logs": ("scan", "logs_count"),
        "nominations": ("scan", "candidate_count"),
        "components": ("components", "connected_components"),
        "tainted_components": ("components", "tainted_components"),
        "selected_for_scope": ("components", "selected_for_scope"),
        "scan_rpc_calls": ("scan", "rpc_calls"),
    }
    for seed, expected_hashes in aggregate["input_artifact_hashes"].items():
        summary_path = repo / f"data/manifests/prelondon-residual-discovery-{seed}-summary.json"
        prereg_path = repo / f"data/manifests/preregistered-prelondon-residual-discovery-{seed}.json"
        for label, path, expected in (
            ("summary", summary_path, expected_hashes["summary_sha256"]),
            ("preregistration", prereg_path, expected_hashes["preregistration_sha256"]),
        ):
            if not path.is_file():
                errors.append(f"seed {seed}: missing {label} {path.relative_to(repo)}")
            elif sha256(path) != expected:
                errors.append(f"seed {seed}: {label} SHA-256 mismatch")
        if not summary_path.is_file():
            continue
        summary = read_json(summary_path)
        row = next(item for item in aggregate["per_seed"] if str(item["seed"]) == seed)
        observed = {
            key: summary.get(section, {}).get(field)
            for key, (section, field) in field_map.items()
        }
        observed["identity_matched"] = summary["identity"]["canonical_identity_status_counts"].get(
            "CANONICAL_ROLE_IDENTITIES_MATCHED", 0
        )
        observed["identity_mismatched"] = summary["scan"]["candidate_count"] - observed["identity_matched"]
        for key, value in observed.items():
            if value != row[key]:
                errors.append(f"seed {seed}: {key} {value!r} != aggregate {row[key]!r}")

    total_field_map = {
        "positions_scanned": "sampled_positions",
        "swap_logs": "swap_logs",
        "nominations": "nominations",
        "identity_matched": "identity_matched",
        "identity_mismatched": "identity_mismatched",
        "components": "components",
        "tainted_components": "tainted_components",
        "selected_for_scope": "selected_for_scope",
        "scan_rpc_calls": "scan_rpc_calls",
    }
    for seed_field, total_field in total_field_map.items():
        actual = sum(row[seed_field] for row in aggregate["per_seed"])
        expected = aggregate["totals"][total_field]
        if actual != expected:
            errors.append(f"total {total_field}: {actual} != aggregate {expected}")

    coverage_gzip_exact_match = False
    if not coverage_json_path.is_file() or not coverage_gzip_path.is_file():
        errors.append("coverage JSON or gzip file is missing")
    else:
        coverage_raw = coverage_json_path.read_bytes()
        coverage_gzip_exact_match = gzip.decompress(coverage_gzip_path.read_bytes()) == coverage_raw
        if not coverage_gzip_exact_match:
            errors.append("coverage gzip does not decompress to the exact JSON bytes")
        coverage = json.loads(coverage_raw)
        expected_coverage = aggregate["coverage_after_seed24"]
        for key in ("covered_block_count", "residual_block_count", "residual_interval_count"):
            if coverage.get(key) != expected_coverage[key]:
                errors.append(f"coverage {key}: {coverage.get(key)!r} != aggregate {expected_coverage[key]!r}")

    result = {
        "aggregate": str(aggregate_path.relative_to(repo)),
        "seed_pairs_checked": len(aggregate["input_artifact_hashes"]),
        "coverage_gzip_exact_match": coverage_gzip_exact_match,
        "covered_positions": aggregate["coverage_after_seed24"]["covered_block_count"],
        "residual_positions": aggregate["coverage_after_seed24"]["residual_block_count"],
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
    }
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
