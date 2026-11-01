"""Receipt and canonical-pair audit for GasTrace positive-block positional leads.

This is still a candidate screen. A matching same-pair triple does not establish
transaction roles, scope, independence, replay fidelity, profit, or harm.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ZERO_ADDRESS = "0x" + "0" * 40
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))

import screen_public_rpc_candidates as scanner  # noqa: E402


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def quantity(value: str | int) -> int:
    return value if isinstance(value, int) else int(value, 16)


def pair_calldata(token_a: str, token_b: str) -> str:
    first, second = sorted((token_a.lower(), token_b.lower()))
    return "0xe6a43905" + first[2:].rjust(64, "0") + second[2:].rjust(64, "0")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screen_manifest", type=Path)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--pool-exclusions", type=Path,
                        default=Path("data/manifests/rpc-pilot-primary-external-seed101-pool-exclusions-20261101-v8.json"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    screen_path = args.screen_manifest.resolve()
    exclusions_path = args.pool_exclusions.resolve()
    screen = json.loads(screen_path.read_text(encoding="utf-8"))
    exclusions = json.loads(exclusions_path.read_text(encoding="utf-8"))
    excluded_pools = {item.lower() for item in exclusions.get("pool_addresses", [])}
    rpc = scanner.rpc_pool(args.rpc_url)
    if quantity(rpc.call("eth_chainId", [])) != 1:
        raise SystemExit("RPC endpoint is not Ethereum mainnet")

    triples = []
    for lead in screen.get("position_only_leads", []):
        before_rows = lead.get("source_positive_before", [])
        after_rows = lead.get("source_positive_after", [])
        if not before_rows or not after_rows:
            continue
        # Keep all source-positive senders on both sides; the output is explicit
        # about the Cartesian combinations and does not choose a preferred pair.
        for before in before_rows:
            for after in after_rows:
                triples.append({
                    "block_number": lead["block_number"],
                    "block_hash": lead["block_hash"],
                    "before": before,
                    "victim": lead["victim_candidate"],
                    "after": after,
                })

    role_hashes = sorted({row[role]["tx_hash"].lower()
                          for row in triples for role in ("before", "victim", "after")})
    observations: dict[str, dict] = {tx_hash: {} for tx_hash in role_hashes}
    calls = []
    order = []
    for tx_hash in role_hashes:
        calls.extend([
            ("eth_getTransactionByHash", [tx_hash]),
            ("eth_getTransactionReceipt", [tx_hash]),
        ])
        order.extend(((tx_hash, "transaction"), (tx_hash, "receipt")))
    for offset in range(0, len(calls), 40):
        batch = calls[offset:offset + 40]
        try:
            results = rpc.call_batch(batch)
        except Exception:
            results = [rpc.call(method, params) for method, params in batch]
        for (tx_hash, kind), result in zip(order[offset:offset + 40], results, strict=True):
            observations[tx_hash][kind] = result

    swap_topic = scanner.SWAP_TOPIC.lower()
    for tx_hash, observed in observations.items():
        tx = observed["transaction"]
        receipt = observed["receipt"]
        swaps = []
        if isinstance(receipt, dict):
            swaps = sorted({log["address"].lower() for log in receipt.get("logs", [])
                            if log.get("topics") and log["topics"][0].lower() == swap_topic})
        observed["swap_pairs"] = swaps
        observed["status"] = quantity(receipt.get("status", "0x0")) if isinstance(receipt, dict) else None
        observed["block_number"] = quantity(tx["blockNumber"]) if isinstance(tx, dict) and tx.get("blockNumber") else None
        observed["transaction_index"] = quantity(tx["transactionIndex"]) if isinstance(tx, dict) and tx.get("transactionIndex") else None
        observed["block_hash"] = tx.get("blockHash") if isinstance(tx, dict) else None
        observed["hash_match"] = isinstance(tx, dict) and tx.get("hash", "").lower() == tx_hash
        observed["receipt_identity_match"] = bool(
            isinstance(tx, dict) and isinstance(receipt, dict)
            and receipt.get("transactionHash", "").lower() == tx_hash
            and receipt.get("blockHash", "").lower() == tx.get("blockHash", "").lower()
            and quantity(receipt.get("blockNumber", "0x0")) == observed["block_number"]
            and quantity(receipt.get("transactionIndex", "0x0")) == observed["transaction_index"]
        )
        decoded = scanner.decode_router_swap(tx) if isinstance(tx, dict) else None
        observed["router02_one_hop_scope_tokens_decoded"] = decoded is not None
        observed["decoded_route"] = decoded["path"] if decoded else None

    pair_requests = []
    pair_keys = []
    for row in triples:
        victim_hash = row["victim"]["tx_hash"].lower()
        route = observations[victim_hash]["decoded_route"]
        if not route:
            continue
        key = (row["block_number"] - 1, *sorted(route))
        if key not in pair_keys:
            pair_keys.append(key)
            pair_requests.append(("eth_call", [{"to": scanner.FACTORY,
                                                 "data": pair_calldata(route[0], route[1])},
                                                hex(key[0])]))
    pair_results = []
    for offset in range(0, len(pair_requests), 40):
        batch = pair_requests[offset:offset + 40]
        try:
            pair_results.extend(rpc.call_batch(batch))
        except Exception:
            pair_results.extend(rpc.call(method, params) for method, params in batch)
    pair_by_key = {key: scanner.word_address(value).lower()
                   for key, value in zip(pair_keys, pair_results, strict=True)}

    audited = []
    for row in triples:
        role_observations = {role: observations[row[role]["tx_hash"].lower()]
                             for role in ("before", "victim", "after")}
        route = role_observations["victim"]["decoded_route"]
        pair = None
        if route:
            pair = pair_by_key[(row["block_number"] - 1, *sorted(route))]
        identity_ok = all(item["hash_match"] and item["receipt_identity_match"]
                          and item["block_number"] == row["block_number"]
                          and item["block_hash"].lower() == row["block_hash"].lower()
                          for item in role_observations.values())
        indexes = [role_observations[role]["transaction_index"]
                   for role in ("before", "victim", "after")]
        order_ok = (all(index is not None for index in indexes)
                    and indexes[0] < indexes[1] < indexes[2])
        successes = all(item["status"] == 1 for item in role_observations.values())
        same_pair_swaps = bool(pair and pair != ZERO_ADDRESS and all(
            pair in item["swap_pairs"] for item in role_observations.values()))
        victim_is_exact_one_hop = bool(route and len(route) == 2)
        audited.append({
            "block_number": row["block_number"],
            "block_hash": row["block_hash"],
            "before_tx_hash": row["before"]["tx_hash"].lower(),
            "victim_tx_hash": row["victim"]["tx_hash"].lower(),
            "after_tx_hash": row["after"]["tx_hash"].lower(),
            "source_positive_before": row["before"].get("sender"),
            "victim_sender": role_observations["victim"]["transaction"].get("from") if role_observations["victim"]["transaction"] else None,
            "source_positive_after": row["after"].get("sender"),
            "victim_route": route,
            "canonical_v2_pair_at_parent": pair,
            "pool_in_frozen_exclusion_list": pair in excluded_pools if pair else None,
            "receipt_statuses": {role: value["status"] for role, value in role_observations.items()},
            "receipt_identity_and_block_match": identity_ok,
            "receipt_order_matches_before_victim_after": order_ok,
            "all_transactions_succeeded": successes,
            "all_three_have_swap_log_from_same_parent_factory_pair": same_pair_swaps,
            "position_and_receipt_pair_prefilter_pass": bool(
                identity_ok and order_ok and successes and victim_is_exact_one_hop and same_pair_swaps
            ),
            "scope_gate_status": "NOT_RUN",
            "original_replay_status": "NOT_RUN",
            "counterfactual_status": "NOT_RUN",
            "human_label_status": "NOT_AVAILABLE",
        })

    summary = {
        "schema_version": "gastrace-position-lead-receipt-audit-v1",
        "screen_manifest_path": screen_path.relative_to(REPO).as_posix(),
        "screen_manifest_sha256": digest(screen_path),
        "pool_exclusions_path": exclusions_path.relative_to(REPO).as_posix(),
        "pool_exclusions_sha256": digest(exclusions_path),
        "audit_script_sha256": digest(Path(__file__).resolve()),
        "rpc_source": rpc.source,
        "chain_id": 1,
        "unique_role_transaction_count": len(role_hashes),
        "position_combinations_audited": len(audited),
        "all_role_receipts_success_count": sum(x["all_transactions_succeeded"] for x in audited),
        "victim_one_hop_registered_token_decode_count": sum(bool(x["victim_route"]) for x in audited),
        "same_pair_swap_prefilter_count": sum(x["all_three_have_swap_log_from_same_parent_factory_pair"] for x in audited),
        "receipt_and_route_pair_prefilter_pass_count": sum(x["position_and_receipt_pair_prefilter_pass"] for x in audited),
        "pool_exclusion_hit_count": sum(x["pool_in_frozen_exclusion_list"] is True for x in audited),
        "transactions": observations,
        "position_combinations": audited,
        "next_gate": "Only non-excluded same-pair candidates may proceed to connected-component leakage and full parent-state scope proof; original replay remains gated on passing scope.",
        "rpc_calls": rpc.calls,
        "warning": "This audit checks transaction identity, status, a one-hop registered-token victim route, the parent's canonical factory pair, and Swap logs. It does not verify token runtime/proof, independent component, victim economics, roles/ownership/intent, or the project's full EVM replay.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"transactions": len(role_hashes),
                      "position_combinations": len(audited),
                      "prefilter_passes": summary["receipt_and_route_pair_prefilter_pass_count"],
                      "pool_exclusion_hits": summary["pool_exclusion_hit_count"],
                      "manifest": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
