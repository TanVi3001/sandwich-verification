"""Strict log-derived gross output for already scoped, complete Router02 replays.

This postprocessing does not attest independent balances, profit, loss or intent.
Native ETH output is inferred from canonical Router02's matching WETH unwrap.
"""
from decimal import Decimal, localcontext

from screen_public_rpc_candidates import (
    PAIR_CODE_HASH_REFERENCE, ROUTER, SWAP_TOPIC, TRANSFER_TOPIC, WETH, WETH_WITHDRAWAL_TOPIC,
)

ROUTER_CODE_HASH_REFERENCE = "0xa324bc7db3d091b6f1a2d526e48a9c7039e03b3cc35f7d44b15ac7a1544c11d2"
ROUTER_SOURCE_REFERENCE = "https://github.com/Uniswap/v2-periphery/blob/69617118cda519dab608898d62aaa79877a61004/contracts/UniswapV2Router02.sol"


def topic_address(topic):
    if not isinstance(topic, str) or len(topic) != 66:
        raise ValueError("Malformed address topic")
    return "0x" + topic[-40:].lower()


def event_logs(logs, address, topic):
    return [(i, log) for i, log in enumerate(logs)
            if log.get("address", "").lower() == address
            and log.get("topics", [""])[0].lower() == topic]


def single(items, detail):
    if len(items) != 1:
        raise ValueError(detail)
    return items[0]


def amount_word(data):
    if not isinstance(data, str) or len(data) != 66 or not data.startswith("0x"):
        raise ValueError("Event amount must be one uint256 word")
    return int(data, 16)


def extract(step, evidence, decoded):
    if step.get("status") != 1:
        raise ValueError("Victim did not succeed")
    pair = evidence["factory_get_pair"].lower()
    token_out = decoded["path"][-1].lower()
    recipient = decoded["recipient"].lower()
    native = decoded["method"] == "swapExactTokensForETH"
    destination = ROUTER if native else recipient
    logs = step.get("logs", [])
    swap_index, swap = single(event_logs(logs, pair, SWAP_TOPIC), "Victim must have exactly one scoped-pair Swap")
    if (len(swap["topics"]) != 3 or topic_address(swap["topics"][1]) != ROUTER
            or topic_address(swap["topics"][2]) != destination):
        raise ValueError("Swap sender/destination differs from canonical scoped routing")
    data = bytes.fromhex(swap["data"].removeprefix("0x"))
    if len(data) != 128:
        raise ValueError("Swap data must contain four uint256 words")
    offset = 64 if token_out == evidence["pair_token0"].lower() else 96
    output = int.from_bytes(data[offset:offset+32], "big")
    if output <= 0:
        raise ValueError("Successful scoped Swap has no positive output")
    transfers = [(i, log) for i, log in event_logs(logs, token_out, TRANSFER_TOPIC)
                 if len(log["topics"]) == 3 and topic_address(log["topics"][1]) == pair
                 and topic_address(log["topics"][2]) == destination]
    transfer_index, transfer = single(transfers, "Expected exactly one pair-to-output-recipient Transfer")
    if amount_word(transfer["data"]) != output or transfer_index >= swap_index:
        raise ValueError("Output Transfer amount/order differs from the pair Swap")
    positions = dict(transfer=transfer_index, swap=swap_index)
    if native:
        if token_out != WETH:
            raise ValueError("Native ETH path must end in canonical WETH")
        withdrawals = [(i, log) for i, log in event_logs(logs, WETH, WETH_WITHDRAWAL_TOPIC)
                       if len(log["topics"]) == 2 and topic_address(log["topics"][1]) == ROUTER]
        withdrawal_index, withdrawal = single(withdrawals, "Expected exactly one Router02 WETH Withdrawal")
        if amount_word(withdrawal["data"]) != output or withdrawal_index <= swap_index:
            raise ValueError("WETH Withdrawal amount/order differs from scoped Swap output")
        positions["withdrawal"] = withdrawal_index
    return output, positions


