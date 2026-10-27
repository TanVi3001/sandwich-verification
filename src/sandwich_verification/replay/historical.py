"""Original signed-transaction prefix replay using a parent-state proof witness.

Only pre-Merge Byzantium+ execution is supported. No counterfactual or final
sandwich classification is performed here. Block reward/finalization are outside
the transaction-prefix horizon. No RPC transaction submission is possible.
"""
import hashlib
import importlib.metadata
import json
import time
from pathlib import Path

from eth.chains.base import ChainContext
from eth.consensus.context import ConsensusContext
from eth.db.atomic import AtomicDB
from eth.db.chain import ChainDB
from eth_utils import ValidationError as EVMValidationError

from ..evaluation.report import digest, git_state, new_directory, timestamp, write_json
from ..ingest.manifest import check_bundle
from .ethereum import (compare_receipt, header_from_rpc, normalized_logs,
                       verified_block_transactions, vm_class)
from .witness import ReplayError, Witness, account_db_class, quantity, unhex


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


def replay_bundle(directory: Path, root: Path, rpc=None, witness_path: Path | None = None,
                  max_calls: int = 1000):
    """Write a new run even on missing-state/mismatch; never mutate source data."""
    start = time.perf_counter()
    directory, root = directory.resolve(), root.resolve()
    output = new_directory(root / "artifacts" / "runs", "evm_original")
    report = dict(case_id="unresolved_evm_prefix", kind="EVM_PREFIX_UNCLASSIFIED",
        intervention_spec_version="remove-suspects-v1", verdict="INCONCLUSIVE", reason_codes=[],
        replay_status="INCONCLUSIVE", evidence_level="NONE", effect=None,
        actual_replay=None, original_comparison=None, counterfactual_execution=None,
        intent_inferred=False, scope_verified=False, backend="py-evm",
        py_evm_version=importlib.metadata.version("py-evm"),
        consensus_validated=False, parent_state_root_verified=False)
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
        horizon = resolved["prefix_length"]
        if (type(horizon) is not int or not 1 <= horizon <= 1000
            or resolved["block_hash"].lower() != block["hash"].lower()
            or resolved["parent_hash"].lower() != parent_data["hash"].lower()
            or resolved["chain_id"] != 1 or resolved["block_number"] != number):
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Resolved case context/horizon mismatch")
        transactions = verified_block_transactions(block, header, base_vm_class.get_transaction_builder())
        if horizon > len(transactions):
            raise ReplayError("INSUFFICIENT_EVIDENCE", "Prefix exceeds source block")
        cache = _load(directory, "state-witness.json", files) if "state-witness.json" in files else None
        if witness_path is not None:
            supplied = json.loads(witness_path.read_text(encoding="utf-8"))
            if cache is None:
                cache = supplied
            else:
                if any(cache[key] != supplied[key] for key in ("format", "parent_hash", "parent_state_root")):
                    raise ReplayError("MISSING_STATE", "Witness files have different trust anchors")
                cache = {**cache, "entries": [*cache["entries"], *supplied["entries"]]}
        witness = Witness(parent_data["hash"], parent_data["stateRoot"], cache, rpc, max_calls)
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
        report["actual_replay"] = dict(valid=True, steps=steps, prefix_length=horizon,
                                       block_finalization_performed=False)
        for index, transaction in enumerate(transactions[:horizon]):
            # A signed byte string reconstructed from source fields is accepted
            # only after signature/sender/hash and full transaction-root checks.
            raw_name = f"raw_tx_{index:04d}.json"
            if raw_name in files:
                raw = unhex(_load(directory, raw_name, files))
                if raw != transaction.encode():
                    raise ReplayError("INSUFFICIENT_EVIDENCE", "Raw signed transaction differs from source fields")
            expected = _load(directory, f"prefix_receipt_{index:04d}.json", files)
            gas_before = execution_header.gas_used
            try:
                receipt, computation = engine.apply_transaction(execution_header, transaction)
            except EVMValidationError:
                report["actual_replay"]["valid"] = False
                raise ReplayError("PROTOCOL_INVALID", f"Signed transaction validation failed at index {index}") from None
            actual = dict(tx_hash="0x"+transaction.hash.hex(), index=index,
                status=0 if computation.is_error else 1,
                gas_used=receipt.gas_used-gas_before, cumulative_gas_used=receipt.gas_used,
                logs=normalized_logs(receipt.logs), return_data="0x"+computation.output.hex(),
                execution_error=type(computation.error).__name__ if computation.is_error else None)
            steps.append(actual)
            differences.extend(compare_receipt(actual["tx_hash"], index, block["hash"], expected, actual))
            execution_header = engine.add_receipt_to_header(execution_header, receipt)
            # Fail closed at the first original mismatch. Never compute effects.
            if differences:
                break
        balance_comparisons = []
        checked = ["signed transaction hashes/senders", "full transaction trie root", "header RLP hashes",
                   "receipt status", "gasUsed", "cumulativeGasUsed", "ordered log address/topics/data"]
        unchecked = ["PoW/consensus", "end-of-block state root", "sandwich scope/linkage/economics",
                     "victim token output independent of logs", "historical token/native balances"]
        if "expected-balances.json" in files and not differences:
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
        report["original_comparison"] = dict(matched=not differences and len(steps)==horizon,
            differences=differences, checked_fields=checked, unchecked_fields=unchecked,
            compared_transactions=len(steps), balance_comparisons=balance_comparisons,
            observation_source="checksum-covered source bundle; synthetic evidence is labelled separately")
        if differences:
            report.update(replay_status="ORIGINAL_REPLAY_MISMATCH", reason_codes=["ORIGINAL_REPLAY_MISMATCH"])
        else:
            report.update(replay_status="ORIGINAL_REPLAY_MATCHED", reason_codes=["INSUFFICIENT_EVIDENCE"],
                evidence_level="SYNTHETIC_EVM_ORIGINAL_REPLAY" if report["kind"]=="SYNTHETIC_EVM" else "HISTORICAL_ORIGINAL_PREFIX_REPLAY",
                detail="Original prefix matched checked observations. Sandwich scope and final criteria are not certified.")
    except ReplayError as error:
        report.update(reason_codes=[error.code], detail=str(error))
    except (FileNotFoundError, KeyError):
        report.update(reason_codes=["MISSING_STATE"], detail="Required source/witness field or file is missing")
    except (TypeError, ValueError, OSError):
        report.update(reason_codes=["INSUFFICIENT_EVIDENCE"], detail="Invalid source/witness format or I/O failure")
    except Exception as error:
        # Missing trie/code nodes must never become a zero value or successful
        # execution. Report exception type only; do not leak provider credentials.
        name = type(error).__name__
        missing = "Missing" in name or name in {"BadTrieProof", "InvalidNode"}
        report.update(reason_codes=["MISSING_STATE" if missing else "EXECUTION_ERROR"],
                      detail=f"EVM stopped: {name}")
    if report["actual_replay"] is not None:
        execution = report["actual_replay"]
        complete = len(execution["steps"]) == execution["prefix_length"]
        execution["execution_complete"] = complete
        if execution["valid"] is not False:
            execution["valid"] = True if complete else None
    elapsed = time.perf_counter()-start
    cache = witness.export() if witness is not None else None
    write_json(output/"state-witness.json", cache)
    descriptor = dict(bundle_manifest_sha256=digest(directory/"manifest.json") if (directory/"manifest.json").exists() else None,
        bundle_files=source_manifest.get("files") if source_manifest else None,
        supplied_witness_sha256=digest(witness_path) if witness_path and witness_path.exists() else None)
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
        elapsed_seconds=elapsed, witness_rpc_calls=witness.calls if witness else 0,
        offline_replay=rpc is None, source_bundle=str(directory)))
    return output, report
