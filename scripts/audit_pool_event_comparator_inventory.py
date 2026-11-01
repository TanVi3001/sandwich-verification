"""Inventory proof-backed pool-event comparisons and verify their recorded inputs."""

from __future__ import annotations

import hashlib
import json
import argparse
import os
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = ROOT / "data" / "manifests"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def comparison_files() -> list[tuple[Path, dict[str, Any]]]:
    rows = []
    for path in sorted(MANIFESTS.glob("*.json")):
        if "pool-event" not in path.name or not any(
            marker in path.name for marker in ("comparison", "exploratory", "comparator")
        ):
            continue
        document = read_json(path)
        if document is None or not isinstance(document.get("comparison"), dict):
            continue
        parent = document.get("parent_reserves")
        if (
            document.get("status") != "PROOF_BACKED_EXPLORATORY_EXCLUDED"
            or not isinstance(parent, dict)
            or parent.get("proof_verified") is not True
        ):
            continue
        rows.append((path, document))
    return rows


def version_rank(path: Path) -> int:
    match = re.search(r"-v(\d+)\.json$", path.name)
    return int(match.group(1)) if match else 0


def candidate_input_paths(case_ids: set[str]) -> list[Path]:
    paths = list(MANIFESTS.rglob("*.json")) + list(MANIFESTS.rglob("*.jsonl"))
    paths += list((ROOT / "artifacts" / "runs").rglob("*.json"))
    paths += list((ROOT / "artifacts" / "runs").rglob("*.jsonl"))
    raw_root = ROOT / "data" / "raw"
    for directory, _, filenames in os.walk(raw_root):
        if any(case_id in directory for case_id in case_ids):
            paths.extend(
                Path(directory) / name for name in filenames
                if name.endswith((".json", ".jsonl"))
            )
        elif "eth_getProof.json" in filenames:
            paths.append(Path(directory) / "eth_getProof.json")
    research_root = ROOT / "data" / "research"
    if research_root.exists():
        for directory, _, filenames in os.walk(research_root):
            if any(case_id in directory for case_id in case_ids):
                paths.extend(
                    Path(directory) / name for name in filenames
                    if name.endswith((".json", ".jsonl"))
                )
    paths.append(ROOT / "scripts" / "compare_pool_event_baseline.py")
    return [path for path in paths if path.is_file()]


def add_historical_script_hashes(index: dict[str, list[str]]) -> None:
    command = ["git", "log", "--format=%H", "--", "scripts/compare_pool_event_baseline.py"]
    revisions = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout.splitlines()
    for revision in revisions:
        blob = subprocess.run(
            ["git", "show", f"{revision}:scripts/compare_pool_event_baseline.py"],
            cwd=ROOT,
            check=False,
            capture_output=True,
        )
        if blob.returncode == 0:
            digest = hashlib.sha256(blob.stdout).hexdigest()
            index.setdefault(digest, []).append(f"git:{revision}:scripts/compare_pool_event_baseline.py")


def parent_proof_status(document: dict[str, Any]) -> tuple[bool, str | None]:
    parent = document["parent_reserves"]
    metadata = parent.get("proof_metadata")
    if not isinstance(metadata, dict):
        return False, "PROOF_METADATA_MISSING"
    expected = str(metadata.get("proof_sha256", "")).lower()
    proof_ref = metadata.get("proof_artifact")
    if len(expected) != 64 or not isinstance(proof_ref, str):
        return False, "PROOF_REFERENCE_OR_CHECKSUM_MISSING"
    proof_path = Path(proof_ref.replace("\\", "/"))
    if not proof_path.is_absolute():
        proof_path = ROOT / proof_path
    if not proof_path.is_file():
        return False, "PROOF_FILE_MISSING"
    return sha256(proof_path) == expected, str(proof_path.resolve().relative_to(ROOT))


