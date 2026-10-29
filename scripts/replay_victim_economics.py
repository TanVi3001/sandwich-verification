"""Replay the pilot offline and read victim asset balances at its transaction boundary."""
import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from pathlib import Path

from report_pilot_resume import load, relative
from screen_public_rpc_candidates import decode_router_swap
from sandwich_verification.evaluation.report import digest
from sandwich_verification.ingest.manifest import check_bundle
from sandwich_verification.replay.historical import replay_bundle, replay_counterfactual


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "data/manifests/rolling-shadows-expanded-pilot-cases-20261028T120700493441Z.jsonl"
INVALID_CASE = "RIS_cbc566ae5cb2_f9382bce"
INVALID_PREFIX = ROOT / f"data/manifests/{INVALID_CASE}-partial-victim-prefix-20261028.json"


def as_int(value):
    if isinstance(value, int):
        return value
    return int(value, 16) if isinstance(value, str) and value.startswith("0x") else int(value)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_cases(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def decode_minimum_output(transaction, decoded):
    payload = bytes.fromhex(transaction.get("input", transaction.get("data", "0x"))[2:])
    word_index = 0 if decoded["method"] == "swapExactETHForTokens" else 1
    start = 4 + 32 * word_index
    if len(payload) < start + 32:
        raise ValueError("Victim calldata is too short to contain amountOutMin")
    return int.from_bytes(payload[start:start + 32], "big")


def effective_gas_price(transaction, block):
    tx_type = as_int(transaction.get("type", "0x0"))
    if tx_type in (0, 1):
        return as_int(transaction["gasPrice"]), "signed gasPrice"
    if tx_type == 2:
        base_fee = as_int(block["baseFeePerGas"])
        priority = as_int(transaction["maxPriorityFeePerGas"])
        maximum = as_int(transaction["maxFeePerGas"])
        price = min(maximum, base_fee + priority)
        if price < base_fee:
            raise ValueError("Type-2 transaction effective gas price falls below base fee")
        rpc_price = transaction.get("gasPrice")
        if rpc_price is not None and as_int(rpc_price) != price:
            raise ValueError("RPC gasPrice does not match the type-2 effective gas price")
        return price, "min(maxFeePerGas, baseFeePerGas + maxPriorityFeePerGas)"
    raise ValueError(f"Unsupported victim transaction type {tx_type}")


def make_balance_spec(row, bundle, block, resolved, scope):
    victim_hash = resolved["victim_tx"].lower()
    tx = next(item for item in block["transactions"] if item["hash"].lower() == victim_hash)
    decoded = decode_router_swap(tx)
    if decoded is None:
        raise ValueError("Victim is not a supported exact-input Router02 swap")
    method = decoded["method"]
    native_input = method == "swapExactETHForTokens"
    native_output = method == "swapExactTokensForETH"
    sender, recipient = tx["from"].lower(), decoded["recipient"].lower()
    input_token = None if native_input else decoded["path"][0].lower()
    output_token = None if native_output else decoded["path"][-1].lower()
    token_balances = []
    if input_token:
        token_balances.append(dict(role="input_sender", token=input_token, account=sender))
    if output_token:
        token_balances.append(dict(role="output_recipient", token=output_token, account=recipient))
    expected_hashes = row["scope_evidence"].get("token_runtime_code_hashes", {})
    return tx, decoded, dict(
        victim_tx=victim_hash,
        sender=sender,
        recipient=recipient,
        method=method,
        path=[address.lower() for address in decoded["path"]],
        input_asset="ETH" if native_input else input_token,
        output_asset="ETH" if native_output else output_token,
        input_amount_raw=int(decoded["amount_in_raw"]),
        amount_out_min_raw=decode_minimum_output(tx, decoded),
        native_input=native_input,
        native_output=native_output,
        native_balance_accounts=sorted({sender, recipient} if native_output else {sender}),
        token_balances=token_balances,
        expected_token_runtime_code_hashes={k.lower(): v.lower() for k, v in expected_hashes.items()},
        parent_state_root=scope["parent_state_root"].lower(),
        block_hash=scope["block_hash"].lower(),
    )


def snapshot_map(snapshot):
    native = {key.lower(): value for key, value in snapshot["native_balance_raw"].items()}
    tokens = {}
    for item in snapshot["erc20_balances"]:
        tokens[(item["token"].lower(), item["account"].lower())] = item
    return native, tokens


def token_balance_pair(observation, token, account):
    if not observation or "before" not in observation or "after" not in observation:
        return None
    _, before_tokens = snapshot_map(observation["before"])
    _, after_tokens = snapshot_map(observation["after"])
    key = (token.lower(), account.lower())
    before, after = before_tokens.get(key), after_tokens.get(key)
    if not before or not after or not before.get("available") or not after.get("available"):
        return None
    return before["balance_raw"], after["balance_raw"], before, after


def native_balance_pair(observation, account):
    if not observation or "before" not in observation or "after" not in observation:
        return None
    before_native, _ = snapshot_map(observation["before"])
    after_native, _ = snapshot_map(observation["after"])
    account = account.lower()
    if account not in before_native or account not in after_native:
        return None
    return before_native[account], after_native[account]


def victim_economics(row, transaction, block, decoded, spec, report, output_reference_raw=None):
    observation_record = report.get("victim_balance_observation") or {}
    observation = observation_record.get("observation")
    step_key = "counterfactual_execution" if report.get("counterfactual_execution") is not None else "actual_replay"
    steps = (report.get(step_key) or {}).get("steps", [])
    step = next((item for item in steps if item["tx_hash"].lower() == spec["victim_tx"]), None)
    if step is None:
        return dict(balance_observation_status=observation_record.get("status", "UNAVAILABLE"),
                    victim_status=None, reason_code="VICTIM_STEP_NOT_EXECUTED")
    gas_price, gas_price_basis = effective_gas_price(transaction, block)
    gas_fee = step["gas_used"] * gas_price
    status = step["status"]
    economics = dict(
        victim_status=status,
        input_asset=spec["input_asset"],
        input_amount_raw=str(spec["input_amount_raw"]),
        output_asset=spec["output_asset"],
        amount_out_min_raw=str(spec["amount_out_min_raw"]),
        gas_used=step["gas_used"],
        effective_gas_price_wei=str(gas_price),
        victim_gas_fee_wei=str(gas_fee),
        gas_price_basis=gas_price_basis,
        balance_observation_status=observation_record.get("status", "UNAVAILABLE"),
        input_balance_spend_raw=None,
        output_balance_change_raw=None,
        output_balance_matches_log=None,
        input_balance_matches_signed_amount=None,
        input_balance_rolled_back=None,
        native_balance_matches_transaction=None,
        output_rolled_back=None,
        output_above_amount_out_min=None,
        amount_out_min_margin_raw=None,
        common_numeraire_value=None,
    )
    if observation is None or "before" not in observation or "after" not in observation:
        economics["reason_code"] = "BALANCE_OBSERVATION_UNAVAILABLE"
        return economics

    if spec["input_asset"] != "ETH":
        pair = token_balance_pair(observation, spec["input_asset"], spec["sender"])
        if pair:
            before, after, before_record, after_record = pair
            spend = before - after
            economics["input_balance_spend_raw"] = str(spend)
            expected = spec["expected_token_runtime_code_hashes"].get(spec["input_asset"])
            economics["input_balance_code_hash_matches_scope"] = bool(expected and
                before_record["runtime_code_hash"].lower() == expected and after_record["runtime_code_hash"].lower() == expected)
            economics["input_balance_matches_signed_amount"] = (
                spend == spec["input_amount_raw"] if status == 1 else None
            )
            economics["input_balance_rolled_back"] = status == 0 and spend == 0
    else:
        sender_native = native_balance_pair(observation, spec["sender"])
        if sender_native:
            sender_delta = sender_native[1] - sender_native[0]
            economics["native_input_sender_delta_wei"] = str(sender_delta)
            net_native_spend = -sender_delta - gas_fee
            economics["input_balance_spend_raw"] = str(net_native_spend)
            if status == 1:
                economics["input_balance_matches_signed_amount"] = net_native_spend == spec["input_amount_raw"]
            else:
                economics["input_balance_rolled_back"] = net_native_spend == 0

    if spec["output_asset"] != "ETH":
        pair = token_balance_pair(observation, spec["output_asset"], spec["recipient"])
        if pair:
            before, after, before_record, after_record = pair
            change = after - before
            economics["output_balance_change_raw"] = str(change)
            expected = spec["expected_token_runtime_code_hashes"].get(spec["output_asset"])
            economics["output_balance_code_hash_matches_scope"] = bool(expected and
                before_record["runtime_code_hash"].lower() == expected and after_record["runtime_code_hash"].lower() == expected)
            if status == 1:
                economics["output_balance_matches_log"] = output_reference_raw is not None and change == int(output_reference_raw)
                economics["output_above_amount_out_min"] = change >= spec["amount_out_min_raw"]
                economics["amount_out_min_margin_raw"] = str(change - spec["amount_out_min_raw"])
            else:
                economics["output_rolled_back"] = change == 0
    else:
        recipient_native = native_balance_pair(observation, spec["recipient"])
        if recipient_native:
            recipient_delta = recipient_native[1] - recipient_native[0]
            gross_output = recipient_delta + (gas_fee if spec["recipient"] == spec["sender"] else 0)
            economics["native_output_recipient_delta_wei"] = str(recipient_delta)
            economics["output_balance_change_raw"] = str(gross_output)
            if status == 1:
                economics["output_balance_matches_log"] = output_reference_raw is not None and gross_output == int(output_reference_raw)
                economics["output_above_amount_out_min"] = gross_output >= spec["amount_out_min_raw"]
                economics["amount_out_min_margin_raw"] = str(gross_output - spec["amount_out_min_raw"])
            else:
                economics["output_rolled_back"] = gross_output == 0

    sender_native = native_balance_pair(observation, spec["sender"])
    if sender_native:
        actual_sender_delta = sender_native[1] - sender_native[0]
        value_sent = as_int(transaction.get("value", "0x0"))
        expected_sender_delta = -gas_fee if status == 0 else -value_sent - gas_fee
        if spec["native_output"] and spec["sender"] == spec["recipient"] and output_reference_raw is not None:
            expected_sender_delta += int(output_reference_raw)
        economics["sender_native_balance_delta_wei"] = str(actual_sender_delta)
        economics["expected_sender_native_balance_delta_wei"] = str(expected_sender_delta)
        economics["native_balance_matches_transaction"] = actual_sender_delta == expected_sender_delta

    economics["input_output_asset_match"] = spec["input_asset"] == spec["output_asset"]
    successful_trade_reconciled = (
        status == 1
        and economics.get("output_balance_matches_log") is True
        and economics.get("input_balance_matches_signed_amount") is True
        and economics.get("native_balance_matches_transaction") is True
    )
    reverted_trade_reconciled = (
        status == 0
        and economics.get("input_balance_rolled_back") is True
        and economics.get("output_rolled_back") is True
        and economics.get("native_balance_matches_transaction") is True
    )
    economics["economics_status"] = (
        "BALANCES_AND_GAS_RECONCILED" if successful_trade_reconciled
        else "REVERTED_GAS_ONLY_RECONCILED" if reverted_trade_reconciled
        else "PARTIAL_OR_MISMATCH"
    )
    economics["valuation_note"] = "No USD/common-numeraire valuation: token prices, pool inventory valuation, and actor ownership are not established by this replay."
    return economics


def process_case(row, checkpoint):
    case_id = row["case_id"]
    case_dir = checkpoint / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    bundle = (ROOT / row["bundle"]).resolve()
    if not check_bundle(bundle)["valid"] or digest(bundle / "manifest.json") != row["bundle_manifest_sha256"]:
        raise ValueError(f"{case_id}: source bundle failed checksum gate")
    block = load(bundle / "block.json")
    resolved = load(bundle / "resolved_case.json")
    scope_path = ROOT / "data/manifests" / f"{case_id}.scope.json"
    scope = load(scope_path)
    if (scope.get("scope_verified") is not True
        or scope.get("block_hash", "").lower() != block["hash"].lower()
        or scope.get("parent_state_root", "").lower() != load(bundle / "parent.json")["stateRoot"].lower()):
        raise ValueError(f"{case_id}: scope and replay anchors do not match")
    tx, decoded, spec = make_balance_spec(row, bundle, block, resolved, scope)
    victim_index = next(i for i, item in enumerate(block["transactions"])
                        if item["hash"].lower() == spec["victim_tx"])
    original_path = (ROOT / row["original_run"]).resolve()
    original_reference = load(original_path / "report.json")
    original_manifest = load(original_path / "manifest.json")
    if (original_manifest.get("report_sha256") != digest(original_path / "report.json")
        or original_reference.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
        or not original_reference.get("original_comparison", {}).get("matched")):
        raise ValueError(f"{case_id}: baseline original replay gate failed")

    original_stage = case_dir / "original.json"
    if original_stage.exists():
        saved_original = load(original_stage)
        original_run = ROOT / saved_original["run_path"]
        actual_report = load(original_run / "report.json")
        if digest(original_run / "report.json") != saved_original["report_sha256"]:
            raise ValueError(f"{case_id}: checkpointed original report hash changed")
    else:
        original_run, actual_report = replay_bundle(bundle, ROOT, rpc=None,
            witness_path=original_path / "state-witness.json", max_calls=0,
            balance_observation=spec, victim_horizon_only=True)
        expected_actual_steps = [step for step in original_reference["actual_replay"]["steps"]
                                 if step["index"] <= victim_index]
        if (actual_report.get("replay_status") != "VICTIM_PREFIX_REPLAYED"
            or actual_report.get("original_comparison", {}).get("matched") is not True
            or actual_report.get("actual_replay", {}).get("steps") != expected_actual_steps):
            raise ValueError(f"{case_id}: victim-horizon original differs from the matched full original prefix")
        data = dict(case_id=case_id, run_path=relative(original_run),
            report_sha256=digest(original_run / "report.json"),
            witness_sha256=digest(original_run / "state-witness.json"),
            offline_replay=True, witness_rpc_calls=load(original_run / "manifest.json")["witness_rpc_calls"],
            source_report_sha256=digest(original_path / "report.json"),
            scope_sha256=digest(scope_path), observation_status=(actual_report.get("victim_balance_observation") or {}).get("status"))
        with original_stage.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, sort_keys=True); handle.write("\n")

    output_reference = row.get("scoped_output_comparison") or {}
    original_output_ref = (output_reference.get("actual_output_raw")
        if output_reference.get("comparable") else scope["evidence"]["details"]["victim_output_raw"])
    original_economics = victim_economics(row, tx, block, decoded, spec, actual_report, original_output_ref)

    cf_stage = case_dir / "counterfactual.json"
    if cf_stage.exists():
        saved_cf = load(cf_stage)
        cf_run = ROOT / saved_cf["run_path"]
        branch_report = load(cf_run / "report.json")
        if digest(cf_run / "report.json") != saved_cf["report_sha256"]:
            raise ValueError(f"{case_id}: checkpointed counterfactual report hash changed")
    else:
        counterfactual_source = (ROOT / row["counterfactual_run"]).resolve()
        cf_run, branch_report = replay_counterfactual(bundle, ROOT, original_path,
            rpc=None, witness_path=counterfactual_source / "state-witness.json", max_calls=0,
            balance_observation=spec, victim_horizon_only=True)
        prior_cf = load(ROOT / row["counterfactual_run"] / "report.json")
        expected_cf_steps = [step for step in prior_cf.get("counterfactual_execution", {}).get("steps", [])
                             if step["index"] <= victim_index]
        if branch_report.get("counterfactual_execution", {}).get("steps") != expected_cf_steps:
            raise ValueError(f"{case_id}: victim-horizon branch differs from the saved signed-transaction replay")
        if (branch_report.get("replay_status") not in {"VICTIM_PREFIX_REPLAYED", "INCONCLUSIVE"}
            or branch_report.get("parent_state_root", "").lower() != spec["parent_state_root"]):
            raise ValueError(f"{case_id}: invalid victim-horizon execution status or anchor")
        data = dict(case_id=case_id, run_path=relative(cf_run),
            report_sha256=digest(cf_run / "report.json"),
            witness_sha256=digest(cf_run / "state-witness.json"),
            offline_replay=True, witness_rpc_calls=load(cf_run / "manifest.json")["witness_rpc_calls"],
            source_report_sha256=digest(ROOT / row["counterfactual_run"] / "report.json"),
            scope_sha256=digest(scope_path), observation_status=(branch_report.get("victim_balance_observation") or {}).get("status"))
        with cf_stage.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, sort_keys=True); handle.write("\n")

    full_branch_valid = row.get("counterfactual_status") == "COUNTERFACTUAL_REPLAYED"
    if full_branch_valid:
        branch_output_ref = (row.get("scoped_output_comparison") or {}).get("counterfactual_output_raw")
    elif ((row.get("scoped_output_comparison") or {}).get("comparable") is True
          and (row.get("scoped_output_comparison") or {}).get("horizon_kind") == "VICTIM_TRANSACTION_INCLUSIVE_PREFIX_ONLY"):
        branch_output_ref = (row.get("scoped_output_comparison") or {}).get("counterfactual_output_raw")
    elif case_id == INVALID_CASE and INVALID_PREFIX.exists():
        branch_output_ref = load(INVALID_PREFIX)["victim_output"]["removed_suspects_prefix_amount_raw"]
    else:
        branch_output_ref = None
    branch_economics = victim_economics(row, tx, block, decoded, spec, branch_report, branch_output_ref)

    result = dict(case_id=case_id, stratum=row["primary_stratum"], block_number=row["block_number"],
        victim_method=decoded["method"], victim_tx=spec["victim_tx"],
        original_run=relative(original_run), original_report_sha256=digest(original_run / "report.json"),
        original_balance_observation=actual_report.get("victim_balance_observation"),
        original_economics=original_economics,
        counterfactual_run=relative(cf_run), counterfactual_report_sha256=digest(cf_run / "report.json"),
        counterfactual_victim_horizon_status=branch_report.get("replay_status"),
        full_counterfactual_status=row.get("counterfactual_status"), full_branch_valid=full_branch_valid,
        counterfactual_balance_observation=branch_report.get("victim_balance_observation"),
        counterfactual_economics=branch_economics,
        output_delta_raw=(str(int(branch_output_ref) - int(original_output_ref))
                          if branch_output_ref is not None and original_output_ref is not None else None),
        output_delta_horizon=("VICTIM_TRANSACTION_INCLUSIVE_PREFIX_ONLY"
                              if branch_output_ref is not None and original_output_ref is not None
                              and (row.get("scoped_output_comparison") or {}).get("horizon_kind") == "VICTIM_TRANSACTION_INCLUSIVE_PREFIX_ONLY"
                              else "FULL_VALID_BRANCH" if branch_output_ref is not None
                              and original_output_ref is not None and full_branch_valid else None),
        input_asset=spec["input_asset"], input_amount_raw=str(spec["input_amount_raw"]),
        output_asset=spec["output_asset"], amount_out_min_raw=str(spec["amount_out_min_raw"]),
        parent_state_root=spec["parent_state_root"], block_hash=spec["block_hash"],
        bundle_manifest_sha256=digest(bundle / "manifest.json"), scope_sha256=digest(scope_path),
        source_block_sha256=digest(bundle / "block.json"),
        victim_source_transaction_index=next(i for i, item in enumerate(block["transactions"])
            if item["hash"].lower() == spec["victim_tx"]))
    return result


