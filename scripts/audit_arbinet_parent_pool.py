"""Pin candidate pair/token observations to their historical parent blocks.

This read-only probe checks RPC-reported parent-state calls and code. It does
not treat those calls as cryptographic state proofs or pass the scope gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from eth_hash.auto import keccak

from audit_arbinet_tensor_dataset import _digest


DEFAULT_RPC = "https://mainnet.gateway.tenderly.co"
FACTORY = "0x5c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
GET_PAIR = "0xe6a43905"
PAIR_FACTORY = "0xc45a0155"
PAIR_TOKEN0 = "0x0dfe1681"
PAIR_TOKEN1 = "0xd21220a7"


def rpc(url: str, method: str, params: list):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "method": method, "params": params}).encode()
    request = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "research-audit/1.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        envelope = json.load(response)
    return envelope.get("result"), envelope.get("error")


def address_word(address: str) -> str:
    return address.lower().removeprefix("0x").rjust(64, "0")


def decode_address(value: str) -> str:
    if not isinstance(value, str) or len(value) != 66:
        raise ValueError("Expected ABI-encoded address")
    return "0x" + value[-40:].lower()


def code_observation(url: str, address: str, block_number: int):
    code, error = rpc(url, "eth_getCode", [address, hex(block_number)])
    if error or not isinstance(code, str):
        return {"address": address, "error": error or "CODE_UNAVAILABLE"}
    raw = bytes.fromhex(code.removeprefix("0x"))
    return {"address": address, "byte_length": len(raw),
            "keccak256": "0x" + keccak(raw).hex(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("enrichment_manifest", type=Path)
    parser.add_argument("--token-source-manifest", type=Path, required=True)
    parser.add_argument("--token-registry", type=Path,
                        default=Path("data/manifests/token-scope-registry-2026-11-01.4.json"))
    parser.add_argument("--rpc-url", default=DEFAULT_RPC)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    enrichment = json.loads(args.enrichment_manifest.read_text(encoding="utf-8"))
    token_source = json.loads(args.token_source_manifest.read_text(encoding="utf-8"))
    registry = json.loads(args.token_registry.read_text(encoding="utf-8"))
    candidates = [row for row in enrichment["leads"] if row.get("same_pair_swap_pattern")]
    if not candidates:
        raise ValueError("No same-pair Swap leads in the enrichment manifest")

    pools = {pool for row in candidates for pool in row["same_pair_swap_addresses"]}
    route_sets = {frozenset(row["victim"].get("path", [])) for row in candidates}
    if len(pools) != 1 or len(route_sets) != 1:
        raise ValueError("Expected one pool and one token pair for this bounded audit")
    pair = next(iter(pools))
    route = sorted(next(iter(route_sets)))
    if len(route) != 2 or WETH not in route:
        raise ValueError("This audit expects the observed one-hop STATE/WETH route")
    token = next(address for address in route if address != WETH)

    token_addr = token_source["address"].lower()
    token_code_hash = token_source["runtime_code_hash"].lower()
    token_source_path = next(row["path"] for row in token_source["source_files"]
                             if row["original_name"].endswith("NewWorldOrder.sol"))
    source_text = (Path(token_source_path)).read_text(encoding="utf-8")
    pause_checks = {
        "owner_only_pause_function": "function pause() public onlyOwner" in source_text,
        "owner_only_unpause_function": "function unpause() public onlyOwner" in source_text,
        "ordinary_transfer_hook_gated_when_paused": "_beforeTokenTransfer" in source_text
            and "whenNotPaused" in source_text,
    }
    if token_addr != token or not all(pause_checks.values()):
        raise ValueError("Token/source evidence differs from the reviewed STATE contract")

    weth_row = next(row for row in registry["tokens"] if row["address"].lower() == WETH)
    expected_weth_hash = weth_row["expected_runtime_code_hash"].lower()
    chain_id, chain_error = rpc(args.rpc_url, "eth_chainId", [])
    if chain_error or chain_id != "0x1":
        raise ValueError("Configured RPC did not confirm Ethereum mainnet")

    parent_rows = []
    for block_number in sorted({row["block_number"] for row in candidates}):
        block_candidates = [row for row in candidates if row["block_number"] == block_number]
        expected_child_hashes = {row["block_hash"].lower() for row in block_candidates}
        child, error = rpc(args.rpc_url, "eth_getBlockByNumber", [hex(block_number), False])
        if error or not child or child["hash"].lower() not in expected_child_hashes:
            raise ValueError(f"Source/RPC block hash mismatch at {block_number}")
        parent_number = block_number - 1
        parent, error = rpc(args.rpc_url, "eth_getBlockByNumber", [hex(parent_number), False])
        if error or not parent or parent["hash"].lower() != child["parentHash"].lower():
            raise ValueError(f"Parent linkage mismatch at {block_number}")

        parent_tag = hex(parent_number)
        factory_input = GET_PAIR + address_word(min(route).lower()) + address_word(max(route).lower())
        get_pair, get_pair_error = rpc(args.rpc_url, "eth_call",
                                       [{"to": FACTORY, "data": factory_input}, parent_tag])
        pair_factory, pair_factory_error = rpc(args.rpc_url, "eth_call",
                                               [{"to": pair, "data": PAIR_FACTORY}, parent_tag])
        pair_token0, pair_token0_error = rpc(args.rpc_url, "eth_call",
                                             [{"to": pair, "data": PAIR_TOKEN0}, parent_tag])
        pair_token1, pair_token1_error = rpc(args.rpc_url, "eth_call",
                                             [{"to": pair, "data": PAIR_TOKEN1}, parent_tag])
        calls = [get_pair_error, pair_factory_error, pair_token0_error, pair_token1_error]
        if any(calls):
            raise RuntimeError(f"Historical parent eth_call failed at {parent_number}: {calls}")

        code = [code_observation(args.rpc_url, address, parent_number)
                for address in (pair, token, WETH)]
        try:
            proof, proof_error = rpc(args.rpc_url, "eth_getProof", [pair, [], parent_tag])
            proof_observation = ({"available": True,
                                  "account_proof_nodes": len(proof.get("accountProof", [])),
                                  "state_root_anchor": parent["stateRoot"],
                                  "code_hash": proof.get("codeHash")}
                                 if proof and not proof_error else
                                 {"available": False, "error": proof_error})
        except Exception as exc:
            proof_observation = {"available": False,
                                 "error": f"{type(exc).__name__}: {exc}"}

        parent_rows.append({
            "block_number": block_number,
            "block_hash": child["hash"],
            "parent_number": parent_number,
            "parent_hash": parent["hash"],
            "parent_state_root": parent["stateRoot"],
            "factory_get_pair": decode_address(get_pair),
            "pair_factory": decode_address(pair_factory),
            "pair_token0": decode_address(pair_token0),
            "pair_token1": decode_address(pair_token1),
            "factory_and_pair_match": decode_address(get_pair) == pair
                and decode_address(pair_factory) == FACTORY
                and {decode_address(pair_token0), decode_address(pair_token1)} == set(route),
            "parent_runtime_code": code,
            "state_proof": proof_observation,
        })

    weth_hashes = {row["address"]: row["keccak256"] for row in parent_rows[0]["parent_runtime_code"]}
    source_runtime_match = next(row["keccak256"] for row in parent_rows[0]["parent_runtime_code"]
                                if row["address"] == token) == token_code_hash
    weth_runtime_match = weth_hashes[WETH] == expected_weth_hash
    all_factory_matches = all(row["factory_and_pair_match"] for row in parent_rows)
    all_parent_code_matches = all(
        next(code["keccak256"] for code in row["parent_runtime_code"] if code["address"] == token) == token_code_hash
        and next(code["keccak256"] for code in row["parent_runtime_code"] if code["address"] == WETH) == expected_weth_hash
        for row in parent_rows
    )

    result = {
        "schema_version": "arbinet-parent-pool-probe-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "chain_id": 1,
        "rpc_endpoint": args.rpc_url,
        "enrichment_manifest": str(args.enrichment_manifest).replace("\\", "/"),
        "enrichment_manifest_sha256": _digest(args.enrichment_manifest),
        "token_source_manifest": str(args.token_source_manifest).replace("\\", "/"),
        "token_source_manifest_sha256": _digest(args.token_source_manifest),
        "token_registry": str(args.token_registry).replace("\\", "/"),
        "token_registry_sha256": _digest(args.token_registry),
        "component": {"candidate_occurrences": len(candidates),
                      "unique_victim_hashes": len({row["victim"]["tx_hash"] for row in candidates}),
                      "unique_blocks": sorted({row["block_number"] for row in candidates}),
                      "pair": pair, "route": route, "token_address": token},
        "pool_parent_observations": parent_rows,
        "factory_at_parent_rpc_calls_match": all_factory_matches,
        "token_source_runtime_hash_matches_parent_rpc_code": source_runtime_match,
        "weth_registry_hash_matches_parent_rpc_code": weth_runtime_match,
        "all_parent_token_code_hashes_match_rpc_observations": all_parent_code_matches,
        "token_source_transfer_review": {
            "token_name": "New World Order (STATE)",
            "sourcify_match": token_source["sourcify_match"],
            "sourcify_runtime_match": token_source["sourcify_runtime_match"],
            "runtime_code_hash": token_code_hash,
            "source_path": token_source_path.replace("\\", "/"),
            "source_path_sha256": next(row["sha256"] for row in token_source["source_files"]
                                        if row["path"] == token_source_path),
            "source_checks": pause_checks,
            "scope_decision": "EXCLUDED_ADMIN_PAUSE_CAN_BLOCK_ORDINARY_TRANSFERS",
        },
        "scope_gate_passed": False,
        "scope_gate_status": "NOT_PASSED_PARENT_EIP1186_PROOF_UNAVAILABLE_AND_TOKEN_HAS_ADMIN_PAUSE",
        "parent_state_proof_verified": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "human_label_status": "PENDING_TWO_INDEPENDENT_REVIEWERS",
        "limitations": [
            "eth_call and eth_getCode responses are RPC observations, not cryptographic proofs against the recorded parent state root.",
            "The proof endpoint reported a historical proof-window limitation; no parent account proof is claimed.",
            "Source/runtime verification at latest and matching historical eth_getCode observations do not replace EIP-1186 parent proofs.",
            "Same-pool ordering does not establish common ownership, intent, or sandwich ground truth.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidate_occurrences": len(candidates),
                      "unique_blocks": len(parent_rows),
                      "factory_parent_calls_match": all_factory_matches,
                      "parent_token_code_match": source_runtime_match,
                      "weth_code_match": weth_runtime_match,
                      "parent_proof_verified": False,
                      "scope_gate_passed": False,
                      "manifest": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
