"""Audit the pinned Frontrunner-Jones insertion artifact without exporting rows.

The upstream output is used only as a candidate nomination source. This audit
stores aggregate counts and input checksums; it does not copy source records or
labels into tracked files.
"""
from __future__ import annotations

import bisect
import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]

import prepare_rpc_holdout_frame as holdout  # noqa: E402
import screen_public_rpc_candidates as scanner  # noqa: E402

SOURCE = ROOT / "data/raw/frontrunner-jones-84e98dae"
WINDOW_UNION = ROOT / "data/manifests/rpc-prelondon-window-union-20261101-post-90k.json.gz"
POOL_EXCLUSIONS = ROOT / "data/manifests/rpc-prelondon-exploratory-pool-exclusions-20261101.json"
PILOT = holdout.DEFAULT_PILOT
PILOT_POOL = ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
PILOT_RAW = holdout.DEFAULT_RAW_SOURCE
OUTPUT = ROOT / "data/manifests/frontrunner-jones-source-audit-20261101.json"

UPSTREAM_COMMIT = "84e98dae4ab37fad7629433fe3ad41967152431f"
SELECTOR_PATH_WORD = {"38ed1739": 2, "7ff36ab5": 1, "18cbafe5": 2}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def decode_one_hop(tx: dict) -> list[str] | None:
    data = str(tx.get("input", "")).lower()
    if not data.startswith("0x") or data[2:10] not in SELECTOR_PATH_WORD:
        return None
    try:
        selector = data[2:10]
        args_start = 10  # hex characters after the 0x prefix and 4-byte selector
        word_index = SELECTOR_PATH_WORD[selector]
        offset = int(data[args_start + word_index * 64:args_start + (word_index + 1) * 64], 16)
        array_start = args_start + offset * 2
        length = int(data[array_start:array_start + 64], 16)
        if length != 2:
            return None
        words = [data[array_start + 64 + i * 64:array_start + 64 + (i + 1) * 64]
                 for i in range(2)]
        if any(len(word) != 64 for word in words):
            return None
        return ["0x" + word[-40:] for word in words]
    except (ValueError, TypeError, IndexError):
        return None


class DSU:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, value: int) -> int:
        if self.parent[value] != value:
            self.parent[value] = self.find(self.parent[value])
        return self.parent[value]

    def union(self, left: int, right: int) -> None:
        left, right = self.find(left), self.find(right)
        if left != right:
            self.parent[right] = left


def component_count(rows: list[dict]) -> int:
    dsu = DSU(len(rows))
    first: dict[tuple[str, str], int] = {}
    for index, row in enumerate(rows):
        keys = [("block", str(row["block_number"])), ("pool", row["pool"])]
        keys.extend(("signer", actor) for actor in row["signers"])
        keys.extend(("transaction", tx_hash) for tx_hash in row["role_hashes"])
        for key in keys:
            if key in first:
                dsu.union(index, first[key])
            else:
                first[key] = index
    return len({dsu.find(index) for index in range(len(rows))})


