import argparse
import json
import os
import platform
import shutil
import sys
import time
from pathlib import Path

from pydantic import ValidationError

from . import __version__
from .candidates.importers import import_candidates
from .candidates.sampling import sample_candidates
from .config import load_config
from .evaluation.compare import compare_runs
from .evaluation.metrics import summarize_reports
from .evaluation.report import read_run, save_run
from .ingest.fetch import collect
from .ingest.manifest import check_bundle
from .ingest.rpc import RpcClient, RpcPool
from .replay.backend import backend_capabilities
from .replay.historical import ReplayError, replay_bundle, replay_counterfactual
from .schemas import SeedCase, SyntheticCase, load_case
from .verification.verdict import verify


def emit(value):
    print(json.dumps(value, ensure_ascii=True, indent=2))


def rpc_client(endpoint, timeout):
    clients = [RpcClient(endpoint, timeout=timeout)]
    fallbacks = [value.strip() for value in os.environ.get("ETH_RPC_FALLBACK_URLS", "").split(";") if value.strip()]
    clients.extend(RpcClient(value, timeout=timeout) for value in fallbacks)
    return clients[0] if len(clients) == 1 else RpcPool(clients)


def main(argv=None):
    parser = argparse.ArgumentParser(description="NCKH: synthetic pool research and read-only historical ingestion")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository/artifact root (default: current directory)")
    parser.add_argument("--config", type=Path, help="YAML overlay on configs/default.yaml")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="inspect environment without printing secrets")
    commands.add_parser("config", help="show effective config without reading RPC secrets")
    schema = commands.add_parser("schema", help="emit the machine-readable case JSON schema")
    schema.add_argument("--kind", choices=["synthetic", "seed"], default="synthetic")
    for name in ("validate", "run"):
        commands.add_parser(name).add_argument("case", type=Path)
    commands.add_parser("demo", help="run all versioned synthetic fixtures")
    commands.add_parser("evm-demo", help="execute a signed synthetic EVM prefix offline; compare hand-derived observations")
    evm = commands.add_parser("replay-actual", help="replay one original pre-Merge Ethereum prefix with verified parent-state proofs")
    evm.add_argument("bundle", type=Path)
    evm.add_argument("--offline", action="store_true", help="forbid live archive RPC calls")
    evm.add_argument("--witness", type=Path, help="additional previously recorded parent-state witness")
    evm.add_argument("--max-rpc-calls", type=int, help="bounded witness acquisition budget, 0..5000")
    removal = commands.add_parser("replay-counterfactual", help="remove only resolved suspects after a matched original replay")
    removal.add_argument("bundle", type=Path)
    removal.add_argument("original_run", type=Path)
    removal.add_argument("--offline", action="store_true", help="forbid live archive RPC calls")
    removal.add_argument("--witness", type=Path, help="additional parent-state witness for branch-only accesses")
    removal.add_argument("--max-rpc-calls", type=int, help="bounded witness acquisition budget, 0..5000")
    acquire = commands.add_parser("collect", help="download one historical seed, read-only")
    acquire.add_argument("case", type=Path)
    acquire.add_argument("--max-transactions", type=int)
    acquire.add_argument("--skip-raw-transactions", action="store_true",
                         help="skip optional raw-transaction endpoint; signed transactions remain in block.json")
    acquire.add_argument("--full-block", action="store_true",
                         help="collect/replay receipts through the last transaction in the block")
    integrity = commands.add_parser("check-bundle", help="verify raw snapshot file hashes")
    integrity.add_argument("directory", type=Path)
    sample = commands.add_parser("sample", help="select manifests deterministically by sampling group")
    sample.add_argument("input", type=Path)
    sample.add_argument("--limit", type=int)
    sample.add_argument("--seed", type=int)
    summary = commands.add_parser("summarize", help="count supplied runs; not an accuracy estimate")
    summary.add_argument("runs", type=Path, nargs="+")
    comparison = commands.add_parser("compare", help="compare two runs of the same case and intervention")
    comparison.add_argument("reference", type=Path)
    comparison.add_argument("candidate", type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        config = load_config(root, args.config)
        if args.command == "doctor":
            emit(dict(version=__version__, python=platform.python_version(), platform=platform.system(),
                git=bool(shutil.which("git")), anvil=bool(shutil.which("anvil")),
                archive_rpc_configured=bool(os.environ.get(config.rpc.url_env)),
                evm_backend_implemented=True, backends=backend_capabilities(), rpc_endpoint="not displayed"))
        elif args.command == "config":
            emit(config.model_dump())
        elif args.command == "schema":
            emit((SyntheticCase if args.kind == "synthetic" else SeedCase).model_json_schema())
        elif args.command == "validate":
            case = load_case(args.case)
            emit(dict(valid=True, case_id=case.case_id, kind=case.kind))
        elif args.command in {"evm-demo", "replay-actual"}:
            bundle = root/"tests"/"fixtures"/"evm"/"bytecode-prefix" if args.command=="evm-demo" else args.bundle
            endpoint = None if args.command=="evm-demo" or args.offline else os.environ.get(config.rpc.url_env)
            rpc = rpc_client(endpoint, config.rpc.timeout_seconds) if endpoint else None
            budget = config.evm.max_witness_rpc_calls
            if args.command=="replay-actual" and args.max_rpc_calls is not None:
                budget = args.max_rpc_calls
            if not 0 <= budget <= 5000:
                raise ValueError("EVM RPC budget must be 0..5000")
            witness_path = args.witness if args.command=="replay-actual" else None
            output, report = replay_bundle(bundle, root, rpc, witness_path, budget)
            emit(dict(case_id=report["case_id"], kind=report["kind"], replay_status=report["replay_status"],
                reason_codes=report["reason_codes"], detail=report.get("detail"),
                compared_transactions=(report.get("original_comparison") or {}).get("compared_transactions",0),
                verdict=report["verdict"], artifacts=str(output)))
            return 0 if report["replay_status"]=="ORIGINAL_REPLAY_MATCHED" else 2
        elif args.command == "replay-counterfactual":
            endpoint = None if args.offline else os.environ.get(config.rpc.url_env)
            rpc = rpc_client(endpoint, config.rpc.timeout_seconds) if endpoint else None
            budget = config.evm.max_witness_rpc_calls if args.max_rpc_calls is None else args.max_rpc_calls
            if not 0 <= budget <= 5000:
                raise ValueError("EVM RPC budget must be 0..5000")
            output, report = replay_counterfactual(args.bundle, root, args.original_run, rpc,
                args.witness, budget)
            emit(dict(case_id=report["case_id"], kind=report["kind"], replay_status=report["replay_status"],
                reason_codes=report["reason_codes"], detail=report.get("detail"),
                executed_transactions=len((report.get("counterfactual_execution") or {}).get("steps", [])),
                victim_output_comparison=report.get("victim_output_comparison"),
                verdict=report["verdict"], artifacts=str(output)))
            return 0 if report["replay_status"]=="COUNTERFACTUAL_REPLAYED" else 2
        elif args.command in {"run", "demo"}:
            paths = [args.case] if args.command == "run" else sorted((root / config.demo_fixtures).glob("S*.json"))
            if not paths:
                raise ValueError("no fixtures found at the configured demo_fixtures path")
            for path in paths:
                start = time.perf_counter()
                case = load_case(path)
                report = verify(case)
                elapsed = time.perf_counter() - start
                output = save_run(root, path, report, elapsed, config.model_dump())
                emit(dict(case_id=case.case_id, verdict=report["verdict"],
                          reason_codes=report["reason_codes"], effect=report["effect"],
                          artifacts=str(output)))
        elif args.command == "collect":
            case = load_case(args.case)
            if not isinstance(case, SeedCase):
                raise ValueError("collect accepts ETHEREUM_SEED only")
            endpoint = os.environ.get(config.rpc.url_env)
            if not endpoint:
                emit(dict(status="BLOCKED", reason=f"{config.rpc.url_env} is not configured", network_calls=0))
                return 2
            limit = config.rpc.max_transactions if args.max_transactions is None else args.max_transactions
            rpc = rpc_client(endpoint, config.rpc.timeout_seconds)
            directory, manifest = collect(case, rpc, root / "data" / "raw", limit,
                                          include_raw_transactions=not args.skip_raw_transactions,
                                          full_block=args.full_block)
            emit(dict(directory=str(directory), manifest=manifest))
            return 2 if manifest["status"] == "BLOCKED" else 0
        elif args.command == "check-bundle":
            result = check_bundle(args.directory)
            emit(result)
            return 0 if result["valid"] else 2
        elif args.command == "sample":
            selected = sample_candidates(import_candidates(args.input),
                config.sampling.pilot_target if args.limit is None else args.limit,
                config.sampling.seed if args.seed is None else args.seed)
            emit([case.model_dump() for case in selected])
        elif args.command == "summarize":
            emit(summarize_reports(read_run(directory)[0] for directory in args.runs))
        elif args.command == "compare":
            emit(compare_runs(args.reference, args.candidate))
    except ValidationError as error:
        # Avoid embedding input values (which might accidentally contain secrets).
        emit(dict(error="INVALID_CASE", fields=[list(e["loc"]) for e in error.errors(include_input=False)]))
        return 2
    except ReplayError as error:
        emit(dict(replay_status="INCONCLUSIVE", reason_codes=[error.code], detail=str(error)))
        return 2
    except (ValueError, OSError, KeyError, TypeError):
        emit(dict(error="INVALID_INPUT_OR_IO", detail="Check case schema, paths and configuration; existing files are never overwritten."))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
