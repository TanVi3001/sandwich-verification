"""Recover and verify an implementation's compiler-linked sources from EVM metadata.

The bytecode is read from an existing parent-state witness. Sources are accepted
only if their Keccak-256 hashes match the metadata embedded in that bytecode.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from eth_hash.auto import keccak


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WITNESS = ROOT / "data/raw/20261028T172059Z_public_rpc_v2_fe363d1d/RPC13362009_8ad029ba.witness.partial.json"
IMPLEMENTATION = "0xa2327a938febf5fec13bacfb16ae10ecbc4cbdcf"
EXPECTED_CODE_HASH = "0x10d68f9bb2ba9f5e9163cadc4a3446be0c6b2ab8b1b65079e79dcd94a6dc329c"
GATEWAYS = (
    "https://ipfs.io/ipfs/",
    "https://dweb.link/ipfs/",
    "https://gateway.pinata.cloud/ipfs/",
    "https://w3s.link/ipfs/",
    "https://nftstorage.link/ipfs/",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def b58encode(raw: bytes) -> str:
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    number = int.from_bytes(raw, "big")
    result = ""
    while number:
        number, digit = divmod(number, 58)
        result = alphabet[digit] + result
    zeros = len(raw) - len(raw.lstrip(b"\x00"))
    return "1" * zeros + (result or ("" if zeros else "1"))


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "sandwich-verification-source-audit/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def fetch_ipfs(cid: str) -> tuple[bytes, str]:
    errors = []
    for gateway in GATEWAYS:
        url = gateway + cid
        try:
            return fetch(url), url
        except (OSError, urllib.error.URLError) as error:
            errors.append(f"{gateway}: {error}")
    raise RuntimeError("Unable to retrieve IPFS content: " + "; ".join(errors))


def find_source_cid(urls: list[str]) -> str:
    for url in urls:
        match = re.search(r"(?:dweb:/ipfs/|ipfs://)([A-Za-z0-9]+)", url)
        if match:
            return match.group(1)
    raise ValueError(f"No IPFS source URL in compiler metadata: {urls}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witness", type=Path, default=DEFAULT_WITNESS)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/research/token-sources/usdc-implementation-a232")
    args = parser.parse_args()
    witness_path = args.witness if args.witness.is_absolute() else ROOT / args.witness
    output_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
    if output_dir.exists() and any(output_dir.iterdir()):
        raise SystemExit(f"Refusing to overwrite source snapshot: {output_dir}")

    witness = json.loads(witness_path.read_text(encoding="utf-8"))
    entry = next(
        item for item in witness["entries"]
        if item["method"] == "eth_getCode" and item["params"][0].lower() == IMPLEMENTATION
    )
    bytecode = bytes.fromhex(entry["result"][2:])
    code_hash = "0x" + keccak(bytecode).hex()
    if code_hash != EXPECTED_CODE_HASH:
        raise ValueError(f"Implementation code hash mismatch: {code_hash}")
    metadata_length = int.from_bytes(bytecode[-2:], "big")
    metadata = bytecode[-2 - metadata_length : -2]
    marker = bytes.fromhex("a2646970667358221220")
    if not metadata.startswith(marker) or bytes.fromhex("64736f6c6343") not in metadata:
        raise ValueError("Unexpected Solidity CBOR/IPFS metadata structure")
    ipfs_digest = metadata[len(marker) : len(marker) + 32]
    metadata_cid = b58encode(b"\x12\x20" + ipfs_digest)
    print(f"Fetching metadata CID {metadata_cid}", flush=True)
    metadata_bytes, metadata_url = fetch_ipfs(metadata_cid)
    if hashlib.sha256(metadata_bytes).digest() != ipfs_digest:
        raise ValueError("Compiler metadata bytes do not match the IPFS digest embedded in runtime")
    compiler_metadata = json.loads(metadata_bytes)

    output_dir.mkdir(parents=True, exist_ok=True)
    sources_dir = output_dir / "sources"
    sources_dir.mkdir()
    source_records = []
    for index, (source_name, description) in enumerate(sorted(compiler_metadata["sources"].items())):
        expected_keccak = description["keccak256"].lower()
        source_cid = find_source_cid(description.get("urls", []))
        source_bytes, source_url = fetch_ipfs(source_cid)
        actual_keccak = "0x" + keccak(source_bytes).hex()
        if actual_keccak != expected_keccak:
            raise ValueError(f"Source hash mismatch for {source_name}: {actual_keccak} != {expected_keccak}")
        safe_path = PurePosixPath(source_name)
        if safe_path.is_absolute() or ".." in safe_path.parts:
            raise ValueError(f"Unsafe source path in metadata: {source_name}")
        filename = f"{index:03d}_{safe_path.as_posix().replace('/', '__')}"
        target = sources_dir / filename
        target.write_bytes(source_bytes)
        source_records.append({
            "source_name": source_name,
            "local_path": target.relative_to(ROOT).as_posix(),
            "bytes": len(source_bytes),
            "keccak256": actual_keccak,
            "sha256": sha256(source_bytes),
            "ipfs_cid": source_cid,
            "retrieved_from": source_url,
        })

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "chain_id": 1,
        "implementation_address": IMPLEMENTATION,
        "implementation_code_hash": code_hash,
        "implementation_runtime_bytes": len(bytecode),
        "parent_hash": witness["parent_hash"],
        "parent_state_root": witness["parent_state_root"],
        "witness_path": witness_path.relative_to(ROOT).as_posix(),
        "witness_sha256": sha256(witness_path.read_bytes()),
        "embedded_metadata_cid": metadata_cid,
        "metadata_url": metadata_url,
        "metadata_sha256": sha256(metadata_bytes),
        "compiler": compiler_metadata.get("compiler"),
        "settings": compiler_metadata.get("settings"),
        "compilation_target": compiler_metadata.get("settings", {}).get("compilationTarget"),
        "source_count": len(source_records),
        "sources": source_records,
        "qualification_limit": "This pins the exact source inputs and compiler metadata embedded in the witnessed runtime. It does not independently recompile Solidity bytecode.",
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "implementation": IMPLEMENTATION,
        "code_hash": code_hash,
        "metadata_cid": metadata_cid,
        "compiler": compiler_metadata.get("compiler"),
        "compilation_target": manifest["compilation_target"],
        "source_count": len(source_records),
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
