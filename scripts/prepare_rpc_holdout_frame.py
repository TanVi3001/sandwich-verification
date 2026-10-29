"""Audit pilot leakage and select one case per component from an RPC scan."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POOL = ROOT / "data/manifests/rpc-candidate-pool-20261028T184603Z_fe363d1d.jsonl"
DEFAULT_STRATA = ROOT / "data/manifests/rpc-candidate-strata-20261028T184857Z_fe363d1d.csv"
DEFAULT_SCOPE = ROOT / "data/manifests/rpc-candidate-scope-20261028T184857Z_fe363d1d.jsonl"
DEFAULT_PILOT = ROOT / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"
DEFAULT_RAW_SOURCE = ROOT / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json"

import sys
sys.path.insert(0, str(ROOT / "src"))
from sandwich_verification.ingest.rpc import RpcClient, RpcPool  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def raw_index(path: Path) -> dict[str, tuple[dict, dict]]:
    result = {}
    with path.open(encoding="utf-8") as stream:
        raw = [json.loads(line) for line in stream if line.strip()]
    for item in raw:
        for victim in item.get("victim_transactions", []):
            tx_hash = str(victim.get("hash", "")).lower()
            if tx_hash:
                result[tx_hash] = item, victim
    return result


def pilot_entities(pilot_cases: list[dict], pilot_pool: list[dict], raw: dict) -> tuple[dict, list[str]]:
    pool_by_id = {row["case_id"]: row for row in pilot_pool}
    entities = {"blocks": set(), "pools": set(), "actors": set(), "hashes": set()}
    unmapped = []
    for pilot in pilot_cases:
        case = pool_by_id.get(pilot.get("case_id"))
        victim_hash = str((case or {}).get("victim_tx", "")).lower()
        source = raw.get(victim_hash)
        if case is None or source is None:
            unmapped.append(pilot.get("case_id", "UNKNOWN"))
            continue
        row, victim = source
        entities["blocks"].add(int(case["block_number"]))
        pool = str(victim.get("exchange_address", "")).lower()
        if pool:
            entities["pools"].add(pool)
        actor = str(victim.get("from", "")).lower()
        if actor.startswith("0x"):
            entities["actors"].add(actor)
        if victim.get("hash"):
            entities["hashes"].add(str(victim["hash"]).lower())
        for field in ("attacker_transaction_1", "attacker_transaction_2"):
            tx = row.get(field) or {}
            sender, tx_hash = str(tx.get("from", "")).lower(), str(tx.get("hash", "")).lower()
            if sender.startswith("0x"):
                entities["actors"].add(sender)
            if tx_hash.startswith("0x"):
                entities["hashes"].add(tx_hash)
    return entities, unmapped


class DSU:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: int, b: int) -> None:
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[b] = a


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, action="append", default=None,
                        help="candidate pool JSONL; repeat to combine scan batches")
    parser.add_argument("--strata", type=Path, action="append", default=None,
                        help="candidate strata CSV; repeat in the same order as --pool")
    parser.add_argument("--scope", type=Path, action="append", default=None,
                        help="scope result JSONL; repeat in the same order as --pool")
    parser.add_argument("--pilot", type=Path, default=DEFAULT_PILOT)
    parser.add_argument("--pilot-pool", type=Path, default=ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl")
    parser.add_argument("--pilot-raw", type=Path, default=DEFAULT_RAW_SOURCE)
    parser.add_argument("--seed", type=int, default=20261030)
    parser.add_argument("--output-prefix", default="rpc-holdout-feasibility-20261029")
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    args = parser.parse_args()

    args.pool = args.pool or [DEFAULT_POOL]
    args.strata = args.strata or [DEFAULT_STRATA]
    args.scope = args.scope or [DEFAULT_SCOPE]
    if not (len(args.pool) == len(args.strata) == len(args.scope)):
        parser.error("repeat --pool, --strata, and --scope the same number of times")
    for name in ("pool", "strata", "scope"):
        setattr(args, name, [path if path.is_absolute() else ROOT / path for path in getattr(args, name)])
    for name in ("pilot", "pilot_pool", "pilot_raw"):
        value = getattr(args, name)
        if not value.is_absolute():
            setattr(args, name, ROOT / value)

    pool = [case for path in args.pool for case in read_jsonl(path)]
    pilot_pool, pilot_cases = read_jsonl(args.pilot_pool), read_jsonl(args.pilot)
    strata = {}
    for path in args.strata:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            strata.update({row["case_id"]: row for row in csv.DictReader(stream)})
    scope = {row["case_id"]: row for path in args.scope for row in read_jsonl(path)}
    pilot, unmapped_pilot = pilot_entities(pilot_cases, pilot_pool, raw_index(args.pilot_raw))
    rpc_clients = [RpcClient(args.rpc_url, timeout=30)]
    if not os.environ.get("ETH_RPC_URL") and args.rpc_url == "https://eth-mainnet.public.blastapi.io":
        rpc_clients.append(RpcClient("https://rpc.mevblocker.io", timeout=30))
    rpc = rpc_clients[0] if len(rpc_clients) == 1 else RpcPool(rpc_clients)

    mapped, unmapped_candidate = [], []
    for case in pool:
        case_id = case["case_id"]
        if case_id not in strata:
            unmapped_candidate.append(case_id)
            continue
        meta = strata[case_id]
        tx_hashes = [case["victim_tx"], *case.get("suspected_attacker_txs", [])]
        txs = [rpc.call("eth_getTransactionByHash", [tx_hash]) for tx_hash in tx_hashes]
        if any(tx is None for tx in txs):
            unmapped_candidate.append(case_id)
            continue
        actors = sorted({str(tx.get("from", "")).lower() for tx in txs if tx.get("from")})
        hashes = {str(tx.get("hash", "")).lower() for tx in txs if tx.get("hash")}
        pair = str(meta["pair"]).lower()
        reasons = []
        if int(case["block_number"]) in pilot["blocks"]:
            reasons.append("pilot_block")
        if pair in pilot["pools"]:
            reasons.append("pilot_pool")
        if set(actors) & pilot["actors"]:
            reasons.append("pilot_signer")
        if hashes & pilot["hashes"]:
            reasons.append("pilot_transaction")
        mapped.append({"case": case, "meta": meta, "actors": actors, "hashes": sorted(hashes),
                       "pair": pair, "pilot_overlap": reasons,
                       "scope_status": scope.get(case_id, {}).get("gate_status", "MISSING_SCOPE_RECORD")})

    excluded_counts = Counter(reason for item in mapped for reason in item["pilot_overlap"])
    eligible = [item for item in mapped if not item["pilot_overlap"]]
    dsu = DSU(len(eligible))
    first: dict[tuple[str, str], int] = {}
    for i, item in enumerate(eligible):
        case = item["case"]
        keys = [("block", str(case["block_number"])), ("pool", item["pair"])]
        keys.extend(("signer", actor) for actor in item["actors"])
        for key in keys:
            if key in first:
                dsu.union(i, first[key])
            else:
                first[key] = i
    components: dict[int, list[dict]] = defaultdict(list)
    for i, item in enumerate(eligible):
        components[dsu.find(i)].append(item)
    ordered = sorted(components.values(), key=lambda group: min(x["case"]["case_id"] for x in group))
    rng = random.Random(args.seed)
    selected = []
    for number, group in enumerate(ordered, 1):
        group.sort(key=lambda x: x["case"]["case_id"])
        chosen = group[rng.randrange(len(group))]
        case, meta = chosen["case"], chosen["meta"]
        selected.append({
            "case_id": case["case_id"],
            "block_number": int(case["block_number"]),
            "block_hash": case["block_hash"],
            "pair": chosen["pair"],
            "signers": chosen["actors"],
            "role_hashes": chosen["hashes"],
            "primary_stratum": meta["primary_stratum"],
            "scope_gate_status": chosen["scope_status"],
            "component_id": hashlib.sha256("|".join([str(case["block_number"]), chosen["pair"], *chosen["actors"]]).encode()).hexdigest()[:16],
            "component_size": len(group),
            "case_inclusion_probability_within_component": 1 / len(group),
            "component_inclusion_probability": 1.0,
            "pilot_overlap": [],
            "blind_id": f"RPC{number:04d}",
        })

    output_jsonl = ROOT / "data/manifests" / f"{args.output_prefix}.jsonl"
    output_json = ROOT / "data/manifests" / f"{args.output_prefix}.json"
    with output_jsonl.open("x", encoding="utf-8", newline="\n") as stream:
        for item in selected:
            stream.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "status": "FEASIBILITY_FRAME_ONLY_NOT_CONFIRMATORY",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "pilot_exclusion_rule": "Exclude every case sharing a pilot block, pool, sender, or role transaction hash, then form connected components on those same keys and choose one random case per component.",
        "inputs": {str(path.relative_to(ROOT)): sha256(path) for path in [*args.pool, *args.strata, *args.scope, args.pilot, args.pilot_pool, args.pilot_raw]},
        "pilot_entities": {"cases": len(pilot_cases), "mapped_cases": len(pilot_cases) - len(unmapped_pilot), "unmapped_case_ids": unmapped_pilot,
                           "blocks": len(pilot["blocks"]), "pools": len(pilot["pools"]), "signers": len(pilot["actors"]), "role_hashes": len(pilot["hashes"])},
        "frame": {"scanned_candidate_rows": len(pool), "mapped_with_sender_data": len(mapped), "unmapped_candidate_case_ids": unmapped_candidate,
                  "pilot_exclusions_nonexclusive": dict(excluded_counts), "eligible_after_pilot_exclusion": len(eligible),
                  "connected_components": len(ordered), "component_sizes_descending": sorted([len(group) for group in ordered], reverse=True),
                  "selected_one_per_component": len(selected), "selected_scope_status_counts": dict(Counter(item["scope_gate_status"] for item in selected))},
        "rpc_hosts": rpc.source,
        "read_only_rpc_calls": rpc.calls,
        "selection_file": str(output_jsonl.relative_to(ROOT)),
        "selection_sha256": sha256(output_jsonl),
        "limitations": ["Scope-unverified cases are not enrolled into a confirmatory denominator.", "The random-block screen is a candidate sample, not a prevalence or recall sample.", "This scan found no candidate passing the frozen ordinary-token scope gate; no original replay or counterfactual was run."],
    }
    output_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": str(output_json.relative_to(ROOT)), "selection": str(output_jsonl.relative_to(ROOT)), **summary["frame"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
