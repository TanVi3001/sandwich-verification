"""Audit immutable batch checkpoints and emit a fresh 30-case snapshot and report."""
import argparse
import csv
import json
from eth.constants import EMPTY_SHA3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from resume_pilot_batch import REPO, load, relative, resource_retry_witness, run_record
from screen_public_rpc_candidates import decode_router_swap
from scoped_output import compare_scoped_output, ROUTER, ROUTER_SOURCE_REFERENCE
from sandwich_verification.ingest.manifest import check_bundle, digest, write_json


def summarize(rows):
    matched = [r for r in rows if r["original_status"] == "ORIGINAL_REPLAY_MATCHED"]
    branches = [r for r in rows if r.get("counterfactual_status") == "COUNTERFACTUAL_REPLAYED"]
    invalid = [r for r in rows if "PROTOCOL_INVALID" in r.get("counterfactual_reason_codes", [])]
    if any(r["original_status"] != "ORIGINAL_REPLAY_MATCHED" for r in branches + invalid):
        raise ValueError("Counterfactual outcome without a matched original")
    return dict(cases=len(rows), original_matched=len(matched), original_unmatched=len(rows)-len(matched),
                counterfactual_complete=len(branches), counterfactual_protocol_invalid=len(invalid),
                counterfactual_other_blocked=len(matched)-len(branches)-len(invalid),
                comparable_log_output=sum(bool(r.get("counterfactual_output_comparison", {}).get("comparable")) for r in branches),
                complete_branch_output_unavailable=sum(not bool(r.get("counterfactual_output_comparison", {}).get("comparable")) for r in branches),
                comparable_scoped_output=sum(bool(r.get("scoped_output_comparison", {}).get("comparable")) for r in branches),
                complete_branch_scoped_output_unavailable=sum(not bool(r.get("scoped_output_comparison", {}).get("comparable")) for r in branches))


def validate_retained(block, resolved, report):
    removed = {h.lower() for h in resolved["suspected_attacker_txs"]}
    expected = [(i, tx["hash"].lower()) for i, tx in enumerate(block["transactions"]) if tx["hash"].lower() not in removed]
    execution = report.get("counterfactual_execution") or {}
    actual = [(s["index"], s["tx_hash"].lower()) for s in execution.get("steps", [])]
    if actual != expected[:len(actual)]:
        raise ValueError("Counterfactual changed retained transaction order/hash")
    if report["replay_status"] == "COUNTERFACTUAL_REPLAYED" and (
            actual != expected or not execution.get("execution_complete") or execution.get("valid") is not True):
        raise ValueError("Complete branch has missing transactions or invalid execution")
    return len(actual)


def output_limit(method, sender, recipient, original_status, branch_status):
    if original_status != 1 or branch_status != 1:
        return "VICTIM_NOT_SUCCESSFUL", "A victim replay reverted or has no complete status; no comparable output delta."
    if method == "swapExactTokensForETH":
        return "NATIVE_ETH_EXTRACTOR_UNSUPPORTED", "Native ETH output is not decoded by the current ERC-20 Transfer recipient extractor."
    if sender.lower() != recipient.lower():
        return "ROUTER_RECIPIENT_DIFFERS_FROM_SENDER", "Router calldata names a recipient different from the sender; the current replay extractor searches transfers to the sender."
    return "TOKEN_OUTPUT_NOT_UNIQUE_OR_MISSING", "No unique comparable token amount was decoded; see replay logs."


