"""Original signed-transaction prefix replay using a parent-state proof witness.

Only pre-Merge Byzantium+ execution is supported. Counterfactual runs remove
only named transactions and do not repair the remaining signed sequence. Block
reward/finalization are outside the transaction-prefix horizon. No RPC
transaction submission is possible.
"""
import hashlib
import gc
import importlib.metadata
import json
import time
from pathlib import Path

from eth.chains.base import ChainContext
from eth.consensus.context import ConsensusContext
from eth.db.atomic import AtomicDB
from eth.db.chain import ChainDB
from eth_utils import ValidationError as EVMValidationError
from eth_hash.auto import keccak
from eth.vm.message import Message

from ..evaluation.report import digest, git_state, new_directory, timestamp, write_json
from ..ingest.manifest import check_bundle
from .ethereum import (compare_receipt, header_from_rpc, normalized_logs,
                       verified_block_transactions, vm_class)
from .witness import ReplayError, Witness, account_db_class, quantity, unhex

TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


def _load(directory: Path, name: str, files: dict):
    # Only consume source files covered by the integrity manifest.
    if name not in files:
        raise ReplayError("MISSING_STATE", f"Source manifest does not cover {name}")
    return json.loads((directory / name).read_text(encoding="utf-8"))


def _ancestor_hashes(parent_data, witness):
    current = parent_data
    for _ in range(256):
        header = header_from_rpc(current)
        yield header.hash
        if header.block_number == 0:
            break
        previous = witness.request("eth_getBlockByHash", [current["parentHash"], False])
        previous_header = header_from_rpc(previous)
        if previous_header.hash != header.parent_hash or previous_header.block_number + 1 != header.block_number:
            raise ReplayError("MISSING_STATE", "BLOCKHASH ancestor linkage mismatch")
        current = previous


def _token_output_from_logs(step, recipient):
    """Read ERC-20 Transfer events to a recipient; this is log-derived evidence."""
    transfers = {}
    recipient_topic = "0x" + "00" * 12 + recipient.lower().removeprefix("0x")
    for log in step.get("logs", []):
        topics = [topic.lower() for topic in log.get("topics", [])]
        if len(topics) != 3 or topics[0] != TRANSFER_TOPIC or topics[2] != recipient_topic:
            continue
        token = log["address"].lower()
        transfers[token] = transfers.get(token, 0) + int(log["data"], 16)
    tokens = [{"token": token, "amount_raw": amount} for token, amount in sorted(transfers.items())]
    return dict(recipient=recipient.lower(), status=step.get("status"), transfers=tokens,
        unique_token=tokens[0]["token"] if len(tokens) == 1 else None,
        amount_raw=tokens[0]["amount_raw"] if len(tokens) == 1 else None,
        basis="ERC-20 Transfer logs reproduced by EVM replay and matched to receipt logs",
        independently_checked_against_token_balance=False)


def _balance_of_at_state(state, token: str, account: str, origin: str):
    """Read ERC-20 balanceOf from the replay state using a read-only EVM call."""
    token_bytes, account_bytes = unhex(token, 20), unhex(account, 20)
    origin_bytes = unhex(origin, 20)
    code = state.get_code(token_bytes)
    code_hash = "0x" + keccak(code).hex()
    if not code:
        return dict(available=False, reason_code="NO_TOKEN_CODE", token=token.lower(),
                    account=account.lower(), runtime_code_hash=code_hash)
    calldata = bytes.fromhex("70a08231") + bytes(12) + account_bytes
    message = Message(gas=1_000_000, to=token_bytes, sender=origin_bytes, value=0,
                      data=calldata, code=code, should_transfer_value=False, is_static=True)
    tx_context = state.get_transaction_context_class()(gas_price=0, origin=origin_bytes)
    computation = state.computation_class.apply_message(state, message, tx_context)
    if computation.is_error:
        return dict(available=False, reason_code="BALANCE_OF_REVERTED", token=token.lower(),
                    account=account.lower(), runtime_code_hash=code_hash,
                    call_error=type(computation.error).__name__)
    if len(computation.output) != 32:
        return dict(available=False, reason_code="BALANCE_OF_BAD_RETURN", token=token.lower(),
                    account=account.lower(), runtime_code_hash=code_hash,
                    return_length=len(computation.output))
    return dict(available=True, token=token.lower(), account=account.lower(),
                balance_raw=int.from_bytes(computation.output, "big"),
                runtime_code_hash=code_hash, static_call_gas_used=computation.get_gas_used())


