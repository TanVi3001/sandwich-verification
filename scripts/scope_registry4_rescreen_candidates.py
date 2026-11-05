#!/usr/bin/env python3
"""Run an explicitly exploratory parent-state scope gate on new registry rows.

The candidates come from blocks already inspected under the older token
registry. This script never marks them as independent holdout cases. It selects
one post-hoc feasibility row for each newly added token, verifies the saved
source artifacts and role transaction anchors, checks within-selection and
pilot identity collisions, then runs the normal parent-proof scope gate.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import tarfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import screen_public_rpc_candidates as scanner  # noqa: E402
from prepare_rpc_holdout_frame import DEFAULT_PILOT, DEFAULT_RAW_SOURCE, pilot_entities, raw_index, read_jsonl  # noqa: E402
from sandwich_verification.evaluation.report import digest, write_json  # noqa: E402

COMPARISON = ROOT / "data/manifests/token-registry-rescreen-seeds15-24-20261102.json"
INDEX = ROOT / "data/manifests/token-registry-rescreen-seeds15-24-evidence-20261102-index.json"
BUNDLE = ROOT / "data/manifests/token-registry-rescreen-seeds15-24-evidence-20261102.tar.gz"
REGISTRY = ROOT / "data/manifests/token-scope-registry.json"
OUT_PREFIX = "registry4-rescreen-feasibility-20261102"
PILOT_POOL = ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"


def read_member(files: dict[str, bytes], path: str) -> bytes:
    normalized = path.replace("\\", "/")
    if normalized not in files:
        raise ValueError(f"Evidence bundle is missing {normalized}")
    return files[normalized]


def main() -> int:
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    if digest(BUNDLE) != index["sha256"]:
        raise SystemExit("Evidence bundle SHA-256 differs from its index")
    comparison = json.loads(COMPARISON.read_text(encoding="utf-8"))
    with tarfile.open(BUNDLE, "r:gz") as archive:
        files = {item.name: archive.extractfile(item).read() for item in archive.getmembers()
                 if item.isfile()}

    candidates_by_id: dict[str, tuple[dict, dict, dict]] = {}
    provenance = []
    for item in comparison["per_seed"]:
        old_pool_path = item["old_pool"].replace("\\", "/")
        new_pool_path = item["new_pool"].replace("\\", "/")
        strata_path = new_pool_path.replace("candidate-pool-", "candidate-strata-").replace(".jsonl", ".csv")
        old_bytes = read_member(files, old_pool_path)
        new_bytes = read_member(files, new_pool_path)
        strata_bytes = read_member(files, strata_path)
        if hashlib.sha256(old_bytes).hexdigest() != item["old_pool_sha256"]:
            raise SystemExit(f"Old pool checksum mismatch: {old_pool_path}")
        if hashlib.sha256(new_bytes).hexdigest() != item["new_pool_sha256"]:
            raise SystemExit(f"New pool checksum mismatch: {new_pool_path}")
        old_rows = [json.loads(line) for line in old_bytes.decode("utf-8-sig").splitlines() if line.strip()]
        new_rows = [json.loads(line) for line in new_bytes.decode("utf-8-sig").splitlines() if line.strip()]
        old_ids = {row["case_id"] for row in old_rows}
        strata = {row["case_id"]: row for row in csv.DictReader(io.StringIO(strata_bytes.decode("utf-8-sig")))}
        if not item["raw_sha256_maps_exact"]:
            raise SystemExit("Old and new registry scans do not share the exact saved raw-log checksum map")
        old_manifest = json.loads(read_member(files, item["old_manifest"]).decode("utf-8-sig"))
        new_manifest = json.loads(read_member(files, item["new_manifest"]).decode("utf-8-sig"))
        if old_manifest.get("block_window_sampling") != new_manifest.get("block_window_sampling"):
            raise SystemExit("Registry rescreen changed the sampled block-window plan")
        in_windows = {(int(window["from_block"]), int(window["to_block"]))
                      for window in old_manifest["block_window_sampling"]["windows"]}
        for case in new_rows:
            if case["case_id"] in old_ids:
                continue
            case_id = case["case_id"]
            if case_id not in strata:
                raise SystemExit(f"Rescreen strata omit candidate {case_id}")
            block_number = int(case["block_number"])
            if not any(start <= block_number <= end for start, end in in_windows):
                raise SystemExit(f"Candidate block is outside its recorded source windows: {case_id}")
            candidates_by_id[case_id] = (case, strata[case_id], item)
        provenance.append({
            "seed": item["seed"], "old_pool": old_pool_path,
            "old_pool_sha256": item["old_pool_sha256"], "new_pool": new_pool_path,
            "new_pool_sha256": item["new_pool_sha256"], "strata": strata_path,
            "strata_sha256": hashlib.sha256(strata_bytes).hexdigest(),
            "same_sampled_windows_and_raw_log_hashes": True,
        })

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    added_names = set(comparison["new_cases_by_added_token"])
    token_names = {entry["address"].lower(): entry["name"] for entry in registry["tokens"]
                   if entry["name"] in added_names}
    by_token: dict[str, list[tuple[dict, dict, dict]]] = defaultdict(list)
    for case, meta, source in candidates_by_id.values():
        path = [part.lower() for part in meta["path"].split("->")]
        token = next((address for address in path if address in token_names), None)
        if token:
            by_token[token].append((case, meta, source))

    selected = []
    for token in sorted(token_names, key=lambda address: token_names[address].casefold()):
        rows = by_token.get(token, [])
        if not rows:
            continue
        adjacent = [row for row in rows if row[1]["primary_stratum"] == "adjacent"]
        pool = adjacent or rows
        selected.append(sorted(pool, key=lambda row: (int(row[0]["block_number"],), row[0]["case_id"]))[0])

    if not selected:
        raise SystemExit("No new-registry candidate could be selected for feasibility scope checks")
    if len({case["case_id"] for case, _, _ in selected}) != len(selected):
        raise SystemExit("Feasibility selection contains duplicate case IDs")

    # These are post-hoc cases from already inspected windows. No row can enter
    # a holdout, regardless of the remaining exact-identity checks.
    rpc = scanner.rpc_pool("https://eth-mainnet.public.blastapi.io")
    if scanner.quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint did not identify Ethereum mainnet")
    role_hashes = sorted({str(tx).lower() for case, _, _ in selected
                          for tx in [*case.get("suspected_attacker_txs", []), case["victim_tx"]]})
    transactions = {tx_hash: rpc.call("eth_getTransactionByHash", [tx_hash]) for tx_hash in role_hashes}

    pilot_cases = read_jsonl(DEFAULT_PILOT)
    pilot_pool = read_jsonl(PILOT_POOL)
    pilot, unmapped_pilot = pilot_entities(pilot_cases, pilot_pool, raw_index(DEFAULT_RAW_SOURCE))
    selected_signers: dict[str, set[str]] = {}
    selection_records = []
    scope_input_rows = []
    role_identity_errors = []
    for case, csv_meta, source in selected:
        case_id = case["case_id"]
        hashes = [case["suspected_attacker_txs"][0], case["victim_tx"], case["suspected_attacker_txs"][1]]
        expected_indexes = [int(csv_meta["front_index"]), int(csv_meta["victim_index"]), int(csv_meta["back_index"])]
        txs = [transactions[str(tx_hash).lower()] for tx_hash in hashes]
        reasons = []
        if int(case["block_number"]) in pilot["blocks"]:
            reasons.append("PILOT_BLOCK_OVERLAP")
        if csv_meta["pair"].lower() in pilot["pools"]:
            reasons.append("PILOT_POOL_OVERLAP")
        signers = set()
        role_identity_ok = True
        for role, tx_hash, tx, expected_index in zip(("front", "victim", "back"), hashes, txs, expected_indexes, strict=True):
            if not isinstance(tx, dict):
                role_identity_errors.append({"case_id": case_id, "role": role, "reason": "TRANSACTION_NOT_FOUND"})
                role_identity_ok = False
                continue
            try:
                checks = {
                    "hash": tx.get("hash", "").lower() == str(tx_hash).lower(),
                    "block_number": scanner.quantity(tx["blockNumber"]) == int(case["block_number"]),
                    "block_hash": tx.get("blockHash", "").lower() == case["block_hash"].lower(),
                    "transaction_index": scanner.quantity(tx["transactionIndex"]) == expected_index,
                    "sender_present": isinstance(tx.get("from"), str),
                }
            except (KeyError, TypeError, ValueError):
                checks = {"hash": False, "block_number": False, "block_hash": False,
                          "transaction_index": False, "sender_present": False}
            if not all(checks.values()):
                role_identity_errors.append({"case_id": case_id, "role": role, "checks": checks})
                role_identity_ok = False
                continue
            signers.add(tx["from"].lower())
        selected_signers[case_id] = signers
        overlaps = [actor for actor in signers & pilot["actors"]]
        if overlaps:
            reasons.append("PILOT_SIGNER_OVERLAP")
        selection_records.append({
            "case_id": case_id, "token": next((token_names[address] for address in token_names
                if address in csv_meta["path"].lower()), "UNKNOWN"),
            "block_number": int(case["block_number"]), "pool": csv_meta["pair"].lower(),
            "role_hashes": [str(tx).lower() for tx in hashes], "signers": sorted(signers),
            "stratum": csv_meta["primary_stratum"], "source_seed": source["seed"],
            "source_run_manifest": source["new_manifest"],
            "same_block_window_previously_screened": True,
            "independent_holdout_eligible": False,
            "leakage_reasons": ["BLOCK_WINDOW_ALREADY_INSPECTED"] + reasons,
            "pilot_overlap": reasons,
        })
        if not reasons and role_identity_ok and len(signers) >= 1:
            decoded = scanner.decode_router_swap(txs[1])
            if not decoded or decoded["path"] != [token.lower() for token in csv_meta["path"].split("->")]:
                role_identity_errors.append({"case_id": case_id, "role": "victim", "reason": "ROUTER_PATH_MISMATCH"})
                continue
            meta = dict(
                primary_stratum=csv_meta["primary_stratum"], stratum_subtype=csv_meta["stratum_subtype"],
                pair=csv_meta["pair"].lower(), front_index=expected_indexes[0], victim_index=expected_indexes[1],
                back_index=expected_indexes[2], victim_method=decoded["method"], victim_selector=decoded["selector"],
                path=decoded["path"], recipient=decoded["recipient"], amount_in_raw=decoded["amount_in_raw"],
                scan_block_hash=case["block_hash"].lower(), parent_hash=case["parent_hash"].lower(),
                swap_log_present=True, source_tx_index=expected_indexes[1],
            )
            scope_input_rows.append({"case": case, "metadata": meta, "_signers": sorted(signers),
                                     "_token": selection_records[-1]["token"]})

    # Drop candidates connected by signer identity before scope; pool, block,
    # and role-hash identities were also checked above and are unique by the
    # one-row-per-token selection rule, but are rechecked here explicitly.
    eligible = []
    used_blocks: set[int] = set()
    used_pools: set[str] = set()
    used_hashes: set[str] = set()
    used_signers: set[str] = set()
    for row in sorted(scope_input_rows, key=lambda value: (value["_token"].casefold(), value["case"]["case_id"])):
        case, meta = row["case"], row["metadata"]
        hashes = {case["victim_tx"].lower(), *(tx.lower() for tx in case["suspected_attacker_txs"])}
        signers = set(row["_signers"])
        collisions = []
        if int(case["block_number"]) in used_blocks: collisions.append("SELECTED_BLOCK_COMPONENT")
        if meta["pair"] in used_pools: collisions.append("SELECTED_POOL_COMPONENT")
        if hashes & used_hashes: collisions.append("SELECTED_TRANSACTION_COMPONENT")
        if signers & used_signers: collisions.append("SELECTED_SIGNER_COMPONENT")
        row["_selection_component_collisions"] = collisions
        if collisions:
            continue
        eligible.append(row)
        used_blocks.add(int(case["block_number"]))
        used_pools.add(meta["pair"])
        used_hashes.update(hashes)
        used_signers.update(signers)

    raw_dir = ROOT / "data/raw" / OUT_PREFIX
    raw_dir.mkdir(parents=True, exist_ok=True)
    scope_results = []
    for row in eligible:
        result = scanner.run_scope_gate(rpc, {"case": row["case"], "metadata": row["metadata"]}, raw_dir)
        result["source_seed"] = next(record["source_seed"] for record in selection_records
                                     if record["case_id"] == row["case"]["case_id"])
        result["exploratory_only"] = True
        result["independent_holdout_eligible"] = False
        scope_results.append(result)

    pool_path = ROOT / "data/manifests" / f"{OUT_PREFIX}-pool.jsonl"
    scope_path = ROOT / "data/manifests" / f"{OUT_PREFIX}-scope.jsonl"
    identity_path = ROOT / "data/manifests" / f"{OUT_PREFIX}-selection.jsonl"
    for path, rows in ((pool_path, [row["case"] for row in eligible]),
                       (scope_path, scope_results), (identity_path, selection_records)):
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n")
    result_manifest = {
        "schema_version": 1,
        "audit_id": OUT_PREFIX,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_comparison_manifest": COMPARISON.relative_to(ROOT).as_posix(),
        "source_comparison_sha256": digest(COMPARISON),
        "source_bundle": BUNDLE.relative_to(ROOT).as_posix(),
        "source_bundle_sha256": digest(BUNDLE),
        "source_registry": REGISTRY.relative_to(ROOT).as_posix(),
        "source_registry_sha256": digest(REGISTRY),
        "source_seed_inputs": provenance,
        "new_candidate_rows_verified": len(candidates_by_id),
        "selection_rule": "One post-hoc row per registry-added token; prefer adjacent stratum, else earliest block/case ID.",
        "selected_pre_identity": len(selected),
        "selected_case_ids": [row["case_id"] for row in selection_records],
        "candidate_frame_is_independent": False,
        "block_leakage_reason": "Every selected case is within a seed15-24 block window already screened under registry .3; registry .4 rescreen did not create a new sampling frame.",
        "confirmatory_eligible_cases": 0,
        "role_identity_errors": role_identity_errors,
        "pilot_unmapped_case_ids": unmapped_pilot,
        "selected_for_scope": [row["case"]["case_id"] for row in eligible],
        "scope_gate_results": scope_results,
        "scope_pass_count": sum(row.get("gate_status") == "SCOPE_VERIFIED" for row in scope_results),
        "rpc_source": rpc.source,
        "rpc_calls": rpc.calls,
        "pool_path": pool_path.relative_to(ROOT).as_posix(), "pool_sha256": digest(pool_path),
        "identity_path": identity_path.relative_to(ROOT).as_posix(), "identity_sha256": digest(identity_path),
        "scope_path": scope_path.relative_to(ROOT).as_posix(), "scope_sha256": digest(scope_path),
        "limitations": ["Post-hoc feasibility only; not a random holdout.",
                        "This script checks pilot overlap and components among the seven selected rows; full-project prior-signer independence is not asserted.",
                        "A scope pass is not original replay, comparator evidence, or a sandwich label."],
    }
    manifest_path = ROOT / "data/manifests" / f"{OUT_PREFIX}.json"
    write_json(manifest_path, result_manifest)
    print(json.dumps({"manifest": manifest_path.relative_to(ROOT).as_posix(),
                      "selected": len(selected), "scope_selected": len(eligible),
                      "scope_passed": result_manifest["scope_pass_count"],
                      "role_identity_errors": len(role_identity_errors), "rpc_calls": rpc.calls,
                      "rpc_source": rpc.source}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
