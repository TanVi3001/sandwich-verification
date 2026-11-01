#!/usr/bin/env python3
"""Resume one remove-suspects replay from a matched original checkpoint."""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from sandwich_verification.evaluation.report import digest, write_json
from sandwich_verification.replay.historical import ReplayError, replay_counterfactual
from screen_public_rpc_candidates import rpc_pool


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--result", type=Path, required=True,
                        help="result JSON from replay_scoped_rpc_candidate.py")
    parser.add_argument("--max-rpc-calls", type=int, default=5000)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    args = parser.parse_args()
    result_path = args.result if args.result.is_absolute() else ROOT / args.result
    result = read(result_path)
    if (result.get("original_replay_status") != "ORIGINAL_REPLAY_MATCHED"
            or result.get("original_comparison") is not True):
        parser.error("counterfactual requires a matched original replay")
    if result.get("scope_status") != "SCOPE_VERIFIED":
        parser.error("counterfactual requires a scope-verified case")

    scope_path = ROOT / result["scope_path"]
    if digest(scope_path) != result.get("scope_sha256"):
        parser.error("scope result checksum differs from original replay record")
    scope_rows = [json.loads(line) for line in scope_path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    scope = next((row for row in scope_rows if row.get("case_id") == result["case_id"]), None)
    evidence = (scope or {}).get("evidence", {})
    witness_path = ROOT / evidence.get("witness_path", "")
    if (not scope or scope.get("gate_status") != "SCOPE_VERIFIED" or not witness_path.is_file()
            or digest(witness_path) != evidence.get("witness_sha256")):
        parser.error("verified scope witness missing or checksum mismatch")

    bundle = ROOT / result["bundle"]
    if not (bundle / "manifest.json").is_file():
        parser.error("bundle manifest missing")
    original_run = ROOT / result["original_run"]
    original_report = read(original_run / "report.json")
    if (original_report.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
            or not (original_report.get("original_comparison") or {}).get("matched")):
        parser.error("persisted original report is not matched")
    original_witness = original_run / "state-witness.json"
    if not original_witness.is_file():
        parser.error("original state witness missing")

    rpc = rpc_pool(args.rpc_url)
    try:
        cf_dir, cf_report = replay_counterfactual(
            bundle, ROOT, original_run, rpc, original_witness, args.max_rpc_calls)
    except ReplayError as exc:
        payload = {"case_id": result["case_id"], "status": "COUNTERFACTUAL_BLOCKED",
                   "reason_code": exc.code, "detail": str(exc), "rpc_calls": rpc.calls,
                   "created_at_utc": datetime.now(timezone.utc).isoformat()}
    else:
        payload = {
            "case_id": result["case_id"],
            "status": "COUNTERFACTUAL_FINISHED",
            "counterfactual_replay_status": cf_report.get("replay_status"),
            "reason_codes": cf_report.get("reason_codes", []),
            "victim_output_comparison": cf_report.get("victim_output_comparison"),
            "counterfactual_run": str(cf_dir.relative_to(ROOT)).replace("\\", "/"),
            "counterfactual_report_sha256": digest(cf_dir / "report.json"),
            "source_replay_result": str(result_path.relative_to(ROOT)).replace("\\", "/"),
            "source_replay_result_sha256": digest(result_path),
            "original_run": result["original_run"],
            "original_report_sha256": result["original_report_sha256"],
            "scope_path": result["scope_path"],
            "scope_sha256": result["scope_sha256"],
            "bundle": result["bundle"],
            "bundle_manifest_sha256": digest(bundle / "manifest.json"),
            "rpc_source": rpc.source,
            "rpc_calls": rpc.calls,
            "max_rpc_calls": args.max_rpc_calls,
            "counterfactual_policy": "Exact remove-suspects-v1; no nonce repair, funding, calldata edit, or reorder.",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
        }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = ROOT / "data/manifests" / f"rpc-case-counterfactual-{stamp}-{result['case_id']}.json"
    write_json(out, payload)
    print(json.dumps({"result": str(out.relative_to(ROOT)).replace("\\", "/"), **payload}, indent=2))
    return 0 if payload.get("status") == "COUNTERFACTUAL_FINISHED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
