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
HOLDOUT_SCOPE_EXCLUDED_TOKENS = {
    "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": "TOKEN_HAS_ADMIN_PAUSE_AND_BLACKLIST_CONTROLS",
}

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
                        help="available scope-result JSONL files; batches without scope records may be omitted")
    parser.add_argument("--scan-manifest", type=Path, action="append", default=None,
                        help="scanner run JSON; repeat in the same order as --pool")
    parser.add_argument("--pilot", type=Path, default=DEFAULT_PILOT)
    parser.add_argument("--pilot-pool", type=Path, default=ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl")
    parser.add_argument("--pilot-raw", type=Path, default=DEFAULT_RAW_SOURCE)
    parser.add_argument("--prior-selection", type=Path, action="append", default=[],
                        help="previously selected feasibility/holdout JSONL; its matching <stem>-audit.jsonl is loaded to exclude entire sampled components")
    parser.add_argument("--seed", type=int, default=20261030)
    parser.add_argument("--output-prefix", default="rpc-holdout-feasibility-20261029")
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    args = parser.parse_args()

    args.pool = args.pool or [DEFAULT_POOL]
    args.strata = args.strata or [DEFAULT_STRATA]
    args.scope = args.scope or []
    args.scan_manifest = args.scan_manifest or []
    if len(args.pool) != len(args.strata) or len(args.scope) > len(args.pool):
        parser.error("repeat --pool and --strata equally; provide at most one --scope per pool")
    if args.scan_manifest and len(args.pool) != len(args.scan_manifest):
        parser.error("repeat --scan-manifest once per --pool, in the same order")
    for name in ("pool", "strata", "scope", "scan_manifest"):
        setattr(args, name, [path if path.is_absolute() else ROOT / path for path in getattr(args, name)])
    for name in ("pilot", "pilot_pool", "pilot_raw"):
        value = getattr(args, name)
        if not value.is_absolute():
            setattr(args, name, ROOT / value)
    args.prior_selection = [path if path.is_absolute() else ROOT / path for path in args.prior_selection]

    pool_by_id = {}
    for path in args.pool:
        for case in read_jsonl(path):
            case_id = case["case_id"]
            prior = pool_by_id.get(case_id)
            if prior is not None:
                identity_fields = ("block_number", "block_hash", "victim_tx", "suspected_attacker_txs")
                if any(prior.get(field) != case.get(field) for field in identity_fields):
                    raise SystemExit(f"Conflicting duplicate candidate identity for {case_id}")
                continue
            pool_by_id[case_id] = case
    pool = list(pool_by_id.values())
    pilot_pool, pilot_cases = read_jsonl(args.pilot_pool), read_jsonl(args.pilot)
    strata = {}
    for path in args.strata:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            strata.update({row["case_id"]: row for row in csv.DictReader(stream)})
    scope = {row["case_id"]: row for path in args.scope for row in read_jsonl(path)}
    token_scope_exclusions = []
    pilot, unmapped_pilot = pilot_entities(pilot_cases, pilot_pool, raw_index(args.pilot_raw))
    prior_selection_rows = []
    prior_component_rows = []
    prior_audit_paths = []
    for selection_path in args.prior_selection:
        if not selection_path.is_file():
            raise SystemExit(f"Prior selection file does not exist: {selection_path}")
        selection_rows = read_jsonl(selection_path)
        selected_components = {str(row.get("component_id")) for row in selection_rows if row.get("component_id")}
        if not selected_components:
            raise SystemExit(f"Prior selection has no component_id values: {selection_path}")
        audit_path = selection_path.with_name(f"{selection_path.stem}-audit.jsonl")
        if not audit_path.is_file():
            raise SystemExit(f"Matching prior candidate audit does not exist: {audit_path}")
        audit_rows = read_jsonl(audit_path)
        component_rows = [row for row in audit_rows if str(row.get("component_id")) in selected_components]
        if not component_rows:
            raise SystemExit(f"Prior audit has no rows for selected components: {audit_path}")
        prior_selection_rows.extend(selection_rows)
        prior_component_rows.extend(component_rows)
        prior_audit_paths.append(audit_path)
    prior_refs: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in prior_component_rows:
        case_id = str(row.get("case_id", "UNKNOWN"))
        if row.get("block_number") is not None:
            prior_refs[("block", str(int(row["block_number"])))].add(case_id)
        pair = str(row.get("pair", "")).lower()
        if pair.startswith("0x"):
            prior_refs[("pool", pair)].add(case_id)
        for actor in row.get("signers", []):
            actor = str(actor).lower()
            if actor.startswith("0x"):
                prior_refs[("signer", actor)].add(case_id)
        for tx_hash in row.get("role_hashes", []):
            tx_hash = str(tx_hash).lower()
            if tx_hash.startswith("0x"):
                prior_refs[("transaction", tx_hash)].add(case_id)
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
        path_tokens = [token.lower() for token in str(meta.get("path", "")).split("->") if token]
        excluded_tokens = sorted(set(path_tokens) & set(HOLDOUT_SCOPE_EXCLUDED_TOKENS))
        if excluded_tokens:
            token_scope_exclusions.append({"case_id": case_id, "excluded_tokens": excluded_tokens,
                "reason_codes": sorted({HOLDOUT_SCOPE_EXCLUDED_TOKENS[token] for token in excluded_tokens})})
            continue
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
        prior_matches: dict[str, set[str]] = defaultdict(set)
        for key in [("block", str(int(case["block_number"]))), ("pool", pair)]:
            prior_matches[key[0]].update(prior_refs.get(key, set()))
        for actor in actors:
            prior_matches["signer"].update(prior_refs.get(("signer", actor), set()))
        for tx_hash in hashes:
            prior_matches["transaction"].update(prior_refs.get(("transaction", tx_hash), set()))
        mapped.append({"case": case, "meta": meta, "actors": actors, "hashes": sorted(hashes),
                       "pair": pair, "pilot_overlap": reasons,
                       "prior_selection_overlap": {key: sorted(value) for key, value in prior_matches.items() if value},
                       "scope_status": scope.get(case_id, {}).get("gate_status", "MISSING_SCOPE_RECORD")})

    excluded_counts = Counter(reason for item in mapped for reason in item["pilot_overlap"])
    prior_excluded = [item for item in mapped if item["prior_selection_overlap"]]
    prior_exclusion_counts = Counter(key for item in prior_excluded for key in item["prior_selection_overlap"])
    eligible = [item for item in mapped if not item["pilot_overlap"] and not item["prior_selection_overlap"]]
    dsu = DSU(len(eligible))
    first: dict[tuple[str, str], int] = {}
    for i, item in enumerate(eligible):
        case = item["case"]
        keys = [("block", str(case["block_number"])), ("pool", item["pair"])]
        keys.extend(("signer", actor) for actor in item["actors"])
        keys.extend(("transaction", tx_hash) for tx_hash in item["hashes"])
        for key in keys:
            if key in first:
                dsu.union(i, first[key])
            else:
                first[key] = i
    components: dict[int, list[dict]] = defaultdict(list)
    for i, item in enumerate(eligible):
        components[dsu.find(i)].append(item)
    ordered = sorted(components.values(), key=lambda group: min(x["case"]["case_id"] for x in group))
    component_id_by_case = {}
    for group in ordered:
        component_id = hashlib.sha256("|".join(sorted(x["case"]["case_id"] for x in group)).encode()).hexdigest()[:16]
        for item in group:
            component_id_by_case[item["case"]["case_id"]] = component_id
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
            "component_id": component_id_by_case[case["case_id"]],
            "component_size": len(group),
            "case_inclusion_probability_within_component": 1 / len(group),
            "component_inclusion_probability": 1.0,
            "pilot_overlap": [],
            "blind_id": f"RPC{number:04d}",
        })

    mapped_by_id = {item["case"]["case_id"]: item for item in mapped}
    token_exclusion_by_id = {item["case_id"]: item for item in token_scope_exclusions}
    unmapped_ids = set(unmapped_candidate)
    selected_ids = {item["case_id"] for item in selected}
    audit_path = ROOT / "data/manifests" / f"{args.output_prefix}-audit.jsonl"
    audit_records = []
    for case in pool:
        case_id = case["case_id"]
        meta = strata.get(case_id, {})
        item = mapped_by_id.get(case_id)
        token_exclusion = token_exclusion_by_id.get(case_id)
        if token_exclusion:
            frame_status = "EXCLUDED_TOKEN_SCOPE"
        elif item is None:
            frame_status = "UNMAPPED_CANDIDATE" if case_id in unmapped_ids else "MISSING_AUDIT_RECORD"
        elif item["pilot_overlap"]:
            frame_status = "EXCLUDED_PILOT_OVERLAP"
        elif item["prior_selection_overlap"]:
            frame_status = "EXCLUDED_PRIOR_SELECTION_COMPONENT"
        else:
            frame_status = "ELIGIBLE_COMPONENT"
        audit_records.append({
            "case_id": case_id,
            "block_number": int(case["block_number"]),
            "block_hash": case["block_hash"],
            "pair": item["pair"] if item else str(meta.get("pair", "")).lower() or None,
            "path": [token.lower() for token in str(meta.get("path", "")).split("->") if token],
            "primary_stratum": meta.get("primary_stratum"),
            "scope_gate_status": item["scope_status"] if item else scope.get(case_id, {}).get("gate_status", "MISSING_SCOPE_RECORD"),
            "pilot_overlap": item["pilot_overlap"] if item else [],
            "pilot_overlap_signers": sorted(set(item["actors"]) & pilot["actors"]) if item else [],
            "pilot_overlap_transaction_hashes": sorted(set(item["hashes"]) & pilot["hashes"]) if item else [],
            "prior_selection_overlap": item["prior_selection_overlap"] if item else {},
            "token_scope_exclusion": token_exclusion,
            "signers": item["actors"] if item else [],
            "role_hashes": item["hashes"] if item else [],
            "frame_status": frame_status,
            "component_id": component_id_by_case.get(case_id),
            "selected_for_scope_gate": case_id in selected_ids,
        })
    with audit_path.open("x", encoding="utf-8", newline="\n") as stream:
        for item in audit_records:
            stream.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")

    scan_window_audit = {"sources": [], "overlaps": [], "candidate_case_ids_in_overlaps": []}
    if args.scan_manifest:
        windows_by_source = []
        for pool_path, manifest_path in zip(args.pool, args.scan_manifest):
            scan_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            source = {"manifest": str(manifest_path.relative_to(ROOT)),
                      "sha256": sha256(manifest_path), "windows": scan_manifest.get("block_window_sampling", {}).get("windows", [])}
            scan_window_audit["sources"].append(source)
            windows_by_source.append((pool_path, source["windows"]))
        for i, (path_a, windows_a) in enumerate(windows_by_source):
            for path_b, windows_b in windows_by_source[i + 1:]:
                for window_a in windows_a:
                    for window_b in windows_b:
                        start = max(int(window_a["from_block"]), int(window_b["from_block"]))
                        end = min(int(window_a["to_block"]), int(window_b["to_block"]))
                        if start <= end:
                            scan_window_audit["overlaps"].append({
                                "source_a": path_a.name, "source_b": path_b.name,
                                "from_block": start, "to_block": end,
                                "overlapping_block_count": end - start + 1})
        overlap_ranges = [(item["from_block"], item["to_block"]) for item in scan_window_audit["overlaps"]]
        scan_window_audit["candidate_case_ids_in_overlaps"] = sorted({
            item["case"]["case_id"] for item in mapped
            if any(start <= int(item["case"]["block_number"]) <= end for start, end in overlap_ranges)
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
        "pilot_exclusion_rule": "Exclude every case sharing a pilot block, pool, sender, or role transaction hash, then form connected components on those same keys (including transaction hashes) and choose one random case per component.",
        "inputs": {str(path.relative_to(ROOT)): sha256(path) for path in [*args.pool, *args.strata, *args.scope, *args.scan_manifest, *args.prior_selection, *prior_audit_paths, args.pilot, args.pilot_pool, args.pilot_raw]},
        "pilot_entities": {"cases": len(pilot_cases), "mapped_cases": len(pilot_cases) - len(unmapped_pilot), "unmapped_case_ids": unmapped_pilot,
                           "blocks": len(pilot["blocks"]), "pools": len(pilot["pools"]), "signers": len(pilot["actors"]), "role_hashes": len(pilot["hashes"])},
        "prior_selected_components": {"selection_files": len(args.prior_selection), "selected_cases": len(prior_selection_rows),
                                       "components": len({str(row["component_id"]) for row in prior_selection_rows if row.get("component_id")}),
                                       "component_member_rows": len(prior_component_rows),
                                       "excluded_candidates": len(prior_excluded),
                                       "overlap_entities_nonexclusive": dict(prior_exclusion_counts)},
        "frame": {"scanned_candidate_rows": len(pool), "mapped_with_sender_data": len(mapped), "unmapped_candidate_case_ids": unmapped_candidate,
                  "pilot_exclusions_nonexclusive": dict(excluded_counts), "eligible_after_pilot_and_prior_selection_exclusion": len(eligible),
                  "excluded_by_frozen_token_scope": token_scope_exclusions,
                  "connected_components": len(ordered), "component_sizes_descending": sorted([len(group) for group in ordered], reverse=True),
                  "selected_one_per_component": len(selected), "selected_scope_status_counts": dict(Counter(item["scope_gate_status"] for item in selected))},
        "scan_window_independence_audit": scan_window_audit,
        "rpc_hosts": rpc.source,
        "read_only_rpc_calls": rpc.calls,
        "selection_file": str(output_jsonl.relative_to(ROOT)),
        "selection_sha256": sha256(output_jsonl),
        "candidate_audit_file": str(audit_path.relative_to(ROOT)),
        "candidate_audit_sha256": sha256(audit_path),
        "limitations": ["Scope-unverified cases are not enrolled into a confirmatory denominator.", "The random-block screen is a candidate sample, not a prevalence or recall sample.", "A selected case with MISSING_SCOPE_RECORD must pass the frozen scope gate before original replay; counterfactuals require a matched original replay.", "Prior selected components must be supplied explicitly with --prior-selection; the command excludes every candidate linked by block, pool, signer, or role transaction hash to those components."],
    }
    output_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": str(output_json.relative_to(ROOT)), "selection": str(output_jsonl.relative_to(ROOT)),
                      "candidate_audit": str(audit_path.relative_to(ROOT)),
                      "scan_window_overlaps": scan_window_audit["overlaps"], **summary["frame"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
