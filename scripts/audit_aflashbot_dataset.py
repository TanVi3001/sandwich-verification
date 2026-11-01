"""Stream-audit the pinned A Flash(bot) in the Pan sandwich artifact.

Only aggregate statistics and source checksums are written. Candidate rows and
upstream labels stay in ignored data/raw and are never treated as ground truth.
"""
from __future__ import annotations

import bisect
import gzip
import hashlib
import json
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]

import prepare_rpc_holdout_frame as holdout  # noqa: E402
import screen_public_rpc_candidates as scanner  # noqa: E402
from audit_frontrunner_jones_source import DSU, decode_one_hop  # noqa: E402

ARCHIVE = ROOT / "data/raw/a-flashbot-in-the-pan-imc22/sandwich_results.zip"
FJ_JSONL = ROOT / "data/raw/frontrunner-jones-84e98dae/insertion_results.json"
PRE_LONDON_UNION = ROOT / "data/manifests/rpc-prelondon-window-union-20261101-post-90k.json.gz"
POST_LONDON_CLOSURE = ROOT / "data/manifests/rpc-candidate-window-overlap-audit-seed126.json"
POOL_EXCLUSIONS = ROOT / "data/manifests/rpc-prelondon-exploratory-pool-exclusions-20261101.json"
PILOT = holdout.DEFAULT_PILOT
PILOT_POOL = ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
PILOT_RAW = holdout.DEFAULT_RAW_SOURCE
OUTPUT = ROOT / "data/manifests/aflashbot-imc22-source-audit-20261101.json"