def compare_scoped_output(row, decoded, victim_hash, original, branch, router_code_hash):
    def unavailable(code, detail):
        return dict(comparable=False, reason_codes=[code], detail=detail,
                    actual_output_raw=None, counterfactual_output_raw=None, delta_output_raw=None,
                    independently_checked_balances=False)

    if original.get("replay_status") != "ORIGINAL_REPLAY_MATCHED" or not (original.get("original_comparison") or {}).get("matched"):
        return unavailable("ORIGINAL_NOT_MATCHED", "A matching original receipt replay is required")
    execution = branch.get("counterfactual_execution") or {}
    if (branch.get("replay_status") != "COUNTERFACTUAL_REPLAYED"
            or not execution.get("execution_complete") or execution.get("valid") is not True):
        return unavailable("BRANCH_NOT_VALID_COMPLETE", "A complete, protocol-valid branch is required")
    evidence = row.get("scope_evidence") or {}
    try:
        if (row.get("scope_status") != "SCOPE_VERIFIED"
                or not evidence.get("all_parent_code_proofs_verified")
                or evidence["pair_code_hash"].lower() != PAIR_CODE_HASH_REFERENCE
                or router_code_hash != ROUTER_CODE_HASH_REFERENCE
                or decoded["method"] != row["victim_method"]
                or decoded["path"] != row["path"].split("->")
                or {evidence["pair_token0"].lower(), evidence["pair_token1"].lower()} != set(decoded["path"])
                or original["parent_state_root"].lower() != evidence["parent_state_root"].lower()
                or branch["parent_state_root"].lower() != original["parent_state_root"].lower()
                or branch["block_hash"].lower() != original["block_hash"].lower()):
            return unavailable("SCOPE_CONTEXT_NOT_VERIFIED", "Replay anchors, runtime identity or scoped calldata differ")
        actual_step = single([s for s in original["actual_replay"]["steps"] if s["tx_hash"].lower() == victim_hash.lower()], "Missing/duplicate original victim step")
        branch_step = single([s for s in execution["steps"] if s["tx_hash"].lower() == victim_hash.lower()], "Missing/duplicate branch victim step")
        if actual_step.get("status") != 1 or branch_step.get("status") != 1:
            return unavailable("VICTIM_NOT_SUCCESSFUL", "Reverted victim output has no comparable delta")
        actual, actual_positions = extract(actual_step, evidence, decoded)
        changed, changed_positions = extract(branch_step, evidence, decoded)
        if actual != int(evidence["victim_output_raw"]):
            return unavailable("ORIGINAL_SCOPE_OUTPUT_MISMATCH", "Decoded original output differs from recorded scope receipt evidence")
    except (KeyError, TypeError, ValueError, IndexError) as error:
        return unavailable("OUTPUT_LOG_EVIDENCE_INCOMPLETE", str(error))
    native = decoded["method"] == "swapExactTokensForETH"
    with localcontext() as context:
        context.prec = 60
        percent = str(Decimal(changed-actual)*100/Decimal(actual))
    return dict(comparable=True, reason_codes=[], asset_kind="NATIVE_ETH" if native else "ERC20",
                asset="ETH" if native else decoded["path"][-1], recipient=decoded["recipient"].lower(),
                actual_output_raw=actual, counterfactual_output_raw=changed, delta_output_raw=changed-actual,
                delta_output_percent=percent, original_event_positions=actual_positions,
                counterfactual_event_positions=changed_positions, router_runtime_code_hash=router_code_hash,
                basis=("Gross native ETH output inferred from canonical Router02: pair Swap output equals pair-to-Router WETH Transfer and subsequent Router WETH Withdrawal; recipient comes from unchanged signed calldata."
                       if native else "Scoped pair Swap output equals the exact ERC-20 Transfer from that pair to the Router calldata recipient in each replay."),
                independently_checked_balances=False)


