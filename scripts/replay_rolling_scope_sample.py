"""Collect complete blocks and replay only cases that passed the scope gate."""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from sandwich_verification.ingest.fetch import collect
from sandwich_verification.ingest.manifest import digest, write_json
from sandwich_verification.replay.historical import ReplayError, replay_bundle, replay_counterfactual
from sandwich_verification.schemas import SeedCase
from screen_public_rpc_candidates import rpc_pool

DEFAULT_SCOPE_RUN = REPO / "data/manifests/rolling-shadows-expanded-run-20261028T024757Z_token_scope.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope-run", type=Path, default=DEFAULT_SCOPE_RUN)
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--max-transactions", type=int, default=1000)
    parser.add_argument("--max-rpc-calls", type=int, default=1000)
    parser.add_argument("--case-ids", nargs="+", help="restrict collection/replay to these sampled case IDs")
    parser.add_argument("--no-counterfactual", action="store_true",
                        help="stop after original replay, even when matched")
    args = parser.parse_args()
    args.scope_run = args.scope_run.resolve()

    run = json.loads(args.scope_run.read_text(encoding="utf-8"))
    sample_path = REPO / run["sample_path"]
    scope_path = REPO / run["scope_results_path"]
    pool_path = REPO / run["source_pool"]
    cases = {}
    with pool_path.open(encoding="utf-8") as stream:
        for line in stream:
            case = json.loads(line)
            cases[case["case_id"]] = case
    with sample_path.open(encoding="utf-8-sig", newline="") as stream:
        sample_rows = list(__import__("csv").DictReader(stream))
    scope = {}
    with scope_path.open(encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            scope[item["case_id"]] = item
    selected = [row for row in sample_rows if scope.get(row["case_id"], {}).get("gate_status") == "SCOPE_VERIFIED"]
    if args.case_ids:
        requested = set(args.case_ids)
        available = {row["case_id"] for row in selected}
        missing = requested - available
        if missing:
            raise SystemExit("Requested case IDs are not scope-verified in this run: " + ", ".join(sorted(missing)))
        selected = [row for row in selected if row["case_id"] in requested]
    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_original_replay"
    evidence_dir = REPO / "data/raw" / f"rolling-expanded-replay-{run_tag}"
    evidence_dir.mkdir(parents=True, exist_ok=False)
    seed_dir = evidence_dir / "seeds"
    seed_dir.mkdir()
    seed_manifest_path = REPO / "data/manifests" / f"rolling-shadows-expanded-case-seeds-{run_tag}.jsonl"
    result_path = REPO / "data/manifests" / f"rolling-shadows-expanded-replay-results-{run_tag}.jsonl"
    rpc = rpc_pool(args.rpc_url)
    if int(rpc.call("eth_chainId", []), 16) != 1:
        raise SystemExit("RPC is not Ethereum mainnet")

    outcomes = []
    with seed_manifest_path.open("x", encoding="utf-8", newline="\n") as seed_stream, \
         result_path.open("x", encoding="utf-8", newline="\n") as result_stream:
        for index, row in enumerate(selected, 1):
            case_id = row["case_id"]
            scope_result = scope[case_id]
            base = dict(cases[case_id])
            block = rpc.call("eth_getBlockByNumber", [hex(int(row["block_number"])), False])
            if not block or block.get("hash", "").lower() == "":
                outcome = dict(case_id=case_id, primary_stratum=row["primary_stratum"],
                    status="COLLECTION_BLOCKED", detail="block metadata unavailable after scope pass")
                result_stream.write(json.dumps(outcome, sort_keys=True)+"\n"); result_stream.flush()
                outcomes.append(outcome); print(json.dumps(outcome), flush=True); continue
            base["block_hash"] = block["hash"].lower()
            base["parent_hash"] = block["parentHash"].lower()
            base["block_number"] = int(row["block_number"])
            seed = SeedCase.model_validate(base)
            seed_path = seed_dir / f"{case_id}.json"
            write_json(seed_path, seed.model_dump())
            seed_stream.write(json.dumps(dict(case=seed.model_dump(),scope_result=scope_result),
                sort_keys=True,separators=(",",":"))+"\n"); seed_stream.flush()
            outcome = dict(case_id=case_id, primary_stratum=row["primary_stratum"])
            try:
                bundle, collection = collect(seed, rpc, REPO / "data/raw", args.max_transactions,
                    include_raw_transactions=False, full_block=True)
                if collection.get("status") == "BLOCKED" or not collection.get("full_block_requested"):
                    outcome = dict(case_id=case_id, primary_stratum=row["primary_stratum"],
                        status="COLLECTION_BLOCKED", bundle=str(bundle.relative_to(REPO)),
                        collection_status=collection.get("status"), issues=collection.get("issues", []))
                    result_stream.write(json.dumps(outcome, sort_keys=True)+"\n"); result_stream.flush()
                    outcomes.append(outcome); print(json.dumps(outcome), flush=True); continue
                witness_path = REPO / scope_result["evidence"]["witness_path"]
                original_dir, original_report = replay_bundle(bundle, REPO, rpc, witness_path, args.max_rpc_calls)
                outcome = dict(case_id=case_id, primary_stratum=row["primary_stratum"],
                    bundle=str(bundle.relative_to(REPO)), full_block_transactions=len(json.loads((bundle/"block.json").read_text(encoding="utf-8"))["transactions"]),
                    collection_status=collection.get("status"), collection_issues=collection.get("issues", []),
                    original_replay_status=original_report["replay_status"],
                    original_reason_codes=original_report.get("reason_codes", []),
                    original_compared_transactions=(original_report.get("original_comparison") or {}).get("compared_transactions"),
                    original_run=str(original_dir.relative_to(REPO)))
                if original_report.get("replay_status") == "ORIGINAL_REPLAY_MATCHED" and not args.no_counterfactual:
                    parent = json.loads((bundle/"parent.json").read_text(encoding="utf-8"))
                    expected_root = scope_result.get("evidence", {}).get("parent_state_root", "").lower()
                    if expected_root != parent["stateRoot"].lower():
                        raise ReplayError("MISSING_STATE", "Collected parent state root differs from the scope witness")
                    scope_sidecar = REPO / "data/manifests" / f"{case_id}.scope.json"
                    sidecar = dict(case_id=case_id, scope_verified=True,
                        block_hash=block["hash"].lower(), parent_hash=block["parentHash"].lower(),
                        parent_state_root=parent["stateRoot"].lower(), eligible_for_remove_suspects_v1=True,
                        assessment=dict(canonical_v2=True, victim_exact_input=True, victim_one_hop=True,
                            ordinary_transfer_for_observed_case=True),
                        evidence=dict(scope_result_path=str(scope_path.relative_to(REPO)).replace("\\","/"),
                            scope_result_sha256=digest(scope_path), details=scope_result.get("evidence", {})),
                        qualification="Source/runtime transfer review plus matching parent-root code proof and observed victim Transfer output; hypotheses are removable candidates, not asserted attacker identities.")
                    if scope_sidecar.exists():
                        raise ReplayError("INSUFFICIENT_EVIDENCE", "Scope sidecar already exists; refusing to overwrite it")
                    write_json(scope_sidecar, sidecar)
                    cf_dir, cf_report = replay_counterfactual(bundle, REPO, original_dir, rpc,
                        original_dir/"state-witness.json", args.max_rpc_calls)
                    outcome.update(scope_sidecar=str(scope_sidecar.relative_to(REPO)),
                        counterfactual_replay_status=cf_report["replay_status"],
                        counterfactual_reason_codes=cf_report.get("reason_codes", []),
                        counterfactual_victim_output_comparison=cf_report.get("victim_output_comparison"),
                        counterfactual_run=str(cf_dir.relative_to(REPO)))
                else:
                    outcome["counterfactual_replay_status"] = "NOT_RUN_ORIGINAL_NOT_MATCHED" if not args.no_counterfactual else "DISABLED"
            except ReplayError as exc:
                outcome.update(status="REPLAY_BLOCKED", reason_code=exc.code, detail=str(exc),
                    bundle=str(bundle.relative_to(REPO)) if "bundle" in locals() else None)
            except (OSError, KeyError, TypeError, ValueError) as exc:
                outcome.update(status="PROCESSING_ERROR", detail=type(exc).__name__)
            result_stream.write(json.dumps(outcome, sort_keys=True, separators=(",",":"))+"\n")
            result_stream.flush()
            outcomes.append(outcome)
            print(json.dumps(dict(index=index, total=len(selected), **outcome), ensure_ascii=True), flush=True)

    counts = Counter(item.get("original_replay_status", item.get("status", "UNKNOWN")) for item in outcomes)
    counterfactual_counts = Counter(item.get("counterfactual_replay_status", "NOT_RUN") for item in outcomes)
    manifest = dict(status="FULL_BLOCK_ORIGINAL_REPLAY_COMPLETE", created_at_utc=datetime.now(timezone.utc).isoformat(),
        scope_run=str(args.scope_run.relative_to(REPO)), scope_run_sha256=digest(args.scope_run),
        scope_results=str(scope_path.relative_to(REPO)), scope_results_sha256=digest(scope_path),
        source_pool=str(pool_path.relative_to(REPO)), source_pool_sha256=digest(pool_path),
        sample_size=len(sample_rows), scope_verified_count=len(selected),
        original_replay_counts=dict(counts), counterfactual_counts=dict(counterfactual_counts),
        max_transactions=args.max_transactions, full_block_requested=True,
        counterfactual_policy="Run only after ORIGINAL_REPLAY_MATCHED and a checksum-recorded scope sidecar was written.",
        seed_manifest=str(seed_manifest_path.relative_to(REPO)), seed_manifest_sha256=digest(seed_manifest_path),
        results_path=str(result_path.relative_to(REPO)), results_sha256=digest(result_path),
        raw_evidence_directory=str(evidence_dir.relative_to(REPO)), rpc_source=rpc.source,
        rpc_calls=rpc.calls, bytes_received=rpc.bytes_received)
    manifest_path = REPO / "data/manifests" / f"rolling-shadows-expanded-replay-run-{run_tag}.json"
    write_json(manifest_path, manifest)
    write_json(evidence_dir / "manifest.json", dict(run_manifest=str(manifest_path.relative_to(REPO)),
        run_manifest_sha256=digest(manifest_path), results_sha256=digest(result_path)))
    print(json.dumps(dict(manifest=str(manifest_path.relative_to(REPO)),original=dict(counts),
        counterfactual=dict(counterfactual_counts),results=str(result_path.relative_to(REPO))),indent=2),flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
