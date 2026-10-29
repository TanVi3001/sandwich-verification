"""Import and scope-screen one pinned pre-Merge shard from Rolling in the Shadows.

The paper's detector output is treated as a source of candidate hypotheses, not
as ground truth. The script independently checks the pool Swap logs and runs a
parent-state proof gate on a deterministic sample.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from sandwich_verification.ingest.manifest import digest, write_json
from sandwich_verification.schemas import SeedCase
from screen_public_rpc_candidates import (
    ROUTER, SWAP_TOPIC, TOKEN_SOURCES, KNOWN_TOKENS, WBTC, WETH, USDC, DAI, UNI,
    known_transaction_hashes, rpc_pool, run_scope_gate,
)


SOURCE_COMMIT = "79d31e0a07b702b5eabb849ac5d513863cad8bb3"
SOURCE_RELATIVE_PATH = "data/mev/sandwiching/ethereum/mev_sandwich_results_1.json"
SOURCE_URL = ("https://raw.githubusercontent.com/christoftorres/Rolling-in-the-Shadows/"
              f"{SOURCE_COMMIT}/{SOURCE_RELATIVE_PATH}")
EXPECTED_SOURCE_SHA256 = "10a64416d307c9eabe2fbf55bc1ddb d892011d873cb62ad5bedc56e99ea6942b".replace(" ", "")
FIRST_POS_BLOCK = 15_537_394
EXACT_INPUT_SELECTORS = {"0x38ed1739": 2, "0x7ff36ab5": 1, "0x18cbafe5": 2}
STRATA = ("adjacent", "background_same_pool_swap", "disagreement_revert_ambiguous")


def word(payload: bytes, position: int) -> int:
    start = position * 32
    if start + 32 > len(payload):
        raise ValueError("truncated ABI word")
    return int.from_bytes(payload[start:start + 32], "big")


def decode_one_hop(victim: dict) -> dict | None:
    if victim.get("to", "").lower() != ROUTER:
        return None
    calldata = victim.get("input", "")
    selector = calldata[:10].lower()
    path_word = EXACT_INPUT_SELECTORS.get(selector)
    if path_word is None or not calldata.startswith("0x"):
        return None
    try:
        payload = bytes.fromhex(calldata[10:])
        offset = word(payload, path_word)
        path_length = word(payload, offset // 32)
        if path_length != 2:
            return None
        path_start = offset + 32
        if path_start + 64 > len(payload):
            return None
        path = ["0x" + payload[path_start + 12:path_start + 32].hex(),
                "0x" + payload[path_start + 44:path_start + 64].hex()]
        if path[0] == path[1]:
            return None
        if selector == "0x7ff36ab5":
            method = "swapExactETHForTokens"
            amount_in = int(victim.get("value", "0x0"), 16)
            recipient_word = word(payload, 2)
        else:
            method = "swapExactTokensForTokens" if selector == "0x38ed1739" else "swapExactTokensForETH"
            amount_in = word(payload, 0)
            recipient_word = word(payload, 3)
        recipient = "0x" + recipient_word.to_bytes(32, "big")[-20:].hex()
        if amount_in <= 0:
            return None
        return dict(selector=selector, method=method, path=path, recipient=recipient,
                    amount_in_raw=str(amount_in))
    except (ValueError, TypeError, OverflowError):
        return None


def source_rows(path: Path, excluded_hashes: set[str],
                expected_source_sha256: str = EXPECTED_SOURCE_SHA256):
    raw_hash = digest(path)
    if raw_hash != expected_source_sha256:
        raise ValueError("Downloaded source shard checksum differs from the pinned artifact")
    rows = []
    seen_victims = set()
    rejected = Counter()
    min_block, max_block = 2**63, 0
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSONL source line {line_no}") from error
        block_number = event.get("block_number")
        if type(block_number) is not int or block_number >= FIRST_POS_BLOCK:
            rejected["non_premerge_or_missing_block"] += len(event.get("victim_transactions", []))
            continue
        min_block, max_block = min(min_block, block_number), max(max_block, block_number)
        if block_number < 11_565_019:
            rejected["before_paper_coverage"] += len(event.get("victim_transactions", []))
            continue
        if len(event.get("victim_transactions", [])) == 0:
            rejected["no_victim"] += 1
            continue
        front, back = event.get("attacker_transaction_1", {}), event.get("attacker_transaction_2", {})
        for victim in event["victim_transactions"]:
            victim_hash = str(victim.get("hash", "")).lower()
            if victim.get("exchange_name") != "Uniswap V2":
                rejected["not_uniswap_v2"] += 1
                continue
            decoded = decode_one_hop(victim)
            if decoded is None:
                rejected["not_router02_exact_input_one_hop"] += 1
                continue
            front_hash, back_hash = str(front.get("hash", "")).lower(), str(back.get("hash", "")).lower()
            if not victim_hash.startswith("0x") or not front_hash.startswith("0x") or not back_hash.startswith("0x"):
                rejected["missing_role_hash"] += 1
                continue
            if victim_hash in excluded_hashes or front_hash in excluded_hashes or back_hash in excluded_hashes:
                rejected["overlaps_previously_known_seed"] += 1
                continue
            if victim_hash in seen_victims:
                rejected["duplicate_victim_event"] += 1
                continue
            try:
                vi = int(victim["transactionIndex"])
                fi = int(front["transactionIndex"])
                bi = int(back["transactionIndex"])
                pair = str(victim["exchange_address"]).lower()
                if not (pair.startswith("0x") and len(pair) == 42 and fi < vi < bi):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                rejected["invalid_role_indices_or_pool"] += 1
                continue
            source_event_id = str(event.get("id", event.get("_id", {}).get("$oid", "unknown")))
            case_id = f"RIS_{source_event_id[:12]}_{victim_hash[2:10]}"
            seed = SeedCase.model_validate(dict(
                case_id=case_id,
                kind="ETHEREUM_SEED",
                chain_id=1,
                candidate_source="Rolling in the Shadows Ethereum sandwich dataset; source detector output",
                source_commit=SOURCE_COMMIT,
                sampling_group="published_seed",
                intervention_spec_version="remove-suspects-v1",
                victim_tx=victim_hash,
                suspected_attacker_txs=[front_hash, back_hash],
                block_number=block_number,
                hardfork="pre-Merge PoW (pinned shard range)",
                scope_verified=False,
                note=("Published detector candidate. Front/back roles are source hypotheses only; "
                      "not ground truth, common ownership, intent, or proof of victim harm."),
            ))
            seen_victims.add(victim_hash)
            adjacent = fi == vi - 1 and bi == vi + 1
            path_pair = set(decoded["path"])
            rows.append(dict(case=seed.model_dump(), metadata=dict(
                source_event_id=source_event_id,
                pair=pair,
                front_index=fi,
                victim_index=vi,
                back_index=bi,
                exchange_name=victim.get("exchange_name"),
                victim_method=decoded["method"],
                victim_selector=decoded["selector"],
                path=decoded["path"],
                recipient=decoded["recipient"],
                amount_in_raw=decoded["amount_in_raw"],
                structural_adjacent_hint=adjacent,
                known_source_token_pair=path_pair.issubset(KNOWN_TOKENS),
                initial_stratum="adjacent" if adjacent else "disagreement_revert_ambiguous",
                initial_subtype="source_indices_literal_neighbors" if adjacent else "nonadjacent_pending_pool_log_check",
            )))
    if min_block == 2**63:
        min_block = None
    return rows, dict(rejected), min_block, max_block, raw_hash


def ensure_source(path: Path, download: bool) -> None:
    """Fetch the immutable pinned shard only when explicitly requested."""
    if path.exists():
        return
    if not download:
        raise FileNotFoundError(
            f"Pinned source shard not found at {path}; pass --download-source to fetch it"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(SOURCE_URL, timeout=90) as response:
        payload = response.read()
    observed = hashlib.sha256(payload).hexdigest()
    if observed != EXPECTED_SOURCE_SHA256:
        raise ValueError("Downloaded source shard checksum differs from the pinned artifact")
    with path.open("xb") as stream:
        stream.write(payload)


def classify_pool_brackets(rpc, rows: list[dict], raw_dir: Path):
    groups: dict[tuple[int, str], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["case"]["block_number"], row["metadata"]["pair"])].append(row)
    keys = sorted(groups)
    log_map = {}
    log_records = []
    calls = [("eth_getLogs", [{"fromBlock": hex(block), "toBlock": hex(block),
                                "address": pair, "topics": [SWAP_TOPIC]}]) for block, pair in keys]
    for offset in range(0, len(calls), 20):
        result_batch = rpc.call_batch(calls[offset:offset + 20])
        for key, logs in zip(keys[offset:offset + 20], result_batch):
            if not isinstance(logs, list):
                logs = []
            log_map[key] = logs
            log_records.append(dict(block_number=key[0], pair=key[1], logs=logs))
    log_path = raw_dir / "same_pool_swap_logs.jsonl"
    with log_path.open("x", encoding="utf-8", newline="\n") as stream:
        for record in log_records:
            stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")

    for row in rows:
        case, meta = row["case"], row["metadata"]
        logs = log_map[(case["block_number"], meta["pair"])]
        swap_txs = {}
        for log in logs:
            try:
                if (log.get("topics", [None])[0].lower() == SWAP_TOPIC
                        and log.get("address", "").lower() == meta["pair"]):
                    swap_txs[int(log["transactionIndex"], 16)] = log["transactionHash"].lower()
            except (AttributeError, KeyError, TypeError, ValueError):
                continue
        roles = {meta["front_index"]: case["suspected_attacker_txs"][0].lower(),
                 meta["victim_index"]: case["victim_tx"].lower(),
                 meta["back_index"]: case["suspected_attacker_txs"][1].lower()}
        role_logs_match = all(swap_txs.get(index) == tx_hash for index, tx_hash in roles.items())
        low, high = meta["front_index"], meta["back_index"]
        background = [index for index in sorted(swap_txs)
                      if low < index < high and index not in roles]
        adjacent = meta["front_index"] == meta["victim_index"] - 1 and meta["back_index"] == meta["victim_index"] + 1
        if role_logs_match and adjacent:
            stratum, subtype = "adjacent", "all_three_role_transactions_emit_pair_swap"
        elif role_logs_match and background:
            stratum, subtype = "background_same_pool_swap", "one_or_more_other_pair_swap_transactions_between_legs"
        else:
            stratum = "disagreement_revert_ambiguous"
            subtype = "source_roles_not_all_confirmed_as_same_pair_swaps" if not role_logs_match else "nonadjacent_without_extra_pair_swap"
        meta.update(primary_stratum=stratum, stratum_subtype=subtype,
                    role_swap_logs_match=role_logs_match,
                    background_same_pool_swap_count=len(background),
                    background_same_pool_swap_indices=background,
                    same_pool_swap_transaction_count=len(swap_txs))
        case["note"] += f" Structural stratum after same-pair Swap-log check: {stratum} ({subtype})."
    return len(groups), len(calls), digest(log_path), log_path


def choose_sample(rows: list[dict], seed: int, per_stratum: int):
    groups = defaultdict(list)
    for row in rows:
        groups[row["metadata"]["primary_stratum"]].append(row)
    selected = []
    for stratum in STRATA:
        ordered = sorted(groups.get(stratum, []), key=lambda row: hashlib.sha256(
            f"{seed}:{row['case']['case_id']}".encode()).digest())
        selected.extend(ordered[:per_stratum])
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=REPO / "data" / "raw" / "rolling-shadows-79d31e0a" / "mev_sandwich_results_1.json")
    parser.add_argument("--rpc-url", default="https://eth-mainnet.public.blastapi.io")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scope-per-stratum", type=int, default=10)
    parser.add_argument("--download-source", action="store_true",
                        help="download the pinned 17 MB shard if it is not already cached")
    args = parser.parse_args()

    ensure_source(args.source, args.download_source)
    excluded = known_transaction_hashes()
    rows, rejected, minimum, maximum, source_hash = source_rows(args.source, excluded)
    if not rows:
        raise SystemExit("No candidate survived the pinned source, Uniswap V2, Router02 and one-hop filters")
    run_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_rolling_" + source_hash[:8]
    raw_dir = REPO / "data" / "raw" / f"rolling-screen-{run_tag}"
    raw_dir.mkdir(parents=True, exist_ok=False)
    rpc = rpc_pool(args.rpc_url)
    if int(rpc.call("eth_chainId", []), 16) != 1:
        raise SystemExit("RPC is not Ethereum mainnet")
    unique_groups, log_calls, swap_log_hash, swap_log_path = classify_pool_brackets(rpc, rows, raw_dir)
    rows.sort(key=lambda row: (STRATA.index(row["metadata"]["primary_stratum"]),
                               row["case"]["block_number"], row["case"]["case_id"]))

    gate_sample = choose_sample(rows, args.seed, args.scope_per_stratum)
    token_scoped = [row for row in rows if row["metadata"]["known_source_token_pair"]]
    # The strict-token subset is deliberately screened in full; it is small and
    # its token source/runtime evidence can be reviewed rather than assumed.
    selected_by_id = {row["case"]["case_id"]: row for row in gate_sample}
    for row in token_scoped:
        selected_by_id.setdefault(row["case"]["case_id"], row)
    scope_sample = list(selected_by_id.values())

    manifests = REPO / "data" / "manifests"
    output_pool = manifests / f"rolling-shadows-candidate-pool-{run_tag}.jsonl"
    output_strata = manifests / f"rolling-shadows-strata-{run_tag}.csv"
    output_scope = manifests / f"rolling-shadows-scope-{run_tag}.jsonl"
    with output_pool.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            case = SeedCase.model_validate(row["case"])
            stream.write(json.dumps(case.model_dump(), sort_keys=True, separators=(",", ":")) + "\n")

    scope_results = []
    for row in scope_sample:
        block = rpc.call("eth_getBlockByNumber", [hex(row["case"]["block_number"]), False])
        if not block or int(block["number"], 16) != row["case"]["block_number"]:
            scope_results.append(dict(case_id=row["case"]["case_id"], gate_status="SCOPE_UNVERIFIED",
                                     reason_codes=["BLOCK_METADATA_UNAVAILABLE"]))
            continue
        if int(block.get("difficulty", "0x0"), 16) == 0 or row["case"]["block_number"] >= FIRST_POS_BLOCK:
            scope_results.append(dict(case_id=row["case"]["case_id"], gate_status="REJECTED",
                                     reason_codes=["NOT_PREMERGE"]))
            continue
        enriched = dict(row)
        enriched["case"] = SeedCase.model_validate({**row["case"], "block_hash": block["hash"].lower(),
            "parent_hash": block["parentHash"].lower()}).model_dump()
        scope_results.append(run_scope_gate(rpc, enriched, raw_dir))
    with output_scope.open("x", encoding="utf-8", newline="\n") as stream:
        for item in scope_results:
            stream.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")

    status_by_id = {item["case_id"]: item["gate_status"] for item in scope_results}
    with output_strata.open("x", encoding="utf-8-sig", newline="") as stream:
        fields = ["case_id", "source_event_id", "block_number", "pair", "front_index", "victim_index",
                  "back_index", "victim_tx", "front_tx", "back_tx", "victim_method", "path",
                  "primary_stratum", "stratum_subtype", "role_swap_logs_match",
                  "background_same_pool_swap_count", "known_source_token_pair", "scope_gate_status"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            case, meta = row["case"], row["metadata"]
            writer.writerow(dict(case_id=case["case_id"], source_event_id=meta["source_event_id"],
                block_number=case["block_number"], pair=meta["pair"], front_index=meta["front_index"],
                victim_index=meta["victim_index"], back_index=meta["back_index"], victim_tx=case["victim_tx"],
                front_tx=case["suspected_attacker_txs"][0], back_tx=case["suspected_attacker_txs"][1],
                victim_method=meta["victim_method"], path="->".join(meta["path"]),
                primary_stratum=meta["primary_stratum"], stratum_subtype=meta["stratum_subtype"],
                role_swap_logs_match=meta["role_swap_logs_match"],
                background_same_pool_swap_count=meta["background_same_pool_swap_count"],
                known_source_token_pair=meta["known_source_token_pair"],
                scope_gate_status=status_by_id.get(case["case_id"], "NOT_SELECTED_FOR_SCOPE_GATE")))

    counts = Counter(row["metadata"]["primary_stratum"] for row in rows)
    gate_counts = Counter(item["gate_status"] for item in scope_results)
    scoped_token_counts = Counter(row["metadata"]["primary_stratum"] for row in token_scoped)
    manifest = dict(
        status="COMPLETE_SCREENING_SCOPE_SAMPLE",
        dataset="Rolling in the Shadows Ethereum sandwich detector output, one JSONL shard",
        dataset_repository="https://github.com/christoftorres/Rolling-in-the-Shadows",
        dataset_commit=SOURCE_COMMIT,
        dataset_file=SOURCE_RELATIVE_PATH,
        dataset_file_url=SOURCE_URL,
        dataset_file_sha256=source_hash,
        dataset_file_bytes=args.source.stat().st_size,
        observed_shard_range=dict(min_block=minimum, max_block=maximum, all_pre_merge=maximum < FIRST_POS_BLOCK),
        paper_ethereum_coverage=dict(from_block=11_565_019, to_block=18_037_987),
        selection=dict(seed=args.seed, rule="sha256(seed:case_id) ascending within each verified structural stratum",
                       scope_gate_per_stratum=args.scope_per_stratum),
        source_labels_are_ground_truth=False,
        known_prior_seed_role_hashes_excluded=sorted(excluded),
        source_rows_read=5000,
        candidate_count=len(rows),
        candidate_filters=dict(exchange_name="Uniswap V2", router=ROUTER,
            exact_input_selectors=sorted(EXACT_INPUT_SELECTORS), one_hop=True),
        rejected_counts=dict(rejected),
        stratum_counts=dict(counts),
        known_source_token_candidate_count=len(token_scoped),
        known_source_token_stratum_counts=dict(scoped_token_counts),
        pair_block_groups_checked=unique_groups,
        pair_swap_log_rpc_methods=log_calls,
        pair_swap_logs_path=str(swap_log_path.relative_to(REPO)),
        pair_swap_logs_sha256=swap_log_hash,
        scope_sample_count=len(scope_sample),
        scope_gate_counts=dict(gate_counts),
        scope_results_path=str(output_scope.relative_to(REPO)),
        scope_results_sha256=digest(output_scope),
        candidate_pool_path=str(output_pool.relative_to(REPO)),
        candidate_pool_sha256=digest(output_pool),
        strata_path=str(output_strata.relative_to(REPO)),
        strata_sha256=digest(output_strata),
        scope_sample_token_subset="All candidates whose one-hop path is entirely in the manually reviewed token source list were included; remaining scope sample is deterministic and stratified.",
        limitations=[
            "The dataset contains another research detector's candidates and does not supply independent ground truth.",
            "This is one shard, not a complete reproduction of the paper's dataset or detector.",
            "Only direct canonical Uniswap V2 Router02 one-hop exact-input victims were imported.",
            "Source detector front/back roles remain hypotheses; ownership and intent are not inferred.",
            "Scope was run on a deterministic stratified sample plus the small manually source-reviewed-token subset.",
            "Original full-block replay and any counterfactual remain separate later steps.",
        ],
        rpc_source_hosts=rpc.source,
        raw_evidence_directory=str(raw_dir.relative_to(REPO)),
    )
    manifest_path = manifests / f"rolling-shadows-run-{run_tag}.json"
    write_json(manifest_path, manifest)
    write_json(raw_dir / "manifest.json", dict(manifest_file=str(manifest_path.relative_to(REPO)),
        manifest_sha256=digest(manifest_path), raw_dataset_sha256=source_hash,
        pair_swap_logs_sha256=swap_log_hash))
    print(json.dumps(dict(manifest=str(manifest_path.relative_to(REPO)), candidates=len(rows),
        strata=dict(counts), source_reviewed_token_candidates=len(token_scoped),
        scope_gate=dict(gate_counts), raw_evidence=raw_dir.relative_to(REPO).as_posix()), indent=2))


if __name__ == "__main__":
    main()
