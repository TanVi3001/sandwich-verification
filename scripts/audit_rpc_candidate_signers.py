"""Attach canonical RPC senders to scanner candidate role transactions."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import screen_public_rpc_candidates as scanner  # noqa: E402
from prepare_rpc_holdout_frame import pilot_entities, raw_index  # noqa: E402
from sandwich_verification.ingest.manifest import write_json  # noqa: E402
from sandwich_verification.ingest.rpc import RpcError  # noqa: E402

PILOT_CASES = ROOT / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"
PILOT_POOL = ROOT / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
PILOT_RAW = ROOT / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def quantity(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def read_strata(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {row["case_id"]: row for row in csv.DictReader(stream)}


def batch(rpc, calls: list[tuple[str, list]], size: int) -> list:
    values = []
    for offset in range(0, len(calls), size):
        current = calls[offset:offset + size]
        try:
            results = rpc.call_batch(current)
        except RpcError:
            results = [rpc.call(method, params) for method, params in current]
        values.extend(results)
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--strata", type=Path, required=True)
    parser.add_argument("--output-frame", type=Path, required=True)
    parser.add_argument("--output-summary", type=Path, required=True)
    parser.add_argument("--rpc-url", default=None)
    parser.add_argument("--rpc-batch-size", type=int, default=20)
    args = parser.parse_args()
    for attr in ("pool", "strata"):
        path = getattr(args, attr)
        setattr(args, attr, path if path.is_absolute() else ROOT / path)
    for attr in ("output_frame", "output_summary"):
        path = getattr(args, attr)
        setattr(args, attr, path if path.is_absolute() else ROOT / path)
    if not 1 <= args.rpc_batch_size <= 50:
        parser.error("--rpc-batch-size must be between 1 and 50")

    cases = read_jsonl(args.pool)
    strata = read_strata(args.strata)
    missing = sorted({case["case_id"] for case in cases} - set(strata))
    if missing:
        raise SystemExit(f"strata file omits {len(missing)} candidate IDs")
    role_hashes = sorted({
        str(tx_hash).lower()
        for case in cases
        for tx_hash in [case["victim_tx"], *case.get("suspected_attacker_txs", [])]
    })

    rpc = scanner.rpc_pool(args.rpc_url or "https://eth-mainnet.public.blastapi.io")
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")
    rpc_calls_start = rpc.calls
    tx_calls = [("eth_getTransactionByHash", [tx_hash]) for tx_hash in role_hashes]
    tx_results = batch(rpc, tx_calls, args.rpc_batch_size)
    tx_by_hash = {tx_hash: result for tx_hash, result in zip(role_hashes, tx_results, strict=True)}

    pilot_files = (PILOT_CASES, PILOT_POOL, PILOT_RAW)
    missing_pilot = [str(path.relative_to(ROOT)) for path in pilot_files if not path.is_file()]
    if missing_pilot:
        raise SystemExit("pilot exclusion inputs missing: " + ", ".join(missing_pilot))
    pilot, unmapped_pilot = pilot_entities(read_jsonl(PILOT_CASES), read_jsonl(PILOT_POOL), raw_index(PILOT_RAW))

    rows = []
    status_counts = Counter()
    pilot_overlap_counts = Counter()
    for case in cases:
        case_id = case["case_id"]
        meta = strata[case_id]
        front_hash, back_hash = [str(value).lower() for value in case.get("suspected_attacker_txs", [])]
        victim_hash = str(case["victim_tx"]).lower()
        expected = [
            (front_hash, int(meta["front_index"])),
            (victim_hash, int(meta["victim_index"])),
            (back_hash, int(meta["back_index"])),
        ]
        signers = []
        mismatches = []
        for tx_hash, expected_index in expected:
            tx = tx_by_hash.get(tx_hash)
            if not isinstance(tx, dict):
                mismatches.append(f"MISSING_TX:{tx_hash}")
                continue
            try:
                checks = {
                    "hash": tx.get("hash", "").lower() == tx_hash,
                    "block": quantity(tx.get("blockNumber")) == int(case["block_number"]),
                    "block_hash": tx.get("blockHash", "").lower() == str(case["block_hash"]).lower(),
                    "index": quantity(tx.get("transactionIndex")) == expected_index,
                    "sender": isinstance(tx.get("from"), str) and tx["from"].lower().startswith("0x"),
                }
            except (TypeError, ValueError, OverflowError):
                checks = {"hash": False, "block": False, "block_hash": False, "index": False, "sender": False}
            mismatches.extend(f"{name.upper()}:{tx_hash}" for name, matched in checks.items() if not matched)
            if isinstance(tx.get("from"), str) and tx["from"].lower().startswith("0x"):
                signers.append(tx["from"].lower())
        signers = sorted(set(signers))
        status = "CANONICAL_ROLE_IDENTITIES_MATCHED" if not mismatches and len(signers) >= 2 else "CANONICAL_ROLE_IDENTITY_MISMATCH"

        pilot_overlap = []
        if int(case["block_number"]) in pilot["blocks"]:
            pilot_overlap.append("pilot_block")
        pair = str(meta["pair"]).lower()
        if pair in pilot["pools"]:
            pilot_overlap.append("pilot_pool")
        if set(signers) & pilot["actors"]:
            pilot_overlap.append("pilot_signer")
        if {front_hash, victim_hash, back_hash} & pilot["hashes"]:
            pilot_overlap.append("pilot_transaction")
        pilot_overlap_counts.update(pilot_overlap)
        status_counts[status] += 1

        rows.append({
            "case_id": case_id,
            "block_number": int(case["block_number"]),
            "block_hash": str(case["block_hash"]).lower(),
            "pair": pair,
            "signers": signers,
            "role_hashes": [front_hash, victim_hash, back_hash],
            "victim_transaction_hash": victim_hash,
            "primary_stratum": meta.get("primary_stratum"),
            "stratum_subtype": meta.get("stratum_subtype"),
            "front_index": int(meta["front_index"]),
            "victim_index": int(meta["victim_index"]),
            "back_index": int(meta["back_index"]),
            "canonical_identity_status": status,
            "canonical_identity_mismatches": mismatches,
            "pilot_overlap": pilot_overlap,
            "case": case,
            "metadata": meta,
        })

    args.output_frame.parent.mkdir(parents=True, exist_ok=True)
    args.output_summary.parent.mkdir(parents=True, exist_ok=True)
    with args.output_frame.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "schema_version": "rpc-candidate-signer-audit-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "candidate_pool_path": args.pool.relative_to(ROOT).as_posix(),
        "candidate_pool_sha256": digest(args.pool),
        "strata_path": args.strata.relative_to(ROOT).as_posix(),
        "strata_sha256": digest(args.strata),
        "identity_frame_path": args.output_frame.relative_to(ROOT).as_posix(),
        "identity_frame_sha256": digest(args.output_frame),
        "candidate_count": len(cases),
        "unique_role_transaction_hashes": len(role_hashes),
        "canonical_identity_status_counts": dict(status_counts),
        "pilot_entities": {"blocks": len(pilot["blocks"]), "pools": len(pilot["pools"]),
                           "signers": len(pilot["actors"]), "role_hashes": len(pilot["hashes"]),
                           "unmapped_pilot_case_ids": unmapped_pilot},
        "pilot_overlap_nonexclusive": dict(pilot_overlap_counts),
        "rpc_source": rpc.source,
        "rpc_calls": rpc.calls - rpc_calls_start,
        "warning": "This attaches canonical senders to structurally generated candidate rows. It does not label attacks or complete component selection, scope verification, or replay.",
    }
    write_json(args.output_summary, summary)
    print(json.dumps({"identity_frame": args.output_frame.relative_to(ROOT).as_posix(),
                      "summary": args.output_summary.relative_to(ROOT).as_posix(),
                      "candidate_count": len(cases), "role_tx_hashes": len(role_hashes),
                      "canonical_identity_status_counts": dict(status_counts),
                      "pilot_overlap_nonexclusive": dict(pilot_overlap_counts), "rpc_calls": summary["rpc_calls"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