def _observe_replay_balances(state, spec):
    """Capture native and token balances around one victim without changing chain state."""
    origin = spec["sender"].lower()
    native_accounts = sorted({address.lower() for address in spec["native_balance_accounts"]})
    native = {address: state.get_balance(unhex(address, 20)) for address in native_accounts}
    token_balances = []
    for item in spec.get("token_balances", []):
        token_balances.append(_balance_of_at_state(state, item["token"], item["account"], origin))
    return dict(native_balance_raw=native, erc20_balances=token_balances)


def replay_bundle(directory: Path, root: Path, rpc=None, witness_path: Path | None = None,
                  max_calls: int = 1000, removed_transactions=None, intervention_gate=None,
                  balance_observation: dict | None = None, victim_horizon_only: bool = False):
    """Write a new run even on missing-state/mismatch; never mutate source data."""
    start = time.perf_counter()
    directory, root = directory.resolve(), root.resolve()
    counterfactual = removed_transactions is not None
    removed_transactions = {tx.lower() for tx in (removed_transactions or [])}
    execution_key = "counterfactual_execution" if counterfactual else "actual_replay"
    output = new_directory(root / "artifacts" / "runs",
                           "evm_remove_suspects" if counterfactual else "evm_original")
    report = dict(case_id="unresolved_evm_prefix", kind="EVM_PREFIX_UNCLASSIFIED",
        intervention_spec_version="remove-suspects-v1", verdict="INCONCLUSIVE", reason_codes=[],
        replay_status="INCONCLUSIVE", evidence_level="NONE", effect=None,
        actual_replay=None, original_comparison=None, counterfactual_execution=None,
        intent_inferred=False, scope_verified=False, backend="py-evm",
        py_evm_version=importlib.metadata.version("py-evm"),
        consensus_validated=False, parent_state_root_verified=False)
    if counterfactual:
        report["intervention"] = intervention_gate
        report["scope_verified"] = bool((intervention_gate or {}).get("scope_verified"))
        report["scope_evidence"] = (intervention_gate or {}).get("scope_evidence")
    witness = None
    source_manifest = None
    try:
        integrity = check_bundle(directory)
        if not integrity["valid"]:
            raise ReplayError("MISSING_STATE", "Source bundle checksum verification failed")
        source_manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        files = source_manifest["files"]
        report["case_id"] = source_manifest["case_id"]
        if source_manifest.get("data_kind") == "SYNTHETIC_EVM":
            report["kind"] = "SYNTHETIC_EVM"
        elif source_manifest.get("data_kind") == "ETHEREUM_MAINNET_RPC":
            report["kind"] = "ETHEREUM_EVM_PREFIX"
        else:
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Source bundle must explicitly declare synthetic or mainnet RPC provenance")
        if _load(directory, "chain_id.json", files) != "0x1":
            raise ReplayError("OUT_OF_SCOPE", "Replay requires Ethereum chain ID 1")
        block = _load(directory, "block.json", files)
        parent_data = _load(directory, "parent.json", files)
        number = quantity(block["number"])
        base_vm_class = vm_class(number)
        header, parent = header_from_rpc(block), header_from_rpc(parent_data)
        if parent.hash != header.parent_hash or parent.block_number + 1 != header.block_number:
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Parent header linkage mismatch")
        if (number >= 12_965_000) != ("baseFeePerGas" in block):
            raise ReplayError("OUT_OF_SCOPE", "Header fields do not match the selected hardfork")
        resolved = _load(directory, "resolved_case.json", files)
        full_horizon = resolved["prefix_length"]
        if (type(full_horizon) is not int or not 1 <= full_horizon <= 1000
            or resolved["block_hash"].lower() != block["hash"].lower()
            or resolved["parent_hash"].lower() != parent_data["hash"].lower()
            or resolved["chain_id"] != 1 or resolved["block_number"] != number):
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Resolved case context/horizon mismatch")
        transactions = verified_block_transactions(block, header, base_vm_class.get_transaction_builder())
        if full_horizon > len(transactions):
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Prefix exceeds source block")
        transaction_indices = {"0x"+transaction.hash.hex().lower(): index
                               for index, transaction in enumerate(transactions[:full_horizon])}
        victim_index = transaction_indices.get(resolved["victim_tx"].lower())
        if victim_horizon_only and victim_index is None:
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Victim is outside the checked transaction prefix")
        horizon = victim_index + 1 if victim_horizon_only else full_horizon
        if counterfactual:
            resolved_victim = resolved["victim_tx"].lower()
            if not removed_transactions or resolved_victim in removed_transactions:
                raise ReplayError("OUT_OF_SCOPE", "Removal must name suspects and must retain the victim")
            if not removed_transactions <= transaction_indices.keys():
                raise ReplayError("INSUFFICIENT_EVIDENCE", "Every removed transaction must be inside the original prefix")
        cache = _load(directory, "state-witness.json", files) if "state-witness.json" in files else None
        if witness_path is not None:
            supplied = json.loads(witness_path.read_text(encoding="utf-8"))
            if cache is None:
                cache = supplied
            else:
                if any(cache[key] != supplied[key] for key in ("format", "parent_hash", "parent_state_root")):
                    raise ReplayError("MISSING_STATE", "Witness files have different trust anchors")
                cache = {**cache, "entries": [*cache["entries"], *supplied["entries"]]}
        witness = Witness(parent_data["hash"], parent_data["stateRoot"], cache, rpc, max_calls,
                          checkpoint_path=output/"state-witness.json")
        witness.save_checkpoint()
        db = AtomicDB()
        state_class = base_vm_class.get_state_class().configure(account_db_class=account_db_class(witness))
        engine_class = base_vm_class.configure(_state_class=state_class)
        execution_header = header.copy(state_root=parent.state_root, gas_used=0, bloom=0)
        context = ChainContext(1)
        engine = engine_class(execution_header, ChainDB(db), context, ConsensusContext(db))
        execution_context = engine.create_execution_context(execution_header, _ancestor_hashes(parent_data, witness), context)
        engine._state = state_class(db, execution_context, parent.state_root)
        report.update(hardfork=engine.fork, chain_id=1, block_number=number,
            block_hash=block["hash"], parent_hash=parent_data["hash"],
            parent_state_root=parent_data["stateRoot"], transaction_trie_root_verified=True)
        steps, differences = [], []
        removed_in_horizon = removed_transactions.intersection(
            {"0x"+transaction.hash.hex().lower() for transaction in transactions[:horizon]})
        execution = dict(valid=True, steps=steps, prefix_length=horizon,
                         full_prefix_length=full_horizon,
                         horizon_kind="THROUGH_VICTIM" if victim_horizon_only else "FULL_RESOLVED_PREFIX",
                         block_finalization_performed=False)
        if counterfactual:
            execution.update(intervention="remove-suspects-v1",
                removed_transactions=[dict(tx_hash=tx_hash, index=transaction_indices[tx_hash])
                                      for tx_hash in sorted(removed_transactions)],
                removed_transactions_after_horizon=[dict(tx_hash=tx_hash, index=transaction_indices[tx_hash])
                    for tx_hash in sorted(removed_transactions-removed_in_horizon)],
                retained_transaction_count=horizon-len(removed_in_horizon),
                full_block_retained_transaction_count=full_horizon-len(removed_transactions),
                baseline_replay_status=(intervention_gate or {}).get("baseline_replay_status"))
        report[execution_key] = execution
        victim_observation = None
        if balance_observation is not None:
            if victim_index is None or (
                balance_observation.get("victim_tx", "").lower() != resolved["victim_tx"].lower()
                or balance_observation.get("sender", "").lower() != block["transactions"][victim_index]["from"].lower()
            ):
                raise ReplayError("INSUFFICIENT_EVIDENCE", "Balance observation does not match the bundled victim transaction")
        for index, transaction in enumerate(transactions[:horizon]):
            # A signed byte string reconstructed from source fields is accepted
            # only after signature/sender/hash and full transaction-root checks.
            raw_name = f"raw_tx_{index:04d}.json"
            if raw_name in files:
                raw = unhex(_load(directory, raw_name, files))
                if raw != transaction.encode():
                    raise ReplayError("INSUFFICIENT_EVIDENCE", "Raw signed transaction differs from source fields")
            tx_hash = "0x"+transaction.hash.hex().lower()
            if counterfactual and tx_hash in removed_transactions:
                continue
            if balance_observation is not None and index == victim_index:
                victim_observation = dict(victim_tx=tx_hash, victim_index=index,
                    before=_observe_replay_balances(engine.state, balance_observation))
            expected = None if counterfactual else _load(directory, f"prefix_receipt_{index:04d}.json", files)
            gas_before = execution_header.gas_used
            try:
                receipt, computation = engine.apply_transaction(execution_header, transaction)
            except EVMValidationError:
                execution["valid"] = False
                raise ReplayError("PROTOCOL_INVALID", f"Signed transaction validation failed at index {index}") from None
            actual = dict(tx_hash="0x"+transaction.hash.hex(), index=index,
                status=0 if computation.is_error else 1,
                gas_used=receipt.gas_used-gas_before, cumulative_gas_used=receipt.gas_used,
                logs=normalized_logs(receipt.logs), return_data="0x"+computation.output.hex(),
                execution_error=type(computation.error).__name__ if computation.is_error else None)
            steps.append(actual)
            if balance_observation is not None and index == victim_index:
                victim_observation.update(status=actual["status"], gas_used=actual["gas_used"],
                    after=_observe_replay_balances(engine.state, balance_observation))
            if not counterfactual:
                differences.extend(compare_receipt(actual["tx_hash"], index, block["hash"], expected, actual))
            execution_header = engine.add_receipt_to_header(execution_header, receipt)
            # Fail closed at the first original mismatch. Never compute effects.
            if differences and not counterfactual:
                break
        balance_comparisons = []
        checked = ["signed transaction hashes/senders", "full transaction trie root", "header RLP hashes",
                   "receipt status", "gasUsed", "cumulativeGasUsed", "ordered log address/topics/data"]
        unchecked = ["PoW/consensus", "end-of-block state root", "sandwich scope/linkage/economics",
                     "victim token output independent of logs", "historical token/native balances"]
        if not counterfactual and not victim_horizon_only and "expected-balances.json" in files and not differences:
            expectations = _load(directory, "expected-balances.json", files)
            if expectations["after_transaction_index"] != horizon-1 or not expectations.get("source"):
                raise ReplayError("INSUFFICIENT_EVIDENCE", "Balance observations lack source or exact horizon")
            for entry in expectations["accounts"]:
                address = unhex(entry["address"], 20)
                actual_balance, actual_nonce = engine.state.get_balance(address), engine.state.get_nonce(address)
                matched = actual_balance == quantity(entry["balance"]) and actual_nonce == quantity(entry["nonce"])
                record = dict(address=entry["address"], matched=matched, balance_raw=actual_balance, nonce=actual_nonce)
                for slot in entry.get("storage", []):
                    value = engine.state.get_storage(address, quantity(slot["key"]))
                    matched = matched and value == quantity(slot["value"])
                record["matched"] = matched
                balance_comparisons.append(record)
                if not matched:
                    differences.append({"field": "observed account balance/nonce/storage", "address": entry["address"]})
            checked.append("explicitly supplied account balance/nonce/storage observations at exact prefix horizon")
        report["parent_state_root_verified"] = True
        victim_index = transaction_indices.get(resolved["victim_tx"].lower())
        victim_step = next((step for step in steps if step["index"] == victim_index), None)
        victim_tx_rpc = block["transactions"][victim_index] if victim_index is not None else None
        report["victim_token_output"] = (_token_output_from_logs(victim_step, victim_tx_rpc["from"])
            if victim_step is not None and victim_tx_rpc is not None else None)
        if balance_observation is not None:
            observation_status = "UNAVAILABLE"
            if victim_observation and "after" in victim_observation:
                token_records = [*victim_observation["before"]["erc20_balances"],
                                 *victim_observation["after"]["erc20_balances"]]
                observation_status = "COMPLETE" if all(item.get("available") for item in token_records) else "PARTIAL"
            report["victim_balance_observation"] = dict(
                status=observation_status,
                basis="EVM state at the pinned parent root after replaying the signed transaction prefix; ERC-20 values are read by a static balanceOf call, native values by state balance lookup.",
                static_calls_excluded_from_transaction_gas=True,
                observation=victim_observation,
                spec=balance_observation)
        if counterfactual:
            complete = len(steps) == horizon-len(removed_in_horizon)
            execution["execution_complete"] = complete
            execution["full_block_execution_complete"] = complete and not victim_horizon_only
            execution["valid"] = True if complete else (False if execution["valid"] is False else None)
            report["counterfactual_execution"]["receipt_comparison_performed"] = False
            report["counterfactual_execution"]["receipt_comparison_note"] = (
                "Branch receipts are expected to differ from canonical receipts after the intervention.")
            baseline_output = (intervention_gate or {}).get("baseline_victim_token_output")
            branch_output = report["victim_token_output"]
            comparable = (complete and baseline_output and branch_output
                and baseline_output.get("status") == 1 and branch_output.get("status") == 1
                and baseline_output.get("unique_token") is not None
                and baseline_output.get("unique_token") == branch_output.get("unique_token")
                and baseline_output.get("amount_raw") is not None
                and branch_output.get("amount_raw") is not None)
            report["victim_output_comparison"] = dict(
                comparable=bool(comparable),
                token=baseline_output.get("unique_token") if comparable else None,
                actual_output_raw=baseline_output.get("amount_raw") if comparable else None,
                counterfactual_output_raw=branch_output.get("amount_raw") if comparable else None,
                delta_output_raw=(branch_output["amount_raw"]-baseline_output["amount_raw"] if comparable else None),
                basis="matched original receipt/replay Transfer log versus counterfactual replay Transfer log",
                horizon_kind="THROUGH_VICTIM" if victim_horizon_only else "FULL_RESOLVED_PREFIX",
                full_block_execution_complete=execution.get("full_block_execution_complete", complete),
                token_balances_independently_checked=False)
            if complete:
                report.update(replay_status="VICTIM_PREFIX_REPLAYED" if victim_horizon_only else "COUNTERFACTUAL_REPLAYED",
                    reason_codes=["INSUFFICIENT_EVIDENCE"],
                    evidence_level="HISTORICAL_EVM_VICTIM_PREFIX" if victim_horizon_only else "HISTORICAL_EVM_REMOVE_SUSPECTS_REPLAY",
                    detail=("The registered victim-output horizon executed with all preceding retained signed transactions unchanged."
                            if victim_horizon_only else
                            "Removal branch executed from the verified parent state with the remaining signed transactions unchanged."))
        else:
            token_output = report.get("victim_token_output") or {}
            if token_output.get("unique_token") is not None and token_output.get("amount_raw") is not None:
                checked.append("victim output amount decoded from matched ERC-20 Transfer receipt log")
            else:
                unchecked.append(
                    "recipient output amount unavailable to the unique ERC-20 Transfer extractor; "
                    "native ETH output requires the scoped Router02/WETH Withdrawal decoder")
            report["original_comparison"] = dict(matched=not differences and len(steps)==horizon,
                differences=differences, checked_fields=checked, unchecked_fields=unchecked,
                compared_transactions=len(steps), balance_comparisons=balance_comparisons,
                horizon_kind="THROUGH_VICTIM" if victim_horizon_only else "FULL_RESOLVED_PREFIX",
                observation_source="checksum-covered source bundle; synthetic evidence is labelled separately")
        if not counterfactual and differences:
            report.update(replay_status="ORIGINAL_REPLAY_MISMATCH", reason_codes=["ORIGINAL_REPLAY_MISMATCH"])
        elif not counterfactual:
            report.update(replay_status="VICTIM_PREFIX_REPLAYED" if victim_horizon_only else "ORIGINAL_REPLAY_MATCHED",
                reason_codes=["INSUFFICIENT_EVIDENCE"],
                evidence_level=("HISTORICAL_EVM_VICTIM_PREFIX" if victim_horizon_only else
                    "SYNTHETIC_EVM_ORIGINAL_REPLAY" if report["kind"]=="SYNTHETIC_EVM" else "HISTORICAL_ORIGINAL_PREFIX_REPLAY"),
                detail=("The original receipts matched from block start through the victim transaction."
                        if victim_horizon_only else
                        "Original prefix matched checked observations. Sandwich scope and final criteria are not certified."))
    except ReplayError as error:
        report.update(reason_codes=[error.code], detail=str(error))
        if counterfactual and error.code == "PROTOCOL_INVALID" and report["counterfactual_execution"] is not None:
            report["counterfactual_execution"]["valid"] = False
    except (FileNotFoundError, KeyError):
        report.update(reason_codes=["MISSING_STATE"], detail="Required source/witness field or file is missing")
    except (TypeError, ValueError, OSError) as error:
        report.update(reason_codes=["INSUFFICIENT_EVIDENCE"],
                      detail=f"Invalid source/witness format or I/O failure ({type(error).__name__})")
    except Exception as error:
        # Missing trie/code nodes must never become a zero value or successful
        # execution. Report exception type only; do not leak provider credentials.
        name = type(error).__name__
        missing = "Missing" in name or name in {"BadTrieProof", "InvalidNode"}
        report.update(reason_codes=["MISSING_STATE" if missing else "EXECUTION_ERROR"],
                      detail=f"EVM stopped: {name}")
    if report[execution_key] is not None:
        execution = report[execution_key]
        expected_steps = execution.get("retained_transaction_count", execution["prefix_length"])
        complete = len(execution["steps"]) == expected_steps
        execution["execution_complete"] = complete
        execution["full_block_execution_complete"] = complete and not victim_horizon_only
        if execution["valid"] is not False:
            execution["valid"] = True if complete else None
    elapsed = time.perf_counter()-start
    witness_calls = witness.calls if witness is not None else 0
    if witness is not None:
        witness.save_checkpoint()
    else:
        write_json(output/"state-witness.json", None)
    if "engine" in locals(): del engine
    if "db" in locals(): del db
    if "engine_class" in locals(): del engine_class
    if "state_class" in locals(): del state_class
    if "execution_context" in locals(): del execution_context
    if "execution_header" in locals(): del execution_header
    if "computation" in locals(): del computation
    if "receipt" in locals(): del receipt
    if "transaction" in locals(): del transaction
    if "actual" in locals(): del actual
    if witness is not None:
        del witness
    gc.collect()
    descriptor = dict(bundle_manifest_sha256=digest(directory/"manifest.json") if (directory/"manifest.json").exists() else None,
        bundle_files=source_manifest.get("files") if source_manifest else None,
        supplied_witness_sha256=digest(witness_path) if witness_path and witness_path.exists() else None,
        baseline_report_sha256=(intervention_gate or {}).get("baseline_report_sha256"))
    write_json(output/"case.json", descriptor)
    write_json(output/"report.json", report)
    config = dict(backend="py-evm", version=report["py_evm_version"], max_rpc_calls=max_calls,
                  offline=rpc is None, chain_id=1, hardfork=report.get("hardfork"))
    sources = {str(path.relative_to(root)).replace("\\", "/"): digest(path)
               for path in sorted((root/"src").rglob("*.py"))}
    config["source_sha256"] = sources
    if (root/"uv.lock").is_file():
        config["uv_lock_sha256"] = digest(root/"uv.lock")
    write_json(output/"manifest.json", dict(created_at_utc=timestamp(), git=git_state(root),
        case_sha256=digest(output/"case.json"), report_sha256=digest(output/"report.json"),
        witness_sha256=digest(output/"state-witness.json"), config=config,
        config_hash=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
        elapsed_seconds=elapsed, witness_rpc_calls=witness_calls,
        offline_replay=rpc is None, source_bundle=str(directory)))
    return output, report


