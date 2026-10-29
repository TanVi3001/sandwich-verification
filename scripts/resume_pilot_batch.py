"""Resume cached pilot cases; persist every replay stage before opening the next gate."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import sys
import threading
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from sandwich_verification.ingest.manifest import check_bundle, digest, write_json
from sandwich_verification.replay.historical import replay_bundle, replay_counterfactual
from screen_public_rpc_candidates import rpc_pool

DEFAULT_SOURCE = REPO / "data/manifests/rolling-shadows-expanded-pilot-aggregate-20261028T095235Z.json"
PRINT_LOCK = threading.Lock()


def emit(value):
    with PRINT_LOCK:
        print(json.dumps(value, sort_keys=True), flush=True)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def relative(path):
    return str(path.resolve().relative_to(REPO))


def run_record(path):
    manifest = load(path / "manifest.json")
    for name, key in (("report.json", "report_sha256"), ("case.json", "case_sha256"),
                      ("state-witness.json", "witness_sha256")):
        if digest(path / name) != manifest[key]:
            raise ValueError("Replay artifact checksum mismatch")
    return dict(path=relative(path), manifest_sha256=digest(path / "manifest.json"),
                report_sha256=manifest["report_sha256"], witness_sha256=manifest["witness_sha256"],
                witness_rpc_calls=manifest["witness_rpc_calls"], offline=manifest["offline_replay"])


def retryable(report):
    return (report.get("replay_status") == "INCONCLUSIVE"
            and "MISSING_STATE" in report.get("reason_codes", [])
            and ("RPC transport" in report.get("detail", "")
                 or "RPC rejected" in report.get("detail", "")))


def remaining_budget(events, maximum):
    used = sum(e.get("run", {}).get("witness_rpc_calls", 0) for e in events)
    if used > maximum:
        raise ValueError("Recorded witness requests exceed the per-case budget")
    return maximum - used


def resource_retry_witness(original, failed):
    """A setup MemoryError can export null; keep the last usable closed witness."""
    path = failed / "state-witness.json"
    cache = load(path)
    if cache is None:
        return original / "state-witness.json"
    if isinstance(cache, dict) and cache.get("format") == "eip1186-cache-v1":
        return path
    raise ValueError("Resource retry predecessor is not a valid witness cache")


def scope_sidecar(row, scope, scope_path, bundle):
    parent, resolved = load(bundle / "parent.json"), load(bundle / "resolved_case.json")
    if (scope.get("gate_status") != "SCOPE_VERIFIED"
            or scope["evidence"]["parent_state_root"].lower() != parent["stateRoot"].lower()
            or digest(REPO / scope["evidence"]["witness_path"]) != scope["evidence"]["witness_sha256"]):
        raise ValueError("Scope evidence does not match the collected parent")
    path = REPO / "data/manifests" / (row["case_id"] + ".scope.json")
    anchors = dict(case_id=row["case_id"], block_hash=resolved["block_hash"],
                   parent_hash=resolved["parent_hash"], parent_state_root=parent["stateRoot"])
    if path.exists():
        saved = load(path)
        if (any(saved.get(k) != v for k, v in anchors.items())
                or saved.get("scope_verified") is not True
                or saved.get("eligible_for_remove_suspects_v1") is not True
                or not all(saved.get("assessment", {}).get(k) is True for k in
                           ("canonical_v2", "victim_exact_input", "victim_one_hop", "ordinary_transfer_for_observed_case"))
                or saved.get("evidence", {}).get("scope_result_sha256") != digest(scope_path)):
            raise ValueError("Existing scope sidecar differs; refusing to overwrite")
    else:
        write_json(path, dict(**anchors, scope_verified=True, eligible_for_remove_suspects_v1=True,
            assessment=dict(canonical_v2=True, victim_exact_input=True, victim_one_hop=True,
                            ordinary_transfer_for_observed_case=True),
            evidence=dict(scope_result_path=relative(scope_path), scope_result_sha256=digest(scope_path),
                          details=scope["evidence"]),
            qualification="Parent-root scope and source/runtime review; source suspect roles are hypotheses, not ownership/intent or ground truth."))
    return dict(path=relative(path), sha256=digest(path))


class ProgressRpc:
    def __init__(self, rpc, case_id):
        self.rpc, self.case_id, self.requests, self.phase = rpc, case_id, 0, "START"

    def call(self, method, params):
        self.requests += 1
        if self.requests % 100 == 0:
            emit(dict(event="RPC_PROGRESS", case_id=self.case_id, phase=self.phase,
                      witness_requests_this_process=self.requests))
        return self.rpc.call(method, params)


def process_case(row, scope, scope_path, directory, rpc, maximum=5000, online_attempts=3, retry_blocked=False):
    """A single case owns its RPC client and immutable stage files; safe across workers."""
    directory.mkdir(parents=True, exist_ok=True)
    events = [load(p) for p in sorted(directory.glob("stage-*.json"))]
    for event in events:
        if event["case_id"] != row["case_id"]:
            raise ValueError("Checkpoint case mismatch")
        if event.get("run"):
            path = REPO / event["run"]["path"]
            if run_record(path) != event["run"]:
                raise ValueError("Checkpoint replay artifacts changed")
    if events and events[-1]["phase"] == "RESULT":
        saved = events[-1]["result"]
        if not (retry_blocked and saved["outcome"] in ("ORIGINAL_BLOCKED", "COUNTERFACTUAL_BLOCKED")
                and remaining_budget(events, maximum) > 0):
            return saved

    bundle = (REPO / row["bundle"]).resolve()
    if not check_bundle(bundle)["valid"] or digest(bundle / "manifest.json") != row["bundle_manifest_sha256"]:
        raise ValueError("Source bundle integrity check failed")
    prior = REPO / row["original_run"]
    run_record(prior)
    if row.get("original_report_sha256") and digest(prior / "report.json") != row["original_report_sha256"]:
        raise ValueError("Prior replay differs from the source snapshot")
    original_path = None
    original_report = None
    cf_path = None
    cf_report = None

    def record(phase, **fields):
        event = dict(case_id=row["case_id"], phase=phase,
                     created_at_utc=datetime.now(timezone.utc).isoformat(), **fields)
        write_json(directory / f"stage-{len(events)+1:04d}.json", event)
        events.append(event)

    def stage(phase, witness, offline, original=None):
        rpc.phase = phase
        budget = 0 if offline else remaining_budget(events, maximum)
        emit(dict(event="STAGE_START", case_id=row["case_id"], phase=phase,
                  remaining_witness_budget=remaining_budget(events, maximum)))
        if original is None:
            path, report = replay_bundle(bundle, REPO, None if offline else rpc, witness, budget)
        else:
            path, report = replay_counterfactual(bundle, REPO, original, None if offline else rpc, witness, budget)
        record(phase, run=run_record(path), replay_status=report["replay_status"],
               reason_codes=report.get("reason_codes", []), detail=report.get("detail"))
        emit(dict(event="STAGE_DONE", case_id=row["case_id"], phase=phase,
                  replay_status=report["replay_status"], remaining_witness_budget=remaining_budget(events, maximum)))
        return path, report

    def finish(outcome):
        result = dict(case_id=row["case_id"], primary_stratum=row["primary_stratum"], outcome=outcome,
                      new_witness_rpc_calls=maximum-remaining_budget(events, maximum),
                      original_run=relative(original_path) if original_path else None,
                      original_status=original_report["replay_status"] if original_report else row["original_status"],
                      original_reason_codes=original_report.get("reason_codes", []) if original_report else [],
                      original_detail=original_report.get("detail") if original_report else None,
                      counterfactual_run=relative(cf_path) if cf_path else None,
                      counterfactual_status=cf_report["replay_status"] if cf_report else "NOT_RUN_ORIGINAL_NOT_MATCHED",
                      counterfactual_reason_codes=cf_report.get("reason_codes", []) if cf_report else [],
                      counterfactual_detail=cf_report.get("detail") if cf_report else None,
                      victim_output_comparison=cf_report.get("victim_output_comparison") if cf_report else None,
                      research_verdict="INCONCLUSIVE", checkpoint_directory=relative(directory))
        record("RESULT", result=result)
        return result

    old_originals = [e for e in events if e["phase"] == "ORIGINAL_ONLINE"]
    if old_originals:
        original_path = REPO / old_originals[-1]["run"]["path"]
        original_report = load(original_path / "report.json")
    witness = (original_path or prior) / "state-witness.json"
    for _ in range(online_attempts):
        if original_report and original_report["replay_status"] == "ORIGINAL_REPLAY_MATCHED":
            break
        if remaining_budget(events, maximum) == 0:
            break
        original_path, original_report = stage("ORIGINAL_ONLINE", witness, False)
        witness = original_path / "state-witness.json"
        if original_report["replay_status"] != "ORIGINAL_REPLAY_MATCHED" and not retryable(original_report):
            break
    if not original_report or original_report["replay_status"] != "ORIGINAL_REPLAY_MATCHED":
        return finish("ORIGINAL_BLOCKED")
    if not (original_report.get("original_comparison") or {}).get("matched"):
        raise ValueError("Matched status without matched receipt comparison")
    if original_report["original_comparison"]["compared_transactions"] != row["full_block_transactions"]:
        raise ValueError("Original comparison did not cover the full block")

    reproduced = [e for e in events if e["phase"] == "ORIGINAL_OFFLINE"]
    if reproduced:
        offline_report = load(REPO / reproduced[-1]["run"]["path"] / "report.json")
    else:
        _, offline_report = stage("ORIGINAL_OFFLINE", original_path / "state-witness.json", True)
    if (offline_report["replay_status"] != "ORIGINAL_REPLAY_MATCHED"
            or offline_report.get("victim_token_output") != original_report.get("victim_token_output")):
        return finish("OFFLINE_ORIGINAL_NOT_REPRODUCED")
    sidecar = scope_sidecar(row, scope, scope_path, bundle)
    if not any(e["phase"] == "SCOPE_SIDECAR" for e in events):
        record("SCOPE_SIDECAR", sidecar=sidecar)

    cf_events = [e for e in events if e["phase"].startswith("COUNTERFACTUAL_")]
    if cf_events:
        cf_path = REPO / cf_events[-1]["run"]["path"]
        cf_report = load(cf_path / "report.json")
        if (retry_blocked and cf_report.get("detail") == "EVM stopped: MemoryError"
                and "EXECUTION_ERROR" in cf_report.get("reason_codes", [])):
            cf_path, cf_report = stage("COUNTERFACTUAL_OFFLINE_RESOURCE_RETRY",
                resource_retry_witness(original_path, cf_path), True, original_path)
    else:
        cf_path, cf_report = stage("COUNTERFACTUAL_OFFLINE", original_path / "state-witness.json", True, original_path)
    if cf_report["replay_status"] != "COUNTERFACTUAL_REPLAYED" and "MISSING_STATE" in cf_report.get("reason_codes", []):
        for _ in range(online_attempts):
            if remaining_budget(events, maximum) == 0:
                break
            cf_path, cf_report = stage("COUNTERFACTUAL_ONLINE", cf_path / "state-witness.json", False, original_path)
            if cf_report["replay_status"] == "COUNTERFACTUAL_REPLAYED" or not retryable(cf_report):
                break
    if "PROTOCOL_INVALID" in cf_report.get("reason_codes", []):
        return finish("COUNTERFACTUAL_PROTOCOL_INVALID")
    if cf_report["replay_status"] != "COUNTERFACTUAL_REPLAYED":
        return finish("COUNTERFACTUAL_BLOCKED")
    if not (cf_report.get("counterfactual_execution") or {}).get("execution_complete"):
        raise ValueError("Counterfactual status without complete execution")
    # An online branch must also reproduce with a closed witness and zero RPC calls.
    if cf_events and cf_events[-1]["phase"] == "COUNTERFACTUAL_OFFLINE_REPRODUCED":
        pass
    elif not load(cf_path / "manifest.json")["offline_replay"]:
        cf_path, cf_report = stage("COUNTERFACTUAL_OFFLINE_REPRODUCED", cf_path / "state-witness.json", True, original_path)
        if cf_report["replay_status"] != "COUNTERFACTUAL_REPLAYED":
            return finish("OFFLINE_COUNTERFACTUAL_NOT_REPRODUCED")
    block, resolved = load(bundle / "block.json"), load(bundle / "resolved_case.json")
    removed = {t.lower() for t in resolved["suspected_attacker_txs"]}
    expected = [(i, tx["hash"].lower()) for i, tx in enumerate(block["transactions"]) if tx["hash"].lower() not in removed]
    actual = [(s["index"], s["tx_hash"].lower()) for s in cf_report["counterfactual_execution"]["steps"]]
    if expected != actual:
        raise ValueError("Retained signed transaction hash/index sequence differs")
    return finish("REPLAY_PIPELINE_COMPLETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-aggregate", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--resume", type=Path, help="existing checkpoint directory; preserve its plan and parameters")
    parser.add_argument("--retry-blocked", action="store_true", help="retry checkpointed missing-state cases using only their unspent budget")
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL") or "https://rpc.mevblocker.io")
    parser.add_argument("--max-rpc-calls", type=int, default=5000)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--case-ids", nargs="+")
    args = parser.parse_args()
    if not 1 <= args.max_rpc_calls <= 5000:
        parser.error("--max-rpc-calls must be 1..5000")
    if not os.environ.get("ETH_RPC_FALLBACK_URLS"):
        os.environ["ETH_RPC_FALLBACK_URLS"] = "https://eth-mainnet.public.blastapi.io"
    source = args.source_aggregate.resolve()
    if args.resume:
        directory = args.resume.resolve()
        plan = load(directory / "plan.json")
        source = REPO / plan["source_aggregate"]
        args.max_rpc_calls = plan["max_new_witness_requests_per_case"]
        if digest(source) != plan["source_aggregate_sha256"]:
            raise ValueError("Source aggregate changed since checkpoint")
    else:
        tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        directory = REPO / "data/raw" / ("pilot-resume-" + tag)
        directory.mkdir(parents=True, exist_ok=False)
        plan = None
    aggregate = load(source)
    rows_path = REPO / aggregate["case_results"]
    if digest(rows_path) != aggregate["case_results_sha256"]:
        raise ValueError("Source case snapshot checksum mismatch")
    rows = [json.loads(l) for l in rows_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    pending = [r for r in rows if r.get("counterfactual_status") != "COUNTERFACTUAL_REPLAYED"]
    if plan:
        selected = {cid for cid in plan["case_ids"]}
    else:
        selected = set(args.case_ids or [r["case_id"] for r in pending])
    if selected - {r["case_id"] for r in pending}:
        raise ValueError("Requested case is missing or already completed in source snapshot")
    pending = sorted((r for r in pending if r["case_id"] in selected),
                     key=lambda r: (r["full_block_transactions"]-r["replay_steps"], r["case_id"]))
    if digest(REPO / aggregate["scope_run"]) != aggregate["scope_run_sha256"]:
        raise ValueError("Scope run checksum mismatch")
    scope_run = load(REPO / aggregate["scope_run"])
    scope_path = REPO / scope_run["scope_results_path"]
    if digest(scope_path) != scope_run["scope_results_sha256"]:
        raise ValueError("Scope result checksum mismatch")
    scopes = {x["case_id"]: x for x in (json.loads(l) for l in scope_path.read_text(encoding="utf-8").splitlines() if l.strip())}
    if plan is None:
        plan = dict(source_aggregate=relative(source), source_aggregate_sha256=digest(source),
                    scope_path=relative(scope_path), scope_sha256=digest(scope_path),
                    case_ids=[r["case_id"] for r in pending], max_new_witness_requests_per_case=args.max_rpc_calls,
                    budget_policy="One shared logical Witness.request cap across original and counterfactual; cached/offline calls cost zero. Endpoint failover may issue extra transport requests.",
                    workers=args.workers, script_sha256=digest(Path(__file__)), rpc_source=rpc_pool(args.rpc_url).source)
        write_json(directory / "plan.json", plan)
    elif digest(scope_path) != plan["scope_sha256"]:
        raise ValueError("Scope results changed since checkpoint")
    invocation_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    write_json(directory / "invocations" / (invocation_tag + ".json"),
               dict(script_sha256=digest(Path(__file__)), workers=args.workers, retry_blocked=args.retry_blocked,
                    rpc_source=rpc_pool(args.rpc_url).source, max_new_witness_requests_per_case=args.max_rpc_calls))
    emit(dict(event="BATCH_START", checkpoint_directory=relative(directory), cases=len(pending), workers=args.workers))
    outcomes = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_case, row, scopes[row["case_id"]], scope_path,
                                  directory / row["case_id"], ProgressRpc(rpc_pool(args.rpc_url), row["case_id"]),
                                  args.max_rpc_calls, 3, args.retry_blocked): row for row in pending}
        for future in concurrent.futures.as_completed(futures):
            row = futures[future]
            try:
                result = future.result()
            except Exception as error:
                result = dict(case_id=row["case_id"], primary_stratum=row["primary_stratum"],
                              outcome="CASE_ERROR", error_type=type(error).__name__,
                              detail=str(error) if isinstance(error, ValueError) else type(error).__name__,
                              checkpoint_directory=relative(directory / row["case_id"]))
                error_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
                write_json(directory / row["case_id"] / ("error-" + error_tag + ".json"), result)
                # Never print unsanitized provider exceptions or overwrite stage evidence.
            outcomes.append(result)
            emit(dict(event="CASE_DONE", completed=len(outcomes), total=len(pending), **result))
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    result_path = REPO / "data/manifests" / f"pilot-resume-results-{tag}.jsonl"
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        for result in sorted(outcomes, key=lambda r: r["case_id"]):
            stream.write(json.dumps(result, sort_keys=True, separators=(",", ":"))+"\n")
    strata = {}
    for stratum in sorted({r["primary_stratum"] for r in outcomes}):
        strata[stratum] = dict(Counter(r["outcome"] for r in outcomes if r["primary_stratum"] == stratum))
    manifest_path = REPO / "data/manifests" / f"pilot-resume-run-{tag}.json"
    write_json(manifest_path, dict(status="BATCH_ATTEMPTS_RECORDED", checkpoint_directory=relative(directory),
        plan_sha256=digest(directory / "plan.json"), source_aggregate=relative(source), source_aggregate_sha256=digest(source),
        case_count=len(outcomes), outcome_counts=dict(Counter(r["outcome"] for r in outcomes)), strata=strata,
        results_path=relative(result_path), results_sha256=digest(result_path),
        max_new_witness_requests_per_case=args.max_rpc_calls, script_sha256=digest(Path(__file__))))
    emit(dict(event="BATCH_DONE", manifest=relative(manifest_path), outcomes=dict(Counter(r["outcome"] for r in outcomes))))
    return 0 if not any(r["outcome"] == "CASE_ERROR" for r in outcomes) else 2


if __name__ == "__main__":
    raise SystemExit(main())
