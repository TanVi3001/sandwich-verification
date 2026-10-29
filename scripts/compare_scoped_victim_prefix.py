#!/usr/bin/env python3
"""Decode scoped output for a successful victim before a later nonce gap."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from eth_utils import keccak

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "src")]

from screen_public_rpc_candidates import decode_router_swap
from scoped_output import ROUTER_CODE_HASH_REFERENCE, compare_scoped_victim_prefix


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True, help="checksum-recorded per-case scope sidecar")
    parser.add_argument("--original-run", type=Path, required=True)
    parser.add_argument("--counterfactual-run", type=Path, required=True)
    parser.add_argument("--nonce-audit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.bundle, args.scope, args.original_run, args.counterfactual_run, args.nonce_audit = [
        path.resolve() for path in (args.bundle, args.scope, args.original_run,
                                    args.counterfactual_run, args.nonce_audit)
    ]
    block = read_json(args.bundle / "block.json")
    resolved = read_json(args.bundle / "resolved_case.json")
    scope = read_json(args.scope)
    original = read_json(args.original_run / "report.json")
    branch = read_json(args.counterfactual_run / "report.json")
    nonce = read_json(args.nonce_audit)
    if nonce.get("case_id") != resolved.get("case_id"):
        parser.error("Nonce audit case ID differs from the bundle")
    refs = nonce.get("artifacts", {})
    if (refs.get("original_report_sha256") != sha256(args.original_run / "report.json")
            or refs.get("counterfactual_report_sha256") != sha256(args.counterfactual_run / "report.json")):
        parser.error("Nonce audit report hashes do not match the supplied replay reports")
    if (scope.get("scope_verified") is not True
            or scope.get("block_hash", "").lower() != block.get("hash", "").lower()
            or scope.get("parent_state_root", "").lower() != read_json(args.bundle / "parent.json").get("stateRoot", "").lower()):
        parser.error("Scope sidecar anchors do not match the replay bundle")

    victim_hash = str(resolved["victim_tx"]).lower()
    tx = next(item for item in block["transactions"] if item["hash"].lower() == victim_hash)
    decoded = decode_router_swap(tx)
    if decoded is None:
        parser.error("Victim calldata is not a supported Router02 exact-input swap")
    original_witness = read_json(args.original_run / "state-witness.json")
    router = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
    router_code = next((entry.get("result") for entry in original_witness.get("entries", [])
                        if entry.get("method") == "eth_getCode"
                        and entry.get("params", [None])[0].lower() == router), None)
    if not isinstance(router_code, str) or not router_code.startswith("0x"):
        parser.error("Original witness does not contain canonical Router02 runtime code")
    router_hash = "0x" + keccak(bytes.fromhex(router_code[2:])).hex()
    if router_hash != ROUTER_CODE_HASH_REFERENCE:
        parser.error("Parent-witness Router02 runtime hash differs from the pinned reference")

    row = {
        "scope_status": "SCOPE_VERIFIED",
        "scope_evidence": scope.get("evidence", {}).get("details", {}),
        "victim_method": decoded["method"],
        "path": "->".join(address.lower() for address in decoded["path"]),
    }
    comparison = compare_scoped_victim_prefix(
        row, decoded, victim_hash, original, branch, router_hash, nonce
    )
    output = {
        "schema_version": 1,
        "case_id": resolved["case_id"],
        "comparison": comparison,
        "inputs_sha256": {
            "bundle_manifest": sha256(args.bundle / "manifest.json"),
            "scope": sha256(args.scope),
            "original_report": sha256(args.original_run / "report.json"),
            "counterfactual_report": sha256(args.counterfactual_run / "report.json"),
            "nonce_audit": sha256(args.nonce_audit),
            "original_witness": sha256(args.original_run / "state-witness.json"),
        },
    }
    out = args.out if args.out.is_absolute() else REPO / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(output, indent=2, sort_keys=True) + "\n")
    return 0 if comparison.get("comparable") else 2


if __name__ == "__main__":
    raise SystemExit(main())
