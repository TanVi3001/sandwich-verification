#!/usr/bin/env python3
"""Verify a historical EIP-1186 account/storage proof against a pinned root."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from eth_hash.auto import keccak

from sandwich_verification.ingest.rpc import RpcClient
from sandwich_verification.replay.witness import Witness, quantity, unhex

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block-number", type=int, required=True)
    parser.add_argument("--block-hash", required=True)
    parser.add_argument("--parent-state-root", required=True)
    parser.add_argument("--address", required=True)
    parser.add_argument("--expected-code-hash", required=True)
    parser.add_argument("--slot", type=lambda x: int(x, 0), action="append", default=[])
    parser.add_argument("--header-context", choices=("paris", "pre-merge"), default="paris")
    parser.add_argument("--rpc-url", default="https://eth-mainnet.g.alchemy.com/public")
    parser.add_argument("--case-id", default="provider-preflight")
    parser.add_argument("--out-dir", type=Path, required=True,
                        help="new directory below data/raw")
    args = parser.parse_args()
    block_hash = args.block_hash.lower()
    address = unhex(args.address.lower(), 20)
    expected_code_hash = args.expected_code_hash.lower()
    if len(unhex(block_hash, 32)) != 32 or len(unhex(args.parent_state_root, 32)) != 32:
        parser.error("invalid block hash or state root")
    if len(unhex(expected_code_hash, 32)) != 32:
        parser.error("invalid expected code hash")
    out_dir = args.out_dir if args.out_dir.is_absolute() else ROOT / args.out_dir
    out_dir = out_dir.resolve()
    if not out_dir.is_relative_to((ROOT / "data/raw").resolve()):
        parser.error("--out-dir must be below data/raw")
    out_dir.mkdir(parents=True, exist_ok=False)

    rpc = RpcClient(args.rpc_url, timeout=30)
    if quantity(rpc.call("eth_chainId", [])) != 1:
        parser.error("endpoint is not Ethereum mainnet")
    header = rpc.call("eth_getBlockByHash", [block_hash, False])
    if (not header or header.get("hash", "").lower() != block_hash
            or quantity(header["number"]) != args.block_number
            or header.get("stateRoot", "").lower() != args.parent_state_root.lower()):
        parser.error("fetched header does not match the supplied block number/hash/state root")
    if args.header_context == "paris":
        if not 15537394 <= args.block_number < 17034870:
            parser.error("Paris context must fall in [15,537,394, 17,034,870)")
        if (quantity(header.get("difficulty", "0x0")) != 0
                or header.get("nonce", "").lower() != "0x0000000000000000"
                or header.get("sha3Uncles", "").lower()
                != "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347"
                or len(unhex(header.get("extraData", "0x"))) > 32):
            parser.error("header does not satisfy the checked Paris PoS header-field constraints")
        header_checks = ["block hash", "block number", "parent state root", "zero difficulty",
                         "zero nonce", "empty ommers hash", "extraData <= 32 bytes"]
    else:
        if not args.block_number < 15537394:
            parser.error("pre-merge context must precede block 15,537,394")
        header_checks = ["block hash", "block number", "parent state root", "pre-Merge block-height bound"]

    witness = Witness(block_hash, args.parent_state_root, rpc=rpc, max_calls=4 + len(args.slot))
    account, _ = witness.proof(address, sorted(set(args.slot)))
    if "0x" + account.code_hash.hex() != expected_code_hash:
        parser.error("parent-root proof code hash differs from expected code hash")
    witness_db: dict[bytes, bytes] = {}
    witness.ensure_code(address, witness_db)
    code = witness_db.get(account.code_hash, b"")
    if keccak(code) != account.code_hash:
        parser.error("code bytes do not match the proven code hash")

    witness_path = out_dir / "witness.json"
    witness_path.write_text(json.dumps(witness.export(), indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")
    payload = {
        "schema_version": "historical-eip1186-proof-probe-v1",
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "case_id": args.case_id,
        "chain_id": 1,
        "rpc_endpoint": args.rpc_url,
        "block_number": args.block_number,
        "block_hash": block_hash,
        "parent_state_root": args.parent_state_root.lower(),
        "address": args.address.lower(),
        "expected_code_hash": expected_code_hash,
        "verified_code_hash": "0x" + account.code_hash.hex(),
        "verified_storage_slots": sorted(set(args.slot)),
        "proof_verified": True,
        "proof_verifier": "sandwich_verification.replay.witness.Witness.proof; HexaryTrie against supplied parent state root",
        "header_context": args.header_context,
        "header_checks": header_checks,
        "code_bytes_verified": True,
        "witness_artifact": str(witness_path.relative_to(ROOT)).replace("\\", "/"),
        "witness_sha256": sha256(witness_path),
        "rpc_calls": rpc.calls,
        "secret_in_endpoint": False,
    }
    manifest_path = ROOT / "data/manifests" / f"{args.case_id}.historical-proof-probe.json"
    if manifest_path.exists():
        parser.error(f"refusing to overwrite {manifest_path}")
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"proof_verified": True, "code_hash": payload["verified_code_hash"],
                      "slots": payload["verified_storage_slots"], "rpc_calls": rpc.calls,
                      "manifest": str(manifest_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
