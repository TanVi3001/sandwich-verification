#!/usr/bin/env python3
"""Find prefiltered A Flashbot candidates with no recorded identity overlap.

This is a discovery screen, not scope, replay, or ground truth. It deliberately
excludes all signer/pool/block/transaction identities found in local manifests.
"""
from __future__ import annotations

import bisect
import gzip
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/a-flashbot-in-the-pan-imc22/sandwich_results.zip"
WINDOWS = ROOT / "data/manifests/rpc-prelondon-window-union-20261101-post-90k.json.gz"
EXCLUSIONS = ROOT / "data/manifests/rpc-prelondon-exploratory-pool-exclusions-20261101.json"
REGISTRY = ROOT / "data/manifests/token-scope-registry.json"
OUTPUT = ROOT / "data/manifests/aflashbot-unregistered-token-residual-screen-20261101.json"
sys.path.insert(0, str(ROOT / "scripts"))
from audit_frontrunner_jones_source import decode_one_hop  # noqa: E402
from screen_public_rpc_candidates import ROUTER  # noqa: E402

SIGNER_KEYS = {"signers", "signer_addresses", "actors", "actor_addresses", "sender_addresses"}
POOL_KEYS = {"pair", "pool", "pool_address", "exchange_address"}
HASH_KEYS = {"role_hashes", "role_transaction_hashes", "transaction_hashes", "suspected_attacker_txs",
             "victim_tx", "victim_transaction_hash", "front_tx", "back_tx"}