def compare_scoped_victim_prefix(row, decoded, victim_hash, original, branch,
                                 router_code_hash, nonce_audit):
    """Compare a successful victim prefix when a proven nonce gap occurs later.

    A later invalid retained transaction does not erase EVM state already
    observed at the victim horizon. The nonce audit is required so this path
    cannot silently treat an arbitrary truncated branch as comparable.
    """
    def unavailable(code, detail):
        return dict(comparable=False, reason_codes=[code], detail=detail,
                    actual_output_raw=None, counterfactual_output_raw=None,
                    delta_output_raw=None, independently_checked_balances=False)

    if (original.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
            or not (original.get("original_comparison") or {}).get("matched")):
        return unavailable("ORIGINAL_NOT_MATCHED", "A matching original receipt replay is required")
    execution = branch.get("counterfactual_execution") or {}
    audit = nonce_audit or {}
    nonce = audit.get("nonce_dependency") or {}
    horizon = audit.get("victim_horizon") or {}
    if (branch.get("replay_status") != "INCONCLUSIVE"
            or "PROTOCOL_INVALID" not in branch.get("reason_codes", [])
            or execution.get("valid") is not False
            or nonce.get("kind") != "NONCE_GAP_CAUSED_BY_REMOVAL"
            or nonce.get("dependency") is not True
            or horizon.get("comparable") is not True
            or horizon.get("horizon") != "victim_transaction_inclusive_prefix_only"
            or horizon.get("full_block_branch_valid") is not False):
        return unavailable("INVALID_PREFIX_AUDIT", "A checksummed post-victim nonce-gap audit is required")
    evidence = row.get("scope_evidence") or {}
    try:
        if (row.get("scope_status") != "SCOPE_VERIFIED"
                or not evidence.get("all_parent_code_proofs_verified")
                or evidence["pair_code_hash"].lower() != PAIR_CODE_HASH_REFERENCE
                or router_code_hash != ROUTER_CODE_HASH_REFERENCE
                or decoded["method"] != row["victim_method"]
                or decoded["path"] != row["path"].split("->")
                or {evidence["pair_token0"].lower(), evidence["pair_token1"].lower()} != set(decoded["path"])
                or original["parent_state_root"].lower() != evidence["parent_state_root"].lower()
                or branch["parent_state_root"].lower() != original["parent_state_root"].lower()
                or branch["block_hash"].lower() != original["block_hash"].lower()):
            return unavailable("SCOPE_CONTEXT_NOT_VERIFIED", "Replay anchors, runtime identity or scoped calldata differ")
        actual_step = single([s for s in original["actual_replay"]["steps"]
                              if s["tx_hash"].lower() == victim_hash.lower()],
                             "Missing/duplicate original victim step")
        branch_step = single([s for s in execution.get("steps", [])
                              if s["tx_hash"].lower() == victim_hash.lower()],
                             "Missing/duplicate victim-prefix step")
        if actual_step.get("status") != 1 or branch_step.get("status") != 1:
            return unavailable("VICTIM_NOT_SUCCESSFUL", "Victim must succeed in both victim-horizon prefixes")
        failing_index = int(nonce["failing_original_index"])
        victim_index = int(actual_step["index"])
        if failing_index <= victim_index or int(branch_step["index"]) != victim_index:
            return unavailable("NONCE_GAP_NOT_AFTER_VICTIM", "The audited protocol failure must occur after the victim")
        actual, actual_positions = extract(actual_step, evidence, decoded)
        changed, changed_positions = extract(branch_step, evidence, decoded)
        if actual != int(evidence["victim_output_raw"]):
            return unavailable("ORIGINAL_SCOPE_OUTPUT_MISMATCH", "Decoded original output differs from recorded scope receipt evidence")
        reported_actual = int(horizon["actual_output_raw"])
        reported_changed = int(horizon["counterfactual_output_raw"])
        if actual != reported_actual or changed != reported_changed:
            return unavailable("PREFIX_AUDIT_OUTPUT_MISMATCH", "Nonce audit output does not match scoped EVM logs")
    except (KeyError, TypeError, ValueError, IndexError) as error:
        return unavailable("OUTPUT_LOG_EVIDENCE_INCOMPLETE", str(error))

    native = decoded["method"] == "swapExactTokensForETH"
    with localcontext() as context:
        context.prec = 60
        percent = str(Decimal(changed - actual) * 100 / Decimal(actual))
    return dict(comparable=True, reason_codes=[], asset_kind="NATIVE_ETH" if native else "ERC20",
                asset="ETH" if native else decoded["path"][-1], recipient=decoded["recipient"].lower(),
                actual_output_raw=actual, counterfactual_output_raw=changed,
                delta_output_raw=changed-actual, delta_output_percent=percent,
                horizon_kind="VICTIM_TRANSACTION_INCLUSIVE_PREFIX_ONLY",
                full_block_branch_valid=False, nonce_gap_after_victim=True,
                first_invalid_original_index=int(nonce["failing_original_index"]),
                original_event_positions=actual_positions,
                counterfactual_event_positions=changed_positions,
                router_runtime_code_hash=router_code_hash,
                basis=("Scoped pair Swap output equals the exact ERC-20 Transfer from that pair to the Router calldata recipient in each victim prefix."),
                independently_checked_balances=False)
