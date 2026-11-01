#!/usr/bin/env python3
"""Merge RPC candidates by shared identities, taint whole overlapping components, and sample."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_json(path: Path) -> dict:
    raw = path.read_bytes()
    if path.name.endswith(".gz"):
        raw = gzip.decompress(raw)
    return json.loads(raw)


class DSU:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, value: int) -> int:
        if self.parent[value] != value:
            self.parent[value] = self.find(self.parent[value])
        return self.parent[value]

    def union(self, left: int, right: int) -> None:
        left, right = self.find(left), self.find(right)
        if left != right:
            self.parent[right] = left


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-pool", type=Path, required=True)
    parser.add_argument("--identity-frame", type=Path, required=True)
    parser.add_argument("--direct-overlap", type=Path, required=True)
    parser.add_argument("--scan-manifest", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument(
        "--allow-unfiltered-scan", action="store_true",
        help="accept a scan with no pilot-pool prefilter; pilot taint must still be established by identity audits",
    )
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    for name in ("candidate_pool", "identity_frame", "direct_overlap", "scan_manifest"):
        path = getattr(args, name)
        setattr(args, name, path if path.is_absolute() else ROOT / path)
    for name in ("selection", "audit", "summary"):
        path = getattr(args, name)
        setattr(args, name, path if path.is_absolute() else ROOT / path)

    rows = read_jsonl(args.identity_frame)
    overlap = read_json(args.direct_overlap)
    scan = read_json(args.scan_manifest)
    if overlap.get("candidate_frame_sha256") != sha256(args.identity_frame):
        raise SystemExit("direct-overlap audit was produced from a different identity frame")
    if scan.get("candidate_pool_sha256") != sha256(args.candidate_pool):
        raise SystemExit("scanner manifest was produced from a different candidate pool")
    candidate_ids = {row["case_id"] for row in read_jsonl(args.candidate_pool)}
    if candidate_ids != {row["case_id"] for row in rows}:
        raise SystemExit("identity frame case IDs do not exactly match the scanner candidate pool")
    if len(rows) != int(overlap.get("candidate_rows", -1)):
        raise SystemExit("direct-overlap audit candidate row count does not match")
    if int(overlap.get("direct_overlap_count", -1)) != len(overlap.get("matches", [])):
        raise SystemExit("direct-overlap count does not match its recorded match rows")
    if not scan.get("block_window_sampling", {}).get("windows"):
        raise SystemExit("scanner manifest does not contain sampled windows")
    pilot_pool_exclusion_record = scan.get("pilot_pool_exclusion")
    if (isinstance(pilot_pool_exclusion_record, dict)
            and not pilot_pool_exclusion_record.get("path")
            and not pilot_pool_exclusion_record.get("sha256")
            and int(pilot_pool_exclusion_record.get("requested_pool_count", 0)) == 0):
        pilot_pool_exclusion_record = None
    pilot_pool_exclusion = pilot_pool_exclusion_record
    if not pilot_pool_exclusion and not args.allow_unfiltered_scan:
        raise SystemExit(
            "scanner manifest has no pilot pool prefilter; pass --allow-unfiltered-scan only when "
            "the identity frame contains canonical pilot-overlap checks"
        )
    if pilot_pool_exclusion and not pilot_pool_exclusion.get("sha256"):
        raise SystemExit("scanner manifest has an invalid pilot pool exclusion record")
    for source in overlap.get("sources", []):
        source_path = ROOT / source["path"]
        if not source_path.is_file() or sha256(source_path) != source["sha256"]:
            raise SystemExit(f"prior manifest missing or changed since overlap audit: {source['path']}")
    if pilot_pool_exclusion:
        exclusion_path = ROOT / Path(str(pilot_pool_exclusion["path"]).replace("\\", "/"))
        if not exclusion_path.is_file() or sha256(exclusion_path) != pilot_pool_exclusion["sha256"]:
            raise SystemExit("scanner's frozen pilot-pool exclusion input is missing or changed")

    prior = {"pool": set(), "signer": set(), "transaction": set(), "block": set()}
    for match in overlap.get("matches", []):
        kind = match.get("entity_type")
        if kind in prior:
            value = str(match.get("value", "")).lower()
            if kind == "block":
                value = str(int(value))
            prior[kind].add(value)

    def keys(row: dict) -> list[tuple[str, str]]:
        output = [("block", str(int(row["block_number"])))]
        pair = str(row.get("pair", "")).lower()
        if pair:
            output.append(("pool", pair))
        output.extend(("signer", str(item).lower()) for item in row.get("signers", []))
        output.extend(("transaction", str(item).lower()) for item in row.get("role_hashes", []))
        return output

    dsu = DSU(len(rows))
    first: dict[tuple[str, str], int] = {}
    direct_prior_by_case: dict[str, list[str]] = {}
    for index, row in enumerate(rows):
        for key in keys(row):
            if key in first:
                dsu.union(index, first[key])
            else:
                first[key] = index
        direct_prior_by_case[row["case_id"]] = [f"{kind}:{value}" for kind, value in keys(row) if value in prior[kind]]

    components: dict[int, list[int]] = defaultdict(list)
    for index in range(len(rows)):
        components[dsu.find(index)].append(index)
    groups = sorted(components.values(), key=lambda group: min(rows[i]["case_id"] for i in group))
    rng = random.Random(args.seed)
    audit_rows = []
    selections = []
    component_sizes = []
    taint_counts = Counter()
    for group in groups:
        case_ids = sorted(rows[i]["case_id"] for i in group)
        component_id = hashlib.sha256("|".join(case_ids).encode()).hexdigest()[:16]
        reasons = set()
        for index in group:
            row = rows[index]
            if row.get("canonical_identity_status") != "CANONICAL_ROLE_IDENTITIES_MATCHED":
                reasons.add("CANONICAL_IDENTITY_MISMATCH")
            if row.get("pilot_overlap"):
                reasons.update(name.upper() for name in row["pilot_overlap"])
            if direct_prior_by_case[row["case_id"]]:
                reasons.add("PRIOR_HOLDOUT_IDENTITY_OVERLAP")
        status = "EXCLUDED_CONNECTED_OVERLAP" if reasons else "ELIGIBLE_CONNECTED_COMPONENT"
        component_sizes.append(len(group))
        taint_counts.update(reasons)
        chosen = None
        if not reasons:
            chosen = rows[rng.choice(group)]
            selections.append({
                "case_id": chosen["case_id"],
                "block_number": chosen["block_number"],
                "block_hash": chosen["block_hash"],
                "pair": chosen["pair"],
                "signers": chosen["signers"],
                "role_hashes": chosen["role_hashes"],
                "primary_stratum": chosen.get("primary_stratum"),
                "component_id": component_id,
                "component_size": len(group),
                "case_inclusion_probability_within_component": 1 / len(group),
            "component_selection_probability_within_observed_frame": 1.0,
                "scope_gate_status": "NOT_RUN",
                "sampling_cohort": "pre_london_exploratory",
                "blind_id": f"RPCX{len(selections) + 1:04d}",
            })
        for index in group:
            row = rows[index]
            audit_rows.append({
                "case_id": row["case_id"],
                "block_number": row["block_number"],
                "pair": row["pair"],
                "signers": row["signers"],
                "role_hashes": row["role_hashes"],
                "pilot_overlap": row.get("pilot_overlap", []),
                "direct_prior_overlap": direct_prior_by_case[row["case_id"]],
                "canonical_identity_status": row.get("canonical_identity_status"),
                "component_id": component_id,
                "component_size": len(group),
                "component_status": status,
                "component_exclusion_reasons": sorted(reasons),
                "selected_for_scope_gate": bool(chosen and chosen["case_id"] == row["case_id"]),
            })

    args.selection.parent.mkdir(parents=True, exist_ok=True)
    args.audit.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    for output in (args.selection, args.audit, args.summary):
        if output.exists():
            raise SystemExit(f"refusing to overwrite existing evidence: {output}")
    with args.selection.open("x", encoding="utf-8", newline="\n") as stream:
        for row in selections:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with args.audit.open("x", encoding="utf-8", newline="\n") as stream:
        for row in audit_rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

    summary = {
        "schema_version": "rpc-candidate-component-audit-v1",
        "status": "FEASIBILITY_SCREEN_ONLY",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "inputs": {
            "candidate_pool": {"path": args.candidate_pool.relative_to(ROOT).as_posix(), "sha256": sha256(args.candidate_pool)},
            "identity_frame": {"path": args.identity_frame.relative_to(ROOT).as_posix(), "sha256": sha256(args.identity_frame)},
            "direct_overlap": {"path": args.direct_overlap.relative_to(ROOT).as_posix(), "sha256": sha256(args.direct_overlap)},
            "scan_manifest": {"path": args.scan_manifest.relative_to(ROOT).as_posix(), "sha256": sha256(args.scan_manifest)},
            "prior_manifest_sources": overlap.get("sources", []),
            "pilot_pool_exclusion": pilot_pool_exclusion,
            "pilot_pool_prefilter_applied": bool(pilot_pool_exclusion),
        },
        "frame": {
            "candidate_rows": len(rows),
            "canonical_identity_matched": sum(row.get("canonical_identity_status") == "CANONICAL_ROLE_IDENTITIES_MATCHED" for row in rows),
            "direct_prior_overlap_record_count": int(overlap.get("direct_overlap_count", -1)),
            "pilot_overlapping_rows": sum(bool(row.get("pilot_overlap")) for row in rows),
            "connected_components": len(groups),
            "component_sizes_descending": sorted(component_sizes, reverse=True),
            "tainted_components": len({row["component_id"] for row in audit_rows if row["component_status"] == "EXCLUDED_CONNECTED_OVERLAP"}),
            "component_exclusion_reason_counts_nonexclusive": dict(taint_counts),
            "selected_for_scope": len(selections),
            "scope_gate_run": False,
            "original_replay_run": False,
            "counterfactual_run": False,
        },
        "selection_path": args.selection.relative_to(ROOT).as_posix(),
        "audit_path": args.audit.relative_to(ROOT).as_posix(),
        "limitations": [
            "Connected components are formed before pilot/prior-overlap taint propagation; a whole component is excluded if any member touches a pilot or prior holdout identity.",
            "When pilot_pool_prefilter_applied is false, pilot-linked candidates are still excluded by canonical identity and archived direct-overlap audits; no pool-based filtering occurred during scanning.",
            "The candidate sample is exploratory and is not prevalence, precision, recall, or a confirmatory holdout.",
            "A selected case must still pass canonical scope and complete original replay before any counterfactual.",
        ],
    }
    summary["selection_sha256"] = sha256(args.selection)
    summary["audit_sha256"] = sha256(args.audit)
    with args.summary.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"summary": summary["frame"], "selection": summary["selection_path"], "audit": summary["audit_path"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