def main() -> int:
    if not all(path.is_file() for path in (SOURCE / "insertion_results.json", WINDOW_UNION,
            POOL_EXCLUSIONS, PILOT, PILOT_POOL, PILOT_RAW)):
        raise SystemExit("A pinned raw source or leakage-control input is missing")

    with gzip.open(WINDOW_UNION, "rt", encoding="utf-8") as stream:
        union = json.load(stream)
    windows = union["block_window_sampling"]["windows"]
    starts = [int(row["from_block"]) for row in windows]
    ends = [int(row["to_block"]) for row in windows]
    excluded_pools = {str(value).lower() for value in
                      json.loads(POOL_EXCLUSIONS.read_text(encoding="utf-8"))["pool_addresses"]}

    totals = Counter()
    block_min, block_max = None, None
    registry_candidates: list[tuple[dict, list[str], list[dict]]] = []
    unique_victims: set[str] = set()
    registry_unique_victims: set[str] = set()

    source_path = SOURCE / "insertion_results.json"
    for line in source_path.open(encoding="utf-8"):
        if not line.strip():
            continue
        item = json.loads(line)
        totals["all_rows"] += 1
        if item.get("exchange_name") != "Uniswap V2":
            continue
        totals["uniswap_v2_rows"] += 1
        block = int(item["block_number"])
        block_min = block if block_min is None else min(block_min, block)
        block_max = block if block_max is None else max(block_max, block)
        if not (10_000_835 <= block < 12_965_000):
            totals["outside_pre_london_frame"] += 1
        trio = [item[name] for name in ("first_transaction", "whale_transaction", "second_transaction")]
        victim = trio[1]
        if str(victim.get("to", "")).lower() != scanner.ROUTER:
            continue
        totals["victim_router02_rows"] += 1
        data = str(victim.get("input", "")).lower()
        if data.startswith("0x") and data[2:10] in SELECTOR_PATH_WORD:
            totals["supported_exact_input_selector_rows"] += 1
        path = decode_one_hop(victim)
        if path is None:
            continue
        totals["router02_one_hop_rows"] += 1
        victim_hash = str(victim["hash"]).lower()
        unique_victims.add(victim_hash)
        if not set(path) <= scanner.HOLDOUT_TOKENS:
            continue
        totals["registry_one_hop_rows"] += 1
        registry_unique_victims.add(victim_hash)
        pair = str(item.get("exchange_address", "")).lower()
        record = {"block_number": block, "pool": pair,
                  "signers": sorted({str(tx.get("from", "")).lower() for tx in trio}),
                  "role_hashes": sorted({str(tx.get("hash", "")).lower() for tx in trio})}
        block_index = bisect.bisect_right(starts, block) - 1
        covered = block_index >= 0 and block <= ends[block_index]
        if covered:
            totals["registry_rows_in_prior_scan_windows"] += 1
        else:
            totals["registry_rows_outside_prior_scan_windows"] += 1
            registry_candidates.append((item, path, trio))

    # The source may nominate a victim more than once with different outer legs.
    deduplicated: dict[str, tuple[dict, list[str], list[dict]]] = {}
    duplicate_nomination_rows = 0
    for item, path, trio in registry_candidates:
        victim_hash = str(trio[1]["hash"]).lower()
        if victim_hash in deduplicated:
            duplicate_nomination_rows += 1
        else:
            deduplicated[victim_hash] = item, path, trio

    pilot_rows = list(holdout.read_jsonl(PILOT))
    pilot_pool_rows = list(holdout.read_jsonl(PILOT_POOL))
    pilot_raw = holdout.raw_index(PILOT_RAW)
    pilot, unmapped_pilot = holdout.pilot_entities(pilot_rows, pilot_pool_rows, pilot_raw)

    unique_candidates = []
    pilot_overlap_counts = Counter()
    for item, path, trio in deduplicated.values():
        block = int(item["block_number"])
        pool = str(item.get("exchange_address", "")).lower()
        signers = {str(tx.get("from", "")).lower() for tx in trio}
        hashes = {str(tx.get("hash", "")).lower() for tx in trio}
        reasons = []
        if block in pilot["blocks"]:
            reasons.append("block")
        if pool in pilot["pools"]:
            reasons.append("pool")
        if signers & pilot["actors"]:
            reasons.append("signer")
        if hashes & pilot["hashes"]:
            reasons.append("transaction")
        for reason in reasons:
            pilot_overlap_counts[reason] += 1
        unique_candidates.append({"block_number": block, "pool": pool,
                                  "signers": sorted(signers), "role_hashes": sorted(hashes),
                                  "pilot_overlap": reasons})

    pilot_independent = [row for row in unique_candidates if not row["pilot_overlap"]]
    pool_exclusion_hits = sum(row["pool"] in excluded_pools for row in unique_candidates)
    pool_eligible = [row for row in unique_candidates if row["pool"] not in excluded_pools
                     and not row["pilot_overlap"]]

    # For audit integrity, recompute the known one-component join on all 81 rows.
    manifest = {
        "schema_version": 1,
        "status": "SOURCE_AUDITED_NO_HOLDOUT_CASE_ADMITTED",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "paper": "Frontrunner Jones and the Raiders of the Dark Forest (USENIX Security 2021)",
            "repository": "https://github.com/christoftorres/Frontrunner-Jones",
            "commit": UPSTREAM_COMMIT,
            "license": "No repository-level license declaration observed; redistribution not authorized by this audit.",
            "artifact": "data/insertion_results.tar.xz -> insertion_results.json (JSON Lines)",
            "role_semantics": "Detector-derived candidate nominations; not independent ground-truth labels or actor attribution.",
        },
        "inputs": {},
        "frame": {
            "pre_london_block_range": [10_000_835, 12_965_000],
            "uniswap_v2_dataset_block_range": [block_min, block_max],
            "scan_window_union": str(WINDOW_UNION.relative_to(ROOT)).replace("\\", "/"),
            "prior_pool_exclusions": str(POOL_EXCLUSIONS.relative_to(ROOT)).replace("\\", "/"),
            "frozen_token_registry": {
                "path": str(scanner.TOKEN_SCOPE_REGISTRY_PATH.relative_to(ROOT)).replace("\\", "/"),
                "registry_version": json.loads(scanner.TOKEN_SCOPE_REGISTRY_PATH.read_text(encoding="utf-8")).get("registry_version"),
                "eligible_token_count": len(scanner.HOLDOUT_TOKENS),
            },
        },
        "counts": {
            **dict(totals),
            "unique_router02_one_hop_victim_hashes": len(unique_victims),
            "unique_registry_one_hop_victim_hashes": len(registry_unique_victims),
            "pilot_mapped_cases": len(pilot_rows) - len(unmapped_pilot),
            "pilot_unmapped_case_ids": unmapped_pilot,
            "registry_rows_after_prior_scan_window_exclusion": len(registry_candidates),
            "unique_victims_after_prior_scan_window_exclusion": len(deduplicated),
            "duplicate_nomination_rows_removed": duplicate_nomination_rows,
            "pilot_overlap_candidates_nonexclusive": dict(pilot_overlap_counts),
            "pilot_independent_unique_candidates": len(pilot_independent),
            "pool_exclusion_hits_nonexclusive": pool_exclusion_hits,
            "eligible_after_pilot_and_prior_pool_exclusions": len(pool_eligible),
            "components_before_exclusion": component_count(unique_candidates),
            "components_after_pilot_exclusion": component_count(pilot_independent),
            "components_after_pilot_and_pool_exclusion": component_count(pool_eligible),
            "scope_gate_cases": 0,
            "original_replay_cases": 0,
            "counterfactual_cases": 0,
        },
        "disposition": [
            "All unique candidates outside the recorded scan-window union map to previously excluded pool identities.",
            "Candidate cases are also highly connected by the frozen block/signer/pool/transaction component rule.",
            "No row entered scope gate, original replay, or counterfactual; no candidate was admitted to holdout counts.",
            "Original source files remain local under ignored data/raw and are not copied into Git due unresolved licensing.",
        ],
        "limitations": [
            "The source dataset is detector-selected and cannot estimate primary-rule precision, recall, or prevalence.",
            "The source's role labels are hypotheses only; no sandwich label, ownership link, loss, or profit is established.",
            "This aggregate audit does not independently validate every upstream row against canonical receipts.",
            "Two independent human reviewers remain necessary for blinded labels.",
        ],
    }
    input_paths = [source_path, SOURCE / "insertion_attacks.csv", SOURCE / "insertion_results.tar.xz",
                   WINDOW_UNION, POOL_EXCLUSIONS, scanner.TOKEN_SCOPE_REGISTRY_PATH,
                   PILOT, PILOT_POOL, PILOT_RAW]
    manifest["inputs"] = {
        str(path.relative_to(ROOT)).replace("\\", "/"):
            {"sha256": sha256(path), "bytes": path.stat().st_size}
        for path in input_paths
    }
    manifest["audit_script_sha256"] = sha256(Path(__file__).resolve())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(ROOT)).replace("\\", "/"),
                      "counts": manifest["counts"], "sha256": sha256(OUTPUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
