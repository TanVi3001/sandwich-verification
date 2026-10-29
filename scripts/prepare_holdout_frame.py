"""Audit and randomly sample external candidates after pilot cluster exclusion.

This creates a feasibility frame only. It does not label cases, run scope gates,
or claim that selected records are independent gold-standard observations.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_POOL = REPO / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
DEFAULT_STRATA = REPO / "data/manifests/rolling-shadows-strata-20261028T021341Z_rolling_10a64416.csv"
DEFAULT_RAW = REPO / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json"
DEFAULT_PILOT = REPO / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def raw_index(path: Path) -> dict[str, tuple[dict, dict]]:
    result = {}
    for row in jsonl(path):
        for victim in row.get("victim_transactions", []):
            tx_hash = str(victim.get("hash", "")).lower()
            if tx_hash:
                result[tx_hash] = (row, victim)
    return result


def source_entities(case: dict, source: tuple[dict, dict]) -> dict:
    row, victim = source
    actors = {str(victim.get("from", "")).lower()}
    role_hashes = {str(victim.get("hash", "")).lower()}
    for field in ("attacker_transaction_1", "attacker_transaction_2"):
        tx = row.get(field) or {}
        actor = str(tx.get("from", "")).lower()
        tx_hash = str(tx.get("hash", "")).lower()
        if actor.startswith("0x"):
            actors.add(actor)
        if tx_hash.startswith("0x"):
            role_hashes.add(tx_hash)
    actors.discard("")
    return {
        "actors": actors,
        "role_hashes": role_hashes,
        "pool": str(victim.get("exchange_address", "")).lower(),
    }


class Components:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, item: int) -> int:
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, left: int, right: int) -> None:
        left, right = self.find(left), self.find(right)
        if left != right:
            self.parent[right] = left


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, default=DEFAULT_POOL)
    parser.add_argument("--strata", type=Path, default=DEFAULT_STRATA)
    parser.add_argument("--raw-source", type=Path, default=DEFAULT_RAW)
    parser.add_argument("--pilot", type=Path, default=DEFAULT_PILOT)
    parser.add_argument("--seed", type=int, default=20261029)
    parser.add_argument("--output-prefix", default="holdout-external-feasibility-20261029")
    args = parser.parse_args()

    cases = list(jsonl(args.pool))
    pilot_rows = list(jsonl(args.pilot))
    raw = raw_index(args.raw_source)
    with args.strata.open(encoding="utf-8-sig", newline="") as stream:
        strata_rows = {row["case_id"]: row for row in csv.DictReader(stream)}
    cases_by_id = {case["case_id"]: case for case in cases}

    pilot_entities = {"blocks": set(), "pools": set(), "actors": set(), "hashes": set()}
    unmapped_pilot = []
    for pilot in pilot_rows:
        case = cases_by_id.get(pilot["case_id"])
        if case is None:
            unmapped_pilot.append(pilot["case_id"])
            continue
        source = raw.get(case["victim_tx"].lower())
        if source is None:
            unmapped_pilot.append(pilot["case_id"])
            continue
        entities = source_entities(case, source)
        pilot_entities["blocks"].add(int(case["block_number"]))
        if entities["pool"]:
            pilot_entities["pools"].add(entities["pool"])
        pilot_entities["actors"].update(entities["actors"])
        pilot_entities["hashes"].update(entities["role_hashes"])

    exclusion_counts = Counter()
    eligible = []
    unmapped_candidates = []
    for case in cases:
        source = raw.get(case["victim_tx"].lower())
        if source is None or case["case_id"] not in strata_rows:
            unmapped_candidates.append(case["case_id"])
            continue
        entities = source_entities(case, source)
        hashes = entities["role_hashes"] | {str(tx).lower() for tx in case.get("suspected_attacker_txs", [])}
        reasons = []
        if int(case["block_number"]) in pilot_entities["blocks"]:
            reasons.append("pilot_block")
        if entities["pool"] and entities["pool"] in pilot_entities["pools"]:
            reasons.append("pilot_pool")
        if entities["actors"] & pilot_entities["actors"]:
            reasons.append("pilot_signer")
        if hashes & pilot_entities["hashes"]:
            reasons.append("pilot_transaction")
        if reasons:
            exclusion_counts.update(reasons)
            continue
        eligible.append({"case": case, "entities": entities, "strata": strata_rows[case["case_id"]]})

    dsu = Components(len(eligible))
    first_by_entity: dict[tuple[str, str], int] = {}
    for index, item in enumerate(eligible):
        case, entities = item["case"], item["entities"]
        keys = [("block", str(case["block_number"]))]
        keys.extend(("signer", actor) for actor in sorted(entities["actors"]))
        if entities["pool"]:
            keys.append(("pool", entities["pool"]))
        for key in keys:
            if key in first_by_entity:
                dsu.union(index, first_by_entity[key])
            else:
                first_by_entity[key] = index

    groups: dict[int, list[dict]] = defaultdict(list)
    for index, item in enumerate(eligible):
        groups[dsu.find(index)].append(item)
    ordered_groups = sorted(groups.values(), key=lambda group: min(item["case"]["case_id"] for item in group))
    rng = random.Random(args.seed)
    selected = []
    for component_no, group in enumerate(ordered_groups, 1):
        group = sorted(group, key=lambda item: item["case"]["case_id"])
        chosen = group[rng.randrange(len(group))]
        case, entities, strata = chosen["case"], chosen["entities"], chosen["strata"]
        selected.append({
            "blind_id": f"EXT{component_no:03d}",
            "case_id": case["case_id"],
            "source_arm": "rolling_in_the_shadows_published_candidates",
            "source_event_id": strata.get("source_event_id"),
            "block_number": int(case["block_number"]),
            "pool_address": entities["pool"],
            "signer_addresses": sorted(entities["actors"]),
            "role_transaction_hashes": sorted(entities["role_hashes"]),
            "victim_transaction_hash": case["victim_tx"].lower(),
            "primary_stratum": strata.get("primary_stratum", "unknown"),
            "component_id": hashlib.sha256("|".join(
                [str(case["block_number"]), entities["pool"], *sorted(entities["actors"]) ]
            ).encode()).hexdigest()[:16],
            "component_size": len(group),
            "case_inclusion_probability_within_component": 1 / len(group),
            "component_inclusion_probability": 1.0,
            "scope_status_before_new_gate": strata.get("scope_gate_status", "UNKNOWN"),
        })

    prefix = args.output_prefix
    selection_path = REPO / "data/manifests" / f"{prefix}.jsonl"
    summary_path = REPO / "data/manifests" / f"{prefix}.json"
    with selection_path.open("x", encoding="utf-8", newline="\n") as stream:
        for item in selected:
            stream.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")
    strata_counts = Counter(item["primary_stratum"] for item in selected)
    sizes = [len(group) for group in ordered_groups]
    summary = {
        "status": "FEASIBILITY_FRAME_ONLY_NOT_CONFIRMATORY",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "selection_rule": "Exclude all pilot-overlapping block, signer, pool, and role-hash entities; build connected components on the same keys; include every available component once and draw one case uniformly within each component.",
        "inputs": {
            str(args.pool.relative_to(REPO)): sha256(args.pool),
            str(args.strata.relative_to(REPO)): sha256(args.strata),
            str(args.raw_source.relative_to(REPO)): sha256(args.raw_source),
            str(args.pilot.relative_to(REPO)): sha256(args.pilot),
        },
        "pilot_exclusion_counts": {
            "pilot_cases": len(pilot_rows),
            "mapped_pilot_cases": len(pilot_rows) - len(unmapped_pilot),
            "unmapped_pilot_case_ids": unmapped_pilot,
            "unique_pilot_blocks": len(pilot_entities["blocks"]),
            "unique_pilot_pools": len(pilot_entities["pools"]),
            "unique_pilot_signers": len(pilot_entities["actors"]),
            "unique_pilot_role_hashes": len(pilot_entities["hashes"]),
        },
        "frame_counts": {
            "source_candidates": len(cases),
            "unmapped_candidate_case_ids": unmapped_candidates,
            "excluded_candidate_rows_by_reason_nonexclusive": dict(exclusion_counts),
            "eligible_candidate_rows_after_pilot_exclusion": len(eligible),
            "connected_components": len(ordered_groups),
            "component_sizes_descending": sorted(sizes, reverse=True),
            "selected_one_per_component": len(selected),
            "selected_by_stratum": dict(sorted(strata_counts.items())),
        },
        "selection_file": str(selection_path.relative_to(REPO)),
        "selection_sha256": sha256(selection_path),
        "limitations": [
            "The source candidate detector is a discovery source, not ground truth.",
            "Only a small number of independent components remain after conservative pilot leakage exclusion; this is feasibility data, not the powered holdout.",
            "Scope, original replay, two-person blinded labels, and nonce-dependency are not established by this frame audit.",
            "The candidate-level inclusion probability is conditional on its connected component; weighted evaluation must respect the frame design.",
        ],
    }
    with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({"summary": str(summary_path.relative_to(REPO)),
                      "selection": str(selection_path.relative_to(REPO)),
                      "eligible": len(eligible), "components": len(ordered_groups),
                      "selected": len(selected), "strata": dict(strata_counts)}, indent=2))


if __name__ == "__main__":
    main()
