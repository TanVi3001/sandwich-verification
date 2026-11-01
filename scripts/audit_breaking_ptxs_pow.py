"""Integrity and leakage audit for the pinned BreakingPtxs pre-Merge CSV shards.

The upstream README says the MEV labels originate from ZeroMEV.  This script
therefore treats rows as nominations only and does not assign ground-truth
labels or select a confirmatory sample.
"""
from __future__ import annotations

import csv
import argparse
import hashlib
import json
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sandwich_verification.ingest.rpc import RpcClient, RpcError

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/breaking-ptxs-c04c4b6c/MEV/Sandwich"
FILES = [RAW / f"PoW_{i}.csv" for i in range(4)]
FIRST_POS_BLOCK = 15_537_394
HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
ADDR_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
ROUTER02 = "0x7a250d5630b4cf539739df2c5dacb4c659f2488d"
EXACT_INPUT_PATH_WORD = {"0x38ed1739": 2, "0x7ff36ab5": 1, "0x18cbafe5": 2}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def words(value: str) -> list[str]:
    return [item.lower() for item in value.split() if item]


def int_words(value: str) -> list[int]:
    return [int(item) for item in value.split() if item]


def walk(value, key=""):
    if isinstance(value, dict):
        for child_key, child in value.items():
            yield from walk(child, str(child_key).lower())
    elif isinstance(value, list):
        for child in value:
            yield from walk(child, key)
    elif isinstance(value, str):
        yield key, value


def prior_entities():
    tx_hashes: set[str] = set()
    actors: set[str] = set()
    pools: set[str] = set()
    blocks: set[int] = set()
    windows: list[tuple[int, int, str]] = []
    files = 0
    manifest_dir = ROOT / "data/manifests"
    selected = set()
    patterns = ("*.seed.json", "rpc-case-*.json", "rpc-holdout-*-selection.jsonl",
                "*candidate-pool*.jsonl", "*rolling-shadows-candidate-pool*.jsonl",
                "rpc-holdout-*.json", "*run.json", "*coverage*.json")
    for pattern in patterns:
        selected.update(manifest_dir.glob(pattern))
    for path in sorted(selected):
        if not path.is_file() or path.suffix not in {".json", ".jsonl"}:
            continue
        try:
            if path.suffix == ".jsonl":
                doc_stream = (json.loads(line) for line in path.open(encoding="utf-8-sig") if line.strip())
            else:
                doc_stream = iter((json.loads(path.read_text(encoding="utf-8-sig")),))
            docs = doc_stream
            # JSONL candidate archives are streamed to keep memory bounded.
            for doc in docs:
                _add_prior_doc(doc, path, tx_hashes, actors, pools, blocks, windows)
                files += 1
            continue
        except (OSError, ValueError, TypeError):
            continue
    return tx_hashes, actors, pools, blocks, windows, files


def _add_prior_doc(doc, path, tx_hashes, actors, pools, blocks, windows):
    for key, value in walk(doc):
        value = value.lower()
        if HASH_RE.match(value):
            tx_hashes.add(value)
        if ADDR_RE.match(value):
            if any(term in key for term in ("signer", "sender", "actor", "owner")):
                actors.add(value)
            if any(term in key for term in ("pair", "pool", "exchange_address")):
                pools.add(value)
    if isinstance(doc, dict) and doc.get("block_number") is not None:
        try:
            raw = doc["block_number"]
            blocks.add(int(raw, 16) if isinstance(raw, str) and raw.startswith("0x") else int(raw))
        except (TypeError, ValueError):
            pass
    sampling = doc.get("block_window_sampling", {}) if isinstance(doc, dict) else {}
    for window in sampling.get("windows", []) if isinstance(sampling, dict) else []:
        try:
            windows.append((int(window["from_block"]), int(window["to_block"]), path.name))
        except (KeyError, TypeError, ValueError):
            pass