def linked_original_report_matches(
    input_checks: dict[str, Any], case_document: dict[str, Any]
) -> bool:
    sources = (input_checks.get("original_report") or {}).get("matching_sources", [])
    case_sources = (input_checks.get("case") or {}).get("matching_sources", [])
    case_input = next((read_json(ROOT / source) for source in case_sources if not source.startswith("git:")), None)
    if case_input is None:
        return False
    block_hash = str(case_input.get("block_hash", "")).lower()
    parent_root = str(case_document.get("parent_state_root", "")).lower()
    for source in sources:
        if source.startswith("git:"):
            continue
        report = read_json(ROOT / source)
        if (
            report is not None
            and report.get("replay_status") == "ORIGINAL_REPLAY_MATCHED"
            and (report.get("original_comparison") or {}).get("matched") is True
            and str(report.get("block_hash", "")).lower() == block_hash
            and str(report.get("parent_state_root", "")).lower() == parent_root
        ):
            return True
    return False


def standalone_parent_proofs(comparison_case_ids: set[str]) -> list[dict[str, Any]]:
    no_pair_reasons = {
        "RPC13124205_09fe49b9": "REMOVAL_NONCE_GAP_BEFORE_VICTIM",
        "RPC14249223_d78e18b9": "ORIGINAL_VICTIM_REVERTED",
        "RPC15016908_9241c5a7": "REMOVAL_VICTIM_REVERTED_INSUFFICIENT_OUTPUT_AMOUNT",
    }
    result = []
    for path in sorted(MANIFESTS.glob("*.parent-reserves.json")):
        document = read_json(path)
        if document is None:
            continue
        case_id = document.get("case_id") or path.name.removesuffix(".parent-reserves.json")
        proof_ref = document.get("proof_artifact")
        expected = str(document.get("proof_sha256", "")).lower()
        proof_path = Path()
        candidates: list[Path] = []
        if proof_ref:
            reference = Path(str(proof_ref).replace("\\", "/"))
            candidates.append(reference if reference.is_absolute() else ROOT / reference)
            if not reference.is_absolute():
                candidates.append(path.parent / reference)
        if len(expected) == 64:
            candidates.extend((ROOT / "data" / "raw").glob("**/eth_getProof.json"))
        proof_matches = False
        for candidate in candidates:
            if candidate.is_file() and sha256(candidate) == expected:
                proof_path = candidate
                proof_matches = True
                break
        has_comparator = str(case_id) in comparison_case_ids
        result.append({
            "case_id": case_id,
            "parent_reserves_manifest": path.relative_to(ROOT).as_posix(),
            "parent_reserves_manifest_sha256": sha256(path),
            "proof_file_checksum_matches": proof_matches,
            "proof_file": proof_path.resolve().relative_to(ROOT).as_posix() if proof_matches else None,
            "paired_comparator_present": has_comparator,
            "no_pair_reason": None if has_comparator else no_pair_reasons.get(str(case_id), "REASON_NOT_CLASSIFIED"),
        })
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="optional UTF-8 JSON report path")
    args = parser.parse_args()
    files = comparison_files()
    latest: dict[str, tuple[Path, dict[str, Any]]] = {}
    variant_count: Counter[str] = Counter()
    for path, document in files:
        case_id = document.get("case_id")
        if not isinstance(case_id, str):
            continue
        variant_count[case_id] += 1
        current = latest.get(case_id)
        if current is None or (version_rank(path), path.name) > (
            version_rank(current[0]), current[0].name
        ):
            latest[case_id] = (path, document)

    index: dict[str, list[str]] = {}
    case_ids = {
        document["case_id"] for _, document in latest.values()
        if isinstance(document.get("case_id"), str)
    }
    for path in candidate_input_paths(case_ids):
        try:
            index.setdefault(sha256(path), []).append(str(path.resolve()))
        except OSError:
            continue
    add_historical_script_hashes(index)

    cases = []
    input_digest_checks = 0
    input_digest_matches = 0
    proof_count = 0
    original_match_count = 0
    original_report_status_count = 0
    confirmatory_count = 0
    for case_id, (path, document) in sorted(latest.items()):
        input_checks = {}
        for label, expected in (document.get("inputs_sha256") or {}).items():
            if expected is None:
                continue
            input_digest_checks += 1
            found = str(expected).lower() in index
            input_digest_matches += int(found)
            input_checks[label] = {
                "expected_sha256": expected,
                "source_available": found,
                "matching_sources": [
                    source if source.startswith("git:") else Path(source).relative_to(ROOT).as_posix()
                    for source in index.get(str(expected).lower(), [])
                ],
            }
        proof_ok, proof_path = parent_proof_status(document)
        proof_count += int(proof_ok)
        original = document.get("original_replay_check") or {}
        original_ok = (
            original.get("matched_original_required") is True
            and original.get("reproduced_all_observed_swap_outputs_and_sync_reserves") is True
        )
        original_match_count += int(original_ok)
        original_report_status_ok = linked_original_report_matches(input_checks, document)
        original_report_status_count += int(original_report_status_ok)
        confirmatory = document.get("confirmatory_eligible") is True
        confirmatory_count += int(confirmatory)
        comparison = document["comparison"]
        cases.append({
            "case_id": case_id,
            "artifact": path.relative_to(ROOT).as_posix(),
            "artifact_sha256": sha256(path),
            "variants_found": variant_count[case_id],
            "status": document.get("status"),
            "confirmatory_eligible": confirmatory,
            "parent_proof_verified_flag": document["parent_reserves"].get("proof_verified") is True,
            "parent_proof_file_checksum_matches": proof_ok,
            "parent_proof_file": proof_path,
            "matched_original_check": original_ok,
            "linked_original_report_status_and_anchors_match": original_report_status_ok,
            "victim_horizon": document.get("victim_horizon"),
            "comparison": comparison,
            "input_checksums": input_checks,
        })

    differences = [c for c in cases if float(c["comparison"].get("absolute_method_difference_bps_of_actual_output") or 0) != 0]
    standalone = standalone_parent_proofs(set(latest))
    summary = {
        "schema_version": "pool-event-comparator-inventory-v1",
        "case_count": len(cases),
        "comparison_manifest_variants_scanned": len(files),
        "parent_proof_file_checksum_matches": proof_count,
        "matched_original_checks": original_match_count,
        "linked_original_report_status_and_anchors_match": original_report_status_count,
        "confirmatory_eligible_cases": confirmatory_count,
        "standalone_parent_proof_manifest_count": len(standalone),
        "standalone_proof_file_checksum_matches": sum(c["proof_file_checksum_matches"] is True for c in standalone),
        "standalone_parent_proofs_without_paired_comparator": sum(c["paired_comparator_present"] is False for c in standalone),
        "input_digest_checks": input_digest_checks,
        "input_digest_matches": input_digest_matches,
        "input_digest_misses": input_digest_checks - input_digest_matches,
        "comparison_summary": {
            "exact_matches": len(cases) - len(differences),
            "nonzero_differences": len(differences),
            "material_disagreements": sum(c["comparison"].get("material_disagreement") is True for c in cases),
            "effect_direction_disagreements": sum(c["comparison"].get("effect_direction_disagrees") is True for c in cases),
            "amount_out_min_status_disagreements": sum(c["comparison"].get("amount_out_min_status_disagrees") is True for c in cases),
        },
        "cases": cases,
        "standalone_parent_proof_cases": standalone,
        "interpretation": "Inventory of saved proof-backed exploratory comparisons only. It is not a confirmatory estimate, equivalence test, sandwich label, or victim-loss/attacker-profit estimate.",
    }
    rendered = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output:
        output = args.output if args.output.is_absolute() else ROOT / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8", newline="\n")
        print(json.dumps({
            "output": output.resolve().relative_to(ROOT).as_posix(),
            "case_count": len(cases),
            "parent_proof_file_checksum_matches": proof_count,
            "matched_original_checks": original_match_count,
            "linked_original_report_status_and_anchors_match": original_report_status_count,
            "input_digest_matches": input_digest_matches,
            "input_digest_checks": input_digest_checks,
            "confirmatory_eligible_cases": confirmatory_count,
            "standalone_parent_proof_manifest_count": len(standalone),
            "standalone_proof_file_checksum_matches": sum(c["proof_file_checksum_matches"] is True for c in standalone),
            "standalone_parent_proofs_without_paired_comparator": sum(c["paired_comparator_present"] is False for c in standalone),
            "comparison_summary": summary["comparison_summary"],
        }, indent=2))
    else:
        print(rendered, end="")
    return 0 if (
        proof_count == len(cases)
        and original_match_count == len(cases)
        and original_report_status_count == len(cases)
        and len(standalone) == sum(c["proof_file_checksum_matches"] is True for c in standalone)
        and confirmatory_count == 0
        and input_digest_matches == input_digest_checks
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
