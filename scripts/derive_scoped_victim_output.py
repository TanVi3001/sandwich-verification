#!/usr/bin/env python3
"""Derive strict victim-horizon output from matched full-EVM replay reports.

This produces a checksum-linked sidecar for the proof-backed pool-event
comparator. It reports gross routed output only; it does not infer balances,
profit, harm, intent, or a sandwich label.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from eth_utils import keccak

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "src")]

from screen_public_rpc_candidates import decode_router_swap  # noqa: E402
from scoped_output import (  # noqa: E402
    ROUTER_CODE_HASH_REFERENCE,
    compare_scoped_output,
)


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--original-run", type=Path, required=True)
    parser.add_argument("--counterfactual-run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    try:
        paths = {
            key: value.resolve()
            for key, value in {
                "case": args.case,
                "bundle": args.bundle,
                "scope": args.scope,
                "original": args.original_run,
                "counterfactual": args.counterfactual_run,
            }.items()
        }
        case = read_json(paths["case"])
        scope = read_json(paths["scope"])
        block = read_json(paths["bundle"] / "block.json")
        parent = read_json(paths["bundle"] / "parent.json")
        resolved = read_json(paths["bundle"] / "resolved_case.json")
        original = read_json(paths["original"] / "report.json")
        branch = read_json(paths["counterfactual"] / "report.json")

        case_id = str(case["case_id"])
        victim_hash = str(case["victim_tx"]).lower()
        if resolved.get("case_id") != case_id or resolved.get("victim_tx", "").lower() != victim_hash:
            raise ValueError("Case sidecar and bundle resolved-case victim do not match.")
        if scope.get("case_id") != case_id or not scope.get("scope_verified"):
            raise ValueError("Scope sidecar is missing or not verified for this case.")
        block_hash = str(block.get("hash", "")).lower()
        parent_hash = str(block.get("parentHash", "")).lower()
        state_root = str(parent.get("stateRoot", "")).lower()
        if (scope.get("block_hash", "").lower() != block_hash
                or scope.get("parent_hash", "").lower() != parent_hash
                or scope.get("parent_state_root", "").lower() != state_root):
            raise ValueError("Scope anchors do not match the immutable replay bundle.")
        if (case.get("block_hash", "").lower() != block_hash
                or case.get("parent_hash", "").lower() != parent_hash
                or case.get("parent_state_root", "").lower() != state_root):
            raise ValueError("Case anchors do not match the replay bundle.")
        if (original.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
                or not (original.get("original_comparison") or {}).get("matched")):
            raise ValueError("Original replay is not matched; no output comparison is allowed.")
        if (original.get("block_hash", "").lower() != block_hash
                or original.get("parent_state_root", "").lower() != state_root):
            raise ValueError("Original replay report is anchored to a different block or parent state.")
        execution = branch.get("counterfactual_execution") or {}
        if (branch.get("replay_status") != "COUNTERFACTUAL_REPLAYED"
                or execution.get("valid") is not True
                or execution.get("execution_complete") is not True
                or not execution.get("full_block_execution_complete")):
            raise ValueError("A complete, protocol-valid full-block removal branch is required.")
        if (branch.get("block_hash", "").lower() != block_hash
                or branch.get("parent_state_root", "").lower() != state_root):
            raise ValueError("Counterfactual report is anchored to a different block or parent state.")

        transactions = block.get("transactions", [])
        victim_rows = [tx for tx in transactions if str(tx.get("hash", "")).lower() == victim_hash]
        if len(victim_rows) != 1:
            raise ValueError("Expected exactly one victim transaction in the complete block bundle.")
        decoded = decode_router_swap(victim_rows[0])
        if decoded is None:
            raise ValueError("Victim calldata is not a supported one-hop Router02 exact-input swap.")

        witness = read_json(paths["original"] / "state-witness.json")
        router = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
        router_code = next((
            entry.get("result") for entry in witness.get("entries", [])
            if entry.get("method") == "eth_getCode"
            and str((entry.get("params") or [""])[0]).lower() == router
        ), None)
        if not isinstance(router_code, str) or not router_code.startswith("0x"):
            raise ValueError("Original witness does not contain canonical Router02 runtime code.")
        router_hash = "0x" + keccak(bytes.fromhex(router_code[2:])).hex()
        if router_hash != ROUTER_CODE_HASH_REFERENCE:
            raise ValueError("Witnessed Router02 runtime differs from the pinned canonical code hash.")

        row = {
            "scope_status": "SCOPE_VERIFIED",
            "scope_evidence": scope.get("evidence", {}).get("details", {}),
            "victim_method": decoded["method"],
            "path": "->".join(address.lower() for address in decoded["path"]),
        }
        comparison = compare_scoped_output(
            row, decoded, victim_hash, original, branch, router_hash
        )
        if not comparison.get("comparable"):
            raise ValueError("Scoped output is unavailable: " + ",".join(comparison.get("reason_codes", [])))

        output = {
            "schema_version": 1,
            "case_id": case_id,
            "comparison": comparison,
            "inputs_sha256": {
                "case": sha256(paths["case"]),
                "bundle_manifest": sha256(paths["bundle"] / "manifest.json"),
                "scope": sha256(paths["scope"]),
                "original_report": sha256(paths["original"] / "report.json"),
                "counterfactual_report": sha256(paths["counterfactual"] / "report.json"),
                "original_witness": sha256(paths["original"] / "state-witness.json"),
            },
        }
        out = args.out if args.out.is_absolute() else REPO / args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sys.stdout.write(json.dumps(output, indent=2) + "\n")
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        parser.error(f"Cannot derive scoped victim output: {type(exc).__name__}: {exc}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
