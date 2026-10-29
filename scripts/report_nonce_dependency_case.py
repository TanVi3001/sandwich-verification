"""Audit nonce-dependent remove-suspects validity and victim-prefix output.

This reports one case after scope and original-replay gates. A full-block
protocol-invalid branch is not treated as a valid counterfactual; if the victim
already succeeded, its log-derived prefix output is reported separately.
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, localcontext
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]

from eth.constants import EMPTY_SHA3
from sandwich_verification.ingest.manifest import digest, write_json
from screen_public_rpc_candidates import decode_router_swap
from scoped_output import extract


def read_jsonl_row(path: Path, key: str, value: str) -> dict:
    for line in path.open(encoding="utf-8"):
        row = json.loads(line)
        if row.get(key) == value:
            return row
    raise ValueError(f"{key}={value} not found in {path}")


def nonce_diagnosis(block: dict, report: dict, witness: dict, case: dict) -> dict:
    execution = report.get("counterfactual_execution") or {}
    if report.get("replay_status") != "INCONCLUSIVE" or "PROTOCOL_INVALID" not in report.get("reason_codes", []):
        return {"kind": "NOT_PROTOCOL_INVALID", "dependency": False}
    if execution.get("valid") is not False:
        return {"kind": "PROTOCOL_INVALID_UNDIAGNOSED", "dependency": None}
    removed = {x.lower() for x in case.get("suspected_attacker_txs", [])}
    retained = [(i, tx) for i, tx in enumerate(block["transactions"]) if tx["hash"].lower() not in removed]
    steps = execution.get("steps", [])
    if len(steps) >= len(retained):
        return {"kind": "PROTOCOL_INVALID_UNDIAGNOSED", "dependency": None,
                "detail": "No first unexecuted retained transaction"}
    failing_index, tx = retained[len(steps)]
    if steps and steps[-1]["index"] >= failing_index:
        return {"kind": "PROTOCOL_INVALID_UNDIAGNOSED", "dependency": None,
                "detail": "Executed prefix does not precede the reported invalid transaction"}
    sender = tx["from"].lower()
    proofs = [entry["result"] for entry in witness.get("entries", [])
              if entry.get("method") == "eth_getProof"
              and entry.get("params", [None])[0].lower() == sender]
    parent_nonces = {int(proof["nonce"], 16) for proof in proofs}
    code_hashes = {proof.get("codeHash", "").lower() for proof in proofs}
    result = {"kind": "PROTOCOL_INVALID_UNDIAGNOSED", "dependency": None,
              "failing_original_index": failing_index, "failing_tx_hash": tx["hash"].lower(),
              "sender": sender, "signed_nonce": int(tx["nonce"], 16),
              "executed_prefix_transactions": len(steps)}
    if len(parent_nonces) != 1 or code_hashes != {"0x" + EMPTY_SHA3.hex()}:
        result["detail"] = "Parent account proof does not establish one non-contract signer nonce"
        return result
    parent_nonce = next(iter(parent_nonces))
    accepted = sum(block["transactions"][step["index"]]["from"].lower() == sender for step in steps)
    expected_nonce = parent_nonce + accepted
    removed_same_sender = [
        {"index": index, "tx_hash": candidate["hash"].lower(), "nonce": int(candidate["nonce"], 16)}
        for index, candidate in enumerate(block["transactions"])
        if index < failing_index and candidate["hash"].lower() in removed
        and candidate["from"].lower() == sender
    ]
    gap_nonces = set(range(expected_nonce, int(tx["nonce"], 16)))
    removed_nonces = {item["nonce"] for item in removed_same_sender}
    is_gap = bool(gap_nonces) and gap_nonces.issubset(removed_nonces)
    result.update(parent_state_root=witness.get("parent_state_root"), parent_nonce=parent_nonce,
                  accepted_same_sender_transactions=accepted, expected_nonce=expected_nonce,
                  removed_same_sender=removed_same_sender,
                  missing_nonce_values=sorted(gap_nonces - removed_nonces),
                  dependency=is_gap,
                  kind="NONCE_GAP_CAUSED_BY_REMOVAL" if is_gap else (
                      "NONCE_TOO_LOW" if int(tx["nonce"], 16) < expected_nonce else "NONCE_GAP_UNATTRIBUTED"))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--counterfactual", type=Path, required=True)
    parser.add_argument("--scope-results", type=Path, required=True)
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--source-arm", choices=("primary_random_block", "external_candidate"),
                        default="external_candidate",
                        help="sampling arm for this case; defaults to external_candidate for legacy calls")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    args.bundle, args.original, args.counterfactual, args.scope_results = [
        path.resolve() for path in (args.bundle, args.original, args.counterfactual, args.scope_results)]

    case = json.load((args.bundle / "resolved_case.json").open(encoding="utf-8"))
    block = json.load((args.bundle / "block.json").open(encoding="utf-8"))
    original = json.load((args.original / "report.json").open(encoding="utf-8"))
    branch = json.load((args.counterfactual / "report.json").open(encoding="utf-8"))
    witness = json.load((args.original / "state-witness.json").open(encoding="utf-8"))
    scope = read_jsonl_row(args.scope_results, "case_id", args.case_id)
    if scope.get("gate_status") != "SCOPE_VERIFIED":
        raise SystemExit("scope gate is not verified")
    if original.get("replay_status") != "ORIGINAL_REPLAY_MATCHED":
        raise SystemExit("original replay is not matched")
    if original.get("parent_state_root", "").lower() != scope.get("evidence", {}).get("parent_state_root", "").lower():
        raise SystemExit("original replay and scope gate parent roots differ")

    dependency = nonce_diagnosis(block, branch, witness, case)
    victim_hash = case["victim_tx"].lower()
    actual_step = next((step for step in original.get("actual_replay", {}).get("steps", [])
                        if step["tx_hash"].lower() == victim_hash), None)
    branch_step = next((step for step in (branch.get("counterfactual_execution") or {}).get("steps", [])
                        if step["tx_hash"].lower() == victim_hash), None)
    prefix = {"comparable": False, "reason": "VICTIM_NOT_PRESENT_OR_SUCCESSFUL_ON_BOTH_PREFIXES"}
    if actual_step and branch_step and actual_step.get("status") == 1 and branch_step.get("status") == 1:
        tx = next(tx for tx in block["transactions"] if tx["hash"].lower() == victim_hash)
        decoded = decode_router_swap(tx)
        if decoded is None:
            prefix = {"comparable": False, "reason": "VICTIM_CALLDATA_NOT_DECODED"}
        else:
            actual, actual_positions = extract(actual_step, scope["evidence"], decoded)
            counterfactual, cf_positions = extract(branch_step, scope["evidence"], decoded)
            if actual != int(scope["evidence"]["victim_output_raw"]):
                raise SystemExit("original victim output differs from scope evidence")
            with localcontext() as context:
                context.prec = 60
                percent = str(Decimal(counterfactual-actual) * 100 / Decimal(actual))
            prefix = {"comparable": True, "horizon": "victim_transaction_inclusive_prefix_only",
                      "full_block_branch_valid": branch.get("replay_status") == "COUNTERFACTUAL_REPLAYED",
                      "asset_kind": "NATIVE_ETH" if decoded["method"] == "swapExactTokensForETH" else "ERC20",
                      "asset": "ETH" if decoded["method"] == "swapExactTokensForETH" else decoded["path"][-1].lower(),
                      "recipient": decoded["recipient"].lower(),
                      "actual_output_raw": actual, "counterfactual_output_raw": counterfactual,
                      "delta_output_raw": counterfactual-actual, "delta_output_percent": percent,
                      "original_event_positions": actual_positions, "counterfactual_event_positions": cf_positions,
                      "independently_checked_balances": False}

    output = args.output or REPO / "data/manifests" / f"{args.case_id}.nonce-dependency.json"
    if output.exists():
        raise SystemExit(f"refusing to overwrite {output}")
    output = output.resolve()
    value = {
        "case_id": args.case_id,
        "source_arm": args.source_arm,
        "stratum": scope.get("primary_stratum"),
        "scope_status": scope.get("gate_status"),
        "original_replay_status": original.get("replay_status"),
        "counterfactual_full_block_status": branch.get("replay_status"),
        "nonce_dependency": dependency,
        "victim_horizon": prefix,
        "artifacts": {
            "bundle": str(args.bundle.relative_to(REPO)),
            "scope_results": str(args.scope_results.relative_to(REPO)),
            "scope_results_sha256": digest(args.scope_results),
            "original_run": str(args.original.relative_to(REPO)),
            "original_report_sha256": digest(args.original / "report.json"),
            "witness_sha256": digest(args.original / "state-witness.json"),
            "counterfactual_run": str(args.counterfactual.relative_to(REPO)),
            "counterfactual_report_sha256": digest(args.counterfactual / "report.json"),
        },
        "limitations": ["One exploratory case is not a rate estimate or powered stratum result.",
            "A nonce gap after a successful victim invalidates the full-block branch but leaves only a prefix comparison.",
            "The output delta is log-derived gross routed asset output (native ETH is inferred from Router02 WETH Withdrawal), not total economic harm or a sandwich label."],
    }
    write_json(output, value)
    print(json.dumps({"output": str(output.relative_to(REPO)), "nonce_dependency": dependency,
                      "victim_horizon": prefix}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