def protocol_invalid_diagnosis(block, resolved, report, cache):
    if "PROTOCOL_INVALID" not in report.get("reason_codes", []):
        return None
    execution = report.get("counterfactual_execution") or {}
    if execution.get("valid") is not False:
        raise ValueError("Protocol-invalid report does not mark execution invalid")
    removed = {x.lower() for x in resolved["suspected_attacker_txs"]}
    retained = [(i, t) for i, t in enumerate(block["transactions"]) if t["hash"].lower() not in removed]
    steps = execution.get("steps", [])
    if len(steps) >= len(retained):
        return dict(kind="PROTOCOL_VALIDATION_UNDIAGNOSED", detail="No first unexecuted retained transaction")
    index, transaction = retained[len(steps)]
    sender = transaction["from"].lower()
    account_proofs = [e["result"] for e in cache["entries"]
                      if e["method"] == "eth_getProof" and e["params"][0].lower() == sender]
    nonces = {int(proof["nonce"], 16) for proof in account_proofs}
    code_hashes = {proof.get("codeHash", "").lower() for proof in account_proofs}
    result = dict(kind="PROTOCOL_VALIDATION_UNDIAGNOSED", failing_index=index, sender=sender,
                  signed_nonce=int(transaction["nonce"], 16), executed_prefix_transactions=len(steps))
    # Restrict this simple diagnosis to a proven EOA with a nonzero parent nonce.
    # Do not infer contract nonce changes or creation from transaction counts.
    if len(nonces) != 1 or code_hashes != {"0x" + EMPTY_SHA3.hex()} or next(iter(nonces)) == 0:
        return result
    parent_nonce = next(iter(nonces))
    accepted = sum(block["transactions"][s["index"]]["from"].lower() == sender for s in steps)
    expected = parent_nonce + accepted
    result.update(proven_parent_nonce=parent_nonce, accepted_same_sender_transactions=accepted,
                  expected_nonce=expected, parent_state_root=cache.get("parent_state_root"),
                  removed_same_sender=[dict(index=i, tx_hash=t["hash"], nonce=int(t["nonce"], 16))
                      for i, t in enumerate(block["transactions"]) if t["from"].lower() == sender and t["hash"].lower() in removed])
    if result["signed_nonce"] != expected:
        result["kind"] = "NONCE_GAP" if result["signed_nonce"] > expected else "NONCE_TOO_LOW"
    return result


