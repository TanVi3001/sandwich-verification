"""Check a stratified sample of published detector pairs against canonical blocks and receipts."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import screen_public_rpc_candidates as scanner  # noqa: E402
from import_rolling_shadows_candidates import decode_one_hop  # noqa: E402
from sandwich_verification.ingest.rpc import RpcError  # noqa: E402
from sandwich_verification.schemas import SeedCase  # noqa: E402


def batch(rpc, calls: list[tuple[str, list]], size: int = 20) -> list:
    output = []
    for start in range(0, len(calls), size):
        current = calls[start:start + size]
        try:
            output.extend(rpc.call_batch(current))
        except RpcError:
            output.extend(rpc.call(method, params) for method, params in current)
    return output


def swap_pairs(receipt: dict | None) -> set[str]:
    if not isinstance(receipt, dict):
        return set()
    return {
        str(log.get("address", "")).lower()
        for log in receipt.get("logs", [])
        if log.get("topics") and str(log["topics"][0]).lower() == scanner.SWAP_TOPIC
    }


def screen_sample(sample_path: Path, rpc_url: str) -> tuple[list[dict], dict[str, object]]:
    sample = [json.loads(line) for line in sample_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len({row["block_number"] for row in sample}) != len(sample):
        raise ValueError("The block-stratified sample contains duplicate block numbers")

    rpc = scanner.rpc_pool(rpc_url)
    chain_id = scanner.quantity(rpc.call("eth_chainId", []))
    if chain_id != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")
    calls_before = rpc.calls
    block_results = batch(
        rpc,
        [("eth_getBlockByNumber", [hex(int(row["block_number"])), True]) for row in sample],
        size=10,
    )

    outcomes: list[dict] = []
    receipt_calls: list[tuple[str, list]] = []
    receipt_owner: list[tuple[int, str]] = []
    prepared: list[dict | None] = [None] * len(sample)

    for index, (candidate, block) in enumerate(zip(sample, block_results, strict=True)):
        if not isinstance(block, dict) or scanner.quantity(block.get("number", "0x0")) != int(candidate["block_number"]):
            outcomes.append({"case_id": candidate["case_id"], "screen_status": "RPC_BLOCK_UNAVAILABLE"})
            continue
        block_hash = str(block.get("hash", "")).lower()
        txs = block.get("transactions", [])
        indexes: dict[str, int] = {}
        for tx_index, tx in enumerate(txs):
            tx_hash = str(tx.get("hash", "")).lower()
            if tx_hash:
                indexes[tx_hash] = tx_index
        source_hashes = [candidate["source_front_hash_candidate"].lower(), candidate["source_back_hash_candidate"].lower()]
        if any(tx_hash not in indexes for tx_hash in source_hashes):
            outcomes.append({
                "case_id": candidate["case_id"],
                "screen_status": "SOURCE_HASH_NOT_IN_CANONICAL_BLOCK",
                "block_hash": block_hash,
                "missing_hashes": [tx_hash for tx_hash in source_hashes if tx_hash not in indexes],
            })
            continue
        if indexes[source_hashes[0]] == indexes[source_hashes[1]]:
            outcomes.append({"case_id": candidate["case_id"], "screen_status": "DUPLICATE_SOURCE_ROLE_INDEX"})
            continue

        ordered = sorted(source_hashes, key=lambda tx_hash: indexes[tx_hash])
        front_index, back_index = indexes[ordered[0]], indexes[ordered[1]]
        between = []
        for tx_index in range(front_index + 1, back_index):
            tx = txs[tx_index]
            decoded = decode_one_hop(tx)
            if decoded is not None:
                between.append((tx_index, tx, decoded))
        prepared[index] = {
            "candidate": candidate,
            "block": block,
            "txs": txs,
            "front_hash": ordered[0],
            "back_hash": ordered[1],
            "front_index": front_index,
            "back_index": back_index,
            "between_onehop": between,
        }
        for tx_hash, role in ((ordered[0], "front"), (ordered[1], "back")):
            receipt_calls.append(("eth_getTransactionReceipt", [tx_hash]))
            receipt_owner.append((index, role))
        for tx_index, tx, _decoded in between:
            receipt_calls.append(("eth_getTransactionReceipt", [str(tx["hash"]).lower()]))
            receipt_owner.append((index, f"victim:{tx_index}"))

    receipts = batch(rpc, receipt_calls, size=20) if receipt_calls else []
    receipts_by_case: dict[int, dict[str, dict]] = {}
    for (owner_index, role), receipt in zip(receipt_owner, receipts, strict=True):
        receipts_by_case.setdefault(owner_index, {})[role] = receipt if isinstance(receipt, dict) else {}

    for index, prepared_row in enumerate(prepared):
        if prepared_row is None:
            continue
        candidate = prepared_row["candidate"]
        role_receipts = receipts_by_case.get(index, {})
        front_receipt = role_receipts.get("front", {})
        back_receipt = role_receipts.get("back", {})
        shared_pairs = swap_pairs(front_receipt) & swap_pairs(back_receipt)
        if not shared_pairs:
            outcomes.append({
                "case_id": candidate["case_id"], "screen_status": "NO_SHARED_PAIR_SWAP_IN_ROLE_RECEIPTS",
                "block_hash": str(prepared_row["block"].get("hash", "")).lower(),
                "front_index": prepared_row["front_index"], "back_index": prepared_row["back_index"],
                "front_pair_count": len(swap_pairs(front_receipt)), "back_pair_count": len(swap_pairs(back_receipt)),
            })
            continue

        victim_matches = []
        victim_candidates = []
        for tx_index, tx, decoded in prepared_row["between_onehop"]:
            receipt = role_receipts.get(f"victim:{tx_index}", {})
            if scanner.quantity(receipt.get("status", "0x0")) != 1:
                continue
            shared = sorted(shared_pairs & swap_pairs(receipt))
            victim_candidates.append({
                "tx_index": tx_index, "tx_hash": str(tx["hash"]).lower(), "pair_matches": shared,
                "path": decoded["path"], "decoded": decoded,
            })
            if shared:
                victim_matches.append(victim_candidates[-1])

        if len(victim_matches) != 1:
            outcomes.append({
                "case_id": candidate["case_id"],
                "screen_status": "NO_UNIQUE_ONEHOP_VICTIM_ON_SHARED_PAIR" if not victim_matches else "MULTIPLE_ONEHOP_VICTIMS_ON_SHARED_PAIR",
                "block_hash": str(prepared_row["block"].get("hash", "")).lower(),
                "front_hash": prepared_row["front_hash"], "back_hash": prepared_row["back_hash"],
                "front_index": prepared_row["front_index"], "back_index": prepared_row["back_index"],
                "shared_pairs": sorted(shared_pairs), "onehop_victim_candidates": victim_candidates,
                "matched_victim_count": len(victim_matches),
            })
            continue

        victim = victim_matches[0]
        pair = victim["pair_matches"][0]
        decoded = victim["decoded"]
        block = prepared_row["block"]
        front_tx = prepared_row["txs"][prepared_row["front_index"]]
        back_tx = prepared_row["txs"][prepared_row["back_index"]]
        source_front_sender = str(candidate.get("source_front_sender") or "").lower()
        source_back_sender = str(candidate.get("source_back_sender") or "").lower()
        source_front_to = str(candidate.get("source_front_to") or "").lower()
        source_back_to = str(candidate.get("source_back_to") or "").lower()
        canonical_front_sender = str(front_tx.get("from") or "").lower()
        canonical_back_sender = str(back_tx.get("from") or "").lower()
        canonical_front_to = str(front_tx.get("to") or "").lower()
        canonical_back_to = str(back_tx.get("to") or "").lower()
        case_id = candidate["case_id"]
        seed_case = SeedCase.model_validate(dict(
            case_id=case_id,
            kind="ETHEREUM_SEED",
            chain_id=1,
            candidate_source="The Gold Digger in the Dark Forest: Industrial-Scale MEV Analysis in Ethereum; source detector hypothesis",
            source_commit="7488885cdfddf0feaec2f8b8501903a7da22e9a2",
            sampling_group="pre_london_exploratory",
            intervention_spec_version="remove-suspects-v1",
            victim_tx=victim["tx_hash"],
            suspected_attacker_txs=[prepared_row["front_hash"], prepared_row["back_hash"]],
            block_hash=str(block["hash"]).lower(),
            block_number=int(candidate["block_number"]),
            parent_hash=str(block["parentHash"]).lower(),
            hardfork="pre-Merge PoW",
            scope_verified=False,
            note="Source detector pair is a nomination only. Victim was independently derived as the unique successful Router02 exact-input one-hop transaction between the two source hashes with a matching pair Swap log.",
        ))
        metadata = {
            "pair": pair,
            "path": [str(address).lower() for address in decoded["path"]],
            "victim_method": decoded["method"],
            "victim_selector": decoded["selector"],
            "recipient": str(decoded["recipient"]).lower(),
            "amount_in_raw": str(decoded["amount_in_raw"]),
            "primary_stratum": "external_detector_pair_screen",
            "source_role_hashes": [prepared_row["front_hash"], prepared_row["back_hash"]],
            "source_role_signers": [canonical_front_sender, canonical_back_sender],
            "source_group_id": candidate["source_group_id"],
            "source_category": candidate["source_category"],
            "source_order_matches_canonical_order": candidate["source_front_hash_candidate"].lower() == prepared_row["front_hash"],
            "source_metadata_senders_match_canonical_rpc": (
                source_front_sender == canonical_front_sender and source_back_sender == canonical_back_sender
            ),
            "source_metadata_recipients_match_canonical_rpc": (
                source_front_to == canonical_front_to and source_back_to == canonical_back_to
            ),
            "front_index": prepared_row["front_index"],
            "victim_index": victim["tx_index"],
            "back_index": prepared_row["back_index"],
        }
        outcomes.append({
            "case_id": case_id,
            "screen_status": "TRIAD_CANDIDATE_DERIVED",
            "candidate": {"case": seed_case.model_dump(), "metadata": metadata},
            "evidence": {
                "block_hash": str(block["hash"]).lower(),
                "parent_hash": str(block["parentHash"]).lower(),
                "source_front_and_back_receipts_successful": all(
                    scanner.quantity(receipt.get("status", "0x0")) == 1 for receipt in (front_receipt, back_receipt)
                ),
                "victim_receipt_status": scanner.quantity(role_receipts[f"victim:{victim['tx_index']}"]["status"]),
                "common_pair_swap_logs": sorted(shared_pairs),
                "source_metadata_senders_match_canonical_rpc": metadata["source_metadata_senders_match_canonical_rpc"],
                "source_metadata_recipients_match_canonical_rpc": metadata["source_metadata_recipients_match_canonical_rpc"],
                "victim_path_tokens_in_reviewed_registry": set(metadata["path"]).issubset(scanner.TOKEN_REGISTRY),
            },
        })

    status_counts = Counter(row["screen_status"] for row in outcomes)
    summary = {
        "schema_version": "industrial-scale-mev-rpc-pair-screen-v1",
        "source_repository": "https://github.com/OntheEvolutionOfMEVData/Industrial-Scale-MEV-Detection-and-Analysis-in-Ethereum",
        "source_commit": "7488885cdfddf0feaec2f8b8501903a7da22e9a2",
        "source_pair_sample_sha256": __import__("hashlib").sha256(sample_path.read_bytes()).hexdigest(),
        "sample_rows": len(sample),
        "unique_blocks": len({row["block_number"] for row in sample}),
        "seed": 20261102,
        "scope_gate_run": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "screen_status_counts": dict(status_counts),
        "triad_candidates": sum(row["screen_status"] == "TRIAD_CANDIDATE_DERIVED" for row in outcomes),
        "rpc_endpoint_host": rpc.source,
        "rpc_calls": rpc.calls - calls_before,
        "rpc_bytes_received": rpc.bytes_received,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "interpretation": "Detector nominations were screened against canonical full-block transactions and receipts. A derived triad remains a candidate until local leakage audit and parent-state scope proof; original replay must match before any removal counterfactual.",
    }
    return outcomes, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    args = parser.parse_args()
    sample_path = args.sample.resolve()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    outcomes, summary = screen_sample(sample_path, args.rpc_url)
    outcomes_path = out_dir / "rpc-pair-screen-results.jsonl"
    summary_path = out_dir / "rpc-pair-screen-summary.json"
    with outcomes_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in outcomes:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    summary["outcomes_path"] = outcomes_path.as_posix()
    summary["summary_path"] = summary_path.as_posix()
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