def main() -> None:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    known_tokens = {x["address"].lower() for x in registry["tokens"]}
    with gzip.open(WINDOWS, "rt", encoding="utf-8") as stream:
        prior = json.load(stream)
    windows = prior["block_window_sampling"]["windows"]
    starts, ends = [int(x["from_block"]) for x in windows], [int(x["to_block"]) for x in windows]
    excluded_pools = {x.lower() for x in json.loads(EXCLUSIONS.read_text(encoding="utf-8"))["pool_addresses"]}

    prior_signers: set[str] = set()
    prior_pools: set[str] = set()
    prior_hashes: set[str] = set()
    prior_blocks: set[int] = set()
    files_scanned = 0

    def gather(doc):
        nonlocal files_scanned
        if isinstance(doc, list):
            for row in doc:
                gather(row)
        elif isinstance(doc, dict):
            for key, value in doc.items():
                kl = key.lower()
                if kl in SIGNER_KEYS and isinstance(value, list):
                    prior_signers.update(str(x).lower() for x in value if isinstance(x, str))
                elif kl in POOL_KEYS and isinstance(value, str) and value.lower().startswith("0x"):
                    prior_pools.add(value.lower())
                elif kl in HASH_KEYS:
                    values = value if isinstance(value, list) else [value]
                    prior_hashes.update(str(x).lower() for x in values if isinstance(x, str) and str(x).startswith("0x"))
                elif kl in {"block_number", "blocknumber"}:
                    try:
                        prior_blocks.add(int(value, 16) if isinstance(value, str) and value.startswith("0x") else int(value))
                    except (TypeError, ValueError):
                        pass
                gather(value)

    for path in sorted((ROOT / "data/manifests").glob("*")):
        if not path.is_file() or path.name.startswith(("aflashbot-starlink-", "aflashbot-unregistered-token-", "rpc-case-replay-", "rpc-case-counterfactual-")):
            continue
        if path.suffix not in {".json", ".jsonl"}:
            continue
        try:
            if path.suffix == ".jsonl":
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    if line.strip():
                        gather(json.loads(line))
            else:
                gather(json.loads(path.read_text(encoding="utf-8-sig")))
            files_scanned += 1
        except (OSError, ValueError, json.JSONDecodeError):
            continue

    counts = Counter()
    token_candidates: dict[str, dict[str, set]] = defaultdict(lambda: {"victims": set(), "pools": set()})
    candidates = {}
    with zipfile.ZipFile(RAW) as archive, archive.open("sandwich_results.json") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            item = json.loads(line)
            if item.get("exchange_name") != "Uniswap V2":
                continue
            block = int(item.get("block_number", 0))
            if not 10_000_835 <= block < 12_965_000:
                continue
            counts["pre_london_uniswap_v2_rows"] += 1
            txs = [item.get(k) or {} for k in ("first_transaction", "whale_transaction", "second_transaction")]
            victim = txs[1]
            if str(victim.get("to", "")).lower() != ROUTER:
                continue
            path = decode_one_hop(victim)
            if path is None or not (set(path) - known_tokens):
                continue
            counts["onehop_with_unregistered_token"] += 1
            window_index = bisect.bisect_right(starts, block) - 1
            if window_index >= 0 and block <= ends[window_index]:
                counts["prior_window_excluded"] += 1
                continue
            pool = str(item.get("exchange_address", "")).lower()
            if pool in excluded_pools or pool in prior_pools:
                counts["prior_pool_excluded"] += 1
                continue
            if block in prior_blocks:
                counts["prior_block_excluded"] += 1
                continue
            signers = {str(tx.get("from", "")).lower() for tx in txs}
            hashes = {str(tx.get("hash", "")).lower() for tx in txs}
            if signers & prior_signers:
                counts["prior_signer_excluded"] += 1
                continue
            if hashes & prior_hashes:
                counts["prior_transaction_excluded"] += 1
                continue
            victim_hash = str(victim.get("hash", "")).lower()
            if victim_hash in candidates:
                continue
            unknown = sorted(set(path) - known_tokens)
            candidates[victim_hash] = {"line_number": line_number, "block_number": block, "pool": pool,
                                       "path": path, "unknown_tokens": unknown, "signers": signers,
                                       "role_hashes": hashes,
                                       "source_role_hashes": [str(tx.get("hash", "")).lower() for tx in txs],
                                       "source_role_signers": [str(tx.get("from", "")).lower() for tx in txs]}
            for token in unknown:
                token_candidates[token]["victims"].add(victim_hash)
                token_candidates[token]["pools"].add(pool)
            counts["post_identity_filter_candidates"] += 1

    top = [{"address": address, "candidate_count": len(values["victims"]),
            "distinct_pool_count": len(values["pools"])}
           for address, values in sorted(token_candidates.items(),
               key=lambda item: (-len(item[1]["victims"]), item[0]))[:100]]
    candidate_examples = []
    for token in (row["address"] for row in top):
        options = [(hashlib.sha256(f"aflashbot-unregistered-token-screen-v1:{victim}".encode()).hexdigest(),
                    victim, row) for victim, row in candidates.items() if token in row["unknown_tokens"]]
        if not options:
            continue
        key_hash, victim_hash, row = min(options)
        candidate_examples.append({"token": token, "victim_tx": victim_hash,
                                   "source_line_number": row["line_number"],
                                   "block_number": row["block_number"], "pool": row["pool"],
                                   "path": row["path"], "source_role_hashes": row["source_role_hashes"],
                                   "source_role_signers": row["source_role_signers"],
                                   "selection_key_sha256": key_hash})
    payload = {
        "schema_version": 1,
        "status": "DISCOVERY_SCREEN_ONLY",
        "source_commit": "c94ac4b70c5e2cc0683dee31062cb0468810898a",
        "token_registry_version": registry.get("registry_version"),
        "prior_manifest_files_scanned": files_scanned,
        "prior_signer_count": len(prior_signers),
        "prior_pool_count": len(prior_pools | excluded_pools),
        "prior_block_count": len(prior_blocks),
        "prior_transaction_hash_count": len(prior_hashes),
        "counts": dict(counts),
        "top_unregistered_tokens_after_all_identity_filters": top,
        "deterministic_candidate_examples_for_source_review": candidate_examples,
        "candidate_rows_are_not_labels": True,
        "limitation": "No scope gate, source/runtime review, replay, or holdout admission is performed by this screen.",
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(ROOT)), "counts": payload["counts"],
                      "top_tokens": top[:20]}, indent=2))


if __name__ == "__main__":
    main()
