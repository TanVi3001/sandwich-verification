"""Reproduce the structural predicates of Remeasuring Algorithm 4 on pilot triples.

This is a deliberately scoped partial reproduction: it validates only the selected
Uniswap V2 front/victim/back triples. It does not run the paper's profitability
algorithm or scan full blocks for candidates.
"""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from report_pilot_resume import load, relative
from screen_public_rpc_candidates import SWAP_TOPIC


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"
PAPER = "https://arxiv.org/abs/2405.17944v2"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def address_from_topic(topic):
    if not isinstance(topic, str) or len(topic) != 66:
        raise ValueError("Malformed indexed address in Swap event")
    return "0x" + topic[-40:].lower()


def swap_direction(step, pair, token0, token1):
    logs = [log for log in step.get("logs", [])
            if log.get("address", "").lower() == pair
            and log.get("topics", [""])[0].lower() == SWAP_TOPIC]
    if len(logs) != 1:
        raise ValueError(f"expected one scoped-pair Swap log, found {len(logs)}")
    log = logs[0]
    if len(log.get("topics", [])) != 3:
        raise ValueError("malformed Uniswap V2 Swap topics")
    data = bytes.fromhex(log.get("data", "").removeprefix("0x"))
    if len(data) != 128:
        raise ValueError("Uniswap V2 Swap data must contain four uint256 values")
    amount0_in, amount1_in, amount0_out, amount1_out = (
        int.from_bytes(data[offset:offset + 32], "big")
        for offset in range(0, 128, 32)
    )
    inputs = [(token0, amount0_in), (token1, amount1_in)]
    outputs = [(token0, amount0_out), (token1, amount1_out)]
    inputs = [token for token, amount in inputs if amount > 0]
    outputs = [token for token, amount in outputs if amount > 0]
    if len(inputs) != 1 or len(outputs) != 1:
        raise ValueError("selected triple requires one-token-in/one-token-out Swap events")
    return dict(token_in=inputs[0], token_out=outputs[0],
                amount_in_raw=str(max(amount0_in, amount1_in)),
                amount_out_raw=str(max(amount0_out, amount1_out)),
                log_index=log.get("logIndex"))


def assess(row):
    case_id = row["case_id"]
    bundle = (ROOT / row["bundle"]).resolve()
    block = load(bundle / "block.json")
    resolved = load(bundle / "resolved_case.json")
    if not row.get("scope_evidence", {}).get("all_parent_code_proofs_verified"):
        raise ValueError(f"{case_id}: scope evidence lacks parent-root proofs")
    if row.get("scope_status") != "SCOPE_VERIFIED":
        raise ValueError(f"{case_id}: scope gate is not verified")

    original_path = (ROOT / row["original_run"]).resolve()
    original = load(original_path / "report.json")
    manifest = load(original_path / "manifest.json")
    if (original.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
            or original.get("original_comparison", {}).get("matched") is not True
            or manifest.get("report_sha256") != sha256(original_path / "report.json")):
        raise ValueError(f"{case_id}: original replay is not checksum-verified and matched")

    transactions = {tx["hash"].lower(): tx for tx in block["transactions"]}
    suspect_hashes = resolved.get("suspected_attacker_txs", [])
    if len(suspect_hashes) != 2:
        raise ValueError(f"{case_id}: expected exactly two selected suspect transactions")
    suspects = sorted((transactions[h.lower()] for h in suspect_hashes),
                      key=lambda tx: int(tx["transactionIndex"], 16))
    victim_hash = resolved["victim_tx"].lower()
    victim = transactions[victim_hash]
    front, back = suspects
    steps = {step["tx_hash"].lower(): step
             for step in original.get("actual_replay", {}).get("steps", [])}
    triplet = [front, victim, back]
    triplet_steps = [steps.get(tx["hash"].lower()) for tx in triplet]
    if any(step is None for step in triplet_steps):
        raise ValueError(f"{case_id}: missing original EVM step for a selected triple member")

    pair = row["scope_evidence"]["factory_get_pair"].lower()
    token0 = row["scope_evidence"]["pair_token0"].lower()
    token1 = row["scope_evidence"]["pair_token1"].lower()
    directions = [swap_direction(step, pair, token0, token1) for step in triplet_steps]

    indices = [int(tx["transactionIndex"], 16) for tx in triplet]
    chronological = indices[0] < indices[1] < indices[2]
    same_sender = front["from"].lower() == back["from"].lower()
    front_to = (front.get("to") or "").lower()
    back_to = (back.get("to") or "").lower()
    same_recipient = bool(front_to and front_to == back_to)
    shared_endpoint = same_sender or same_recipient
    first_direction = (directions[0]["token_in"], directions[0]["token_out"])
    victim_direction = (directions[1]["token_in"], directions[1]["token_out"])
    last_direction = (directions[2]["token_in"], directions[2]["token_out"])
    direction_match = (first_direction == victim_direction
                       and last_direction == (first_direction[1], first_direction[0]))

    predicates = dict(chronological_victim_middle=chronological,
                      shared_sender_or_recipient=shared_endpoint,
                      front_victim_same_direction_back_opposite=direction_match)
    return dict(case_id=case_id, stratum=row["primary_stratum"],
        block_number=row["block_number"], block_hash=block["hash"],
        parent_state_root=row["scope_evidence"]["parent_state_root"],
        selected_pilot_triple=True,
        front_tx=front["hash"].lower(), victim_tx=victim_hash, back_tx=back["hash"].lower(),
        transaction_indices=indices,
        front_sender=front["from"].lower(), back_sender=back["from"].lower(),
        front_recipient=front_to or None, back_recipient=back_to or None,
        same_sender=same_sender, same_recipient=same_recipient,
        swap_directions=dict(front=directions[0], victim=directions[1], back=directions[2]),
        structural_predicates=predicates, structural_match=all(predicates.values()),
        profitability_stage="NOT_REPRODUCED",
        profitability_reason="The saved bundles contain blocks and receipts but no execution traces. Algorithm 1 requires per-address token balance changes, address filtering, and cross-token exchange-path valuation; its full inputs/configuration are not reproduced here.",
        scope_note="Selected candidate triple only; not a full-block scan, detector precision/recall test, ownership proof, or attack label.")