def replay_counterfactual(directory: Path, root: Path, original_run: Path, rpc=None,
                          witness_path: Path | None = None, max_calls: int = 1000,
                          balance_observation: dict | None = None,
                          victim_horizon_only: bool = False):
    """Gate remove-suspects-v1 on an exact, checksum-matched successful original run."""
    directory, root, original_run = directory.resolve(), root.resolve(), original_run.resolve()
    if not check_bundle(directory)["valid"]:
        raise ReplayError("MISSING_STATE", "Source bundle checksum verification failed")
    source_manifest = json.loads((directory/"manifest.json").read_text(encoding="utf-8"))
    report_path, manifest_path, case_path = (original_run/name for name in ("report.json", "manifest.json", "case.json"))
    baseline_report = json.loads(report_path.read_text(encoding="utf-8"))
    baseline_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    baseline_case = json.loads(case_path.read_text(encoding="utf-8"))
    if (baseline_manifest.get("report_sha256") != digest(report_path)
        or baseline_manifest.get("case_sha256") != digest(case_path)
        or baseline_manifest.get("witness_sha256") != digest(original_run/"state-witness.json")):
        raise ReplayError("MISSING_STATE", "Original run artifact checksum verification failed")
    if (baseline_report.get("replay_status") != "ORIGINAL_REPLAY_MATCHED"
        or not (baseline_report.get("original_comparison") or {}).get("matched")):
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Counterfactual requires a matched original replay")
    if (baseline_manifest.get("source_bundle") != str(directory)
        or baseline_case.get("bundle_manifest_sha256") != digest(directory/"manifest.json")
        or baseline_report.get("case_id") != source_manifest.get("case_id")
        or baseline_report.get("kind") != "ETHEREUM_EVM_PREFIX"):
        raise ReplayError("INSUFFICIENT_EVIDENCE", "Original replay does not attest this exact mainnet bundle")
    resolved = json.loads((directory/"resolved_case.json").read_text(encoding="utf-8"))
    parent_data = _load(directory, "parent.json", source_manifest["files"])
    suspects = [tx.lower() for tx in resolved.get("suspected_attacker_txs", [])]
    if not suspects or len(suspects) != len(set(suspects)):
        raise ReplayError("OUT_OF_SCOPE", "Resolved case has no unique suspect transaction set")
    scope_path = root/"data"/"manifests"/(source_manifest["case_id"]+".scope.json")
    scope = json.loads(scope_path.read_text(encoding="utf-8"))
    if (scope.get("case_id") != source_manifest["case_id"]
        or scope.get("scope_verified") is not True
        or scope.get("block_hash", "").lower() != resolved["block_hash"].lower()
        or scope.get("parent_hash", "").lower() != resolved["parent_hash"].lower()
        or scope.get("parent_state_root", "").lower() != parent_data["stateRoot"].lower()
        or scope.get("eligible_for_remove_suspects_v1") is not True
        or not all((scope.get("assessment") or {}).get(key) is True for key in
                   ("canonical_v2", "victim_exact_input", "victim_one_hop", "ordinary_transfer_for_observed_case"))):
        raise ReplayError("OUT_OF_SCOPE", "A matching, verified scope assessment is required before removal replay")
    witness_path = witness_path or (original_run/"state-witness.json")
    gate = dict(baseline_replay_status=baseline_report["replay_status"],
        baseline_run_id=original_run.name, baseline_report_sha256=digest(report_path),
        baseline_manifest_sha256=digest(manifest_path),
        baseline_victim_token_output=baseline_report.get("victim_token_output"),
        scope_verified=True,
        scope_evidence=dict(path=str(scope_path.relative_to(root)).replace("\\", "/"),
                            sha256=digest(scope_path)))
    return replay_bundle(directory, root, rpc, witness_path, max_calls,
                         removed_transactions=suspects, intervention_gate=gate,
                         balance_observation=balance_observation,
                         victim_horizon_only=victim_horizon_only)
