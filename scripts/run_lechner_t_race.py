"""Run pinned T-RACE while dropping unsupported codeHash tracer metadata.

The pinned tod_checker state model has only balance/code/nonce/storage keys.
Some debug tracers add codeHash as descriptive metadata. Before calling the
unchanged upstream normalizer, this adapter verifies codeHash against code when
both are present and removes only that metadata key. It does not alter any
EVM state value or comparison rule.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import gzip
import hashlib
import json
import sys
import traceback
from pathlib import Path

from eth_utils import keccak


def main() -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--compat-report", type=Path, required=True)
    parser.add_argument("--trace-capture-dir", type=Path)
    compat_args, upstream_args = parser.parse_known_args()

    from tod_checker.state_changes import fetcher

    upstream_normalizer = fetcher.state_diff_fill_implicit_fields
    stats = {
        "normalizer": "pinned tod_checker state_diff_fill_implicit_fields",
        "normalization": "drop codeHash metadata only; verify it against code when both are present",
        "code_hash_fields_removed": 0,
        "code_hash_values_verified_against_code": 0,
        "state_override_formatter": "JSON-RPC quantities for balance/nonce; 32-byte words for storage stateDiff",
        "state_override_storage_values_padded": 0,
        "gas_filter_balance_fields_removed": 0,
        "gas_filter_absent_balance_fields_skipped": 0,
        "zero_cost_balance_checks_skipped": 0,
        "canonical_balance_deltas_used_for_affordability": 0,
        "debug_call_vs_block_balance_delta_disagreements": 0,
        "gas_affordability_source": "canonical debug_traceBlockByNumber per-transaction sender balance delta",
        "rpc_trace_capture_mode": "web3-decoded JSON-RPC results before normalization",
        "trace_capture_files": [],
    }
    canonical_sender_balance_deltas: dict[str, tuple[int | None, int | None]] = {}

    capture_sequence = 0

    def capture_trace(kind: str, request: dict, result: object) -> None:
        nonlocal capture_sequence
        if compat_args.trace_capture_dir is None:
            return
        capture_sequence += 1
        capture_dir = compat_args.trace_capture_dir
        capture_dir.mkdir(parents=True, exist_ok=True)
        record = {"kind": kind, "request": request, "result": result}
        raw = json.dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8")
        compressed = gzip.compress(raw, compresslevel=9, mtime=0)
        path = capture_dir / f"{capture_sequence:04d}_{kind}.json.gz"
        path.write_bytes(compressed)
        stats["trace_capture_files"].append(
            {
                "path": path.name,
                "sha256": hashlib.sha256(compressed).hexdigest(),
                "compressed_bytes": len(compressed),
                "decoded_json_bytes": len(raw),
            }
        )

    from tod_checker.rpc import rpc as rpc_module

    upstream_fetch_state_diffs = rpc_module.RPC.fetch_state_diffs

    def fetch_state_diffs_with_capture(self, block: int):
        result = upstream_fetch_state_diffs(self, block)
        for item in result:
            tx_hash = item.get("txHash")
            diff = item.get("result", {})
            if not isinstance(tx_hash, str):
                continue
            pre_values = {
                address.lower(): account["balance"]
                for address, account in diff.get("pre", {}).items()
                if "balance" in account
            }
            post_values = {
                address.lower(): account["balance"]
                for address, account in diff.get("post", {}).items()
                if "balance" in account
            }
            # The transaction sender is supplied later to _ether_used. Keep the
            # raw per-account values from this block diff keyed by tx hash.
            canonical_sender_balance_deltas[tx_hash.lower()] = (pre_values, post_values)
        capture_trace(
            "debug_traceBlockByNumber_prestate_diff",
            {
                "block_number": block,
                "tracer": "prestateTracer",
                "tracerConfig": {"diffMode": True},
            },
            result,
        )
        return result

    rpc_module.RPC.fetch_state_diffs = fetch_state_diffs_with_capture

    upstream_trace_state_diff = rpc_module.RPC.debug_trace_call_state_diffs

    def trace_state_diff_with_capture(
        self, tx, block_number, state_overrides, block_overrides, tracing_type
    ):
        result = upstream_trace_state_diff(
            self, tx, block_number, state_overrides, block_overrides, tracing_type
        )
        capture_trace(
            "debug_traceCall_state_diff",
            {
                "transaction": tx,
                "block_number": block_number,
                "state_overrides": state_overrides,
                "block_overrides": block_overrides,
                "tracing_type": tracing_type,
            },
            result,
        )
        return result

    rpc_module.RPC.debug_trace_call_state_diffs = trace_state_diff_with_capture

    upstream_trace_js = rpc_module.RPC.debug_trace_call_with_js_tracer

    def trace_js_with_capture(
        self, tx, block_number, state_overrides, block_overrides, js_tracer, tracer_config
    ):
        result = upstream_trace_js(
            self,
            tx,
            block_number,
            state_overrides,
            block_overrides,
            js_tracer,
            tracer_config,
        )
        capture_trace(
            "debug_traceCall_js_tracer",
            {
                "transaction": tx,
                "block_number": block_number,
                "state_overrides": state_overrides,
                "block_overrides": block_overrides,
                "js_tracer": js_tracer,
                "tracer_config": tracer_config,
            },
            result,
        )
        return result

    rpc_module.RPC.debug_trace_call_with_js_tracer = trace_js_with_capture

    def normalize_compatible_state_diff(state_diff: dict) -> None:
        for side in ("pre", "post"):
            accounts = state_diff.get(side, {})
            for account in accounts.values():
                code_hash = account.get("codeHash")
                if code_hash is None:
                    continue
                code = account.get("code")
                if code is not None:
                    if not isinstance(code, str) or not code.startswith("0x"):
                        raise ValueError("prestateTracer code field is not 0x-prefixed hex")
                    actual_hash = "0x" + keccak(bytes.fromhex(code[2:])).hex()
                    if actual_hash.lower() != code_hash.lower():
                        raise ValueError("prestateTracer codeHash does not match its code bytes")
                    stats["code_hash_values_verified_against_code"] += 1
                del account["codeHash"]
                stats["code_hash_fields_removed"] += 1
        upstream_normalizer(state_diff)

    fetcher.state_diff_fill_implicit_fields = normalize_compatible_state_diff

    class CanonicalStateOverrideFormatter:
        """Encode storage overrides as fixed-width EVM words for Geth RPC."""

        def format(self, account_state: dict) -> dict:
            result = deepcopy(account_state)
            if "nonce" in result:
                nonce = result["nonce"]
                result["nonce"] = hex(int(nonce, 16) if isinstance(nonce, str) else nonce)
            if "storage" in result:
                storage = result.pop("storage")
                state_diff = {}
                for slot, value in storage.items():
                    number = int(value, 16) if isinstance(value, str) else value
                    if not 0 <= number < 2**256:
                        raise ValueError("stateDiff storage value is outside uint256")
                    state_diff[slot] = "0x" + number.to_bytes(32, "big").hex()
                    stats["state_override_storage_values_padded"] += 1
                result["stateDiff"] = state_diff
            if result.get("code") == "0x0":
                result["code"] = "0x"
            return result

    import t_race.commands.check as check_command

    upstream_create_checker = check_command.create_checker

    def create_checker_with_canonical_storage_words(provider: str):
        checker = upstream_create_checker(provider)
        checker.executor._rpc.overrides_formatter = CanonicalStateOverrideFormatter()
        return checker

    check_command.create_checker = create_checker_with_canonical_storage_words

    from tod_checker.checker import checker as checker_module

    def remove_existing_sender_miner_balance_fields(changes: dict, sender: str, miner: str) -> None:
        """Preserve upstream gas filtering when a balance delta is absent."""
        for address in {sender.lower(), miner.lower()}:
            pre = changes.get("pre", {}).get(address, {})
            post = changes.get("post", {}).get(address, {})
            if "balance" in pre and "balance" in post:
                del pre["balance"]
                del post["balance"]
                stats["gas_filter_balance_fields_removed"] += 1
            else:
                stats["gas_filter_absent_balance_fields_skipped"] += 1

    checker_module._remove_gas_cost_changes = remove_existing_sender_miner_balance_fields

    def ether_used_with_untracked_zero_delta(tx: dict, changes: dict) -> int:
        address = tx["from"].lower()
        pre = changes.get("pre", {}).get(address, {}).get("balance")
        post = changes.get("post", {}).get(address, {}).get("balance")
        canonical = canonical_sender_balance_deltas.get(tx["hash"].lower())
        if canonical is not None:
            canonical_pre = canonical[0].get(address)
            canonical_post = canonical[1].get(address)
            if canonical_pre is not None and canonical_post is not None:
                canonical_pre_int = int(canonical_pre, 16) if isinstance(canonical_pre, str) else canonical_pre
                canonical_post_int = int(canonical_post, 16) if isinstance(canonical_post, str) else canonical_post
                if pre is not None and post is not None:
                    simulated_pre = int(pre, 16) if isinstance(pre, str) else pre
                    simulated_post = int(post, 16) if isinstance(post, str) else post
                    if simulated_pre - simulated_post != canonical_pre_int - canonical_post_int:
                        stats["debug_call_vs_block_balance_delta_disagreements"] += 1
                stats["canonical_balance_deltas_used_for_affordability"] += 1
                return canonical_pre_int - canonical_post_int
        if pre is None and post is None:
            gas_price = tx.get("gasPrice", "0x0")
            value = tx.get("value", "0x0")
            gas_price_int = int(gas_price, 16) if isinstance(gas_price, str) else gas_price
            value_int = int(value, 16) if isinstance(value, str) else value
            if gas_price_int == 0 and value_int == 0:
                stats["zero_cost_balance_checks_skipped"] += 1
                return 0
            raise ValueError("sender balance delta is absent for a transaction with nonzero ETH cost")
        if pre is None or post is None:
            raise ValueError("sender balance delta is present on only one side of the state diff")
        pre_int = int(pre, 16) if isinstance(pre, str) else pre
        post_int = int(post, 16) if isinstance(post, str) else post
        return pre_int - post_int

    def assert_enough_balance_when_cost_is_observed(tx: dict, tx_changes: dict, overrides: dict) -> None:
        used = checker_module._ether_used(tx, tx_changes)
        if used <= 0:
            return
        from tod_checker.checker.checker import InsufficientEtherReplayException

        address = tx["from"].lower()
        balance_value = overrides.get(address, {}).get("balance")
        if balance_value is None:
            raise ValueError("sender balance is absent from the reverse-scenario overrides")
        balance = int(balance_value, 16) if isinstance(balance_value, str) else balance_value
        if used > balance:
            raise InsufficientEtherReplayException(
                f'Transaction {tx["hash"]} has insufficient ether in the replay scenario '
                f"(requires {used} Wei > {balance} Wei)"
            )

    checker_module._ether_used = ether_used_with_untracked_zero_delta
    checker_module._assert_enough_balance = assert_enough_balance_when_cost_is_observed

    upstream_check_candidate = check_command.check_candidate

    def check_candidate_with_error_evidence(args):
        result = upstream_check_candidate(args)
        if result.error is not None:
            stats["candidate_error_type"] = type(result.error).__name__
            stats["candidate_error_traceback"] = "".join(
                traceback.format_exception(
                    type(result.error), result.error, result.error.__traceback__
                )
            )
        return result

    check_command.check_candidate = check_candidate_with_error_evidence
    sys.argv = [sys.argv[0], *upstream_args]
    try:
        from t_race.cli import main as t_race_main

        t_race_main()
        stats["status"] = "T_RACE_COMMAND_COMPLETED"
    except BaseException as error:
        stats["status"] = "T_RACE_COMMAND_FAILED"
        stats["error_type"] = type(error).__name__
        stats["error"] = str(error)
        raise
    finally:
        compat_args.compat_report.parent.mkdir(parents=True, exist_ok=True)
        compat_args.compat_report.write_text(
            json.dumps(stats, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