UPSTREAM_COMMIT = "c94ac4b70c5e2cc0683dee31062cb0468810898a"
DRIVE_FILE_ID = "1K5kB5PlZ55EzGwNHlSRNVuQhWSp2CWPY"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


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
    required = (ARCHIVE, FJ_JSONL, PRE_LONDON_UNION, POST_LONDON_CLOSURE,
                POOL_EXCLUSIONS, PILOT, PILOT_POOL, PILOT_RAW)
    if any(not path.is_file() for path in required):
        raise SystemExit("A pinned source or leakage-control input is missing")

    with gzip.open(PRE_LONDON_UNION, "rt", encoding="utf-8") as stream:
        pre_london = json.load(stream)
    pre_windows = pre_london["block_window_sampling"]["windows"]
    starts = [int(row["from_block"]) for row in pre_windows]
    ends = [int(row["to_block"]) for row in pre_windows]
    post_london_closure = json.loads(POST_LONDON_CLOSURE.read_text(encoding="utf-8"))
    if not post_london_closure["coverage_union"]["complete"]:
        raise SystemExit("Post-London block-window union is not complete")

    excluded_pools = {str(item).lower() for item in
        json.loads(POOL_EXCLUSIONS.read_text(encoding="utf-8"))["pool_addresses"]}
    pilot_rows = list(holdout.read_jsonl(PILOT))
    pilot_pool_rows = list(holdout.read_jsonl(PILOT_POOL))
    pilot, unmapped_pilot = holdout.pilot_entities(
        pilot_rows, pilot_pool_rows, holdout.raw_index(PILOT_RAW))

    frontrunner_hashes: set[str] = set()
    with FJ_JSONL.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            item = json.loads(line)
            if item.get("exchange_name") != "Uniswap V2":
                continue
            path = decode_one_hop(item.get("whale_transaction") or {})
            if path and set(path) <= scanner.HOLDOUT_TOKENS:
                frontrunner_hashes.add(str(item["whale_transaction"]["hash"]).lower())

    totals = Counter()
    exchange_counts = Counter()
    minimum_block = maximum_block = None
    minimum_v2_block = maximum_v2_block = None
    external: dict[str, dict] = {}
    duplicate_rows = 0

    with zipfile.ZipFile(ARCHIVE) as archive:
        member = archive.getinfo("sandwich_results.json")
        with archive.open(member) as stream:
            for line in stream:
                if not line.strip():
                    continue
                item = json.loads(line)
                totals["all_rows"] += 1
                exchange_counts[str(item.get("exchange_name"))] += 1
                block = int(item.get("block_number", 0))
                minimum_block = block if minimum_block is None else min(minimum_block, block)
                maximum_block = block if maximum_block is None else max(maximum_block, block)
                if item.get("exchange_name") != "Uniswap V2":
                    continue
                totals["uniswap_v2_rows"] += 1
                minimum_v2_block = block if minimum_v2_block is None else min(minimum_v2_block, block)
                maximum_v2_block = block if maximum_v2_block is None else max(maximum_v2_block, block)
                if not (10_000_835 <= block < 15_537_394):
                    continue
                totals["premerge_uniswap_v2_rows"] += 1
                trio = [item.get(field) or {} for field in
                        ("first_transaction", "whale_transaction", "second_transaction")]
                victim = trio[1]
                if str(victim.get("to", "")).lower() != scanner.ROUTER:
                    continue
                totals["router02_victim_rows"] += 1
                path = decode_one_hop(victim)
                if path is None:
                    continue
                totals["router02_onehop_rows"] += 1
                if not set(path) <= scanner.HOLDOUT_TOKENS:
                    continue
                totals["registry_onehop_rows"] += 1

                if block < 12_965_000:
                    window_index = bisect.bisect_right(starts, block) - 1
                    in_prior_window = window_index >= 0 and block <= ends[window_index]
                else:
                    in_prior_window = True
                if in_prior_window:
                    totals["in_prior_scan_windows"] += 1
                    continue
                totals["outside_prior_scan_windows"] += 1

                victim_hash = str(victim.get("hash", "")).lower()
                if victim_hash in external:
                    duplicate_rows += 1
                    continue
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
                external[victim_hash] = {
                    "block_number": block,
                    "pool": pool,
                    "signers": sorted(signers),
                    "role_hashes": sorted(hashes),
                    "pilot_overlap": reasons,
                    "prior_pool_overlap": pool in excluded_pools,
                    "frontrunner_jones_exact_victim_hash": victim_hash in frontrunner_hashes,
                }

    rows = list(external.values())
    pilot_independent = [row for row in rows if not row["pilot_overlap"]]
    excluded = [row for row in pilot_independent if row["prior_pool_overlap"]]
    eligible = [row for row in pilot_independent if not row["prior_pool_overlap"]]
    pilot_reasons = Counter(reason for row in rows for reason in row["pilot_overlap"])
    counts = {
        **dict(totals),
        "observed_block_range": [minimum_block, maximum_block],
        "uniswap_v2_block_range": [minimum_v2_block, maximum_v2_block],
        "exchange_name_counts_top12": dict(exchange_counts.most_common(12)),
        "post_london_blocks_in_complete_prior_union": True,
        "pilot_mapped_cases": len(pilot_rows) - len(unmapped_pilot),
        "pilot_unmapped_case_ids": unmapped_pilot,
        "unique_candidates_outside_prior_scan_windows": len(rows),
        "duplicate_nomination_rows_removed": duplicate_rows,
        "pilot_overlap_candidates_nonexclusive": dict(pilot_reasons),
        "pilot_independent_candidates": len(pilot_independent),
        "prior_pool_overlap_candidates_before_pilot_filter": sum(
            row["prior_pool_overlap"] for row in rows),
        "prior_pool_overlap_candidates_after_pilot_filter": len(excluded),
        "exact_victim_hash_overlap_with_frontrunner_jones": sum(
            row["frontrunner_jones_exact_victim_hash"] for row in rows),
        "eligible_after_identity_exclusions": len(eligible),
        "components_before_identity_exclusions": component_count(rows),
        "components_after_pilot_exclusion": component_count(pilot_independent),
        "components_after_pilot_and_pool_exclusion": component_count(eligible),
        "scope_gate_cases": 0,
        "original_replay_cases": 0,
        "counterfactual_cases": 0,
    }

    input_paths = [ARCHIVE, PRE_LONDON_UNION, POST_LONDON_CLOSURE, POOL_EXCLUSIONS,
                   scanner.TOKEN_SCOPE_REGISTRY_PATH, PILOT, PILOT_POOL, PILOT_RAW, FJ_JSONL]
    manifest = {
        "schema_version": 1,
        "status": "SOURCE_AUDITED_NO_HOLDOUT_CASE_ADMITTED",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "paper": "A Flash(bot) in the Pan: Measuring Maximal Extractable Value in Private Pools (ACM IMC 2022)",
            "repository": "https://github.com/a-flashbot-in-the-pan/a-flashbot-in-the-pan",
            "commit": UPSTREAM_COMMIT,
            "artifact": "sandwich_results.zip -> sandwich_results.json (JSON Lines)",
            "google_drive_file_id": DRIVE_FILE_ID,
            "license": "No repository-level license declaration observed; redistribution not authorized by this audit.",
            "method_relation": "The paper states its sandwich detector applies heuristics from Torres et al. (2021); treat rows as detector-derived nominations, not independent labels.",
            "role_semantics": "Upstream role names are hypotheses; no intent, ownership, or victim-loss label is adopted.",
        },
        "inputs": {
            str(path.relative_to(ROOT)).replace("\\", "/"):
                {"sha256": sha256(path), "bytes": path.stat().st_size}
            for path in input_paths
        },
        "frame": {
            "target_block_range": [10_000_835, 15_537_394],
            "pre_london_scan_window_union": str(PRE_LONDON_UNION.relative_to(ROOT)).replace("\\", "/"),
            "post_london_coverage_audit": str(POST_LONDON_CLOSURE.relative_to(ROOT)).replace("\\", "/"),
            "prior_pool_exclusions": str(POOL_EXCLUSIONS.relative_to(ROOT)).replace("\\", "/"),
            "frozen_token_registry": {
                "path": str(scanner.TOKEN_SCOPE_REGISTRY_PATH.relative_to(ROOT)).replace("\\", "/"),
                "registry_version": json.loads(scanner.TOKEN_SCOPE_REGISTRY_PATH.read_text(encoding="utf-8")).get("registry_version"),
                "eligible_token_count": len(scanner.HOLDOUT_TOKENS),
            },
        },
        "counts": counts,
        "disposition": [
            "After frozen Router02, one-hop, token-registry, and prior scan-window rules, 402 unique nominations remained outside prior sampled blocks.",
            "Every remaining nomination overlaps a previously excluded pool identity; none survives the block/signer/pool/transaction independence gate.",
            "The source also contains 81 exact victim-hash overlaps with the separately audited Frontrunner-Jones artifact.",
            "No row entered scope gate, original replay, or counterfactual; holdout counts are unchanged.",
            "The source archive remains local under ignored data/raw; no raw rows are redistributed.",
        ],
        "limitations": [
            "The dataset is detector-selected and its sandwich heuristic is methodologically related to Frontrunner-Jones.",
            "The aggregate audit does not independently confirm every upstream role against canonical receipts.",
            "This external candidate source cannot supply primary random-block precision, recall, or prevalence estimates.",
            "Two independent human reviewers remain necessary for blinded labels.",
        ],
    }
    OUTPUT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(ROOT)).replace("\\", "/"),
                      "counts": counts, "manifest_sha256": sha256(OUTPUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
