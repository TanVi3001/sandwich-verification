"""Run pinned T-RACE, one pilot pair per process, with auditable checkpoints."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = Path("data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl")
DEFAULT_STRUCTURAL = Path("data/manifests/remeasuring-structural-pilot-20261028T140317778696Z.jsonl")
T_RACE_COMMIT = "0bab1e907c0c70a01473c0201fd460851cfeeea9"
TOD_CHECKER_COMMIT = "94b9b4ebb37ad110a3befcf9776dc3abcc82a618"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def endpoint_origin(url: str) -> str:
    parsed = urlsplit(url)
    if not parsed.scheme or not parsed.hostname:
        return "configured-endpoint-redacted"
    port = f":{parsed.port}" if parsed.port else ""
    return f"{parsed.scheme}://{parsed.hostname}{port}"


def load_input_rows(case_snapshot: Path, structural_results: Path) -> list[dict]:
    cases = [json.loads(line) for line in case_snapshot.read_text(encoding="utf-8").splitlines() if line.strip()]
    structures = [json.loads(line) for line in structural_results.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(cases) != 30 or len(structures) != 30:
        raise ValueError(f"Expected 30 locked pilot cases and 30 structural rows; got {len(cases)} and {len(structures)}")
    case_by_id = {row["case_id"]: row for row in cases}
    structure_by_id = {row["case_id"]: row for row in structures}
    if len(case_by_id) != 30 or set(case_by_id) != set(structure_by_id):
        raise ValueError("Case snapshot and structural baseline rows do not have the same 30 unique case IDs")

    inputs = []
    for case_id in sorted(case_by_id):
        pilot = case_by_id[case_id]
        structure = structure_by_id[case_id]
        bundle = ROOT / pilot["bundle"]
        source_manifest = read_json(bundle / "manifest.json")
        resolved_path = bundle / "resolved_case.json"
        block_path = bundle / "block.json"
        resolved = read_json(resolved_path)
        block = read_json(block_path)
        if source_manifest.get("case_id") != case_id:
            raise ValueError(f"{case_id}: bundle manifest case ID mismatch")
        for path in (resolved_path, block_path):
            expected = source_manifest.get("files", {}).get(path.name)
            if not expected or sha256(path) != expected:
                raise ValueError(f"{case_id}: checksum mismatch for source {path.name}")

        front_hash = structure["front_tx"].lower()
        victim_hash = structure["victim_tx"].lower()
        if not structure.get("selected_pilot_triple") or not structure.get("structural_match"):
            raise ValueError(f"{case_id}: case is not an eligible selected structural triple")
        if front_hash != resolved["suspected_attacker_txs"][0].lower() or victim_hash != resolved["victim_tx"].lower():
            raise ValueError(f"{case_id}: pilot front/victim differs from resolved case roles")
        block_hashes = [tx["hash"].lower() for tx in block["transactions"]]
        try:
            front_index, victim_index = block_hashes.index(front_hash), block_hashes.index(victim_hash)
        except ValueError as error:
            raise ValueError(f"{case_id}: front/victim transaction is absent from bundled block") from error
        if front_index >= victim_index:
            raise ValueError(f"{case_id}: selected front does not precede victim")
        back_hash = structure["back_tx"].lower()
        if back_hash != resolved["suspected_attacker_txs"][1].lower():
            raise ValueError(f"{case_id}: structural back transaction differs from resolved suspect role")
        try:
            back_index = block_hashes.index(back_hash)
        except ValueError as error:
            raise ValueError(f"{case_id}: selected back transaction is absent from bundled block") from error
        if structure.get("transaction_indices") != [front_index, victim_index, back_index]:
            raise ValueError(f"{case_id}: structural transaction indices disagree with bundled block order")

        scope_path = ROOT / "data" / "manifests" / f"{case_id}.scope.json"
        scope = read_json(scope_path)
        original_run = ROOT / pilot["original_run"]
        original_report_path = original_run / "report.json"
        original_manifest_path = original_run / "manifest.json"
        original_case_path = original_run / "case.json"
        witness_path = original_run / "state-witness.json"
        original_report = read_json(original_report_path)
        original_manifest = read_json(original_manifest_path)
        original_case = read_json(original_case_path)
        if (original_report.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
                or not (original_report.get("original_comparison") or {}).get("matched")):
            raise ValueError(f"{case_id}: exact original replay is not matched")
        if (original_manifest.get("report_sha256") != sha256(original_report_path)
                or original_manifest.get("case_sha256") != sha256(original_case_path)
                or original_manifest.get("witness_sha256") != sha256(witness_path)
                or Path(original_manifest.get("source_bundle", "")).resolve() != bundle.resolve()
                or original_case.get("bundle_manifest_sha256") != sha256(bundle / "manifest.json")):
            raise ValueError(f"{case_id}: original replay artifact checksum gate failed")
        if (scope.get("scope_verified") is not True
                or scope.get("block_hash", "").lower() != resolved["block_hash"].lower()
                or scope.get("parent_hash", "").lower() != resolved["parent_hash"].lower()):
            raise ValueError(f"{case_id}: scope sidecar is missing or does not match the pinned block")

        inputs.append({
            "case_id": case_id,
            "block_number": resolved["block_number"],
            "block_hash": resolved["block_hash"],
            "parent_hash": resolved["parent_hash"],
            "stratum": structure["stratum"],
            "tx_a": front_hash,
            "tx_a_index": front_index,
            "tx_b": victim_hash,
            "tx_b_index": victim_index,
            "tx_c": back_hash,
            "tx_c_index": back_index,
            "bundle": rel(bundle),
            "bundle_manifest_sha256": sha256(bundle / "manifest.json"),
            "scope_manifest": rel(scope_path),
            "scope_manifest_sha256": sha256(scope_path),
            "original_run": rel(original_run),
            "original_report_sha256": sha256(original_report_path),
            "original_manifest_sha256": sha256(original_manifest_path),
            "original_witness_sha256": sha256(witness_path),
        })
    return inputs


def parse_one_result(run_dir: Path) -> tuple[str | None, dict | None, dict | None]:
    result_path = run_dir / "tod_check.csv"
    details_path = run_dir / "tod_check_details.jsonl"
    properties_path = run_dir / "tod_properties.csv"
    if not result_path.is_file():
        return None, None, None
    with result_path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 1:
        return None, None, None
    details = None
    if details_path.is_file() and details_path.stat().st_size:
        details = json.loads(details_path.read_text(encoding="utf-8").splitlines()[0])
    properties = None
    if properties_path.is_file():
        with properties_path.open(encoding="utf-8", newline="") as stream:
            property_rows = list(csv.DictReader(stream))
        if property_rows:
            properties = property_rows[0]
    return rows[0].get("result"), details, properties


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-snapshot", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--structural-results", type=Path, default=DEFAULT_STRUCTURAL)
    parser.add_argument("--t-race-python", type=Path, default=Path("data/raw/lechners_t_race/.venv/Scripts/python.exe"))
    parser.add_argument("--provider", default="https://eth.drpc.org")
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args()

    case_snapshot = (ROOT / args.case_snapshot).resolve() if not args.case_snapshot.is_absolute() else args.case_snapshot.resolve()
    structural_results = (ROOT / args.structural_results).resolve() if not args.structural_results.is_absolute() else args.structural_results.resolve()
    t_race_python = (ROOT / args.t_race_python).resolve() if not args.t_race_python.is_absolute() else args.t_race_python.resolve()
    if not t_race_python.is_file():
        raise FileNotFoundError(f"Pinned T-RACE Python environment not found: {t_race_python}")

    run_id = args.run_id or "lechner-tod-pilot-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_root = ROOT / "artifacts" / "runs" / run_id
    raw_root = ROOT / "data" / "raw" / run_id
    case_input_root = raw_root / "candidate-pairs"
    trace_root = raw_root / "traces"
    run_root.mkdir(parents=True, exist_ok=False)
    case_input_root.mkdir(parents=True, exist_ok=True)
    trace_root.mkdir(parents=True, exist_ok=True)

    inputs = load_input_rows(case_snapshot, structural_results)
    input_pairs_path = case_input_root / "pairs.jsonl"
    write_jsonl(input_pairs_path, inputs)
    snapshot_sha = sha256(case_snapshot)
    structural_sha = sha256(structural_results)
    adapter_path = ROOT / "scripts" / "run_lechner_t_race.py"
    start_manifest = {
        "schema_version": 1,
        "run_id": run_id,
        "status": "RUNNING",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": "pinned T-RACE; one front/victim pair per isolated process; tod_method=overall",
        "t_race_commit": T_RACE_COMMIT,
        "tod_checker_commit": TOD_CHECKER_COMMIT,
        "compatibility_adapter": rel(adapter_path),
        "compatibility_adapter_sha256": sha256(adapter_path),
        "provider_origin": endpoint_origin(args.provider),
        "case_snapshot": rel(case_snapshot),
        "case_snapshot_sha256": snapshot_sha,
        "structural_input": rel(structural_results),
        "structural_input_sha256": structural_sha,
        "pair_input_path": rel(input_pairs_path),
        "pair_input_sha256": sha256(input_pairs_path),
        "planned_cases": len(inputs),
        "case_ids": [row["case_id"] for row in inputs],
        "request_timeout_seconds_per_case": args.timeout_seconds,
    }
    manifest_path = ROOT / "data" / "manifests" / f"{run_id}.json"
    results_path = ROOT / "data" / "manifests" / f"{run_id}.jsonl"
    summary_path = ROOT / "data" / "manifests" / f"{run_id}.csv"
    manifest_path.write_text(json.dumps(start_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    wrapper = ROOT / "scripts" / "run_lechner_t_race.py"
    result_rows = []
    for ordinal, case in enumerate(inputs, start=1):
        case_id = case["case_id"]
        pair_csv = case_input_root / f"{case_id}.csv"
        pair_csv.write_text(f"tx_a,tx_b\n{case['tx_a']},{case['tx_b']}\n", encoding="utf-8", newline="")
        run_dir = run_root / case_id
        capture_dir = trace_root / case_id
        compat_report = run_dir / "compatibility-normalization.json"
        run_dir.mkdir(parents=True)
        command = [
            str(t_race_python), str(wrapper),
            "--compat-report", str(compat_report),
            "--trace-capture-dir", str(capture_dir),
            "--provider", args.provider,
            "--base-dir", str(run_dir),
            "--max-workers", "1",
            "check",
            "--tod-candidates-csv", str(pair_csv),
            "--tod-method", "overall",
        ]
        started = datetime.now(timezone.utc)
        timed_out = False
        try:
            completed = subprocess.run(
                command,
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=args.timeout_seconds,
                check=False,
            )
            return_code = completed.returncode
            stdout, stderr = completed.stdout, completed.stderr
        except subprocess.TimeoutExpired as error:
            timed_out = True
            return_code = None
            stdout = error.stdout.decode("utf-8", errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
            stderr = error.stderr.decode("utf-8", errors="replace") if isinstance(error.stderr, bytes) else (error.stderr or "")
        (run_dir / "console.stdout.txt").write_text(stdout, encoding="utf-8")
        (run_dir / "console.stderr.txt").write_text(stderr, encoding="utf-8")

        outcome, details, properties = parse_one_result(run_dir)
        if timed_out:
            attempt_status = "TIMEOUT"
        elif return_code != 0:
            attempt_status = "PROCESS_FAILED"
        elif outcome in {"TOD", "not TOD", "replay diverged", "insufficient ether replay detected", "insufficient ether replay error"}:
            attempt_status = "COMPLETED"
        elif outcome == "error":
            attempt_status = "METHOD_ERROR"
        else:
            attempt_status = "NO_RESULT"

        output_files = {}
        for path in sorted(run_dir.iterdir()):
            if path.is_file():
                output_files[path.name] = {"sha256": sha256(path), "bytes": path.stat().st_size}
        capture_files = []
        if capture_dir.exists():
            for path in sorted(capture_dir.glob("*.json.gz")):
                capture_files.append({"path": rel(path), "sha256": sha256(path), "bytes": path.stat().st_size})
        case_manifest = {
            "run_id": run_id,
            **case,
            "pair_csv": rel(pair_csv),
            "pair_csv_sha256": sha256(pair_csv),
            "run_directory": rel(run_dir),
            "attempt_status": attempt_status,
            "t_race_result": outcome,
            "details": details,
            "properties": properties,
            "process_return_code": return_code,
            "started_at_utc": started.isoformat(),
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "captured_trace_files": capture_files,
            "output_files": output_files,
        }
        run_manifest_path = run_dir / "case-manifest.json"
        run_manifest_path.write_text(json.dumps(case_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        case_manifest["case_manifest_sha256"] = sha256(run_manifest_path)
        result_rows.append(case_manifest)
        write_jsonl(results_path, result_rows)
        print(json.dumps({
            "case": ordinal,
            "total": len(inputs),
            "case_id": case_id,
            "attempt_status": attempt_status,
            "result": outcome,
            "captured_trace_files": len(capture_files),
        }), flush=True)

        start_manifest["completed_cases"] = len(result_rows)
        start_manifest["latest_case_id"] = case_id
        start_manifest["latest_attempt_status"] = attempt_status
        start_manifest["results_jsonl_sha256"] = sha256(results_path)
        manifest_path.write_text(json.dumps(start_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    fields = [
        "case_id", "block_number", "stratum", "tx_a", "tx_a_index", "tx_b", "tx_b_index", "tx_c", "tx_c_index",
        "attempt_status", "t_race_result", "approximately_tod", "overall_tod",
        "attacker_gain_and_victim_loss", "attacker_gain_and_victim_loss_approximation",
        "run_directory", "case_manifest_sha256",
    ]
    with summary_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in result_rows:
            detail = row.get("details") or {}
            td = detail.get("details") or {}
            props = row.get("properties") or {}
            writer.writerow({
                "case_id": row["case_id"], "block_number": row["block_number"], "stratum": row["stratum"],
                "tx_a": row["tx_a"], "tx_a_index": row["tx_a_index"], "tx_b": row["tx_b"], "tx_b_index": row["tx_b_index"],
                "tx_c": row["tx_c"], "tx_c_index": row["tx_c_index"],
                "attempt_status": row["attempt_status"], "t_race_result": row.get("t_race_result"),
                "approximately_tod": td.get("approximately TOD"), "overall_tod": td.get("overall TOD"),
                "attacker_gain_and_victim_loss": props.get("attacker_gain_and_victim_loss"),
                "attacker_gain_and_victim_loss_approximation": props.get("attacker_gain_and_victim_loss_approximation"),
                "run_directory": row["run_directory"], "case_manifest_sha256": row["case_manifest_sha256"],
            })

    outcome_counts = {}
    by_stratum = {}
    for row in result_rows:
        outcome_counts[row["t_race_result"] or "NO_RESULT"] = outcome_counts.get(row["t_race_result"] or "NO_RESULT", 0) + 1
        group = by_stratum.setdefault(row["stratum"], {"cases": 0, "completed": 0, "results": {}})
        group["cases"] += 1
        group["completed"] += int(row["attempt_status"] == "COMPLETED")
        group_result = row["t_race_result"] or "NO_RESULT"
        group["results"][group_result] = group["results"].get(group_result, 0) + 1
    all_attempts_complete = len(result_rows) == len(inputs)
    all_pair_outcomes_classified = all(row["attempt_status"] == "COMPLETED" for row in result_rows)
    status = "COMPLETE" if all_attempts_complete and all_pair_outcomes_classified else (
        "COMPLETE_WITH_CASE_ERRORS" if all_attempts_complete else "PARTIAL"
    )
    start_manifest.update({
        "status": status,
        "completed_cases": len(result_rows),
        "all_pair_outcomes_classified": all_attempts_complete and all_pair_outcomes_classified,
        "attempt_status_counts": {key: sum(row["attempt_status"] == key for row in result_rows) for key in sorted({row["attempt_status"] for row in result_rows})},
        "t_race_result_counts": outcome_counts,
        "by_stratum": by_stratum,
        "results_jsonl": rel(results_path),
        "results_jsonl_sha256": sha256(results_path),
        "summary_csv": rel(summary_path),
        "summary_csv_sha256": sha256(summary_path),
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "interpretation_limit": "T-RACE TOD is transaction-order dependence for a pair, not a sandwich classification, ownership result, or same-intervention remove-suspects baseline.",
    })
    manifest_path.write_text(json.dumps(start_manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"run_id": run_id, "status": start_manifest["status"], "results": outcome_counts, "by_stratum": by_stratum}), flush=True)
    return 0 if start_manifest["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