def audit_checkpoint(result, cap, prior_run):
    path = REPO / result["checkpoint_directory"]
    events = [load(p) for p in sorted(path.glob("stage-*.json"))]
    calls = 0
    original_matched = False
    offline_matched = False
    scope_ready = False
    original_offline = None
    original_path = REPO / prior_run
    cf_path = None
    previous_complete_branch = None
    for event in events:
        if event["case_id"] != result["case_id"]:
            raise ValueError("Checkpoint case mismatch")
        phase = event["phase"]
        if phase == "SCOPE_SIDECAR":
            if not original_matched or not offline_matched:
                raise ValueError("Scope sidecar precedes original gates")
            sidecar = event["sidecar"]
            if digest(REPO / sidecar["path"]) != sidecar["sha256"]:
                raise ValueError("Scope sidecar checksum changed")
            scope_ready = True
        if not event.get("run"):
            continue
        ref = event["run"]
        if run_record(REPO / ref["path"]) != ref:
            raise ValueError("Stage artifact changed")
        calls += ref["witness_rpc_calls"]
        report = load(REPO / ref["path"] / "report.json")
        descriptor = load(REPO / ref["path"] / "case.json")
        if phase == "COUNTERFACTUAL_OFFLINE_RESOURCE_RETRY":
            expected_witness = resource_retry_witness(original_path, cf_path)
        else:
            expected_witness = ((cf_path or original_path) if phase.startswith("COUNTERFACTUAL_") else original_path) / "state-witness.json"
        if descriptor.get("supplied_witness_sha256") != digest(expected_witness):
            raise ValueError("Stage did not reuse the recorded predecessor witness")
        if phase == "ORIGINAL_ONLINE":
            original_matched = report["replay_status"] == "ORIGINAL_REPLAY_MATCHED"
            original_path = REPO / ref["path"]
        elif phase == "ORIGINAL_OFFLINE":
            if not original_matched or not ref["offline"] or ref["witness_rpc_calls"] != 0:
                raise ValueError("Offline original gate invalid")
            offline_matched = report["replay_status"] == "ORIGINAL_REPLAY_MATCHED"
            original_offline = ref["path"]
        elif phase.startswith("COUNTERFACTUAL_"):
            if not (original_matched and offline_matched and scope_ready):
                raise ValueError("Counterfactual ran before original/scope gates")
            if report["replay_status"] == "COUNTERFACTUAL_REPLAYED":
                if previous_complete_branch is not None and any(
                        report.get(k) != previous_complete_branch.get(k)
                        for k in ("counterfactual_execution", "victim_token_output", "victim_output_comparison")):
                    raise ValueError("Counterfactual offline reproduction differs from the completed online branch")
                previous_complete_branch = report
            cf_path = REPO / ref["path"]
    if calls > cap or calls != result.get("new_witness_rpc_calls", calls):
        raise ValueError("Checkpoint request cap/count inconsistent")
    return dict(path=relative(path), stage_files={p.name: digest(p) for p in sorted(path.glob("stage-*.json"))},
                new_witness_rpc_calls=calls, original_offline_run=original_offline,
                latest_original_run=relative(original_path), latest_counterfactual_run=relative(cf_path) if cf_path else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-manifest", type=Path, nargs="+", required=True,
                        help="chronological batch attempts; later records supersede earlier case outcomes")
    args = parser.parse_args()
    sources, outcomes, source = [], {}, None
    for path in args.batch_manifest:
        path = path.resolve()
        manifest = load(path)
        this_source = REPO / manifest["source_aggregate"]
        if digest(this_source) != manifest["source_aggregate_sha256"]:
            raise ValueError("Source aggregate checksum mismatch")
        if source is not None and source != this_source:
            raise ValueError("Batch sources differ")
        source = this_source
        results = REPO / manifest["results_path"]
        if digest(results) != manifest["results_sha256"]:
            raise ValueError("Batch result checksum mismatch")
        plan = REPO / manifest["checkpoint_directory"] / "plan.json"
        if digest(plan) != manifest["plan_sha256"]:
            raise ValueError("Checkpoint plan checksum mismatch")
        for line in results.read_text(encoding="utf-8").splitlines():
            if line.strip():
                result = json.loads(line)
                outcomes[result["case_id"]] = (result, manifest["max_new_witness_requests_per_case"])
        sources.append(dict(path=relative(path), sha256=digest(path)))
    aggregate = load(source)
    source_cases = REPO / aggregate["case_results"]
    if digest(source_cases) != aggregate["case_results_sha256"]:
        raise ValueError("Source case snapshot checksum mismatch")
    rows = [json.loads(l) for l in source_cases.read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(rows) != len({r["case_id"] for r in rows}) or set(outcomes)-{r["case_id"] for r in rows}:
        raise ValueError("Case IDs do not reconcile")
    for row in rows:
        result_cap = outcomes.get(row["case_id"])
        if result_cap:
            result, cap = result_cap
            checkpoint = audit_checkpoint(result, cap, row["original_run"])
            row["prior_original_run"] = row["original_run"]
            row.update(batch_outcome=result["outcome"], latest_checkpoint=checkpoint,
                       new_witness_rpc_calls_this_batch=checkpoint["new_witness_rpc_calls"])
            row["original_run"] = result.get("original_run") or checkpoint["latest_original_run"]
            cf_run = result.get("counterfactual_run") or checkpoint["latest_counterfactual_run"]
            if cf_run:
                row["counterfactual_run"] = cf_run
            if checkpoint.get("original_offline_run"):
                row["original_offline_run"] = checkpoint["original_offline_run"]
        bundle = REPO / row["bundle"]
        if not check_bundle(bundle)["valid"] or digest(bundle / "manifest.json") != row["bundle_manifest_sha256"]:
            raise ValueError("Bundle checksum changed")
        block, resolved = load(bundle / "block.json"), load(bundle / "resolved_case.json")
        victim_tx = next(t for t in block["transactions"] if t["hash"].lower() == resolved["victim_tx"].lower())
        decoded = decode_router_swap(victim_tx)
        if decoded is None:
            raise ValueError("Scoped victim calldata is not a supported Router02 call")
        row.update(victim_sender=victim_tx["from"].lower(), victim_router_recipient=decoded["recipient"].lower())
        original_path = REPO / row["original_run"]
        original_ref = run_record(original_path)
        original = load(original_path / "report.json")
        row.update(original_status=original["replay_status"], original_reason_codes=original.get("reason_codes", []),
                   original_detail=original.get("detail"), original_report_sha256=original_ref["report_sha256"],
                   original_compared_transactions=(original.get("original_comparison") or {}).get("compared_transactions"),
                   original_victim_token_output=original.get("victim_token_output"),
                   original_unchecked_fields=(original.get("original_comparison") or {}).get("unchecked_fields", []),
                   research_verdict="INCONCLUSIVE")
        if row["original_status"] == "ORIGINAL_REPLAY_MATCHED" and (
                row["original_compared_transactions"] != len(block["transactions"])
                or not original["original_comparison"]["matched"]):
            raise ValueError("Matched original does not cover the full source block")
        if row.get("counterfactual_run"):
            if row["original_status"] != "ORIGINAL_REPLAY_MATCHED":
                raise ValueError("Counterfactual exists without matching original")
            cf_path = REPO / row["counterfactual_run"]
            cf_ref = run_record(cf_path)
            cf = load(cf_path / "report.json")
            executed = validate_retained(block, resolved, cf)
            if cf["replay_status"] == "COUNTERFACTUAL_REPLAYED" and (not cf_ref["offline"] or cf_ref["witness_rpc_calls"]):
                raise ValueError("Successful branch lacks final offline reproduction")
            scope_ref = cf.get("scope_evidence") or {}
            if not scope_ref or digest(REPO / scope_ref["path"]) != scope_ref["sha256"]:
                raise ValueError("Counterfactual scope checksum changed")
            row.update(counterfactual_status=cf["replay_status"], counterfactual_reason_codes=cf.get("reason_codes", []),
                       counterfactual_detail=cf.get("detail"), counterfactual_report_sha256=cf_ref["report_sha256"],
                       counterfactual_executed_transactions=executed,
                       counterfactual_output_comparison=cf.get("victim_output_comparison") or {})
            cache = load(original_path / "state-witness.json")
            diagnosis = protocol_invalid_diagnosis(block, resolved, cf, cache)
            if diagnosis:
                row["counterfactual_protocol_diagnosis"] = diagnosis
            router_hashes = {e["result"]["codeHash"].lower() for e in cache["entries"]
                             if e["method"] == "eth_getProof" and e["params"][0].lower() == ROUTER}
            router_hash = next(iter(router_hashes)) if len(router_hashes) == 1 else None
            comparison = compare_scoped_output(row, decoded, resolved["victim_tx"], original, cf, router_hash)
            legacy = row["counterfactual_output_comparison"]
            if comparison["comparable"] and legacy.get("comparable") and any(
                    comparison[k] != legacy[k] for k in ("actual_output_raw", "counterfactual_output_raw", "delta_output_raw")):
                raise ValueError("Scoped output decoding disagrees with existing comparable output")
            row["scoped_output_comparison"] = comparison
            if row["counterfactual_status"] == "COUNTERFACTUAL_REPLAYED" and not row["counterfactual_output_comparison"].get("comparable"):
                code, detail = output_limit(row["victim_method"], row["victim_sender"], row["victim_router_recipient"],
                                            (original.get("victim_token_output") or {}).get("status"),
                                            (cf.get("victim_token_output") or {}).get("status"))
                row.update(output_comparison_limit_code=code, output_comparison_limit=detail)
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    cases_path = REPO / "data/manifests" / f"rolling-shadows-expanded-pilot-cases-{tag}.jsonl"
    with cases_path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"))+"\n")
    csv_path = REPO / "data/manifests" / f"pilot-replay-summary-{tag}.csv"
    fields = ["case_id", "primary_stratum", "victim_method", "full_block_transactions", "original_status",
              "original_compared_transactions", "batch_outcome", "counterfactual_status", "counterfactual_executed_transactions",
              "comparable_scoped_output", "scoped_asset", "scoped_delta_output_raw", "new_witness_rpc_calls_this_batch", "legacy_output_comparison_limit"]
    with csv_path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n"); writer.writeheader()
        for row in rows:
            item = {k: row.get(k, "") for k in fields}
            comparison = row.get("scoped_output_comparison") or {}
            item.update(comparable_scoped_output=comparison.get("comparable", False), scoped_asset=comparison.get("asset"), scoped_delta_output_raw=comparison.get("delta_output_raw"))
            item["legacy_output_comparison_limit"] = row.get("output_comparison_limit", "")
            writer.writerow(item)
    totals = summarize(rows)
    strata = {name: summarize([r for r in rows if r["primary_stratum"] == name])
              for name in sorted({r["primary_stratum"] for r in rows})}
    manifest_path = REPO / "data/manifests" / f"rolling-shadows-expanded-pilot-aggregate-{tag}.json"
    manifest = dict(status="PILOT_BATCH_REPLAY_AUDITED", source_aggregate=relative(source), source_aggregate_sha256=digest(source),
                    batch_manifests=sources, case_results=relative(cases_path), case_results_sha256=digest(cases_path),
                    summary_csv=relative(csv_path), summary_csv_sha256=digest(csv_path),
                    scope_run=aggregate["scope_run"], scope_run_sha256=aggregate["scope_run_sha256"],
                    token_registry=aggregate["token_registry"], token_registry_sha256=aggregate["token_registry_sha256"],
                    case_count=len(rows), scope_status_counts=dict(Counter(r["scope_status"] for r in rows)),
                    original_status_counts=dict(Counter(r["original_status"] for r in rows)),
                    counterfactual_status_counts=dict(Counter(r["counterfactual_status"] for r in rows)),
                    original_failure_reason_counts=dict(Counter(code for r in rows if r["original_status"] != "ORIGINAL_REPLAY_MATCHED" for code in r.get("original_reason_codes", []))),
                    counterfactual_failure_reason_counts=dict(Counter(code for r in rows if r["counterfactual_status"] != "COUNTERFACTUAL_REPLAYED" for code in r.get("counterfactual_reason_codes", []))),
                    totals=totals, strata=strata, final_criteria_certified_case_count=0,
                    legacy_output_comparison_limit_counts=dict(Counter(r["output_comparison_limit_code"] for r in rows if r.get("output_comparison_limit_code"))),
                    scoped_output_failure_counts=dict(Counter(code for r in rows if r["counterfactual_status"] == "COUNTERFACTUAL_REPLAYED" for code in r.get("scoped_output_comparison", {}).get("reason_codes", []))),
                    protocol_invalid_diagnosis_counts=dict(Counter(r["counterfactual_protocol_diagnosis"]["kind"] for r in rows if r.get("counterfactual_protocol_diagnosis"))),
                    new_witness_requests_this_batch=sum(r.get("new_witness_rpc_calls_this_batch", 0) for r in rows),
                    all_bundle_checksums_valid=True, full_block_transaction_count=sum(r["full_block_transactions"] for r in rows),
                    report_script_sha256=digest(Path(__file__)), output_decoder_sha256=digest(Path(__file__).with_name("scoped_output.py")),
                    router_behavior_source=ROUTER_SOURCE_REFERENCE,
                    interpretation="Offline-reproduced receipts and retained signed branches. Detector roles remain hypotheses. Independent balances, full economics, consensus/state-root finalization and final sandwich criteria are not certified.")
    write_json(manifest_path, manifest)
    report_path = REPO / "docs" / f"pilot-batch-{tag}.md"
    lines = ["# Cached pilot batch replay", "", "Status: `DONE` for recorded attempts and audits; final scientific criteria remain `PARTIAL`.", "",
             f"Sample: {len(rows)} existing cases; {totals['original_matched']} original full-block transaction sequences matched, "
             f"{totals['counterfactual_complete']} counterfactual branches completed offline, "
             f"{totals['counterfactual_protocol_invalid']} branches protocol-invalid, "
             f"{totals['original_unmatched']} original runs unmatched/blocked.", "",
             "| Stratum | Cases | Original matched | Branch complete | Protocol invalid | Other branch blocked | Comparable scoped log output |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, counts in strata.items():
        lines.append(f"| {name} | {counts['cases']} | {counts['original_matched']} | {counts['counterfactual_complete']} | {counts['counterfactual_protocol_invalid']} | {counts['counterfactual_other_blocked']} | {counts['comparable_scoped_output']} |")
    lines += ["", "Every new removal attempt followed a matched original, an offline original reproduction, and a verified scope sidecar. "
              "The request cap is shared across original and branch stages, including retries. No nonce, funding, calldata or order repair was applied. "
              "Protocol-invalid execution is recorded separately from transaction reverts.", "",
              f"Scoped log output was comparable in {totals['comparable_scoped_output']} complete branches; "
              f"{totals['complete_branch_scoped_output_unavailable']} complete branches have no comparable scoped output. "
              "ERC-20 output requires one matching pair Swap and pair-to-calldata-recipient Transfer. Native ETH output is inferred only when the pinned canonical Router02 runtime, pair-to-Router WETH Transfer and subsequent WETH Withdrawal match the Swap amount. "
              "This measures gross routed output, not an independently checked wallet balance. Reverted/invalid branches and ambiguous logs have no zero-filled delta.", "",
              f"The native-output interpretation follows the [Router02 source at commit 6961711]({ROUTER_SOURCE_REFERENCE}): it routes WETH to itself, withdraws it and transfers ETH to the calldata recipient. The runtime hash is checked separately against the parent-root witness.", "",
              f"The original backend extractor has comparable output in {totals['comparable_log_output']} branches; its native-ETH/recipient limitations remain recorded in the source reports. "
              "The supplementary scoped decoder preserves those reports and checks agreement wherever the legacy output was already comparable.", "",
              "Outputs are derived from replay logs. Independent token/native balances, full economics, common ownership/intent, "
              "consensus/end-of-block state root and final sandwich criteria remain uncertified. All research verdicts remain `INCONCLUSIVE`. "
              "This purposive sample does not estimate network prevalence or detector accuracy.", "",
              f"Artifacts: [aggregate](../{relative(manifest_path).replace(chr(92), '/')}) · "
              f"[case snapshot](../{relative(cases_path).replace(chr(92), '/')}) · "
              f"[case CSV](../{relative(csv_path).replace(chr(92), '/')}).", ""]
    invalid_rows = [r for r in rows if r.get("counterfactual_protocol_diagnosis")]
    if invalid_rows:
        lines += ["## Protocol-invalid branches", "", "| Case | First unexecuted index | Diagnosis | Expected nonce | Signed nonce |", "|---|---:|---|---:|---:|"]
        for row in invalid_rows:
            d = row["counterfactual_protocol_diagnosis"]
            lines.append(f"| {row['case_id']} | {d.get('failing_index', '')} | {d['kind']} | {d.get('expected_nonce', '')} | {d.get('signed_nonce', '')} |")
        lines += ["", "Expected nonce uses the proven parent account nonce plus accepted retained transactions from the same sender; reverted but accepted transactions still consume nonce. No nonce is repaired and no output delta is certified for an invalid branch.", ""]
    with report_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(lines))
    print(json.dumps(dict(aggregate=relative(manifest_path), cases=relative(cases_path), summary_csv=relative(csv_path),
                          report=relative(report_path), totals=totals, strata=strata), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
