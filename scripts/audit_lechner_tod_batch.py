"""Verify checksums and cross-links for one pinned T-RACE batch."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from eth_utils import keccak


ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repo_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    run_id = args.run_id
    manifest_path = ROOT / "data" / "manifests" / f"{run_id}.json"
    manifest = read_json(manifest_path)
    result_path = repo_path(manifest["results_jsonl"])
    summary_path = repo_path(manifest["summary_csv"])
    pair_path = repo_path(manifest["pair_input_path"])
    snapshot_path = repo_path(manifest["case_snapshot"])
    structural_path = repo_path(manifest["structural_input"])
    adapter_path = repo_path(manifest["compatibility_adapter"])

    failures: list[str] = []

    def require(condition: bool, message: str) -> None:
        if not condition:
            failures.append(message)

    require(manifest.get("run_id") == run_id, "manifest run_id differs from requested run")
    require(manifest.get("status") == "COMPLETE", "batch manifest status is not COMPLETE")
    require(manifest.get("all_pair_outcomes_classified") is True, "manifest says pair outcomes are not all classified")
    require(sha256(snapshot_path) == manifest.get("case_snapshot_sha256"), "case snapshot checksum mismatch")
    require(sha256(structural_path) == manifest.get("structural_input_sha256"), "structural input checksum mismatch")
    require(sha256(pair_path) == manifest.get("pair_input_sha256"), "pair input checksum mismatch")
    require(sha256(adapter_path) == manifest.get("compatibility_adapter_sha256"), "compatibility adapter checksum mismatch")
    require(sha256(result_path) == manifest.get("results_jsonl_sha256"), "results JSONL checksum mismatch")
    require(sha256(summary_path) == manifest.get("summary_csv_sha256"), "summary CSV checksum mismatch")

    inputs = [json.loads(line) for line in pair_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    input_by_id = {row["case_id"]: row for row in inputs}
    snapshot_rows = [json.loads(line) for line in snapshot_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    snapshot_by_id = {row["case_id"]: row for row in snapshot_rows}
    structural_rows = [json.loads(line) for line in structural_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    structural_by_id = {row["case_id"]: row for row in structural_rows}
    rows = [json.loads(line) for line in result_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    result_ids = [row["case_id"] for row in rows]
    require(len(inputs) == manifest.get("planned_cases"), "pair input row count differs from planned cases")
    require(len(snapshot_rows) == len(inputs) and set(snapshot_by_id) == set(input_by_id), "case snapshot IDs differ from pair input IDs")
    require(len(structural_rows) == len(inputs) and set(structural_by_id) == set(input_by_id), "structural result IDs differ from pair input IDs")
    require(len(rows) == manifest.get("completed_cases"), "result row count differs from completed cases")
    require(len(result_ids) == len(set(result_ids)), "duplicate case IDs in result JSONL")
    require(set(result_ids) == set(input_by_id), "result case IDs differ from pair inputs")
    require(result_ids == manifest.get("case_ids"), "result case order differs from manifest case order")

    results = Counter()
    attempts = Counter()
    approximate_tod_counts = Counter()
    overall_tod_counts = Counter()
    strata: dict[str, Counter] = defaultdict(Counter)
    property_true = Counter()
    property_false = Counter()
    compat_totals = Counter()
    trace_count = 0
    output_file_count = 0
    verified_block_trace_count = 0
    verified_call_trace_count = 0
    code_hash_fields_with_code = 0
    zero_code_hash_fields_without_code = 0
    nonzero_code_hash_fields_without_code = 0

    for row in rows:
        case_id = row["case_id"]
        source = input_by_id.get(case_id, {})
        snapshot = snapshot_by_id.get(case_id, {})
        structure = structural_by_id.get(case_id, {})
        case_dir = repo_path(row["run_directory"])
        case_manifest_path = case_dir / "case-manifest.json"
        require(sha256(repo_path(row["pair_csv"])) == row.get("pair_csv_sha256"), f"{case_id}: pair CSV checksum mismatch")
        require(row.get("tx_a", "").lower() == source.get("tx_a", "").lower(), f"{case_id}: tx_a differs from pinned pair input")
        require(row.get("tx_b", "").lower() == source.get("tx_b", "").lower(), f"{case_id}: tx_b differs from pinned pair input")
        require(row.get("bundle_manifest_sha256") == source.get("bundle_manifest_sha256"), f"{case_id}: bundle manifest pin differs from pair input")
        require(source.get("block_number") == snapshot.get("block_number"), f"{case_id}: pair input block number differs from snapshot")
        require(source.get("bundle_manifest_sha256") == snapshot.get("bundle_manifest_sha256"), f"{case_id}: pair input bundle pin differs from snapshot")
        require(row.get("block_hash", "").lower() == source.get("block_hash", "").lower(), f"{case_id}: result block hash differs from pair input")
        require(source.get("tx_a", "").lower() == structure.get("front_tx", "").lower(), f"{case_id}: pair input front differs from structural results")
        require(source.get("tx_b", "").lower() == structure.get("victim_tx", "").lower(), f"{case_id}: pair input victim differs from structural results")
        require(source.get("tx_c", "").lower() == structure.get("back_tx", "").lower(), f"{case_id}: pair input back differs from structural results")
        require(structure.get("selected_pilot_triple") is True and structure.get("structural_match") is True, f"{case_id}: structural eligibility flags are not true")
        require(row.get("attempt_status") == "COMPLETED", f"{case_id}: attempt is not COMPLETED")
        require(row.get("process_return_code") == 0, f"{case_id}: T-RACE process return code is not zero")
        require(row.get("t_race_result") in {"TOD", "not TOD", "replay diverged", "insufficient ether replay detected", "insufficient ether replay error"}, f"{case_id}: unknown or absent T-RACE outcome")

        details = row.get("details") or {}
        require(details.get("error") is None and details.get("failure") is None, f"{case_id}: T-RACE detail reports an error/failure")
        overall_tod = (details.get("details") or {}).get("overall TOD")
        approximate_tod = (details.get("details") or {}).get("approximately TOD")
        require((row.get("t_race_result") == "TOD") == (overall_tod is True), f"{case_id}: overall result/detail mismatch")
        require(isinstance(approximate_tod, bool), f"{case_id}: approximate TOD field is missing or not boolean")
        approximate_tod_counts[str(approximate_tod)] += 1
        overall_tod_counts[str(overall_tod)] += 1
        results[row.get("t_race_result") or "NO_RESULT"] += 1
        attempts[row.get("attempt_status") or "NO_STATUS"] += 1
        strata[row.get("stratum") or "UNKNOWN"][row.get("t_race_result") or "NO_RESULT"] += 1

        original_run = repo_path(row["original_run"])
        for rel_name, field in (("report.json", "original_report_sha256"), ("manifest.json", "original_manifest_sha256"), ("state-witness.json", "original_witness_sha256")):
            path = original_run / rel_name
            require(sha256(path) == row.get(field), f"{case_id}: original {rel_name} checksum mismatch")
        original_report = read_json(original_run / "report.json")
        original_manifest = read_json(original_run / "manifest.json")
        original_case = read_json(original_run / "case.json")
        require(original_report.get("replay_status") == "ORIGINAL_REPLAY_MATCHED", f"{case_id}: pinned original replay is not matched")
        require((original_report.get("original_comparison") or {}).get("matched") is True, f"{case_id}: original comparison is not matched")
        require(original_manifest.get("report_sha256") == sha256(original_run / "report.json"), f"{case_id}: original manifest report pin mismatch")
        require(original_manifest.get("case_sha256") == sha256(original_run / "case.json"), f"{case_id}: original manifest case pin mismatch")
        require(original_manifest.get("witness_sha256") == sha256(original_run / "state-witness.json"), f"{case_id}: original manifest witness pin mismatch")
        require(original_case.get("bundle_manifest_sha256") == row.get("bundle_manifest_sha256"), f"{case_id}: original case points to a different bundle")

        scope_path = repo_path(row["scope_manifest"])
        require(sha256(scope_path) == row.get("scope_manifest_sha256"), f"{case_id}: scope sidecar checksum mismatch")
        scope = read_json(scope_path)
        require(scope.get("scope_verified") is True, f"{case_id}: scope sidecar is not verified")
        require(scope.get("block_hash", "").lower() == row.get("block_hash", "").lower(), f"{case_id}: scope block hash differs from case result")
        require(scope.get("parent_hash", "").lower() == row.get("parent_hash", "").lower(), f"{case_id}: scope parent hash differs from case result")
        bundle_manifest_path = repo_path(row["bundle"]) / "manifest.json"
        require(sha256(bundle_manifest_path) == row.get("bundle_manifest_sha256"), f"{case_id}: bundle manifest checksum mismatch")
        bundle_dir = bundle_manifest_path.parent
        bundle_manifest = read_json(bundle_manifest_path)
        require(bundle_manifest.get("case_id") == case_id, f"{case_id}: source bundle manifest case ID mismatch")
        bundled_block = read_json(bundle_dir / "block.json")
        resolved_case = read_json(bundle_dir / "resolved_case.json")
        for filename in ("block.json", "resolved_case.json"):
            path = bundle_dir / filename
            require(bundle_manifest.get("files", {}).get(filename) == sha256(path), f"{case_id}: source bundle {filename} checksum mismatch")
        block_hashes = [tx["hash"].lower() for tx in bundled_block.get("transactions", [])]
        bundled_block_number = bundled_block.get("number")
        bundled_block_number = int(bundled_block_number, 16) if isinstance(bundled_block_number, str) else bundled_block_number
        require(bundled_block_number == row.get("block_number"), f"{case_id}: block number differs from bundle")
        require(bundled_block.get("hash", "").lower() == row.get("block_hash", "").lower(), f"{case_id}: bundled block hash differs from case result")
        require(resolved_case.get("parent_hash", "").lower() == row.get("parent_hash", "").lower(), f"{case_id}: parent hash differs from resolved case")
        tx_a_index, tx_b_index = row.get("tx_a_index", -1), row.get("tx_b_index", -1)
        require(0 <= tx_a_index < tx_b_index < len(block_hashes), f"{case_id}: T-RACE pair indices are invalid or not in normal block order")
        if 0 <= tx_a_index < len(block_hashes):
            require(block_hashes[tx_a_index] == row.get("tx_a", "").lower(), f"{case_id}: tx_a index/hash differs from bundled block")
        if 0 <= tx_b_index < len(block_hashes):
            require(block_hashes[tx_b_index] == row.get("tx_b", "").lower(), f"{case_id}: tx_b index/hash differs from bundled block")

        require(case_manifest_path.is_file(), f"{case_id}: per-case manifest is missing")
        if case_manifest_path.is_file():
            case_manifest = read_json(case_manifest_path)
            require(sha256(case_manifest_path) == row.get("case_manifest_sha256"), f"{case_id}: per-case manifest checksum mismatch")
            require(case_manifest.get("t_race_result") == row.get("t_race_result"), f"{case_id}: per-case manifest outcome mismatch")

        for name, spec in row.get("output_files", {}).items():
            path = case_dir / name
            require(path.is_file(), f"{case_id}: output file {name} is missing")
            if path.is_file():
                require(path.stat().st_size == spec.get("bytes"), f"{case_id}: output file {name} byte count mismatch")
                require(sha256(path) == spec.get("sha256"), f"{case_id}: output file {name} checksum mismatch")
                output_file_count += 1

        for trace in row.get("captured_trace_files", []):
            path = repo_path(trace["path"])
            require(path.is_file(), f"{case_id}: captured trace is missing: {trace['path']}")
            if path.is_file():
                require(path.stat().st_size == trace.get("bytes"), f"{case_id}: captured trace byte count mismatch")
                require(sha256(path) == trace.get("sha256"), f"{case_id}: captured trace checksum mismatch")
                record = json.loads(gzip.decompress(path.read_bytes()))
                def inspect_code_hashes(value: object) -> None:
                    nonlocal code_hash_fields_with_code
                    nonlocal zero_code_hash_fields_without_code
                    nonlocal nonzero_code_hash_fields_without_code
                    if isinstance(value, dict):
                        if "codeHash" in value:
                            code_hash = str(value["codeHash"]).lower()
                            code = value.get("code")
                            if code is None:
                                if code_hash == "0x" + "0" * 64:
                                    zero_code_hash_fields_without_code += 1
                                else:
                                    nonzero_code_hash_fields_without_code += 1
                                    failures.append(f"{case_id}: nonzero codeHash lacks code bytes in {trace['path']}")
                            else:
                                require(isinstance(code, str) and code.startswith("0x"), f"{case_id}: malformed code bytes next to codeHash in {trace['path']}")
                                if isinstance(code, str) and code.startswith("0x"):
                                    actual = "0x" + keccak(bytes.fromhex(code[2:])).hex()
                                    require(actual == code_hash, f"{case_id}: codeHash does not match code bytes in {trace['path']}")
                                    code_hash_fields_with_code += 1
                        for child in value.values():
                            inspect_code_hashes(child)
                    elif isinstance(value, list):
                        for child in value:
                            inspect_code_hashes(child)

                inspect_code_hashes(record.get("result"))
                kind = record.get("kind")
                request = record.get("request") or {}
                require(request.get("block_number") == row.get("block_number"), f"{case_id}: trace request is for the wrong block")
                require("error" not in record.get("result", {}), f"{case_id}: captured RPC result contains an error")
                if kind == "debug_traceBlockByNumber_prestate_diff":
                    traced_hashes = [item.get("txHash", "").lower() for item in record.get("result", [])]
                    require(traced_hashes == block_hashes, f"{case_id}: block trace transaction hashes/order differ from bundled block")
                    verified_block_trace_count += 1
                elif kind in {"debug_traceCall_state_diff", "debug_traceCall_js_tracer"}:
                    tx_hash = (request.get("transaction") or {}).get("hash", "").lower()
                    require(tx_hash in {row.get("tx_a", "").lower(), row.get("tx_b", "").lower()}, f"{case_id}: traceCall is not for the pinned pair")
                    verified_call_trace_count += 1
                trace_count += 1

        compat = read_json(case_dir / "compatibility-normalization.json")
        require(compat.get("status") == "T_RACE_COMMAND_COMPLETED", f"{case_id}: compatibility adapter did not complete")
        for key in (
            "code_hash_fields_removed",
            "code_hash_values_verified_against_code",
            "gas_filter_absent_balance_fields_skipped",
            "gas_filter_balance_fields_removed",
            "canonical_balance_deltas_used_for_affordability",
            "debug_call_vs_block_balance_delta_disagreements",
            "state_override_storage_values_padded",
        ):
            compat_totals[key] += int(compat.get(key, 0))

        for key, value in (row.get("properties") or {}).items():
            if value == "True" or value is True:
                property_true[key] += 1
            elif value == "False" or value is False:
                property_false[key] += 1

    require(len(rows) == manifest.get("completed_cases"), "final row count is inconsistent")
    expected_counts = manifest.get("t_race_result_counts", {})
    require(dict(results) == expected_counts, "computed outcome counts differ from manifest")
    expected_strata = manifest.get("by_stratum", {})
    computed_strata = {name: {"cases": sum(counts.values()), "completed": sum(counts.values()), "results": dict(counts)} for name, counts in strata.items()}
    require(computed_strata == expected_strata, "computed stratum counts differ from manifest")
    require(compat_totals["code_hash_values_verified_against_code"] == code_hash_fields_with_code, "adapter codeHash verification count differs from captured trace audit")
    require(compat_totals["code_hash_fields_removed"] == code_hash_fields_with_code + zero_code_hash_fields_without_code, "removed codeHash count differs from captured trace audit")

    audit = {
        "schema_version": 1,
        "run_id": run_id,
        "status": "PASS" if not failures else "FAIL",
        "manifest_path": manifest_path.relative_to(ROOT).as_posix(),
        "manifest_sha256": sha256(manifest_path),
        "audit_script_sha256": sha256(Path(__file__)),
        "results_jsonl_sha256": sha256(result_path),
        "summary_csv_sha256": sha256(summary_path),
        "case_snapshot_sha256": sha256(snapshot_path),
        "structural_input_sha256": sha256(structural_path),
        "compatibility_adapter_sha256": sha256(adapter_path),
        "planned_cases": manifest.get("planned_cases"),
        "audited_cases": len(rows),
        "attempt_status_counts": dict(attempts),
        "t_race_result_counts": dict(results),
        "approximately_tod_counts": dict(approximate_tod_counts),
        "overall_tod_counts": dict(overall_tod_counts),
        "by_stratum": computed_strata,
        "property_true_counts": dict(property_true),
        "property_false_counts": dict(property_false),
        "compatibility_adapter_totals": dict(compat_totals),
        "captured_trace_file_count": trace_count,
        "verified_block_trace_count": verified_block_trace_count,
        "verified_trace_call_count": verified_call_trace_count,
        "code_hash_fields_with_code": code_hash_fields_with_code,
        "zero_code_hash_fields_without_code": zero_code_hash_fields_without_code,
        "nonzero_code_hash_fields_without_code": nonzero_code_hash_fields_without_code,
        "verified_output_file_count": output_file_count,
        "failures": failures,
    }
    output_path = args.output or ROOT / "data" / "manifests" / f"{run_id}-audit.json"
    if not output_path.is_absolute():
        output_path = ROOT / output_path
    output_path.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": audit["status"], "audited_cases": len(rows), "results": dict(results), "trace_files": trace_count, "output": output_path.relative_to(ROOT).as_posix(), "failures": failures}, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