def summarize(results):
    groups = {}
    for row in results:
        bucket = groups.setdefault(row["stratum"], dict(cases=0, full_branches_valid=0,
            original_balance_observations_complete=0, counterfactual_balance_observations_complete=0,
            output_balance_matches_log_original=0, output_balance_matches_log_counterfactual=0,
            input_balance_matches_signed_amount_original=0, input_balance_matches_signed_amount_counterfactual=0,
            gas_balance_matches_original=0, gas_balance_matches_counterfactual=0,
            output_above_minimum_original=0, output_above_minimum_counterfactual=0))
        bucket["cases"] += 1
        bucket["full_branches_valid"] += bool(row["full_branch_valid"])
        bucket["original_balance_observations_complete"] += (row["original_balance_observation"] or {}).get("status") == "COMPLETE"
        bucket["counterfactual_balance_observations_complete"] += (row["counterfactual_balance_observation"] or {}).get("status") == "COMPLETE"
        for side in ("original", "counterfactual"):
            econ = row[f"{side}_economics"]
            bucket[f"output_balance_matches_log_{side}"] += econ.get("output_balance_matches_log") is True
            bucket[f"input_balance_matches_signed_amount_{side}"] += econ.get("input_balance_matches_signed_amount") is True
            bucket[f"gas_balance_matches_{side}"] += econ.get("native_balance_matches_transaction") is True
            bucket[f"output_above_minimum_{side}"] += econ.get("output_above_amount_out_min") is True
    for bucket in groups.values():
        for key, value in list(bucket.items()):
            if key != "cases":
                bucket[key] = int(value)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-snapshot", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--limit", type=int, help="process a leading subset for an offline pilot run")
    args = parser.parse_args()
    cases_path = args.case_snapshot.resolve()
    rows = load_cases(cases_path)
    if args.limit is not None:
        if args.limit < 1:
            parser.error("--limit must be positive")
        rows = rows[:args.limit]
    if args.resume and args.checkpoint:
        parser.error("Use either --resume or --checkpoint")
    if args.resume:
        checkpoint = args.resume.resolve()
        plan = load(checkpoint / "plan.json")
        if plan["case_snapshot_sha256"] != digest(cases_path) or plan["case_ids"] != [row["case_id"] for row in rows]:
            raise ValueError("Resume plan does not match this case snapshot/subset")
    else:
        tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        checkpoint = (args.checkpoint or (ROOT / "data/raw" / f"victim-economics-{tag}")).resolve()
        checkpoint.mkdir(parents=True, exist_ok=False)
        plan = dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
            case_snapshot=relative(cases_path), case_snapshot_sha256=digest(cases_path),
            case_ids=[row["case_id"] for row in rows],
            mode="offline replay; zero witness RPC calls; no transaction mutation")
        (checkpoint / "plan.json").write_text(json.dumps(plan, indent=2, sort_keys=True)+"\n", encoding="utf-8")

    results = []
    for index, row in enumerate(rows, 1):
        result = process_case(row, checkpoint)
        results.append(result)
        progress = dict(completed=index, total=len(rows), case_id=row["case_id"],
            original_balance_status=(result["original_balance_observation"] or {}).get("status"),
            counterfactual_balance_status=(result["counterfactual_balance_observation"] or {}).get("status"),
            original_economics_status=result["original_economics"].get("economics_status"),
            counterfactual_economics_status=result["counterfactual_economics"].get("economics_status"))
        print(json.dumps(progress), flush=True)
    tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    cases_output = ROOT / "data/manifests" / f"pilot-victim-economics-cases-{tag}.jsonl"
    with cases_output.open("x", encoding="utf-8", newline="\n") as handle:
        for row in results:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":"))+"\n")
    csv_output = ROOT / "data/manifests" / f"pilot-victim-economics-summary-{tag}.csv"
    fields = ["case_id", "stratum", "full_branch_valid", "full_counterfactual_status", "victim_method",
        "input_asset", "input_amount_raw", "output_asset", "amount_out_min_raw",
        "actual_output_balance_change_raw", "actual_output_matches_log", "actual_gas_fee_wei", "actual_slippage_margin_raw",
        "counterfactual_output_balance_change_raw", "counterfactual_output_matches_log", "counterfactual_gas_fee_wei",
        "counterfactual_slippage_margin_raw", "output_delta_raw", "actual_economics_status", "counterfactual_economics_status"]
    with csv_output.open("x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in results:
            writer.writerow(dict(case_id=row["case_id"], stratum=row["stratum"],
                full_branch_valid=row["full_branch_valid"], full_counterfactual_status=row["full_counterfactual_status"],
                victim_method=row["victim_method"], input_asset=row["input_asset"], input_amount_raw=row["input_amount_raw"],
                output_asset=row["output_asset"], amount_out_min_raw=row["amount_out_min_raw"],
                actual_output_balance_change_raw=row["original_economics"].get("output_balance_change_raw"),
                actual_output_matches_log=row["original_economics"].get("output_balance_matches_log"),
                actual_gas_fee_wei=row["original_economics"].get("victim_gas_fee_wei"),
                actual_slippage_margin_raw=row["original_economics"].get("amount_out_min_margin_raw"),
                counterfactual_output_balance_change_raw=row["counterfactual_economics"].get("output_balance_change_raw"),
                counterfactual_output_matches_log=row["counterfactual_economics"].get("output_balance_matches_log"),
                counterfactual_gas_fee_wei=row["counterfactual_economics"].get("victim_gas_fee_wei"),
                counterfactual_slippage_margin_raw=row["counterfactual_economics"].get("amount_out_min_margin_raw"),
                output_delta_raw=row["output_delta_raw"],
                actual_economics_status=row["original_economics"].get("economics_status"),
                counterfactual_economics_status=row["counterfactual_economics"].get("economics_status")))

    summary = summarize(results)
    aggregate = dict(schema_version=1, created_at_utc=datetime.now(timezone.utc).isoformat(),
        case_count=len(results), full_protocol_valid_branches=sum(row["full_branch_valid"] for row in results),
        original_balance_observations_complete=sum((row["original_balance_observation"] or {}).get("status") == "COMPLETE" for row in results),
        counterfactual_balance_observations_complete=sum((row["counterfactual_balance_observation"] or {}).get("status") == "COMPLETE" for row in results),
        case_results=relative(cases_output), case_results_sha256=sha(cases_output),
        summary_csv=relative(csv_output), summary_csv_sha256=sha(csv_output),
        case_snapshot=relative(cases_path), case_snapshot_sha256=digest(cases_path),
        checkpoint=relative(checkpoint), checkpoint_plan_sha256=digest(checkpoint/"plan.json"),
        strata=summary,
        economics_scope="Exact input/output token flows, victim gas fees, minimum-output margins and state-derived balances at the victim boundary; no cross-asset or USD valuation.",
        limitations=["State-derived balanceOf/static reads use the same proof-backed EVM replay state, not a second independent client.",
            "A protocol-invalid full branch can still have a valid prefix through the victim; it remains excluded from the full-branch count.",
            "No USD prices, LP inventory valuation, attacker ownership, aggregate attacker profit, loss, intent, or final sandwich classification is established."])
    aggregate_path = ROOT / "data/manifests" / f"pilot-victim-economics-aggregate-{tag}.json"
    aggregate_path.write_text(json.dumps(aggregate, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps(dict(status="DONE", checkpoint=relative(checkpoint), case_results=relative(cases_output),
        summary_csv=relative(csv_output), aggregate=relative(aggregate_path), case_count=len(results),
        full_protocol_valid_branches=aggregate["full_protocol_valid_branches"], strata=summary), indent=2))


if __name__ == "__main__":
    main()
