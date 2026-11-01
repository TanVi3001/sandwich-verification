#!/usr/bin/env python3
"""Collect a complete block and replay one leakage-cleared, scope-verified RPC case.

The exact remove-suspects branch is attempted only after the complete original
block replay matches its observed receipts and the matching scope sidecar is
persisted. No transaction is repaired or submitted to the network.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from sandwich_verification.evaluation.report import digest, write_json
from sandwich_verification.ingest.fetch import collect
from sandwich_verification.replay.historical import ReplayError, replay_bundle, replay_counterfactual
from sandwich_verification.schemas import SeedCase
from screen_public_rpc_candidates import rpc_pool


def jsonl_by_case(path: Path) -> dict[str, dict]:
    rows = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        rows[row["case_id"]] = row
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, required=True, help="candidate case JSONL")
    parser.add_argument("--scope", type=Path, required=True, help="scope result JSONL")
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--max-transactions", type=int, default=1000)
    parser.add_argument("--max-rpc-calls", type=int, default=5000)
    parser.add_argument("--no-counterfactual", action="store_true",
                        help="stop after original replay even when it matches")
    args = parser.parse_args()
    args.pool = args.pool if args.pool.is_absolute() else REPO / args.pool
    args.scope = args.scope if args.scope.is_absolute() else REPO / args.scope

    cases, scope_results = jsonl_by_case(args.pool), jsonl_by_case(args.scope)
    if args.case_id not in cases:
        parser.error(f"case is absent from candidate pool: {args.case_id}")
    scope = scope_results.get(args.case_id)
    if not scope or scope.get("gate_status") != "SCOPE_VERIFIED":
        parser.error("case must have a SCOPE_VERIFIED result before collection/replay")
    evidence = scope.get("evidence", {})
    witness_path = REPO / evidence.get("witness_path", "")
    if not witness_path.is_file() or digest(witness_path) != evidence.get("witness_sha256"):
        parser.error("scope witness is absent or its recorded checksum does not match")

    case = SeedCase.model_validate(cases[args.case_id])
    rpc = rpc_pool(args.rpc_url)
    bundle, collection = collect(case, rpc, REPO / "data/raw", args.max_transactions,
                                 include_raw_transactions=False, full_block=True)
    result = {
        "case_id": args.case_id,
        "scope_status": scope["gate_status"],
        "scope_path": str(args.scope.relative_to(REPO)).replace("\\", "/"),
        "scope_sha256": digest(args.scope),
        "pool_path": str(args.pool.relative_to(REPO)).replace("\\", "/"),
        "pool_sha256": digest(args.pool),
        "bundle": str(bundle.relative_to(REPO)).replace("\\", "/"),
        "collection_status": collection["status"],
        "collection_issues": collection.get("issues", []),
        "full_block_requested": collection.get("full_block_requested"),
        "rpc_source": rpc.source,
        "rpc_calls_after_collection": rpc.calls,
    }
    if collection.get("status") == "BLOCKED" or not collection.get("full_block_requested"):
        result["status"] = "COLLECTION_BLOCKED"
    else:
        try:
            original_dir, original_report = replay_bundle(
                bundle, REPO, rpc, witness_path, args.max_rpc_calls)
            original_status = original_report.get("replay_status")
            result.update(
                status="ORIGINAL_REPLAY_FINISHED",
                original_replay_status=original_status,
                original_reason_codes=original_report.get("reason_codes", []),
                original_compared_transactions=(original_report.get("original_comparison") or {}).get(
                    "compared_transactions"),
                original_comparison=(original_report.get("original_comparison") or {}).get("matched"),
                original_run=str(original_dir.relative_to(REPO)).replace("\\", "/"),
                original_report_sha256=digest(original_dir / "report.json"),
                rpc_calls_after_original=rpc.calls,
            )
            if original_status == "ORIGINAL_REPLAY_MATCHED" and (original_report.get("original_comparison") or {}).get("matched"):
                scope_sidecar = REPO / "data/manifests" / f"{args.case_id}.scope.json"
                parent = json.loads((bundle / "parent.json").read_text(encoding="utf-8"))
                block = json.loads((bundle / "block.json").read_text(encoding="utf-8"))
                if (parent["stateRoot"].lower() != evidence.get("parent_state_root", "").lower()
                        or block["hash"].lower() != cases[args.case_id]["block_hash"].lower()):
                    raise ReplayError("MISSING_STATE", "Collected block/parent differs from scope evidence")
                sidecar = dict(
                    case_id=args.case_id,
                    scope_verified=True,
                    block_hash=block["hash"].lower(),
                    parent_hash=block["parentHash"].lower(),
                    parent_state_root=parent["stateRoot"].lower(),
                    eligible_for_remove_suspects_v1=True,
                    assessment=dict(canonical_v2=True, victim_exact_input=True, victim_one_hop=True,
                                    ordinary_transfer_for_observed_case=True),
                    evidence=dict(scope_result_path=str(args.scope.relative_to(REPO)).replace("\\", "/"),
                                  scope_result_sha256=digest(args.scope), details=evidence),
                    qualification=("Source/runtime transfer review plus parent-root code proof and observed "
                                   "victim Transfer output; suspect hashes remain analyst hypotheses."),
                )
                if not scope_sidecar.exists():
                    write_json(scope_sidecar, sidecar)
                else:
                    existing = json.loads(scope_sidecar.read_text(encoding="utf-8"))
                    if existing != sidecar:
                        raise ReplayError("INSUFFICIENT_EVIDENCE", "Existing scope sidecar differs; refusing overwrite")
                result["scope_sidecar"] = str(scope_sidecar.relative_to(REPO)).replace("\\", "/")
                if not args.no_counterfactual:
                    cf_dir, cf_report = replay_counterfactual(
                        bundle, REPO, original_dir, rpc, original_dir / "state-witness.json",
                        args.max_rpc_calls)
                    result.update(
                        counterfactual_replay_status=cf_report.get("replay_status"),
                        counterfactual_reason_codes=cf_report.get("reason_codes", []),
                        counterfactual_victim_output_comparison=cf_report.get("victim_output_comparison"),
                        counterfactual_run=str(cf_dir.relative_to(REPO)).replace("\\", "/"),
                        counterfactual_report_sha256=digest(cf_dir / "report.json"),
                    )
                else:
                    result["counterfactual_replay_status"] = "DISABLED"
            else:
                result["counterfactual_replay_status"] = "NOT_RUN_ORIGINAL_NOT_MATCHED"
        except ReplayError as exc:
            result.update(status="REPLAY_BLOCKED", reason_code=exc.code, detail=str(exc))

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    result["rpc_calls_total"] = rpc.calls
    result["created_at_utc"] = datetime.now(timezone.utc).isoformat()
    result_path = REPO / "data/manifests" / f"rpc-case-replay-{stamp}-{args.case_id}.json"
    write_json(result_path, result)
    run_manifest = dict(
        schema_version=1,
        case_id=args.case_id,
        result_path=str(result_path.relative_to(REPO)).replace("\\", "/"),
        result_sha256=digest(result_path),
        pool_path=str(args.pool.relative_to(REPO)).replace("\\", "/"),
        pool_sha256=digest(args.pool),
        scope_path=str(args.scope.relative_to(REPO)).replace("\\", "/"),
        scope_sha256=digest(args.scope),
        bundle_manifest_path=str((bundle / "manifest.json").relative_to(REPO)).replace("\\", "/"),
        bundle_manifest_sha256=digest(bundle / "manifest.json"),
        original_run=result.get("original_run"),
        original_report_sha256=result.get("original_report_sha256"),
        counterfactual_run=result.get("counterfactual_run"),
        counterfactual_report_sha256=result.get("counterfactual_report_sha256"),
        max_transactions=args.max_transactions,
        max_rpc_calls=args.max_rpc_calls,
        rpc_source=rpc.source,
        rpc_calls=rpc.calls,
        counterfactual_policy="Run only after ORIGINAL_REPLAY_MATCHED and matched scope evidence.",
    )
    manifest_path = REPO / "data/manifests" / f"rpc-case-replay-run-{stamp}-{args.case_id}.json"
    write_json(manifest_path, run_manifest)
    print(json.dumps({"result": str(result_path.relative_to(REPO)), "manifest": str(manifest_path.relative_to(REPO)),
                      **result}, ensure_ascii=True, indent=2))
    return 0 if result.get("original_replay_status") == "ORIGINAL_REPLAY_MATCHED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