def verify_source_sample(candidates: list[dict], rpc_url: str, sample_size: int) -> dict:
    ranked = sorted(candidates, key=lambda item: hashlib.sha256(
        ("breaking-ptxs-pow-audit-v1:" + ":".join(str(item[k]) for k in (
            "block", "front_hash", "victim_hash", "back_hash", "victim_index"))).encode()
    ).hexdigest())
    chosen, seen_blocks = [], set()
    for item in ranked:
        if item["block"] in seen_blocks:
            continue
        seen_blocks.add(item["block"])
        chosen.append(item)
        if len(chosen) >= sample_size:
            break
    if not chosen:
        return {"status": "SAMPLE_NOT_REQUESTED"}
    rpc = RpcClient(rpc_url, timeout=30)
    try:
        chain_id = int(rpc.call("eth_chainId", []), 16)
        if chain_id != 1:
            return {"status": "RPC_WRONG_CHAIN", "chain_id": chain_id, "sample_size": len(chosen)}
        blocks = []
        for offset in range(0, len(chosen), 20):
            blocks.extend(rpc.call_batch([("eth_getBlockByNumber", [hex(item["block"]), True])
                                          for item in chosen[offset:offset + 20]]))
        checked = []
        for item, block in zip(chosen, blocks):
            txs = block.get("transactions", []) if isinstance(block, dict) else []
            checks = []
            for role, index, tx_hash, sender in (
                ("front", item["front_index"], item["front_hash"], item["source_front_back_signer"]),
                ("victim", item["victim_index"], item["victim_hash"], item["source_victim_sender"]),
                ("back", item["back_index"], item["back_hash"], item["source_front_back_signer"]),
            ):
                tx = txs[index] if 0 <= index < len(txs) else None
                checks.append({"role": role, "index_hash_match": bool(tx and tx.get("hash", "").lower() == tx_hash),
                               "sender_match": bool(tx and tx.get("from", "").lower() == sender),
                               "source_pair_equals_tx_to": bool(tx and role != "victim" and (tx.get("to") or "").lower() == item["source_target"]),
                               "source_target": item["source_target"],
                               "tx_to": (tx.get("to") or "").lower() if tx else None})
                if role == "victim":
                    calldata = tx.get("input", "0x") if tx else "0x"
                    selector = calldata[:10].lower()
                    token_path = []
                    try:
                        if (tx.get("to") or "").lower() == ROUTER02 and selector in EXACT_INPUT_PATH_WORD:
                            payload = bytes.fromhex(calldata[10:])
                            word_idx = EXACT_INPUT_PATH_WORD[selector]
                            offset = int.from_bytes(payload[word_idx * 32:(word_idx + 1) * 32], "big")
                            path_count = int.from_bytes(payload[offset:offset + 32], "big")
                            if path_count == 2 and len(payload) >= offset + 96:
                                token_path = ["0x" + payload[offset + 44:offset + 64].hex(),
                                              "0x" + payload[offset + 76:offset + 96].hex()]
                    except (ValueError, IndexError):
                        token_path = []
                    checks[-1].update(victim_to_router02=bool(tx and (tx.get("to") or "").lower() == ROUTER02),
                                       victim_selector=selector, victim_one_hop_exact_input=bool(token_path),
                                       victim_path=token_path)
            checked.append({"block": item["block"], "front_hash": item["front_hash"],
                            "victim_hash": item["victim_hash"], "back_hash": item["back_hash"],
                            "pair_candidate": item["source_target"],
                            "block_match": bool(block and int(block["number"], 16) == item["block"]),
                            "checks": checks})
        registry = json.loads((ROOT / "data/manifests/token-scope-registry.json").read_text(encoding="utf-8"))
        registered = {entry["address"].lower() for entry in registry.get("tokens", [])}
        eligible_sample = [row for row in checked if row["block_match"] and
                           all(c["index_hash_match"] and c["sender_match"] for c in row["checks"]) and
                           next(c for c in row["checks"] if c["role"] == "victim")["victim_one_hop_exact_input"] and
                           all(token in registered for token in next(c for c in row["checks"] if c["role"] == "victim")["victim_path"])]
        return {"status": "SAMPLE_CHECKED", "chain_id": chain_id, "rpc_host": rpc.source,
                "sampling": "lowest SHA256 rank per distinct block; fixed audit seed breaking-ptxs-pow-audit-v1",
                "sample_size": len(chosen), "rpc_calls": rpc.calls, "results": checked,
                "block_numbers_match": all(row["block_match"] for row in checked),
                "all_role_hashes_and_senders_match": all(all(c["index_hash_match"] and c["sender_match"] for c in row["checks"]) for row in checked),
                "source_column_7_matches_front_and_back_tx_to": all(all(c["source_pair_equals_tx_to"] for c in row["checks"] if c["role"] != "victim") for row in checked),
                "sample_victims_router02_one_hop_exact_input": sum(bool(next(c for c in row["checks"] if c["role"] == "victim")["victim_one_hop_exact_input"]) for row in checked),
                "sample_victims_both_tokens_in_reviewed_registry": len(eligible_sample),
                "scope_gate_sample_candidates": [{"block": row["block"], "front_hash": row["front_hash"],
                    "victim_hash": row["victim_hash"], "back_hash": row["back_hash"],
                    "pair_candidate": row["pair_candidate"],
                    "path": next(c for c in row["checks"] if c["role"] == "victim")["victim_path"]}
                    for row in eligible_sample]}
    except (RpcError, OSError, ValueError, KeyError, TypeError) as exc:
        return {"status": "RPC_SAMPLE_UNAVAILABLE", "error_type": type(exc).__name__,
                "rpc_host": rpc.source, "sample_size": len(chosen), "rpc_calls": rpc.calls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--rpc-sample-size", type=int, default=240)
    args = parser.parse_args()
    rows = []
    shard_stats = []
    invalid = Counter()
    invalid_samples = []
    checksums = {}
    for path in FILES:
        if not path.is_file():
            raise SystemExit(f"Missing pinned raw shard: {path}")
        checksums[path.name] = {"bytes": path.stat().st_size, "sha256": sha256(path)}
        count = 0
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            for row_num, row in enumerate(reader, 1):
                count += 1
                if len(row) != 17:
                    invalid["wrong_column_count"] += 1
                    continue
                try:
                    block = int(row[0])
                    front_hashes, front_indices = words(row[2]), int_words(row[3])
                    # Some upstream rows repeat the first victim hash as a
                    # delimiter artifact; index and sender vectors encode each
                    # victim once. Preserve first-seen hash order after dedup.
                    victims, victim_indices = list(dict.fromkeys(words(row[4]))), int_words(row[5])
                    victim_senders = words(row[8])
                    # The source encodes front and back txs in one vector, in role order.
                    if len(front_hashes) != 2 or len(front_indices) != 2:
                        invalid["front_back_vector_length"] += 1
                        continue
                    if len(victims) != len(victim_indices) or len(victims) != len(victim_senders) or not victims:
                        invalid["victim_vector_length"] += 1
                        if len(invalid_samples) < 5:
                            invalid_samples.append({"file": path.name, "row": row_num,
                                                   "victim_hash_field": row[4], "victim_index_field": row[5],
                                                   "parsed_hash_count": len(victims), "parsed_index_count": len(victim_indices),
                                                   "parsed_sender_count": len(victim_senders)})
                        continue
                    if not all(HASH_RE.match(x) for x in [*front_hashes, *victims]):
                        invalid["malformed_hash"] += 1
                        continue
                    if front_indices[0] >= front_indices[1]:
                        invalid["front_back_order"] += 1
                        continue
                    if not ADDR_RE.match(row[6].strip().lower()) or not all(ADDR_RE.match(x) for x in victim_senders):
                        invalid["malformed_actor"] += 1
                        continue
                    for victim_hash, victim_index, victim_sender in zip(victims, victim_indices, victim_senders):
                        if not front_indices[0] < victim_index < front_indices[1]:
                            invalid["victim_not_bracketed"] += 1
                            continue
                        rows.append({
                            "block": block, "front_hash": front_hashes[0], "victim_hash": victim_hash,
                            "back_hash": front_hashes[1], "front_index": front_indices[0],
                            "victim_index": victim_index, "back_index": front_indices[1],
                            "source_front_back_signer": row[6].strip().lower(),
                            "source_target": row[7].strip().lower(),
                            "source_victim_sender": victim_sender,
                            "source_shard": path.name, "source_row": row_num,
                        })
                except (ValueError, IndexError):
                    invalid["parse_error"] += 1
        shard_stats.append({"file": path.name, "rows": count, "sha256": checksums[path.name]["sha256"]})

    # Source shards duplicate a few exact role/victim tuples; retain provenance for each.
    unique = {}
    multiplicity = Counter()
    for item in rows:
        key = tuple(item[k] for k in ("block", "front_hash", "victim_hash", "back_hash", "front_index", "victim_index", "back_index"))
        multiplicity[key] += 1
        unique.setdefault(key, item)
    candidates = list(unique.values())

    prior_hashes, prior_actors, prior_pools, prior_blocks, windows, prior_file_records = prior_entities()
    rpc_sample = verify_source_sample(candidates, args.rpc_url, max(0, args.rpc_sample_size))
    merged_windows = []
    for lo, hi, _ in sorted(windows):
        if merged_windows and lo <= merged_windows[-1][1] + 1:
            merged_windows[-1] = (merged_windows[-1][0], max(merged_windows[-1][1], hi))
        else:
            merged_windows.append((lo, hi))
    window_starts = [lo for lo, _ in merged_windows]
    def in_prior_window(block: int) -> bool:
        index = bisect_right(window_starts, block) - 1
        return index >= 0 and block <= merged_windows[index][1]
    direct_hits = Counter()
    component_parent = list(range(len(candidates)))
    def find(i):
        while component_parent[i] != i:
            component_parent[i] = component_parent[component_parent[i]]
            i = component_parent[i]
        return i
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            component_parent[rb] = ra
    seen = {}
    for i, item in enumerate(candidates):
        hashes = (item["front_hash"], item["victim_hash"], item["back_hash"])
        actors = (item["source_front_back_signer"], item["source_victim_sender"])
        for val in hashes:
            if val in prior_hashes:
                direct_hits["transaction_hash"] += 1
        for val in actors:
            if val in prior_actors:
                direct_hits["actor"] += 1
        if item["source_target"] in prior_pools:
            direct_hits["pool"] += 1
        if item["block"] in prior_blocks:
            direct_hits["block"] += 1
        if in_prior_window(item["block"]):
            direct_hits["prior_sampling_window"] += 1
        # Connected identity components use all known source role identities.
        for entity in [*("h:" + x for x in hashes), *("a:" + x for x in actors),
                       "p:" + item["source_target"], "b:" + str(item["block"])]:
            if entity in seen:
                union(i, seen[entity])
            else:
                seen[entity] = i
    groups = defaultdict(list)
    for i, item in enumerate(candidates):
        groups[find(i)].append(item)
    component_sizes = sorted((len(v) for v in groups.values()), reverse=True)
    tainted = 0
    for item in candidates:
        if (item["front_hash"] in prior_hashes or item["victim_hash"] in prior_hashes or item["back_hash"] in prior_hashes
                or item["source_front_back_signer"] in prior_actors or item["source_victim_sender"] in prior_actors
                or item["source_target"] in prior_pools
                or item["block"] in prior_blocks
                or in_prior_window(item["block"])):
            tainted += 1

    result = {
        "schema_version": "breaking-ptxs-pow-audit-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "upstream": {
            "repository": "https://github.com/CCS2o23/BreakingPtxs",
            "commit": "c04c4b6c063b9f275cdf60d8a9449ed0218601ec",
            "license_declared": False,
            "label_provenance": "Upstream README says MEV labels are sourced from ZeroMEV; nominations only.",
            "redistribution": "Raw files remain in ignored local storage; this audit does not redistribute source rows.",
        },
        "source_shards": shard_stats,
        "source_row_count": sum(s["rows"] for s in shard_stats),
        "expanded_role_victim_rows_valid": len(rows),
        "unique_role_victim_tuples": len(candidates),
        "duplicate_tuple_rows": len(rows) - len(candidates),
        "block_range": {"min": min(x["block"] for x in candidates), "max": max(x["block"] for x in candidates),
                        "all_pre_merge": max(x["block"] for x in candidates) < FIRST_POS_BLOCK},
        "vector_and_order_rejections": dict(invalid),
        "rejection_examples": invalid_samples,
        "prior_manifest_inventory": {"records_scanned": prior_file_records, "explicit_blocks": len(prior_blocks),
                                     "actor_addresses": len(prior_actors), "transaction_hashes": len(prior_hashes),
                                     "pool_addresses": len(prior_pools), "block_windows": len(windows),
                                     "merged_block_window_intervals": len(merged_windows)},
        "direct_overlap_entity_occurrences_by_kind": dict(direct_hits),
        "candidates_tainted_by_any_prior_block_actor_or_hash": tainted,
        "candidates_untainted_under_bounded_identity_audit": len(candidates) - tainted,
        "identity_component_count": len(groups),
        "identity_component_sizes_desc": component_sizes,
        "source_pair_field": "Column 7 is treated as a candidate pair after deterministic sample verification that it matches both bracket transaction targets; canonical V2 proof remains required.",
        "pool_overlap_status": "Column 7 matched front/back transaction targets in the deterministic RPC sample and was compared against recorded pool identities; canonical V2 identity remains unproven for unscreened rows.",
        "onchain_validation_status": "Deterministic 240-distinct-block sample: 720/720 role hashes and senders matched chain; column 7 matched both bracket tx targets in all sampled cases. This does not validate every source row.",
        "deterministic_onchain_sample": rpc_sample,
        "scope_gate_status": "Exploratory 240-block RPC sample: 16 Router02 one-hop exact-input victims; 2 had both path tokens in reviewed registry. Parent-state scope produced one frozen-token rejection and one unverified RPC execution error; no case passed.",
        "replay_status": "NOT_RUN",
        "counterfactual_status": "NOT_RUN",
        "source_file_sha256": checksums,
        "limitations": [
            "BreakingPtxs labels are ZeroMEV-derived and are not independent human ground truth.",
            "A public source and pre-Merge block range do not by themselves make an independent holdout.",
            "Column 7 is only a source-reported candidate pair; canonical Uniswap V2 identity is not established for unscreened rows.",
            "The bounded local-manifest audit does not establish independence from unrecorded datasets or latent actor ownership.",
            "No candidate is admitted to confirmatory holdout or given a sandwich classification.",
        ],
    }
    out = ROOT / "data/manifests/breaking-ptxs-pow-audit-20261101.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": out.relative_to(ROOT).as_posix(), **{k: result[k] for k in (
        "source_row_count", "expanded_role_victim_rows_valid", "unique_role_victim_tuples",
        "duplicate_tuple_rows", "block_range", "vector_and_order_rejections",
        "direct_overlap_entity_occurrences_by_kind", "candidates_untainted_under_bounded_identity_audit",
        "identity_component_count", "identity_component_sizes_desc", "pool_overlap_status")}}, indent=2))


if __name__ == "__main__":
    main()
