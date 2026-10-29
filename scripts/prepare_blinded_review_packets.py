"""Build source-blinded, role-unlabeled reviewer packets for feasibility cases.

This prepares packets only. It does not produce human labels, and the small
external-candidate feasibility set is not a confirmatory holdout.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs" / "labeling-protocol-2026-10.md"
DEFAULT_OUTPUT = ROOT / "data" / "research" / "holdout-2026-10" / "review-packets-20261029-v1"

CASES = [
    {
        "case_id": "RIS_d1b229219c1d_72678b9b",
        "bundle": ROOT / "data/raw/20261028T174006632122Z_RIS_d1b229219c1d_72678b9b_697e1b30",
        "scope": ROOT / "data/manifests/RIS_d1b229219c1d_72678b9b.scope.json",
        "witness": ROOT / "data/raw/rolling-expanded-screen-20261028T173920Z_token_scope/RIS_d1b229219c1d_72678b9b.witness.json",
        "stratum": "adjacent",
        "arm": "external_candidate",
    },
    {
        "case_id": "RIS_b69dd83c9927_2ad9b21f",
        "bundle": ROOT / "data/raw/20261028T180213505194Z_RIS_b69dd83c9927_2ad9b21f_25e1f762",
        "scope": ROOT / "data/manifests/holdout-external-shard2-20261029-20261028T175811Z-scope.jsonl",
        "witness": ROOT / "data/raw/holdout-external-shard2-20261029-20261028T175811Z/RIS_b69dd83c9927_2ad9b21f.witness.json",
        "stratum": "disagreement_revert_ambiguous",
        "arm": "external_candidate",
    },
]

AXES: dict[str, str] = {
    "scope": "IN_SCOPE | OUT_OF_SCOPE | UNKNOWN",
    "structure": "PATTERN_MATCH | PATTERN_MISMATCH | UNKNOWN",
    "account_entity_linkage": "SAME_SIGNING_ACCOUNT | ENTITY_LINK_SUPPORTED | NO_LINK_EVIDENCE | UNKNOWN",
    "asset_flow": "ROUND_TRIP_COMPLETE | ROUND_TRIP_INCOMPLETE | UNKNOWN",
    "net_economics": "POSITIVE_NET | NONPOSITIVE_NET | UNVALUED",
    "victim_effect": "HARM_SUPPORTED | NO_HARM_SUPPORTED | NOT_COMPARABLE | UNKNOWN",
    "composite_conclusion": "SANDWICH_CONFIRMED | STRUCTURAL_CANDIDATE | NOT_CONFIRMED | INCONCLUSIVE | OUT_OF_SCOPE",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scope_evidence(case: dict[str, Any]) -> dict[str, Any]:
    scope_path: Path = case["scope"]
    if scope_path.suffix == ".jsonl":
        rows = [json.loads(line) for line in scope_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        raw = next(row for row in rows if row.get("case_id") == case["case_id"])
    else:
        raw = load_json(scope_path)
    if isinstance(raw, list):
        raw = next(row for row in raw if row.get("case_id") == case["case_id"])
    if "assessment" in raw:
        evidence = raw.get("evidence", {}).get("details", {})
    else:
        evidence = raw.get("evidence", {})
    excluded = {
        "case_id", "source_event_id", "source_sha256", "source_arm", "stratum",
        "gate_status", "reason_codes", "note", "partial_witness_path",
        "partial_witness_sha256", "witness_path", "witness_sha256",
        "scope_result_path", "scope_result_sha256", "scope_run_path", "scope_run_sha256",
    }
    return {key: value for key, value in evidence.items() if key not in excluded}


def transaction_hashes(bundle: Path) -> tuple[list[str], dict[str, Any]]:
    resolved = load_json(bundle / "resolved_case.json")
    focus = [resolved["victim_tx"], *resolved["suspected_attacker_txs"]]
    block = load_json(bundle / "block.json")
    observed = {tx.get("hash") for tx in block.get("transactions", []) if isinstance(tx, dict)}
    if not set(focus).issubset(observed):
        raise ValueError(f"focus transaction missing from block in {bundle}")
    return focus, resolved


def build_packet(case: dict[str, Any], blind_id: str, reviewer: str, case_seed: int, destination: Path) -> dict[str, Any]:
    bundle: Path = case["bundle"]
    focus, resolved = transaction_hashes(bundle)
    destination.mkdir(parents=True)
    raw_dir = destination / "primary-evidence"
    raw_dir.mkdir()

    for filename in ("block.json", "parent.json", "chain_id.json", "client_version.json"):
        shutil.copy2(bundle / filename, raw_dir / filename)
    shutil.copy2(PROTOCOL, destination / "protocol-v1.md")

    with (raw_dir / "receipts.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for receipt_file in sorted(bundle.glob("prefix_receipt_*.json")):
            stream.write(json.dumps(load_json(receipt_file), sort_keys=True) + "\n")

    shutil.copy2(case["witness"], raw_dir / "parent-state-witness.json")
    focus_order = list(focus)
    random.Random(case_seed).shuffle(focus_order)
    packet = {
        "blind_case_id": blind_id,
        "reviewer_id": reviewer,
        "protocol_version": "v1",
        "protocol_sha256": sha256(PROTOCOL),
        "review_scope": "Independently adjudicate the seven protocol axes using only this packet and cited primary evidence.",
        "candidate_source": "WITHHELD",
        "candidate_source_label": "WITHHELD",
        "project_prediction": "WITHHELD",
        "project_replay_or_counterfactual_results": "WITHHELD",
        "nonce_dependency_result": "WITHHELD",
        "candidate_transaction_hashes_unordered": focus_order,
        "block_reference": {
            "chain_id": resolved["chain_id"],
            "block_number": resolved["block_number"],
            "block_hash": resolved["block_hash"],
            "parent_hash": resolved["parent_hash"],
            "transaction_count": resolved["prefix_length"],
        },
        "scope_primary_evidence": scope_evidence(case),
        "known_packet_limitations": [
            "The candidate transaction hashes are supplied as an unordered set; no role is assigned to any hash.",
            "Public on-chain identifiers can make source recognition possible; reviewers must not search candidate-source labels or detector outputs before locking their form.",
            "Reviewers must mark missing asset-flow, valuation, cost, or matched-branch evidence as UNKNOWN, UNVALUED, or INCONCLUSIVE under protocol v1.",
        ],
    }
    packet_path = destination / "packet.json"
    packet_path.write_text(json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    with (destination / "annotation.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["blind_case_id", "reviewer_id", "reviewed_at_utc", "axis", "allowed_values", "label", "evidence_reference", "unknown_reason", "notes"],
        )
        writer.writeheader()
        for axis, allowed in AXES.items():
            writer.writerow({
                "blind_case_id": blind_id,
                "reviewer_id": reviewer,
                "reviewed_at_utc": "",
                "axis": axis,
                "allowed_values": allowed,
                "label": "",
                "evidence_reference": "",
                "unknown_reason": "",
                "notes": "",
            })

    readme = f"""# Blinded review packet — {blind_id}

