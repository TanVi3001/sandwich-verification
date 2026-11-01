"""Safely inspect the public ArbiNet PyTorch-Geometric transaction dataset.

This reader does not import or execute PyTorch/PyG pickle globals. It maps the
small set of expected classes/functions to inert placeholders and refuses any
other global. The dataset is only an upstream candidate nomination source;
labels are not independent ground truth.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import hashlib
import io
import json
import pickle
import re
import struct
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


SOURCE_REPOSITORY = "https://github.com/etelpmoc/arbinet"
SOURCE_COMMIT = "214e20d396e540fd4295c43c7875afbc3511c120"
SOURCE_DATASET_FOLDER = "https://drive.google.com/drive/folders/1M36tcAqObNo1gPzJ5_Z_QtNrqprj6V1s?usp=sharing"
SOURCE_DATASET_URL = "https://dl.dropboxusercontent.com/s/to8wfuwc0y8z72d/test_dataset.pt"
DEFAULT_BLOCKSCOUT = "https://eth.blockscout.com/api/v2/transactions/"
DEFAULT_RPC = "https://ethereum.publicnode.com"
HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")


class _InertObject:
    def __new__(cls, *args, **kwargs):
        return object.__new__(cls)

    def __setstate__(self, state):
        self.__dict__.update(state if isinstance(state, dict) else {"state": state})


class _TensorMetadata:
    def __init__(self, *args):
        self.args = args


class _StorageType:
    def __init__(self, name):
        self.name = name


class _RestrictedUnpickler(pickle.Unpickler):
    _data_classes = {
        ("torch_geometric.data.data", "Data"),
        ("torch_geometric.data.data", "DataEdgeAttr"),
        ("torch_geometric.data.data", "DataTensorAttr"),
        ("torch_geometric.data.storage", "GlobalStorage"),
    }

    def find_class(self, module, name):
        if (module, name) in self._data_classes:
            return _InertObject
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"):
            return _TensorMetadata
        if (module, name) == ("collections", "OrderedDict"):
            return collections.OrderedDict
        if module == "torch" and name in {"FloatStorage", "IntStorage", "LongStorage"}:
            return _StorageType(name)
        raise pickle.UnpicklingError(f"blocked global {module}.{name}")

    def persistent_load(self, persistent_id):
        return ("PERSISTENT_STORAGE", persistent_id)


def _digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def _read_rows(path: Path):
    archive = zipfile.ZipFile(path)
    metadata_names = [name for name in archive.namelist() if name.endswith("/data.pkl")]
    if len(metadata_names) != 1:
        raise ValueError(f"Expected one data.pkl member; found {len(metadata_names)}")
    root_name = metadata_names[0].split("/")[0]
    objects = _RestrictedUnpickler(io.BytesIO(archive.read(metadata_names[0]))).load()
    if not isinstance(objects, list):
        raise ValueError("Dataset root is not a list")

    rows = []
    labels = collections.Counter()
    storage_types = collections.Counter()
    for ordinal, data in enumerate(objects):
        try:
            fields = data._store._mapping
            tx_hash = fields["tx"]
            tensor = fields["y"]
            persistent = tensor.args[0][1]
            storage_type, storage_key, storage_length = (
                persistent[1].name, persistent[2], persistent[4]
            )
        except (AttributeError, IndexError, KeyError, TypeError) as error:
            raise ValueError(f"Unexpected graph structure at row {ordinal}") from error
        if not isinstance(tx_hash, str) or not HASH_RE.fullmatch(tx_hash):
            raise ValueError(f"Invalid transaction hash at row {ordinal}")
        if storage_type != "LongStorage" or storage_length != 1:
            raise ValueError(f"Unsupported label tensor at row {ordinal}")
        raw = archive.read(f"{root_name}/data/{storage_key}")
        if len(raw) != 8:
            raise ValueError(f"Unexpected label storage size at row {ordinal}")
        label = struct.unpack("<q", raw)[0]
        if label not in (0, 1):
            raise ValueError(f"Non-binary source label at row {ordinal}: {label}")
        labels[label] += 1
        storage_types[storage_type] += 1
        rows.append({"tx_hash": tx_hash.lower(), "source_label": label})
    archive.close()
    return root_name, rows, labels, storage_types


def _blockscout_row(tx_hash: str, base: str):
    url = base.rstrip("/") + "/" + tx_hash
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "research-audit/1.0"})
            with urllib.request.urlopen(request, timeout=20) as response:
                record = json.load(response)
            return {
                "tx_hash": tx_hash,
                "block_number": record.get("block_number"),
                "transaction_index": record.get("position"),
                "sender": (record.get("from") or {}).get("hash"),
                "to": (record.get("to") or {}).get("hash"),
                "status": record.get("status"),
                "method": record.get("method"),
                "input_selector": (record.get("raw_input") or "")[:10],
                "timestamp": record.get("timestamp"),
            }
        except (OSError, ValueError) as error:
            if attempt == 2:
                return {"tx_hash": tx_hash, "lookup_error": type(error).__name__}
            time.sleep(attempt + 1)


def _rpc_row(tx_hash: str, url: str):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "method": "eth_getTransactionByHash", "params": [tx_hash]}).encode()
    for attempt in range(3):
        try:
            request = urllib.request.Request(
                url, data=payload,
                headers={"User-Agent": "research-audit/1.0", "Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request, timeout=20) as response:
                envelope = json.load(response)
            if envelope.get("error"):
                raise ValueError(f"RPC error {envelope['error'].get('code')}")
            record = envelope.get("result")
            if record is None:
                return {"tx_hash": tx_hash, "lookup_error": "NOT_FOUND"}
            return {
                "tx_hash": tx_hash,
                "block_number": int(record["blockNumber"], 16),
                "transaction_index": int(record["transactionIndex"], 16),
                "sender": record.get("from"),
                "to": record.get("to"),
                "status": None,
                "method": None,
                "input_selector": (record.get("input") or "")[:10],
                "timestamp": None,
            }
        except (OSError, ValueError, KeyError) as error:
            if attempt == 2:
                return {"tx_hash": tx_hash, "lookup_error": type(error).__name__}
            time.sleep(attempt + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Locally acquired .pt file")
    parser.add_argument("--sample-positive", type=int, default=0,
                        help="Hash-ranked positive sample to resolve through Blockscout")
    parser.add_argument("--exclude-sample-manifest", type=Path, action="append", default=[],
                        help="Previously selected lookup manifest; its hashes are skipped")
    parser.add_argument("--workers", type=int, default=4,
                        help="Maximum concurrent read-only Blockscout lookups")
    parser.add_argument("--seed", default="arbinet-source-audit-v1")
    parser.add_argument("--blockscout-base", default=DEFAULT_BLOCKSCOUT)
    parser.add_argument("--lookup-source", choices=("blockscout", "rpc"), default="blockscout")
    parser.add_argument("--rpc-url", default=DEFAULT_RPC)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    root_name, rows, labels, storage_types = _read_rows(args.dataset)
    if args.sample_positive < 0:
        parser.error("--sample-positive must be non-negative")
    if args.workers < 1 or args.workers > 16:
        parser.error("--workers must be between 1 and 16")
    positives = [row["tx_hash"] for row in rows if row["source_label"] == 1]
    excluded = set()
    excluded_manifests = []
    for manifest_path in args.exclude_sample_manifest:
        prior = json.loads(manifest_path.read_text(encoding="utf-8"))
        prior_rows = prior.get("positive_lookup_results")
        if not isinstance(prior_rows, list):
            parser.error(f"Exclusion manifest has no positive_lookup_results list: {manifest_path}")
        prior_hashes = set()
        for item in prior_rows:
            tx_hash = item.get("tx_hash") if isinstance(item, dict) else None
            if not isinstance(tx_hash, str) or not HASH_RE.fullmatch(tx_hash):
                parser.error(f"Invalid transaction hash in exclusion manifest: {manifest_path}")
            prior_hashes.add(tx_hash.lower())
        excluded.update(prior_hashes)
        excluded_manifests.append({
            "path": str(manifest_path),
            "sha256": _digest(manifest_path),
            "hash_count": len(prior_hashes),
        })
    unknown_exclusions = excluded.difference(positives)
    if unknown_exclusions:
        parser.error("Exclusion manifest contains hashes absent from this dataset")
    eligible_positives = [tx for tx in positives if tx not in excluded]
    sample = sorted(eligible_positives,
                    key=lambda tx: hashlib.sha256((args.seed + tx).encode()).digest())
    sample = sample[:args.sample_positive]
    lookup = (_rpc_row if args.lookup_source == "rpc" else _blockscout_row)
    lookup_url = args.rpc_url if args.lookup_source == "rpc" else args.blockscout_base
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        lookups = list(executor.map(lambda tx: lookup(tx, lookup_url), sample))
    result = {
        "schema_version": "arbinet-tensor-dataset-audit-v1",
        "dataset_path": str(args.dataset),
        "dataset_sha256": _digest(args.dataset),
        "archive_root": root_name,
        "source_repository": SOURCE_REPOSITORY,
        "source_commit": SOURCE_COMMIT,
        "source_artifact_name": "test_dataset.pt",
        "source_dataset_url": SOURCE_DATASET_URL,
        "source_dataset_folder": SOURCE_DATASET_FOLDER,
        "source_data_license_status": "REPOSITORY_CODE_LICENSE_DOES_NOT_EXPLICITLY_LICENSE_DATASET",
        "record_count": len(rows),
        "unique_hash_count": len({row["tx_hash"] for row in rows}),
        "duplicate_hash_count": len(rows) - len({row["tx_hash"] for row in rows}),
        "source_label_counts": {str(k): labels[k] for k in sorted(labels)},
        "label_storage_types": dict(storage_types),
        "block_number_in_dataset": False,
        "selection_seed": args.seed,
        "excluded_sample_manifests": excluded_manifests,
        "excluded_positive_hash_count": len(excluded),
        "eligible_positive_hash_count": len(eligible_positives),
        "lookup_source": args.lookup_source,
        "lookup_endpoint": (args.rpc_url if args.lookup_source == "rpc"
                            else args.blockscout_base),
        "positive_lookup_sample_size": len(sample),
        "positive_lookup_results": lookups,
        "exploratory_only": True,
        "labels_are_independent_human_ground_truth": False,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "dataset_sha256", "archive_root", "record_count", "unique_hash_count",
        "source_label_counts", "block_number_in_dataset", "positive_lookup_sample_size",
    )}, indent=2))
    print("manifest", args.out)


if __name__ == "__main__":
    main()
