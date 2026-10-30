"""Recheck RPC scan artifacts, block-window disjointness, and source checksums.

Run from the repository root, for example:
  uv run python scripts/audit_rpc_candidate_windows.py \
    --run-manifest data/manifests/rpc-candidate-run-....json \
    --output data/manifests/rpc-candidate-window-overlap-audit-seedNN.json

The scan manifests must list the earlier scan manifests they excluded. This
audit verifies those checksums and compares the sampled inclusive block ranges.
"""
from __future__ import annotations

import argparse
import heapq
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def repo_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def windows(manifest: dict[str, Any]) -> list[dict[str, int]]:
    sampling = manifest.get("block_window_sampling", {})
    result = sampling.get("windows", [])
    if result:
        return [
            {"from_block": int(item["from_block"]), "to_block": int(item["to_block"])}
            for item in result
        ]
    # Historical scan manifests store window bounds on each raw file row.
    return [
        {"from_block": int(item["from_block"]), "to_block": int(item["to_block"])}
        for item in manifest.get("raw_window_files", [])
    ]


def check_disjoint(items: list[dict[str, int]]) -> tuple[bool, list[dict[str, int]]]:
    ordered = sorted(items, key=lambda item: (item["from_block"], item["to_block"]))
    overlaps = []
    for left, right in zip(ordered, ordered[1:]):
        if right["from_block"] <= left["to_block"]:
            overlaps.append({
                "left_from": left["from_block"], "left_to": left["to_block"],
                "right_from": right["from_block"], "right_to": right["to_block"],
            })
    return not overlaps, overlaps


def cross_overlap_summary(
    current: list[dict[str, int]], prior: list[dict[str, int]], example_limit: int = 20,
) -> tuple[int, list[dict[str, int]]]:
    """Count intersecting interval pairs with a sweep instead of a Cartesian scan."""
    ordered_current = sorted(current, key=lambda item: (item["from_block"], item["to_block"]))
    ordered_prior = sorted(prior, key=lambda item: (item["from_block"], item["to_block"]))
    if not check_disjoint(ordered_current)[0]:
        examples = []
        overlap_count = 0
        for now in ordered_current:
            for before in ordered_prior:
                if now["from_block"] <= before["to_block"] and before["from_block"] <= now["to_block"]:
                    overlap_count += 1
                    if len(examples) < example_limit:
                        examples.append({
                            "current_from": now["from_block"], "current_to": now["to_block"],
                            "prior_from": before["from_block"], "prior_to": before["to_block"],
                        })
        return overlap_count, examples
    active: dict[int, dict[str, int]] = {}
    ending: list[tuple[int, int]] = []
    prior_index = 0
    overlap_count = 0
    examples = []
    for now in ordered_current:
        while (prior_index < len(ordered_prior)
               and ordered_prior[prior_index]["from_block"] <= now["to_block"]):
            before = ordered_prior[prior_index]
            active[prior_index] = before
            heapq.heappush(ending, (before["to_block"], prior_index))
            prior_index += 1
        while ending and ending[0][0] < now["from_block"]:
            _, expired_index = heapq.heappop(ending)
            active.pop(expired_index, None)
        overlap_count += len(active)
        for before in active.values():
            if len(examples) >= example_limit:
                break
            examples.append({
                "current_from": now["from_block"], "current_to": now["to_block"],
                "prior_from": before["from_block"], "prior_to": before["to_block"],
            })
    return overlap_count, examples


