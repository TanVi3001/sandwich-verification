#!/usr/bin/env python3
"""Fetch and verify a canonical Uniswap V2 pair's parent-state reserve proof."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sandwich_verification.ingest.rpc import RpcClient, RpcError
from sandwich_verification.replay.witness import ReplayError, Witness, quantity, unhex

REPO = Path(__file__).resolve().parents[1]
MASK_112 = (1 << 112) - 1


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, type=Path)
    parser.add_argument("--scope", required=True, type=Path)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io",
                        help="read-only archive RPC; credentials are omitted from artifacts")
    parser.add_argument("--witness", type=Path,
                        help="reuse a checksum-recorded parent-state witness, such as the matched original replay witness")
    parser.add_argument("--out-dir", type=Path,
                        help="new output directory; defaults to a timestamped data/raw directory")
    args = parser.parse_args()

    try:
        case = read_json(args.case)
        scope = read_json(args.scope)
        details = scope.get("evidence", {}).get("details", {})
        pair = str(case["pool"]).lower()
        parent_hash = str(case["parent_hash"]).lower()
        state_root = str(case["parent_state_root"]).lower()
        expected_code_hash = str(details["pair_code_hash"]).lower()
        if not scope.get("scope_verified") or not scope.get("assessment", {}).get("canonical_v2"):
            raise ValueError("The case must have a verified canonical Uniswap V2 scope sidecar.")
        if str(scope.get("parent_hash", "")).lower() != parent_hash:
            raise ValueError("Scope and case parent hashes differ.")
        if str(scope.get("parent_state_root", "")).lower() != state_root:
            raise ValueError("Scope and case parent state roots differ.")

        rpc = RpcClient(args.rpc_url, timeout=25)
        if quantity(rpc.call("eth_chainId", [])) != 1:
            raise ValueError("RPC endpoint is not Ethereum mainnet.")
        cached_witness = read_json(args.witness) if args.witness else None
        witness = Witness(parent_hash, state_root, cache=cached_witness, rpc=rpc, max_calls=4)
        address = unhex(pair, 20)
        account, _ = witness.proof(address, [8])
        if "0x" + account.code_hash.hex() != expected_code_hash:
            raise ValueError("Proof-backed pair code hash differs from the scope review.")
        witness_db: dict[bytes, bytes] = {}
        witness.ensure_code(address, witness_db)

        proof_entries = [entry for entry in witness.export()["entries"]
                         if entry["method"] == "eth_getProof"
                         and entry["params"][0].lower() == pair
                         and entry["params"][1] == ["0x8"]]
        if len(proof_entries) != 1:
            raise ValueError("Expected exactly one raw EIP-1186 proof for slot 8.")
        raw_proof = proof_entries[0]["result"]
        storage_entries = raw_proof.get("storageProof", [])
        if len(storage_entries) != 1 or quantity(storage_entries[0]["key"]) != 8:
            raise ValueError("RPC proof did not return exactly the requested reserve slot.")
        word = quantity(storage_entries[0]["value"])
        reserve0 = word & MASK_112
        reserve1 = (word >> 112) & MASK_112
        timestamp_last = word >> 224
        if reserve0 <= 0 or reserve1 <= 0 or timestamp_last >= 2**32:
            raise ValueError("Decoded reserve storage word is malformed or empty.")

        token0 = str(details["pair_token0"]).lower()
        token1 = str(details["pair_token1"]).lower()
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out_dir = args.out_dir or (REPO / "data" / "raw" / f"{timestamp}_{case['case_id']}_parent_reserves")
        out_dir = out_dir.resolve()
        if not out_dir.is_relative_to(REPO / "data" / "raw"):
            raise ValueError("Output must stay under data/raw.")
        out_dir.mkdir(parents=True, exist_ok=False)

        proof_path = out_dir / "eth_getProof.json"
        proof_path.write_text(json.dumps(raw_proof, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        witness_path = out_dir / "witness.json"
        witness_path.write_text(json.dumps(witness.export(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sidecar = {
            "schema_version": 1,
            "case_id": case["case_id"],
            "pool": pair,
            "token0": token0,
            "token1": token1,
            "parent_hash": parent_hash,
            "parent_state_root": state_root,
            "pair_code_hash": expected_code_hash,
            "storage_slot": "0x8",
            "storage_word": hex(word),
            "reserve0": str(reserve0),
            "reserve1": str(reserve1),
            "block_timestamp_last": timestamp_last,
            "proof_verified": True,
            "proof_verifier": "sandwich_verification.replay.witness.Witness.proof; HexaryTrie EIP-1186 verification",
            "proof_artifact": proof_path.name,
            "proof_sha256": sha256(proof_path),
            "witness_artifact": witness_path.name,
            "witness_sha256": sha256(witness_path),
            "rpc_source": rpc.source,
            "rpc_calls": rpc.calls,
            "inputs_sha256": {
                "case": sha256(args.case), "scope": sha256(args.scope),
                "witness": sha256(args.witness) if args.witness else None,
            },
        }
        sidecar_path = out_dir / "parent-reserves.json"
        sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sys.stdout.write(json.dumps({"out_dir": str(out_dir), "parent_reserves": sidecar}, indent=2) + "\n")
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError, RpcError, ReplayError) as exc:
        parser.error(f"Parent reserve proof unavailable or invalid: {type(exc).__name__}: {exc}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
