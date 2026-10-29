"""Re-run the parent-state scope gate on a deterministic source-reviewed token sample."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from sandwich_verification.ingest.manifest import digest, write_json
from sandwich_verification.schemas import SeedCase
from screen_public_rpc_candidates import (
    FIRST_POS_BLOCK, KNOWN_TOKENS, decode_router_swap, quantity, rpc_pool, run_scope_gate,
)

STRATA = ("adjacent", "background_same_pool_swap", "disagreement_revert_ambiguous")
DEFAULT_POOL = REPO / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
DEFAULT_STRATA = REPO / "data/manifests/rolling-shadows-strata-20261028T021341Z_rolling_10a64416.csv"


def choose_sample(rows: list[dict], seed: int, per_stratum: int) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[row["primary_stratum"]].append(row)
    selected = []
    for stratum in STRATA:
        ordered = sorted(groups.get(stratum, []), key=lambda row: hashlib.sha256(
            f"{seed}:{row['case_id']}".encode()).digest())
        selected.extend(ordered[:per_stratum])
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, default=DEFAULT_POOL)
    parser.add_argument("--strata", type=Path, default=DEFAULT_STRATA)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scope-per-stratum", type=int, default=10)
    args = parser.parse_args()
    args.pool = args.pool.resolve()
    args.strata = args.strata.resolve()
    if args.scope_per_stratum < 1:
        raise SystemExit("--scope-per-stratum must be positive")

    cases = {}
    with args.pool.open(encoding="utf-8") as stream:
        for line in stream:
            case = json.loads(line)
            cases[case["case_id"]] = case
    with args.strata.open(encoding="utf-8-sig", newline="") as stream:
        all_rows = list(csv.DictReader(stream))
    eligible = []
    rejection_counts = Counter()
    for row in all_rows:
        path = [address.lower() for address in row["path"].split("->")]
        if not set(path).issubset(KNOWN_TOKENS):
            rejection_counts["token_not_in_reviewed_registry"] += 1
            continue
        if row["case_id"] not in cases:
            rejection_counts["case_missing_from_pool_manifest"] += 1
            continue
        eligible.append({**row, "path_decoded": path})
    selected = choose_sample(eligible, args.seed, args.scope_per_stratum)
    if not selected:
        raise SystemExit("No candidates use only source-reviewed tokens")

    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_token_scope"
    raw_dir = REPO / "data/raw" / f"rolling-expanded-screen-{run_tag}"
    raw_dir.mkdir(parents=True, exist_ok=False)
    rpc = rpc_pool(args.rpc_url)
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC is not Ethereum mainnet")
    scope_results = []
    selected_records = []
    for row in selected:
        case = dict(cases[row["case_id"]])
        tx = rpc.call("eth_getTransactionByHash", [case["victim_tx"]])
        if not tx or tx.get("hash", "").lower() != case["victim_tx"].lower():
            result = dict(case_id=case["case_id"], primary_stratum=row["primary_stratum"],
                          gate_status="SCOPE_UNVERIFIED", reason_codes=["VICTIM_TRANSACTION_UNAVAILABLE"])
            scope_results.append(result)
            selected_records.append((row, result))
            continue
        decoded = decode_router_swap(tx)
        if decoded is None or decoded["path"] != row["path_decoded"]:
            result = dict(case_id=case["case_id"], primary_stratum=row["primary_stratum"],
                          gate_status="REJECTED", reason_codes=["VICTIM_CALLDATA_DIFFERS_FROM_PINNED_CANDIDATE"])
            scope_results.append(result)
            selected_records.append((row, result))
            continue
        block = rpc.call("eth_getBlockByNumber", [hex(int(row["block_number"])), False])
        if not block or quantity(block.get("number", "0x0")) != int(row["block_number"]):
            result = dict(case_id=case["case_id"], primary_stratum=row["primary_stratum"],
                          gate_status="SCOPE_UNVERIFIED", reason_codes=["BLOCK_METADATA_UNAVAILABLE"])
            scope_results.append(result)
            selected_records.append((row, result))
            continue
        if quantity(block.get("difficulty", "0x0")) == 0 or int(row["block_number"]) >= FIRST_POS_BLOCK:
            result = dict(case_id=case["case_id"], primary_stratum=row["primary_stratum"],
                          gate_status="REJECTED", reason_codes=["NOT_PREMERGE"])
            scope_results.append(result)
            selected_records.append((row, result))
            continue
        case["block_hash"] = block["hash"].lower()
        case["parent_hash"] = block["parentHash"].lower()
        row_for_gate = dict(case=case, metadata={
            "path": decoded["path"], "recipient": decoded["recipient"].lower(),
            "pair": row["pair"].lower(), "primary_stratum": row["primary_stratum"],
            "victim_method": decoded["method"],
        })
        case = SeedCase.model_validate(case).model_dump()
        row_for_gate["case"] = case
        result = run_scope_gate(rpc, row_for_gate, raw_dir)
        result["source_event_id"] = row["source_event_id"]
        result["path"] = row["path"]
        result["block_number"] = int(row["block_number"])
        result["victim_tx"] = case["victim_tx"]
        scope_results.append(result)
        selected_records.append((row, result))

    scope_path = REPO / "data/manifests" / f"rolling-shadows-expanded-scope-{run_tag}.jsonl"
    with scope_path.open("x", encoding="utf-8", newline="\n") as stream:
        for result in scope_results:
            stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
    sample_path = REPO / "data/manifests" / f"rolling-shadows-expanded-sample-{run_tag}.csv"
    with sample_path.open("x", encoding="utf-8-sig", newline="") as stream:
        fields = ["case_id", "source_event_id", "block_number", "pair", "front_index", "victim_index",
                  "back_index", "victim_tx", "front_tx", "back_tx", "victim_method", "path",
                  "primary_stratum", "stratum_subtype", "role_swap_logs_match", "scope_gate_status",
                  "reason_codes"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row, result in selected_records:
            value = {key: row.get(key, "") for key in fields if key not in {"scope_gate_status", "reason_codes"}}
            value["scope_gate_status"] = result.get("gate_status", "SCOPE_UNVERIFIED")
            value["reason_codes"] = ";".join(result.get("reason_codes", []))
            writer.writerow(value)
    counts = Counter(item.get("gate_status", "SCOPE_UNVERIFIED") for item in scope_results)
    strata_counts = Counter(row["primary_stratum"] for row in selected)
    manifest = dict(
        status="TOKEN_EXPANDED_SCOPE_COMPLETE", created_at_utc=datetime.now(timezone.utc).isoformat(),
        source_pool=str(args.pool.relative_to(REPO)), source_pool_sha256=digest(args.pool),
        strata_manifest=str(args.strata.relative_to(REPO)), strata_manifest_sha256=digest(args.strata),
        token_registry="data/manifests/token-scope-registry.json",
        token_registry_sha256=digest(REPO / "data/manifests/token-scope-registry.json"),
        sampling=dict(seed=args.seed, rule="sha256(seed:case_id) ascending among registry-approved one-hop paths",
                      per_stratum=args.scope_per_stratum, selected_counts=dict(strata_counts)),
        registry_eligible_candidate_counts=dict(Counter(row["primary_stratum"] for row in eligible)),
        preselection_rejections=dict(rejection_counts), scope_result_counts=dict(counts),
        scope_results_path=str(scope_path.relative_to(REPO)), scope_results_sha256=digest(scope_path),
        sample_path=str(sample_path.relative_to(REPO)), sample_sha256=digest(sample_path),
        raw_evidence_directory=str(raw_dir.relative_to(REPO)), rpc_source=rpc.source,
        rpc_calls=rpc.calls, bytes_received=rpc.bytes_received,
        original_full_block_replay_performed=False, counterfactual_performed=False,
        note="Only SCOPE_VERIFIED rows are eligible for full-block collection and original replay. No counterfactual is authorized by this screening run.")
    manifest_path = REPO / "data/manifests" / f"rolling-shadows-expanded-run-{run_tag}.json"
    write_json(manifest_path, manifest)
    write_json(raw_dir / "manifest.json", dict(manifest_path=str(manifest_path.relative_to(REPO)),
        manifest_sha256=digest(manifest_path), scope_results_sha256=digest(scope_path)))
    print(json.dumps(dict(manifest=str(manifest_path.relative_to(REPO)),
        eligible_candidates=dict(Counter(row["primary_stratum"] for row in eligible)),
        selected=dict(strata_counts), scope=dict(counts), raw=str(raw_dir.relative_to(REPO))), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