def main():
    rows = [json.loads(line) for line in DEFAULT_CASES.read_text(encoding="utf-8").splitlines()
            if line.strip()]
    results = [assess(row) for row in rows]
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    jsonl = ROOT / "data/manifests" / f"remeasuring-structural-pilot-{tag}.jsonl"
    with jsonl.open("x", encoding="utf-8", newline="\n") as handle:
        for result in results:
            handle.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
    csv_path = ROOT / "data/manifests" / f"remeasuring-structural-pilot-{tag}.csv"
    fields = ["case_id", "stratum", "transaction_indices", "same_sender", "same_recipient",
              "chronological_victim_middle", "shared_sender_or_recipient",
              "front_victim_same_direction_back_opposite", "structural_match",
              "profitability_stage"]
    with csv_path.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for result in results:
            writer.writerow(dict(case_id=result["case_id"], stratum=result["stratum"],
                transaction_indices=",".join(map(str, result["transaction_indices"])),
                same_sender=result["same_sender"], same_recipient=result["same_recipient"],
                chronological_victim_middle=result["structural_predicates"]["chronological_victim_middle"],
                shared_sender_or_recipient=result["structural_predicates"]["shared_sender_or_recipient"],
                front_victim_same_direction_back_opposite=result["structural_predicates"]["front_victim_same_direction_back_opposite"],
                structural_match=result["structural_match"], profitability_stage=result["profitability_stage"]))

    counts = {key: sum(result["structural_predicates"][key] for result in results)
              for key in results[0]["structural_predicates"]} if results else {}
    same_sender = sum(result["same_sender"] for result in results)
    same_recipient = sum(result["same_recipient"] for result in results)
    aggregate = dict(schema_version=1, created_at_utc=datetime.now(timezone.utc).isoformat(),
        method="Remeasuring et al. Algorithm 4 structural predicates only",
        method_source=PAPER, implementation_scope="Selected Uniswap V2 front/victim/back triple in each of 30 pilot cases; not a full detector reproduction.",
        case_snapshot=relative(DEFAULT_CASES), case_snapshot_sha256=sha256(DEFAULT_CASES),
        cases=len(results), structural_matches=sum(result["structural_match"] for result in results),
        structural_predicate_pass_counts=counts, same_sender_pairs=same_sender,
        same_recipient_pairs=same_recipient,
        profitability_reproduced=0, full_block_scanned=False,
        case_results=relative(jsonl), case_results_sha256=sha256(jsonl),
        summary_csv=relative(csv_path), summary_csv_sha256=sha256(csv_path),
        code_sha256=sha256(Path(__file__)),
        limitations=["Candidate triples were selected by the existing pilot; structural matches are not detector precision/recall.",
            "The profitability stage was not reproduced because transaction-level execution traces and full token exchange-path inputs are absent.",
            "Algorithm 4 classifies sandwich patterns; it does not use the project's remove-suspects intervention, so output deltas are not a same-intervention baseline comparison.",
            "Shared transaction recipient can be a router and does not prove common ownership."])
    aggregate_path = ROOT / "data/manifests" / f"remeasuring-structural-aggregate-{tag}.json"
    aggregate_path.write_text(json.dumps(aggregate, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(dict(status="DONE", aggregate=relative(aggregate_path),
        cases=len(results), structural_matches=aggregate["structural_matches"],
        structural_predicate_pass_counts=counts, same_sender_pairs=same_sender,
        same_recipient_pairs=same_recipient, profitability_reproduced=0,
        case_results=relative(jsonl), summary_csv=relative(csv_path)), indent=2))


if __name__ == "__main__":
    main()
