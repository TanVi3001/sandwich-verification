"""Build a pilot-separated, random external-candidate feasibility sample.

Input shards must be pinned by SHA-256. External detector roles are hypotheses;
this script only screens candidates and parent-state scope.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]

import import_rolling_shadows_candidates as importer
from sandwich_verification.ingest.manifest import digest, write_json
from sandwich_verification.replay.witness import ReplayError
from sandwich_verification.schemas import SeedCase
from screen_public_rpc_candidates import (
    TOKEN_REGISTRY, TOKEN_SCOPE_REGISTRY_PATH, rpc_pool, run_scope_gate,
)

PILOT_CASES = REPO / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"
PILOT_POOL = REPO / "data/manifests/rolling-shadows-candidate-pool-20261028T021341Z_rolling_10a64416.jsonl"
PILOT_RAW = REPO / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json"


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def raw_index(path: Path):
    result = {}
    for row in read_jsonl(path):
        for victim in row.get("victim_transactions", []):
            key = str(victim.get("hash", "")).lower()
            if key:
                result[key] = (row, victim)
    return result


def entities(case: dict, source: tuple[dict, dict]):
    row, victim = source
    actors = {str(victim.get("from", "")).lower()}
    hashes = {str(victim.get("hash", "")).lower()}
    for field in ("attacker_transaction_1", "attacker_transaction_2"):
        tx = row.get(field) or {}
        if str(tx.get("from", "")).lower().startswith("0x"):
            actors.add(str(tx["from"]).lower())
        if str(tx.get("hash", "")).lower().startswith("0x"):
            hashes.add(str(tx["hash"]).lower())
    return actors - {""}, str(victim.get("exchange_address", "")).lower(), hashes


def _addresses(value):
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return set()
    return {str(item).lower() for item in value if str(item).lower().startswith("0x")}


def prior_entity_refs(selection_paths: list[Path]):
    """Load exact selected entities and, when available, their full audit components."""
    refs = {"block": defaultdict(set), "pool": defaultdict(set),
            "signer": defaultdict(set), "transaction": defaultdict(set)}
    sources, missing_audits, selected_external_case_ids = [], [], set()
    for path in selection_paths:
        if not path.is_file():
            raise SystemExit(f"Prior selection file does not exist: {path}")
        selected_rows = list(read_jsonl(path))
        component_ids = {str(row["component_id"]) for row in selected_rows
                         if row.get("component_id")}
        audit_path = path.with_name(f"{path.stem}-audit.jsonl")
        component_rows = []
        if component_ids and audit_path.is_file():
            component_rows = [row for row in read_jsonl(audit_path)
                              if str(row.get("component_id", "")) in component_ids]
            if not component_rows:
                raise SystemExit(f"Prior audit has no rows for selected components: {audit_path}")
        elif component_ids:
            missing_audits.append(str(audit_path.relative_to(REPO)))

        rows = selected_rows + component_rows
        for row in rows:
            case_id = str(row.get("case_id", path.stem))
            if case_id.startswith("RIS_"):
                selected_external_case_ids.add(case_id)
            block = row.get("block_number")
            if block is not None:
                refs["block"][str(int(block))].add(case_id)
            for field in ("pool_address", "pair", "pool"):
                pool = str(row.get(field, "")).lower()
                if pool.startswith("0x"):
                    refs["pool"][pool].add(case_id)
            for field in ("signer_addresses", "signers", "actors"):
                for signer in _addresses(row.get(field)):
                    refs["signer"][signer].add(case_id)
            for field in ("role_transaction_hashes", "role_hashes", "transaction_hashes",
                          "suspected_attacker_txs"):
                values = row.get(field)
                if isinstance(values, list):
                    for tx_hash in _addresses(values):
                        refs["transaction"][tx_hash].add(case_id)
            victim_hash = str(row.get("victim_transaction_hash", row.get("victim_tx", ""))).lower()
            if victim_hash.startswith("0x"):
                refs["transaction"][victim_hash].add(case_id)
        sources.append({"selection": str(path.relative_to(REPO)),
                        "selection_sha256": digest(path), "selected_rows": len(selected_rows),
                        "component_id_count": len(component_ids),
                        "expanded_audit": str(audit_path.relative_to(REPO)) if component_rows else None,
                        "audit_sha256": digest(audit_path) if component_rows else None,
                        "expanded_component_rows": len(component_rows)})

    component_expansion = {"source_shards": [], "selected_case_ids": sorted(selected_external_case_ids),
                           "resolved_selected_case_ids": [], "unresolved_selected_case_ids": [],
                           "expanded_component_rows": 0}
    if selected_external_case_ids:
        # Older external manifests do not have companion audit JSONL files.
        # Rebuild their exact source components from the two pinned raw shards.
        pilot_tx = raw_index(PILOT_RAW)
        pilot_by_case = {case["case_id"]: case for case in read_jsonl(PILOT_POOL)}
        pilot_blocks, pilot_pools, pilot_actors, pilot_hashes = set(), set(), set(), set()
        for pilot in read_jsonl(PILOT_CASES):
            case = pilot_by_case.get(pilot["case_id"])
            source = pilot_tx.get(str((case or {}).get("victim_tx", "")).lower()) if case else None
            if case is None or source is None:
                continue
            actors, pool, hashes = entities(case, source)
            pilot_blocks.add(int(case["block_number"]))
            pilot_pools.add(pool)
            pilot_actors.update(actors)
            pilot_hashes.update(hashes)

        external_items = []
        source_paths = [REPO / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_1.json",
                        REPO / "data/raw/rolling-shadows-79d31e0a/mev_sandwich_results_2.json"]
        for source_path in source_paths:
            source_hash = digest(source_path)
            rows, _, _, _, _ = importer.source_rows(
                source_path, importer.known_transaction_hashes(), source_hash)
            tx_index = raw_index(source_path)
            component_expansion["source_shards"].append({
                "path": str(source_path.relative_to(REPO)), "sha256": source_hash,
                "candidate_rows": len(rows)})
            for item in rows:
                case = item["case"]
                source = tx_index.get(case["victim_tx"].lower())
                if source is None:
                    continue
                actors, pool, hashes = entities(case, source)
                if (int(case["block_number"]) in pilot_blocks or pool in pilot_pools
                        or actors & pilot_actors or hashes & pilot_hashes):
                    continue
                item["entities"] = {"actors": actors, "pool": pool, "hashes": hashes}
                external_items.append(item)

        external_parent = list(range(len(external_items)))
        def external_find(index):
            while external_parent[index] != index:
                external_parent[index] = external_parent[external_parent[index]]
                index = external_parent[index]
            return index
        def external_union(left, right):
            left, right = external_find(left), external_find(right)
            if left != right:
                external_parent[right] = left
        external_first = {}
        for index, item in enumerate(external_items):
            case = item["case"]
            ent = item["entities"]
            keys = [("block", str(int(case["block_number"]))), ("pool", ent["pool"])]
            keys.extend(("signer", actor) for actor in sorted(ent["actors"]))
            keys.extend(("transaction", tx_hash) for tx_hash in sorted(ent["hashes"]))
            for key in keys:
                if key in external_first:
                    external_union(index, external_first[key])
                else:
                    external_first[key] = index
        external_components = defaultdict(list)
        for index, item in enumerate(external_items):
            external_components[external_find(index)].append(item)
        component_for_case = {}
        for group in external_components.values():
            for item in group:
                component_for_case[item["case"]["case_id"]] = group

        expanded_entities = set()
        for case_id in sorted(selected_external_case_ids):
            group = component_for_case.get(case_id)
            if group is None:
                component_expansion["unresolved_selected_case_ids"].append(case_id)
                continue
            component_expansion["resolved_selected_case_ids"].append(case_id)
            expanded_entities.update(item["case"]["case_id"] for item in group)
            for item in group:
                case, ent = item["case"], item["entities"]
                refs["block"][str(int(case["block_number"]))].add(case_id)
                refs["pool"][ent["pool"]].add(case_id)
                for actor in ent["actors"]:
                    refs["signer"][actor].add(case_id)
                for tx_hash in ent["hashes"]:
                    refs["transaction"][tx_hash].add(case_id)
        component_expansion["expanded_component_rows"] = len(expanded_entities)
    return refs, sources, missing_audits, component_expansion


def read_pool_exclusions(path: Path | None):
    if path is None:
        return set(), None
    if not path.is_file():
        raise SystemExit(f"Pool exclusion file does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    values = payload if isinstance(payload, list) else payload.get("pool_addresses", [])
    pools = _addresses(values)
    if len(pools) != len(values):
        raise SystemExit(f"Invalid pool address in exclusion file: {path}")
    return pools, {"path": str(path.relative_to(REPO)), "sha256": digest(path),
                   "pool_count": len(pools)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--seed", type=int, default=20261029)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--prefix", required=True, help="unique output prefix")
    parser.add_argument("--blind-prefix", default="EXT3")
    parser.add_argument("--prior-selection", type=Path, action="append", default=[],
                        help="prior selected cases; a matching <stem>-audit.jsonl expands sampled components")
    parser.add_argument("--exclude-pools", type=Path,
                        help="JSON pool exclusion registry, e.g. the frozen primary holdout pool list")
    args = parser.parse_args()
    args.source = args.source.resolve()
    args.prior_selection = [p.resolve() for p in args.prior_selection]
    args.exclude_pools = args.exclude_pools.resolve() if args.exclude_pools else None
    if digest(args.source) != args.source_sha256.lower():
        raise SystemExit("source SHA-256 does not match --source-sha256")

    cases, rejected, min_block, max_block, source_hash = importer.source_rows(
        args.source, importer.known_transaction_hashes(), args.source_sha256.lower())
    source_tx = raw_index(args.source)
    prior_refs, prior_sources, missing_prior_audits, prior_component_expansion = prior_entity_refs(args.prior_selection)
    prior_pools, pool_exclusion_source = read_pool_exclusions(args.exclude_pools)
    pilot_tx = raw_index(PILOT_RAW)
    pilot_by_case = {case["case_id"]: case for case in read_jsonl(PILOT_POOL)}
    pilot_rows = list(read_jsonl(PILOT_CASES))
    pilot_blocks, pilot_pools, pilot_actors, pilot_hashes = set(), set(), set(), set()
    unmapped_pilot = []
    for pilot in pilot_rows:
        case = pilot_by_case.get(pilot["case_id"])
        source = pilot_tx.get(str(case.get("victim_tx", "")).lower()) if case else None
        if case is None or source is None:
            unmapped_pilot.append(pilot["case_id"])
            continue
        actors, pool, hashes = entities(case, source)
        pilot_blocks.add(int(case["block_number"]))
        pilot_pools.add(pool)
        pilot_actors.update(actors)
        pilot_hashes.update(hashes)

    eligible, pilot_overlap_counts, all_overlap_counts, prior_overlap_counts = [], Counter(), Counter(), Counter()
    unmapped_source_transactions = 0
    for item in cases:
        case = item["case"]
        source = source_tx.get(case["victim_tx"].lower())
        if source is None:
            unmapped_source_transactions += 1
            continue
        actors, pool, hashes = entities(case, source)
        reasons = []
        if int(case["block_number"]) in pilot_blocks:
            reasons.append("pilot_block")
        if pool in pilot_pools:
            reasons.append("pilot_pool")
        if actors & pilot_actors:
            reasons.append("pilot_signer")
        if hashes & pilot_hashes:
            reasons.append("pilot_transaction")
        prior_matches = defaultdict(set)
        for entity_type, key in (("block", str(int(case["block_number"]))), ("pool", pool)):
            prior_matches[entity_type].update(prior_refs[entity_type].get(key, set()))
        for actor in actors:
            prior_matches["signer"].update(prior_refs["signer"].get(actor, set()))
        for tx_hash in hashes:
            prior_matches["transaction"].update(prior_refs["transaction"].get(tx_hash, set()))
        if pool in prior_pools:
            reasons.append("registered_prior_pool")
            prior_overlap_counts["registered_prior_pool"] += 1
        for entity_type, case_ids in prior_matches.items():
            if case_ids:
                reason = f"prior_selection_{entity_type}"
                reasons.append(reason)
                prior_overlap_counts[reason] += 1
        if reasons:
            all_overlap_counts.update(reasons)
            pilot_overlap_counts.update(reason for reason in reasons if reason.startswith("pilot_"))
            continue
        item["entities"] = {"actors": actors, "pool": pool, "hashes": hashes}
        eligible.append(item)

    parent = list(range(len(eligible)))
    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index
    def union(left, right):
        left, right = find(left), find(right)
        if left != right:
            parent[right] = left
    first_by_key = {}
    for index, item in enumerate(eligible):
        case, ent = item["case"], item["entities"]
        keys = [("block", str(case["block_number"])), ("pool", ent["pool"])]
        keys.extend(("signer", actor) for actor in sorted(ent["actors"]))
        keys.extend(("transaction", tx_hash) for tx_hash in sorted(ent["hashes"]))
        for key in keys:
            if key in first_by_key:
                union(index, first_by_key[key])
            else:
                first_by_key[key] = index
    components = defaultdict(list)
    for index, item in enumerate(eligible):
        components[find(index)].append(item)
    ordered_components = sorted(components.values(), key=lambda group: min(x["case"]["case_id"] for x in group))

    rng = random.Random(args.seed)
    selected = []
    for group in ordered_components:
        # The registry filter is a pre-scope eligibility screen, not proof of scope.
        candidates = sorted((x for x in group if x["metadata"]["known_source_token_pair"]),
                            key=lambda x: x["case"]["case_id"])
        if not candidates:
            continue
        item = candidates[rng.randrange(len(candidates))]
        item["selection"] = dict(component_size=len(group), eligible_candidates_in_component=len(candidates),
                                 case_inclusion_probability=1 / len(candidates), component_inclusion_probability=1.0)
        item["component_id"] = hashlib.sha256("|".join(
            sorted(x["case"]["case_id"] for x in group)).encode()).hexdigest()[:16]
        selected.append(item)

    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw_dir = REPO / "data/raw" / f"{args.prefix}-{tag}"
    raw_dir.mkdir(parents=True, exist_ok=False)
    rpc = rpc_pool(args.rpc_url)
    if int(rpc.call("eth_chainId", []), 16) != 1:
        raise SystemExit("RPC is not Ethereum mainnet")
    importer.classify_pool_brackets(rpc, selected, raw_dir)

    scope_results, case_rows = [], []
    for component_number, item in enumerate(selected, 1):
        case, meta, ent = item["case"], item["metadata"], item["entities"]
        block = rpc.call("eth_getBlockByNumber", [hex(int(case["block_number"])), False])
        if not block or int(block.get("number", "0x0"), 16) != int(case["block_number"]):
            result = dict(case_id=case["case_id"], gate_status="SCOPE_UNVERIFIED",
                          reason_codes=["BLOCK_METADATA_UNAVAILABLE"])
        elif int(block.get("difficulty", "0x0"), 16) == 0:
            result = dict(case_id=case["case_id"], gate_status="REJECTED", reason_codes=["NOT_PREMERGE"])
        else:
            case["block_hash"] = block["hash"].lower()
            case["parent_hash"] = block["parentHash"].lower()
            item["case"] = SeedCase.model_validate(case).model_dump()
            try:
                result = run_scope_gate(rpc, item, raw_dir)
            except (ReplayError, KeyError, TypeError, ValueError) as error:
                result = dict(case_id=case["case_id"], gate_status="SCOPE_UNVERIFIED",
                              reason_codes=["SCOPE_EVIDENCE_INCOMPLETE"], detail=type(error).__name__)
        result.update(source_event_id=meta["source_event_id"], block_number=int(case["block_number"]),
                      source_sha256=source_hash, primary_stratum=meta["primary_stratum"])
        scope_results.append(result)
        case_rows.append({
            "blind_id": f"{args.blind_prefix}-{component_number:03d}", "case_id": case["case_id"],
            "source_event_id": meta["source_event_id"], "source_arm": "rolling_shadows_external_shard",
            "block_number": int(case["block_number"]), "pool_address": ent["pool"],
            "signer_addresses": sorted(ent["actors"]),
            "role_transaction_hashes": sorted(ent["hashes"]),
            "victim_transaction_hash": case["victim_tx"].lower(),
            "path": "->".join(meta["path"]), "primary_stratum": meta["primary_stratum"],
            "component_id": item["component_id"],
            **item["selection"], "scope_status": result["gate_status"],
            "scope_reason_codes": result.get("reason_codes", []),
        })

    manifest_dir = REPO / "data/manifests"
    sample_path = manifest_dir / f"{args.prefix}-{tag}.jsonl"
    pool_path = manifest_dir / f"{args.prefix}-{tag}-pool.jsonl"
    scope_path = manifest_dir / f"{args.prefix}-{tag}-scope.jsonl"
    with sample_path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in case_rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    with pool_path.open("x", encoding="utf-8", newline="\n") as stream:
        for item in selected:
            stream.write(json.dumps(item["case"], sort_keys=True, separators=(",", ":")) + "\n")
    with scope_path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in scope_results:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    summary_path = manifest_dir / f"{args.prefix}-{tag}-summary.json"
    summary = {
        "status": "EXTERNAL_SHARD_FEASIBILITY_SCOPE_SCREEN",
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "seed": args.seed,
        "source_commit": importer.SOURCE_COMMIT,
        "source_path": str(args.source.relative_to(REPO)), "source_sha256": source_hash,
        "token_scope_registry": {"path": str(TOKEN_SCOPE_REGISTRY_PATH.relative_to(REPO)),
            "sha256": digest(TOKEN_SCOPE_REGISTRY_PATH),
            "registry_version": json.loads(TOKEN_SCOPE_REGISTRY_PATH.read_text(encoding="utf-8")).get("registry_version"),
            "token_count": len(TOKEN_REGISTRY)},
        "source_rows_before_pilot_exclusion": len(cases),
        "source_block_range": [min_block, max_block], "preprocessing_rejections": rejected,
        "pilot_exclusion": {"pilot_cases": len(pilot_rows), "mapped_pilot_cases": len(pilot_rows)-len(unmapped_pilot),
            "unmapped_pilot_case_ids": unmapped_pilot, "pilot_blocks": len(pilot_blocks),
            "pilot_pools": len(pilot_pools), "pilot_signers": len(pilot_actors),
            "pilot_role_transactions": len(pilot_hashes),
            "excluded_rows_by_nonexclusive_reason": dict(pilot_overlap_counts)},
        "unmapped_source_transactions": unmapped_source_transactions,
        "prior_selection_exclusion": {"sources": prior_sources,
            "missing_component_audits": missing_prior_audits,
            "reconstructed_external_components": prior_component_expansion,
            "registered_pool_exclusion": pool_exclusion_source,
            "entity_counts": {key: len(value) for key, value in prior_refs.items()},
            "registered_pool_count": len(prior_pools),
            "excluded_rows_by_nonexclusive_reason": dict(prior_overlap_counts),
            "all_overlaps_by_nonexclusive_reason": dict(all_overlap_counts)},
        "eligible_rows_after_all_exclusions": len(eligible),
        "connected_components": len(ordered_components),
        "components_with_registry_path_candidate": len(selected),
        "selected_by_stratum": dict(Counter(x["metadata"]["primary_stratum"] for x in selected)),
        "scope_counts": dict(Counter(x["gate_status"] for x in scope_results)),
        "selected_cases_path": str(sample_path.relative_to(REPO)), "selected_cases_sha256": digest(sample_path),
        "candidate_pool_path": str(pool_path.relative_to(REPO)), "candidate_pool_sha256": digest(pool_path),
        "scope_results_path": str(scope_path.relative_to(REPO)), "scope_results_sha256": digest(scope_path),
        "raw_evidence_directory": str(raw_dir.relative_to(REPO)), "rpc_source": rpc.source,
        "rpc_calls": rpc.calls, "source_preprocessing_script_sha256": digest(Path(importer.__file__)),
        "screening_script_sha256": digest(Path(__file__)),
        "limitations": ["Published candidate roles are hypotheses, not independent labels.",
            "This is another shard from the same Rolling in the Shadows publication used in prior feasibility work; it is not source-level independent.",
            "Only one candidate per connected block/signer/pool component is sampled.",
            "Scope gate is not original replay; no counterfactual or nonce-dependency outcome is produced.",
            "The external arm is feasibility-only until the powered cluster and per-stratum quotas are met."],
    }
    write_json(summary_path, summary)
    write_json(raw_dir / "run-summary.json", dict(summary_path=str(summary_path.relative_to(REPO)),
        summary_sha256=digest(summary_path)))
    print(json.dumps({"summary": str(summary_path.relative_to(REPO)), "selected": len(selected),
        "strata": summary["selected_by_stratum"], "scope": summary["scope_counts"],
        "source_rows": len(cases), "eligible_after_pilot_exclusion": len(eligible)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
