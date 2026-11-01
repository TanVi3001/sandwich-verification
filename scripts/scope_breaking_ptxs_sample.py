"""Run the existing parent-state scope gate on registered-token sample rows.

The input is an exploratory deterministic sample from a ZeroMEV-derived
candidate source; results are feasibility evidence, never confirmatory labels.
"""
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

from sandwich_verification.ingest.manifest import digest
from sandwich_verification.ingest.rpc import RpcError
from sandwich_verification.replay.ethereum import fork_name
from sandwich_verification.schemas import SeedCase
from import_rolling_shadows_candidates import decode_one_hop
from screen_public_rpc_candidates import HOLDOUT_SCOPE_EXCLUDED_TOKENS, rpc_pool, run_scope_gate

SOURCE_COMMIT = "c04c4b6c063b9f275cdf60d8a9449ed0218601ec"
CANONICAL_FACTORY = "0x5c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f"
DEFAULT_AUDIT = ROOT / "data/manifests/breaking-ptxs-pow-audit-20261101.json"


def word_address(value: str) -> str:
    return "0x" + value[-40:].lower()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=DEFAULT_AUDIT)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    audit_path = args.audit if args.audit.is_absolute() else ROOT / args.audit
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    sample = audit["deterministic_onchain_sample"].get("scope_gate_sample_candidates", [])[:args.limit]
    if not sample:
        raise SystemExit("Audit has no source-sample candidates with both tokens in the reviewed registry")

    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw_dir = ROOT / "data/raw" / f"breaking-ptxs-scope-{run_tag}"
    raw_dir.mkdir(parents=True, exist_ok=False)
    rpc = rpc_pool(args.rpc_url)
    if int(rpc.call("eth_chainId", []), 16) != 1:
        raise SystemExit("Configured RPC is not Ethereum mainnet")
    results = []
    for nomination in sample:
        try:
            tx = rpc.call("eth_getTransactionByHash", [nomination["victim_hash"]])
            block = rpc.call("eth_getBlockByNumber", [hex(nomination["block"]), False])
        except RpcError as exc:
            results.append({"candidate": nomination, "gate_status": "SCOPE_UNVERIFIED",
                            "reason_codes": ["HISTORICAL_RPC_DATA_UNAVAILABLE"], "detail": str(exc)})
            continue
        if not tx or not block or int(tx["blockNumber"], 16) != nomination["block"]:
            results.append({"candidate": nomination, "gate_status": "SCOPE_UNVERIFIED",
                            "reason_codes": ["VICTIM_OR_BLOCK_UNAVAILABLE"]})
            continue
        decoded = decode_one_hop(tx)
        if not decoded or decoded["path"] != nomination["path"]:
            results.append({"candidate": nomination, "gate_status": "REJECTED",
                            "reason_codes": ["ROUTER02_PATH_RECHECK_MISMATCH"]})
            continue
        excluded_tokens = sorted(set(decoded["path"]) & set(HOLDOUT_SCOPE_EXCLUDED_TOKENS))
        if excluded_tokens:
            results.append({"case_id": f"BPX{nomination['block']}_{nomination['victim_hash'][2:10]}",
                            "gate_status": "REJECTED", "reason_codes": ["TOKEN_OUTSIDE_FROZEN_SCOPE"],
                            "evidence": {"excluded_tokens": excluded_tokens,
                                         "exclusion_reasons": {token: HOLDOUT_SCOPE_EXCLUDED_TOKENS[token]
                                                               for token in excluded_tokens}}})
            continue
        parent_tag = {"blockHash": block["parentHash"], "requireCanonical": True}
        pair = nomination["pair_candidate"].lower()
        getter_evidence = {}
        try:
            for label, calldata in (("factory", "0xc45a0155"), ("token0", "0x0dfe1681"),
                                    ("token1", "0xd21220a7")):
                result = rpc.call("eth_call", [{"to": pair, "data": calldata}, parent_tag])
                getter_evidence[label] = word_address(result)
        except RpcError as exc:
            results.append({"case_id": f"BPX{nomination['block']}_{nomination['victim_hash'][2:10]}",
                            "gate_status": "REJECTED", "reason_codes": ["SOURCE_TARGET_V2_PAIR_GETTER_REVERT"],
                            "evidence": {"pair_candidate": pair, "successful_getters": getter_evidence,
                                         "failed_getter": label, "rpc_error": str(exc)}})
            continue
        if (getter_evidence["factory"] != CANONICAL_FACTORY or
                {getter_evidence["token0"], getter_evidence["token1"]} != set(decoded["path"])):
            results.append({"case_id": f"BPX{nomination['block']}_{nomination['victim_hash'][2:10]}",
                            "gate_status": "REJECTED", "reason_codes": ["SOURCE_TARGET_NOT_CANONICAL_V2_PAIR_FOR_PATH"],
                            "evidence": {"pair_candidate": pair, "getters": getter_evidence,
                                         "expected_factory": CANONICAL_FACTORY, "victim_path": decoded["path"]}})
            continue
        case_id = f"BPX{nomination['block']}_{nomination['victim_hash'][2:10]}"
        case = SeedCase.model_validate({
            "case_id": case_id, "kind": "ETHEREUM_SEED", "chain_id": 1,
            "candidate_source": "BreakingPtxs PoW MEV CSV; ZeroMEV-derived candidate nomination",
            "source_commit": SOURCE_COMMIT, "sampling_group": "outside_detector",
            "intervention_spec_version": "remove-suspects-v1",
            "victim_tx": nomination["victim_hash"],
            "suspected_attacker_txs": [nomination["front_hash"], nomination["back_hash"]],
            "block_hash": block["hash"].lower(), "block_number": nomination["block"],
            "parent_hash": block["parentHash"].lower(), "hardfork": fork_name(nomination["block"]),
            "scope_verified": False,
            "note": "Source roles are hypotheses only; deterministic feasibility sample, not independent holdout.",
        }).model_dump()
        row = {"case": case, "metadata": {
            "pair": nomination["pair_candidate"].lower(), "path": [x.lower() for x in decoded["path"]],
            "victim_method": decoded["method"], "recipient": decoded["recipient"].lower(),
            "primary_stratum": "external_source_nomination",
            "source_role_hashes": [nomination["front_hash"], nomination["back_hash"]],
        }}
        results.append(run_scope_gate(rpc, row, raw_dir))

    scope_path = ROOT / "data/manifests" / f"breaking-ptxs-sample-scope-{run_tag}.jsonl"
    with scope_path.open("x", encoding="utf-8", newline="\n") as stream:
        for item in results:
            stream.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")
    summary = {
        "schema_version": "breaking-ptxs-sample-scope-v1", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_audit": audit_path.relative_to(ROOT).as_posix(), "source_audit_sha256": digest(audit_path),
        "selection": "registered-token rows in the frozen deterministic 240-block feasibility sample; not a random holdout",
        "scope_results": scope_path.relative_to(ROOT).as_posix(), "scope_results_sha256": digest(scope_path),
        "raw_evidence_directory": raw_dir.relative_to(ROOT).as_posix(), "rpc_hosts": rpc.source,
        "rpc_calls": rpc.calls, "selected_count": len(sample),
        "gate_counts": dict(Counter(x.get("gate_status", "UNKNOWN") for x in results)),
        "results": results,
        "conclusion": "Scope feasibility only. No original replay or counterfactual was run by this script.",
        "limitations": ["Upstream candidates are ZeroMEV-derived, not independent ground truth.",
                        "This is an outcome-agnostic feasibility sample but not a preregistered holdout draw.",
                        "No role intent, common ownership, victim loss, or attacker profit is inferred."],
    }
    summary_path = ROOT / "data/manifests" / f"breaking-ptxs-sample-scope-{run_tag}.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary_path.relative_to(ROOT).as_posix(),
                      "scope_results": scope_path.relative_to(ROOT).as_posix(),
                      "selected": len(sample), "gate_counts": summary["gate_counts"],
                      "raw_evidence": raw_dir.relative_to(ROOT).as_posix()}, indent=2))


if __name__ == "__main__":
    main()
