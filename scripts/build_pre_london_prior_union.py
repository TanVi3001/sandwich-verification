"""Build a checksum-pinned union of completed pre-London scanner windows."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOWER = 10_000_835
UPPER = 12_965_000
DEFAULT_OUTPUT = ROOT / "data/manifests/rpc-prelondon-prior-window-union-20261101.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict:
    raw = path.read_bytes()
    if path.name.endswith(".gz"):
        raw = gzip.decompress(raw)
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError(f"expected a JSON object: {path}")
    return value


def merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = []
    for start, end in sorted(ranges):
        if result and start <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(result[-1][1], end))
        else:
            result.append((start, end))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifests-dir", type=Path, default=ROOT / "data/manifests")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest_dir = args.manifests_dir.resolve()
    output = args.output.resolve()

    source_manifests = []
    for path in sorted(manifest_dir.glob("rpc-candidate-run-*")):
        if not path.is_file() or not (path.name.endswith(".json") or path.name.endswith(".json.gz")):
            continue
        if path.name.endswith(".json") and path.with_name(f"{path.name}.gz").is_file():
            # Prefer the exact compressed copy so the union does not count the same run twice.
            continue
        try:
            value = read_json(path)
        except (OSError, ValueError, json.JSONDecodeError, gzip.BadGzipFile):
            continue
        sampling = value.get("block_window_sampling")
        if not isinstance(sampling, dict) or not isinstance(sampling.get("windows"), list):
            continue
        raw_records = value.get("raw_window_files")
        if not isinstance(raw_records, list) or len(raw_records) != len(sampling["windows"]):
            # Partial scanner runs are not evidence that every allocated window was queried.
            continue
        source_manifests.append((path, value))

    source_rows = []
    all_ranges = []
    for path, value in source_manifests:
        run_id = value.get("run_id") or path.name
        sampling = value["block_window_sampling"]
        if int(sampling.get("lower_block", UPPER)) >= UPPER or int(sampling.get("upper_block_exclusive", LOWER)) <= LOWER:
            continue
        clipped = []
        for window in sampling["windows"]:
            start = max(LOWER, int(window["from_block"]))
            end = min(UPPER - 1, int(window["to_block"]))
            if start <= end:
                clipped.append((start, end))
        all_ranges.extend(clipped)
        if clipped:
            source_rows.append({
                "run_id": run_id,
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": sha256(path),
                "window_count_in_interval": len(clipped),
            })

    prior_union = merge(all_ranges)
    residual = []
    cursor = LOWER
    for start, end in prior_union:
        if cursor < start:
            residual.append((cursor, start - 1))
        cursor = max(cursor, end + 1)
    if cursor < UPPER:
        residual.append((cursor, UPPER - 1))
    covered = sum(end - start + 1 for start, end in prior_union)
    residual_count = (UPPER - LOWER) - covered
    if residual_count != sum(end - start + 1 for start, end in residual):
        raise AssertionError("residual interval arithmetic mismatch")

    payload = {
        "schema_version": "prelondon-prior-window-union-v1",
        "status": "CONSOLIDATED_COMPLETED_WINDOW_UNION",
        "purpose": "Use as one exclusion manifest when sampling only previously unscanned pre-London blocks.",
        "block_window_sampling": {
            "lower_block": LOWER,
            "upper_block_exclusive": UPPER,
            "sampling_cohort": "pre_london_exploratory",
            "window_size": 1,
            "windows": [{"from_block": start, "to_block": end} for start, end in prior_union],
        },
        "source_manifest_count": len(source_rows),
        "source_manifests": source_rows,
        "covered_block_count": covered,
        "residual_block_count": residual_count,
        "residual_interval_count": len(residual),
        "residual_intervals": [{"from_block": start, "to_block": end} for start, end in residual],
        "limitations": [
            "This consolidates completed scanner window coverage across historical scanner/registry snapshots; it is not a uniform census under one frozen registry.",
            "The exclusion union removes previously queried positions; any new sample remains exploratory and is not a holdout denominator.",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise SystemExit(f"refusing to overwrite existing union manifest: {output}")
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": output.relative_to(ROOT).as_posix(),
        "sha256": sha256(output),
        "source_manifest_count": len(source_rows),
        "covered_block_count": covered,
        "residual_block_count": residual_count,
        "residual_interval_count": len(residual),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
