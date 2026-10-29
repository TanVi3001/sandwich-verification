#!/usr/bin/env python3
"""Compare exact remove-suspects output with a fixed-input V2 pool-event model.

The model is deliberately narrower than EVM replay. It is exploratory unless
the initial reserves are supplied with a parent-root proof.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
SYNC_TOPIC = "0x1c411e9a96e071241c2f21f7726b17ae89e3cab4c78be50e062b03a9fffbbad1"
SWAP_TOPIC = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"


class BaselineUnsupported(Exception):
    pass


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def words(data: str, count: int) -> list[int]:
    body = data.removeprefix("0x")
    if len(body) != count * 64:
        raise BaselineUnsupported(f"Expected {count} ABI words; got {len(body) // 64}.")
    try:
        return [int(body[i * 64 : (i + 1) * 64], 16) for i in range(count)]
    except ValueError as exc:
        raise BaselineUnsupported("Malformed event data.") from exc


def pair_swaps_before_victim(
    steps: list[dict[str, Any]], pair: str, victim_tx: str
) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    victim_seen = False
    for step in steps:
        tx_hash = str(step.get("tx_hash", "")).lower()
        pending_sync: list[int] | None = None
        found_swap = False
        for log in step.get("logs", []):
            if str(log.get("address", "")).lower() != pair:
                continue
            topics = log.get("topics", [])
            topic0 = str(topics[0]).lower() if topics else ""
            if topic0 == SYNC_TOPIC:
                if pending_sync is not None:
                    raise BaselineUnsupported(f"Multiple unpaired Sync logs in tx {tx_hash}.")
                pending_sync = words(str(log.get("data", "")), 2)
            elif topic0 == SWAP_TOPIC:
                if pending_sync is None:
                    raise BaselineUnsupported(f"Swap without preceding Sync in tx {tx_hash}.")
                amounts = words(str(log.get("data", "")), 4)
                events.append(
                    {
                        "tx_hash": tx_hash,
                        "sync_after": pending_sync,
                        "amount0_in": amounts[0],
                        "amount1_in": amounts[1],
                        "amount0_out": amounts[2],
                        "amount1_out": amounts[3],
                    }
                )
                pending_sync = None
                found_swap = True
            else:
                raise BaselineUnsupported(
                    f"Unsupported target-pair event {topic0 or '<no topic>'} in tx {tx_hash}."
                )
        if pending_sync is not None:
            raise BaselineUnsupported(f"Sync without Swap in tx {tx_hash}.")
        if tx_hash == victim_tx:
            if not found_swap:
                raise BaselineUnsupported("Victim transaction has no target-pair Swap event.")
            victim_seen = True
            break
    if not victim_seen:
        raise BaselineUnsupported("Victim transaction not found in original replay steps.")
    return events


def quote_and_apply(
    reserve0: int,
    reserve1: int,
    event: dict[str, Any],
    *,
    require_observed_match: bool,
) -> tuple[int, int, int, int]:
    amount0_in = int(event["amount0_in"])
    amount1_in = int(event["amount1_in"])
    amount0_out = int(event["amount0_out"])
    amount1_out = int(event["amount1_out"])

    if amount0_in > 0 and amount1_in == 0 and amount0_out == 0 and amount1_out > 0:
        amount_in = amount0_in
        amount_out = (amount_in * 997 * reserve1) // (reserve0 * 1000 + amount_in * 997)
        next0, next1 = reserve0 + amount_in, reserve1 - amount_out
        observed_out = amount1_out
    elif amount1_in > 0 and amount0_in == 0 and amount1_out == 0 and amount0_out > 0:
        amount_in = amount1_in
        amount_out = (amount_in * 997 * reserve0) // (reserve1 * 1000 + amount_in * 997)
        next0, next1 = reserve0 - amount_out, reserve1 + amount_in
        observed_out = amount0_out
    else:
        raise BaselineUnsupported("Only ordinary one-sided V2 swaps are supported.")

    if amount_out <= 0 or next0 <= 0 or next1 <= 0:
        raise BaselineUnsupported("Pool quote produced a non-positive reserve or output.")
    if require_observed_match:
        if amount_out != observed_out:
            raise BaselineUnsupported(
                f"Original event replay mismatch: predicted {amount_out}, observed {observed_out}."
            )
        if [next0, next1] != [int(x) for x in event["sync_after"]]:
            raise BaselineUnsupported("Original reserve recurrence does not match Sync log.")
    return amount_out, next0, next1, observed_out


def sign(value: int) -> int:
    return (value > 0) - (value < 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, type=Path, help="case manifest JSON")
    parser.add_argument("--scope", required=True, type=Path, help="scope sidecar with token order")
    parser.add_argument("--original-report", required=True, type=Path)
    parser.add_argument("--scoped-output", required=True, type=Path)
    parser.add_argument("--victim-tx", required=True, help="victim hash from the frozen case input")
    parser.add_argument("--amount-out-min-raw", type=int,
                        help="decoded victim amountOutMin, for success-status comparison")
    parser.add_argument("--parent-reserves", type=Path,
                        help="JSON with reserve0/reserve1, parent_state_root, proof_verified=true")
    parser.add_argument("--victim-prefix-audit", type=Path,
                        help="nonce audit proving a successful victim prefix before a later nonce gap")
    parser.add_argument("--allow-inferred-parent-reserves", action="store_true",
                        help="explicitly allow reverse-inferred reserves; result is exploratory only")
    parser.add_argument("--exclude-from-confirmatory", action="store_true",
                        help="retain a proof-backed result but mark it exploratory because outcomes were already examined")
    parser.add_argument("--confirmatory-exclusion-reason",
                        help="specific reason to record when --exclude-from-confirmatory is set")
    parser.add_argument("--materiality-bps", type=int, default=100)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    try:
        case = read_json(args.case)
        scope = read_json(args.scope)
        original = read_json(args.original_report)
        scoped = read_json(args.scoped_output)
        remove_report_path = Path(str(case.get("counterfactual", {}).get("run", ""))) / "report.json"
        if not remove_report_path.is_file():
            raise BaselineUnsupported(f"Saved full-EVM removal report is missing: {remove_report_path}")
        removal = read_json(remove_report_path)
        prefix_audit = read_json(args.victim_prefix_audit) if args.victim_prefix_audit else None
        victim_tx = args.victim_tx.lower()
        pair = str(case["pool"]).lower()
        parent_root = str(case["parent_state_root"]).lower()
        if not original.get("original_comparison", {}).get("matched"):
            raise BaselineUnsupported("Matched original replay is required.")
        if str(original.get("block_hash", "")).lower() != str(case.get("block_hash", "")).lower():
            raise BaselineUnsupported("Original report block hash differs from the frozen case.")
        if str(original.get("parent_state_root", "")).lower() != parent_root:
            raise BaselineUnsupported("Original report parent root differs from the frozen case.")
        if str(removal.get("block_hash", "")).lower() != str(case.get("block_hash", "")).lower():
            raise BaselineUnsupported("Removal report block hash differs from the frozen case.")
        if str(removal.get("parent_state_root", "")).lower() != parent_root:
            raise BaselineUnsupported("Removal report parent root differs from the frozen case.")
        removal_execution = removal.get("counterfactual_execution", {})
        full_block_complete = removal_execution.get("full_block_execution_complete") is True
        prefix_nonce = (prefix_audit or {}).get("nonce_dependency") or {}
        prefix_horizon = (prefix_audit or {}).get("victim_horizon") or {}
        prefix_supported = (
            removal.get("replay_status") == "INCONCLUSIVE"
            and "PROTOCOL_INVALID" in removal.get("reason_codes", [])
            and removal_execution.get("valid") is False
            and prefix_nonce.get("kind") == "NONCE_GAP_CAUSED_BY_REMOVAL"
            and prefix_nonce.get("dependency") is True
            and prefix_horizon.get("comparable") is True
            and prefix_horizon.get("horizon") == "victim_transaction_inclusive_prefix_only"
            and prefix_horizon.get("full_block_branch_valid") is False
            and (prefix_audit or {}).get("case_id") == case.get("case_id")
            and (prefix_audit or {}).get("artifacts", {}).get("original_report_sha256") == sha256(args.original_report)
            and (prefix_audit or {}).get("artifacts", {}).get("counterfactual_report_sha256") == sha256(remove_report_path)
        )
        if not full_block_complete and not prefix_supported:
            raise BaselineUnsupported("Removal has neither a complete block branch nor a checksummed successful victim-prefix nonce-gap audit.")
        if not case.get("scope", {}).get("status") == "SCOPE_VERIFIED":
            raise BaselineUnsupported("Frozen scope gate is not passed.")
        cf = case.get("counterfactual", {})
        if not cf.get("victim_output_comparable"):
            raise BaselineUnsupported("Matched full-EVM removal victim-horizon output is unavailable.")
        if full_block_complete and not cf.get("full_block_execution_complete"):
            raise BaselineUnsupported("Frozen case manifest does not attest the complete full-block branch.")
        if prefix_supported and cf.get("full_block_execution_complete"):
            raise BaselineUnsupported("Frozen case manifest incorrectly marks the nonce-gap branch full-block complete.")
        if not scoped.get("comparison", {}).get("comparable"):
            raise BaselineUnsupported("Scoped victim output sidecar is not comparable.")
        if str(scope.get("block_hash", "")).lower() != str(case.get("block_hash", "")).lower():
            raise BaselineUnsupported("Scope and case block hashes differ.")
        details = scope.get("evidence", {}).get("details", {})
        if not details.get("canonical_v2") and not scope.get("scope_verified"):
            raise BaselineUnsupported("Canonical Uniswap V2 evidence is missing.")

        actual_output = int(scoped["comparison"]["actual_output_raw"])
        full_output = int(scoped["comparison"]["counterfactual_output_raw"])
        victim_event_output = int(details["victim_output_raw"])
        if actual_output != victim_event_output or actual_output <= 0:
            raise BaselineUnsupported("Scope and scoped-output actual output disagree.")

        steps = original.get("actual_replay", {}).get("steps", [])
        original_victim_steps = [step for step in steps if str(step.get("tx_hash", "")).lower() == victim_tx]
        if len(original_victim_steps) != 1 or int(original_victim_steps[0].get("status", 0)) != 1:
            raise BaselineUnsupported("Matched original victim must execute successfully exactly once.")
        removal_steps = removal.get("counterfactual_execution", {}).get("steps", [])
        removal_victim_steps = [step for step in removal_steps if str(step.get("tx_hash", "")).lower() == victim_tx]
        if len(removal_victim_steps) != 1 or int(removal_victim_steps[0].get("status", 0)) != 1:
            raise BaselineUnsupported("Full-EVM removal victim must execute successfully in the comparable horizon.")
        if prefix_supported:
            failing_index = int(prefix_nonce["failing_original_index"])
            if failing_index <= int(original_victim_steps[0]["index"]):
                raise BaselineUnsupported("Nonce-gap transaction does not occur after the victim horizon.")
            if (str(prefix_horizon.get("actual_output_raw")) != str(scoped["comparison"].get("actual_output_raw"))
                    or str(prefix_horizon.get("counterfactual_output_raw")) != str(scoped["comparison"].get("counterfactual_output_raw"))):
                raise BaselineUnsupported("Nonce audit prefix outputs do not match the scoped-output sidecar.")
        events = pair_swaps_before_victim(steps, pair, victim_tx)
        victim_matches = [event for event in events if event["tx_hash"] == victim_tx]
        if len(victim_matches) != 1:
            raise BaselineUnsupported("Exactly one victim Swap event is required.")
        victim_event = victim_matches[0]
        suspects = {str(x).lower() for x in case.get("suspect_role_hashes_unlabeled", [])}
        if victim_tx not in suspects or len(suspects - {victim_tx}) != 2:
            raise BaselineUnsupported("Expected the frozen front/victim/back hash triple.")
        removed_hashes = suspects - {victim_tx}

        inferred = False
        proof_metadata: dict[str, str] | None = None
        if args.parent_reserves:
            proof = read_json(args.parent_reserves)
            if not proof.get("proof_verified"):
                raise BaselineUnsupported("Parent reserve file must declare proof_verified=true.")
            if str(proof.get("parent_state_root", "")).lower() != parent_root:
                raise BaselineUnsupported("Parent reserve proof root does not match the case root.")
            if str(proof.get("storage_slot", "")).lower() not in {"8", "0x8"}:
                raise BaselineUnsupported("Parent reserve proof must cover canonical Uniswap V2 storage slot 8.")
            proof_artifact_value = proof.get("proof_artifact")
            proof_digest = str(proof.get("proof_sha256", "")).lower()
            verifier = str(proof.get("proof_verifier", "")).strip()
            if not proof_artifact_value or len(proof_digest) != 64 or not verifier:
                raise BaselineUnsupported("Reserve sidecar must name the raw proof, SHA-256, and verifier.")
            proof_artifact_path = Path(str(proof_artifact_value))
            if not proof_artifact_path.is_absolute():
                proof_artifact_path = args.parent_reserves.parent / proof_artifact_path
            if not proof_artifact_path.is_file() or sha256(proof_artifact_path) != proof_digest:
                raise BaselineUnsupported("Raw parent proof artifact is missing or its SHA-256 does not match.")
            reserve0, reserve1 = int(proof["reserve0"]), int(proof["reserve1"])
            reserve_source = str(proof.get("source", "parent-storage-proof"))
            try:
                portable_proof_artifact = proof_artifact_path.resolve().relative_to(REPO).as_posix()
            except ValueError:
                portable_proof_artifact = str(proof_artifact_path.resolve())
            proof_metadata = {
                "proof_sha256": proof_digest,
                "proof_verifier": verifier,
                "proof_artifact": portable_proof_artifact,
                "storage_slot": "0x8",
            }
        else:
            if not args.allow_inferred_parent_reserves:
                raise BaselineUnsupported("Supply proof-backed reserves or pass the explicit exploratory flag.")
            first = events[0]
            reserve0 = int(first["sync_after"][0]) - int(first["amount0_in"]) + int(first["amount0_out"])
            reserve1 = int(first["sync_after"][1]) - int(first["amount1_in"]) + int(first["amount1_out"])
            inferred = True
            reserve_source = "reverse-inferred-from-first-original-Sync-and-Swap"
        if reserve0 <= 0 or reserve1 <= 0:
            raise BaselineUnsupported("Starting reserves must be positive.")

        # Reproduce the observed path first. The supplied/inferred starting
        # reserves must reproduce every target-pair swap through the victim.
        original_r0, original_r1 = reserve0, reserve1
        observed_victim_output: int | None = None
        for event in events:
            amount_out, original_r0, original_r1, observed_out = quote_and_apply(
                original_r0, original_r1, event, require_observed_match=True
            )
            if event["tx_hash"] == victim_tx:
                observed_victim_output = amount_out
        if observed_victim_output != actual_output:
            raise BaselineUnsupported("Replayed original victim output differs from the scoped output.")

        # Re-run the same observed fixed inputs with the two suspect txs omitted.
        pool_r0, pool_r1 = reserve0, reserve1
        pool_victim_output: int | None = None
        prefix_events = [event for event in events if event["tx_hash"] != victim_tx]
        for event in prefix_events:
            if event["tx_hash"] in removed_hashes:
                continue
            _, pool_r0, pool_r1, _ = quote_and_apply(
                pool_r0, pool_r1, event, require_observed_match=False
            )
        pool_victim_output, _, _, _ = quote_and_apply(
            pool_r0, pool_r1, victim_event, require_observed_match=False
        )

        full_delta = full_output - actual_output
        pool_delta = pool_victim_output - actual_output
        method_diff = full_output - pool_victim_output
        diff_bps = abs(method_diff) * 10_000 / actual_output
        minout_disagreement = None
        if args.amount_out_min_raw is not None:
            full_pass = full_output >= args.amount_out_min_raw
            pool_pass = pool_victim_output >= args.amount_out_min_raw
            minout_disagreement = full_pass != pool_pass
        material = diff_bps >= args.materiality_bps or minout_disagreement is True
        if inferred:
            status = "EXPLORATORY_UNPROVEN_PARENT_RESERVES"
        elif args.exclude_from_confirmatory:
            status = "PROOF_BACKED_EXPLORATORY_EXCLUDED"
        else:
            status = "PROOF_BACKED_POOL_EVENT_RESULT"
        output = {
            "schema_version": 1,
            "case_id": case["case_id"],
            "model": "pool-event-v1",
            "status": status,
            "confirmatory_eligible": not inferred and not args.exclude_from_confirmatory,
            "confirmatory_exclusion_reason": (
                args.confirmatory_exclusion_reason or
                "Case outcome was examined during feasibility work before pool-event-v1 was frozen."
                if args.exclude_from_confirmatory else None
            ),
            "pool": pair,
            "parent_state_root": parent_root,
            "parent_reserves": {
                "reserve0": str(reserve0),
                "reserve1": str(reserve1),
                "source": reserve_source,
                "proof_verified": not inferred,
                "proof_metadata": proof_metadata,
            },
            "original_replay_check": {
                "matched_original_required": True,
                "target_pair_swaps_through_victim": len(events),
                "reproduced_all_observed_swap_outputs_and_sync_reserves": True,
                "reproduced_victim_output_raw": str(observed_victim_output),
            },
            "victim_horizon": {
                "comparable": True,
                "horizon": "victim_transaction_inclusive_prefix_only" if prefix_supported else "full_valid_block_victim_step",
                "full_block_branch_valid": bool(removal_execution.get("valid") is True and full_block_complete),
                "first_invalid_original_index": prefix_nonce.get("failing_original_index") if prefix_supported else None,
            },
            "comparison": {
                "output_asset": scoped["comparison"]["asset"],
                "actual_output_raw": str(actual_output),
                "full_evm_remove_output_raw": str(full_output),
                "pool_event_remove_output_raw": str(pool_victim_output),
                "full_evm_effect_raw": str(full_delta),
                "pool_event_effect_raw": str(pool_delta),
                "method_difference_raw": str(method_diff),
                "absolute_method_difference_bps_of_actual_output": diff_bps,
                "materiality_threshold_bps": args.materiality_bps,
                "material_disagreement": material,
                "effect_direction_disagrees": sign(full_delta) != sign(pool_delta),
                "amount_out_min_raw": str(args.amount_out_min_raw) if args.amount_out_min_raw is not None else None,
                "amount_out_min_status_disagrees": minout_disagreement,
            },
            "limitations": [
                "Pool-only baseline holds observed pair inputs for retained pre-victim swaps fixed.",
                "No router, callback, token, nonce, funding, gas, or whole-block execution is modeled.",
                "Do not interpret output disagreement as victim economic loss or sandwich proof.",
            ],
            "inputs_sha256": {
                "case": sha256(args.case),
                "scope": sha256(args.scope),
                "original_report": sha256(args.original_report),
                "scoped_output": sha256(args.scoped_output),
                "removal_report": sha256(remove_report_path),
                "parent_reserves": sha256(args.parent_reserves) if args.parent_reserves else None,
                "victim_prefix_audit": sha256(args.victim_prefix_audit) if args.victim_prefix_audit else None,
                "script": sha256(Path(__file__)),
            },
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sys.stdout.write(json.dumps(output, indent=2, sort_keys=True) + "\n")
        return 0
    except (BaselineUnsupported, KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