def coverage_union_summary(
    intervals: list[dict[str, int]], lower: int, upper: int,
) -> dict[str, Any]:
    """Describe the union coverage and any block gaps in an inclusive range."""
    merged: list[tuple[int, int]] = []
    clipped = sorted((max(lower, row["from_block"]), min(upper, row["to_block"]))
                     for row in intervals
                     if row["to_block"] >= lower and row["from_block"] <= upper)
    for start, end in clipped:
        if start > end:
            continue
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    gaps: list[tuple[int, int]] = []
    cursor = lower
    for start, end in merged:
        if cursor < start:
            gaps.append((cursor, start - 1))
        cursor = max(cursor, end + 1)
    if cursor <= upper:
        gaps.append((cursor, upper))
    covered_blocks = sum(end - start + 1 for start, end in merged)
    return {
        "block_range": [lower, upper],
        "total_blocks": upper - lower + 1,
        "covered_blocks": covered_blocks,
        "remaining_unscanned_blocks": sum(end - start + 1 for start, end in gaps),
        "remaining_unscanned_interval_count": len(gaps),
        "remaining_unscanned_interval_examples": [
            {"from_block": start, "to_block": end} for start, end in gaps[:20]
        ],
        "complete": not gaps,
        "included_window_count": len(intervals),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    run_path = repo_path(args.run_manifest)
    run = load_json(run_path)
    current = windows(run)
    seed = int(run["block_window_sampling"]["seed"])
    raw_root = repo_path(run["raw_dir"])
    raw_manifest_path = raw_root / "manifest.json"
    raw_manifest = load_json(raw_manifest_path)
    raw_manifest_digest = sha256(raw_manifest_path)

    raw_windows = []
    raw_checks_ok = True
    for entry in run.get("raw_window_files", []):
        raw_file = raw_root / entry["raw_file"]
        exists = raw_file.is_file()
        actual_digest = sha256(raw_file) if exists else None
        try:
            content = json.loads(raw_file.read_text(encoding="utf-8")) if exists else None
            actual_count = len(content) if isinstance(content, list) else -1
        except (OSError, json.JSONDecodeError):
            actual_count = -1
        valid = bool(
            exists
            and actual_digest == entry.get("sha256")
            and actual_count == int(entry.get("swap_log_count", -2))
        )
        raw_checks_ok = raw_checks_ok and valid
        raw_windows.append({
            "from_block": int(entry["from_block"]),
            "to_block": int(entry["to_block"]),
            "raw_file": entry["raw_file"],
            "sha256": actual_digest,
            "swap_log_count": actual_count,
            "valid": valid,
        })

    # Confirm the raw directory's manifest captures the same per-window evidence.
    raw_manifest_entries = raw_manifest.get("raw_window_files", [])
    manifest_rows_ok = len(raw_manifest_entries) == len(run.get("raw_window_files", []))
    if manifest_rows_ok:
        for left, right in zip(raw_manifest_entries, run.get("raw_window_files", [])):
            if any(left.get(key) != right.get(key) for key in ("from_block", "to_block", "raw_file", "sha256", "swap_log_count")):
                manifest_rows_ok = False
                break

    prior_checks = []
    prior_intervals: list[dict[str, int]] = []
    prior_checks_ok = True
    lower = int(run["block_window_sampling"]["lower_block"])
    upper = int(run["block_window_sampling"]["upper_block_exclusive"]) - 1
    for item in run.get("excluded_scan_manifests", []):
        prior_path = repo_path(item["path"])
        exists = prior_path.is_file()
        digest = sha256(prior_path) if exists else None
        try:
            prior = load_json(prior_path) if exists else {}
            prior_windows = windows(prior)
            # The scanner records how many prior windows intersect this scan's
            # requested block range. Compare those clipped intervals, matching
            # the scanner's exclusion behavior for older, wider scans.
            prior_windows = [
                {"from_block": max(lower, row["from_block"]),
                 "to_block": min(upper, row["to_block"])}
                for row in prior_windows
                if row["to_block"] >= lower and row["from_block"] <= upper
            ]
            expected_count = int(item.get("window_count", len(prior_windows)))
            valid = digest == item.get("sha256") and len(prior_windows) == expected_count
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
            prior, prior_windows, valid = {}, [], False
        prior_checks_ok = prior_checks_ok and valid
        prior_intervals.extend(prior_windows)
        prior_checks.append({
            "path": Path(item["path"]).as_posix(),
            "sha256": digest,
            "valid": valid,
            "window_count": len(prior_windows),
        })

    current_disjoint, internal_overlaps = check_disjoint(current)
    prior_overlap_count, overlap_examples = cross_overlap_summary(current, prior_intervals)
    coverage_union = coverage_union_summary([*prior_intervals, *current], lower, upper)
    sampled_blocks = sum(item["to_block"] - item["from_block"] + 1 for item in current)
    sample = run["block_window_sampling"]
    expected_blocks = int(sample["window_count"]) * int(sample["window_size"])
    expected_run_hashes = {
        "candidate_pool": (run.get("candidate_pool_path"), run.get("candidate_pool_sha256")),
        "strata": (run.get("strata_path"), run.get("strata_sha256")),
    }
    source_checks = {}
    for name, (path_value, expected_hash) in expected_run_hashes.items():
        path = repo_path(path_value) if path_value else None
        actual = sha256(path) if path and path.is_file() else None
        source_checks[name] = bool(actual is not None and actual == expected_hash)
    scope_path_value = run.get("scope_results_path")
    if scope_path_value:
        scope_path = repo_path(scope_path_value)
        scope_hash = sha256(scope_path) if scope_path.is_file() else None
        source_checks["scope"] = bool(scope_hash is not None and scope_hash == run.get("scope_results_sha256"))
    else:
        source_checks["scope"] = (
            run.get("scope_gate_executed") is False
            and run.get("scope_results_sha256") is None
        )
    exclusion = run.get("pilot_pool_exclusion", {})
    exclusion_path = repo_path(exclusion["path"]) if exclusion.get("path") else None
    exclusion_hash = sha256(exclusion_path) if exclusion_path and exclusion_path.is_file() else None
    source_checks["pool_exclusion"] = bool(exclusion_hash and exclusion_hash == exclusion.get("sha256"))
    token_registry = run.get("token_scope_registry")
    if token_registry:
        registry_path = repo_path(token_registry.get("path", ""))
        registry_exists = registry_path.is_file()
        registry_hash = sha256(registry_path) if registry_exists else None
        try:
            registry_document = load_json(registry_path) if registry_exists else {}
            registry_identity_ok = (
                registry_hash == token_registry.get("sha256")
                and registry_document.get("registry_version") == token_registry.get("registry_version")
                and len(registry_document.get("tokens", [])) == token_registry.get("token_count")
            )
        except (OSError, json.JSONDecodeError, TypeError):
            registry_identity_ok = False
        source_checks["token_scope_registry"] = bool(registry_identity_ok)
    else:
        # Legacy runs predate the registry pin; preserve their existing audits.
        registry_path, registry_hash = None, None
        source_checks["token_scope_registry"] = True
    scanner_snapshot = run.get("preprocessing_script_snapshot")
    if scanner_snapshot:
        snapshot_path = repo_path(scanner_snapshot.get("path", ""))
        snapshot_hash = sha256(snapshot_path) if snapshot_path.is_file() else None
        source_checks["scanner_source_snapshot"] = bool(
            snapshot_hash == scanner_snapshot.get("sha256")
            and snapshot_hash == run.get("preprocessing_script_sha256")
        )
    else:
        snapshot_path, snapshot_hash = None, None
        source_checks["scanner_source_snapshot"] = True
    run_manifest_hash = sha256(run_path)
    raw_windows_match_sample = [
        (int(item["from_block"]), int(item["to_block"]))
        for item in run.get("raw_window_files", [])
    ] == [(item["from_block"], item["to_block"]) for item in current]
    run_manifest_entries_ok = (
        len(current) == int(sample["window_count"]) and raw_windows_match_sample
    )
    checks = {
        "candidate_pool_checksum": source_checks["candidate_pool"],
        "current_windows_disjoint": current_disjoint,
        "no_cross_scan_overlap": prior_overlap_count == 0,
        "pool_exclusion_checksum": source_checks["pool_exclusion"],
        "prior_manifest_checksums": prior_checks_ok,
        "raw_checksums_and_counts": raw_checks_ok and manifest_rows_ok,
        "sampled_blocks": sampled_blocks == expected_blocks,
        "scope_checksum": source_checks["scope"],
        "scanner_source_snapshot_checksum": source_checks["scanner_source_snapshot"],
        "strata_checksum": source_checks["strata"],
        "token_scope_registry_checksum": source_checks["token_scope_registry"],
        "window_count": run_manifest_entries_ok,
    }
    all_pass = all(checks.values())
    report = {
        "schema_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "status": ("COMPLETE_ZERO_CANDIDATES" if int(run.get("candidate_count", 0)) == 0 else
                   "CANDIDATES_SCOPE_PENDING" if run.get("scope_gate_executed") is False else "CANDIDATES_EMITTED"),
        "all_checks_passed": all_pass,
        "checks": checks,
        "block_range": [int(sample["lower_block"]), int(sample["upper_block_exclusive"]) - 1],
        "window_size": int(sample["window_size"]),
        "sampled_windows": len(current),
        "sampled_blocks": sampled_blocks,
        "swap_log_count": sum(int(item.get("swap_log_count", 0)) for item in raw_windows),
        "candidate_count": int(run.get("candidate_count", -1)),
        "run_manifest": Path(args.run_manifest).as_posix(),
        "run_manifest_sha256": run_manifest_hash,
        "raw_manifest": (raw_manifest_path.relative_to(ROOT)).as_posix(),
        "raw_manifest_sha256": raw_manifest_digest,
        "candidate_pool": Path(run["candidate_pool_path"]).as_posix(),
        "candidate_pool_sha256": run.get("candidate_pool_sha256"),
        "scope_results": (Path(run["scope_results_path"]).as_posix()
                          if run.get("scope_results_path") else None),
        "scope_results_sha256": run.get("scope_results_sha256"),
        "strata": Path(run["strata_path"]).as_posix(),
        "strata_sha256": run.get("strata_sha256"),
        "pool_exclusion_manifest": Path(exclusion["path"]).as_posix(),
        "pool_exclusion_sha256": exclusion_hash,
        "token_scope_registry": (dict(path=Path(token_registry["path"]).as_posix(),
            sha256=registry_hash, registry_version=token_registry.get("registry_version"),
            token_count=token_registry.get("token_count")) if token_registry else None),
        "scanner_source_snapshot": (dict(path=Path(scanner_snapshot["path"]).as_posix(),
            sha256=snapshot_hash) if scanner_snapshot else None),
        "prior_scan_manifests_checked": len(prior_checks),
        "prior_windows_checked": len(prior_intervals),
        "coverage_union": coverage_union,
        "prior_manifest_checks": prior_checks,
        "internal_window_overlap_count": len(internal_overlaps),
        "cross_scan_window_overlap_count": prior_overlap_count,
        "overlap_examples": overlap_examples + internal_overlaps,
        "raw_windows": raw_windows,
        "limitations": [
            "No candidate was emitted, so no replay unit was added." if int(run.get("candidate_count", 0)) == 0 else "Candidate output exists; scope and connected-component checks still govern eligibility.",
            "Scope gate was not executed for this run; pilot-leakage and component selection must precede scope gating." if run.get("scope_gate_executed") is False else "Scope results are recorded in the linked scope manifest.",
            "These post-hoc scans add search coverage only and are not confirmatory.",
        ],
    }
    output = repo_path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": output.relative_to(ROOT).as_posix(), "seed": seed, "all_checks_passed": all_pass, "sampled_blocks": sampled_blocks, "swap_log_count": report["swap_log_count"], "candidate_count": report["candidate_count"], "prior_windows_checked": len(prior_intervals), "cross_scan_window_overlap_count": prior_overlap_count}, indent=2))
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