Reviewer: `{reviewer}`  
Protocol: v1, SHA-256 `{sha256(PROTOCOL)}`

This is a **feasibility annotation packet**, not a powered confirmatory holdout. The candidate source, source labels, stratum, project predictions, original replay results, intervention result, and nonce-dependency result are withheld. The transaction hashes are an unordered set and no roles are assigned.

Use only `packet.json`, `primary-evidence/`, and the frozen protocol. Fill `annotation.csv` independently, cite evidence, preserve `UNKNOWN`/`UNVALUED` where required, and do not coordinate with the other reviewer. Do not overwrite this template after submission; return a copy with reviewer ID, UTC timestamp, and SHA-256 recorded by the custodian.

The raw public chain identifiers may allow source recognition. Do not search candidate-source labels or project outputs before locking the form. A label is not a finding of human intent or ownership.
"""
    (destination / "README.md").write_text(readme, encoding="utf-8")
    files = sorted(path for path in destination.rglob("*") if path.is_file())
    return {
        "blind_case_id": blind_id,
        "reviewer_id": reviewer,
        "source_case_id": case["case_id"],
        "source_arm": case["arm"],
        "source_stratum": case["stratum"],
        "source_block_number": resolved["block_number"],
        "source_block_hash": resolved["block_hash"],
        "review_packet_path": str(destination.relative_to(ROOT)).replace("\\", "/"),
        "packet_files": {str(path.relative_to(destination)).replace("\\", "/"): sha256(path) for path in files},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--cases-file", type=Path,
                        help="JSON object with a cases list for additional reviewed cases")
    parser.add_argument("--only-supplied-cases", action="store_true",
                        help="when using --cases-file, omit the built-in feasibility cases")
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    if output.exists() and any(output.iterdir()):
        raise SystemExit(f"Refusing to overwrite non-empty review packet directory: {output}")
    if args.only_supplied_cases and not args.cases_file:
        raise SystemExit("--only-supplied-cases requires --cases-file")
    cases = [] if args.only_supplied_cases else list(CASES)
    cases_file = None
    if args.cases_file:
        cases_file = args.cases_file if args.cases_file.is_absolute() else ROOT / args.cases_file
        cases_file = cases_file.resolve()
        supplied = load_json(cases_file)
        additional = supplied.get("cases") if isinstance(supplied, dict) else None
        if not isinstance(additional, list):
            raise SystemExit("--cases-file must contain a JSON object with a cases list")
        for raw_case in additional:
            if not isinstance(raw_case, dict):
                raise SystemExit("Each additional case must be a JSON object")
            case = dict(raw_case)
            for field in ("bundle", "scope", "witness"):
                if not isinstance(case.get(field), str):
                    raise SystemExit(f"Additional case is missing a string {field} path")
                path = Path(case[field])
                case[field] = (path if path.is_absolute() else ROOT / path).resolve()
                if not case[field].is_file() and not case[field].is_dir():
                    raise SystemExit(f"Additional case {field} path does not exist")
            for field in ("case_id", "stratum", "arm"):
                if not isinstance(case.get(field), str) or not case[field]:
                    raise SystemExit(f"Additional case is missing {field}")
            cases.append(case)
        case_ids = [case["case_id"] for case in cases]
        if len(case_ids) != len(set(case_ids)):
            raise SystemExit("Case IDs must be unique across the packet set")
    output.mkdir(parents=True, exist_ok=True)
    protocol_hash = sha256(PROTOCOL)
    reviewer_dirs = {"reviewer-a": "R-A", "reviewer-b": "R-B"}
    key: dict[str, Any] = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_sha256": protocol_hash,
        "warning": "CUSTODIAN KEY — DO NOT SHARE WITH REVIEWERS BEFORE BOTH INITIAL FORMS ARE LOCKED.",
        "reviewers": {},
    }
    packet_records: list[dict[str, Any]] = []
    seed = random.SystemRandom().randrange(0, 2**63)
    for reviewer_index, (reviewer_dir, reviewer_id) in enumerate(reviewer_dirs.items()):
        reviewer_key = []
        for index, case in enumerate(cases):
            blind_id = uuid.uuid4().hex[:10].upper()
            packet_dir = output / reviewer_dir / blind_id
            record = build_packet(case, blind_id, reviewer_id, seed + reviewer_index * 100 + index, packet_dir)
            packet_records.append(record)
            reviewer_key.append({
                "blind_case_id": blind_id,
                "source_case_id": case["case_id"],
                "source_arm": case["arm"],
                "stratum": case["stratum"],
                "block_number": record["source_block_number"],
                "block_hash": record["source_block_hash"],
                "unordered_candidate_transactions": transaction_hashes(case["bundle"])[0],
            })
        key["reviewers"][reviewer_id] = reviewer_key

    (output / "CUSTODIAN_ONLY_KEY.json").write_text(json.dumps(key, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (output / "packet-checksums.json").write_text(json.dumps({
        "protocol_sha256": protocol_hash,
        "cases_file": str(cases_file.relative_to(ROOT)).replace("\\", "/") if cases_file else None,
        "cases_file_sha256": sha256(cases_file) if cases_file else None,
        "case_ids": [case["case_id"] for case in cases],
        "packets": packet_records,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (output / "README.md").write_text(
        "# Feasibility annotation packets\n\n"
        f"This folder contains role-unlabeled candidate packets for {len(cases)} feasibility case(s). It is not a power-qualified holdout. Send `reviewer-a/` and `reviewer-b/` separately to two different people; **never send `CUSTODIAN_ONLY_KEY.json` or `packet-checksums.json` with the source mapping to reviewers**. The same case has unrelated blind IDs in each folder. Freeze and hash the protocol before review; preserve each returned form unchanged.\n",
        encoding="utf-8",
    )
    print(json.dumps({"output": str(output), "protocol_sha256": protocol_hash, "packet_count": len(packet_records), "custodian_key": str(output / "CUSTODIAN_ONLY_KEY.json")}, indent=2))


if __name__ == "__main__":
    main()
