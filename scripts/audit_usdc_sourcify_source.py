"""Pin Sourcify's exact-match source for the historical USDC implementation."""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from eth_hash.auto import keccak


ROOT = Path(__file__).resolve().parents[1]
ADDRESS = "0xa2327a938febf5fec13bacfb16ae10ecbc4cbdcf"
EXPECTED_CODE_HASH = "0x10d68f9bb2ba9f5e9163cadc4a3446be0c6b2ab8b1b65079e79dcd94a6dc329c"
WITNESS = ROOT / "data/raw/20261028T172059Z_public_rpc_v2_fe363d1d/RPC13362009_8ad029ba.witness.partial.json"
OUTPUT = ROOT / "data/research/token-sources/usdc-implementation-a232"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"Refusing to overwrite source snapshot: {OUTPUT}")
    witness_bytes = WITNESS.read_bytes()
    witness = json.loads(witness_bytes)
    code_entry = next(
        item for item in witness["entries"]
        if item.get("method") == "eth_getCode"
        and item.get("params", [None])[0].lower() == ADDRESS
    )
    parent_runtime = bytes.fromhex(code_entry["result"][2:])
    parent_hash = "0x" + keccak(parent_runtime).hex()
    if parent_hash != EXPECTED_CODE_HASH:
        raise ValueError(f"Parent-proof implementation hash mismatch: {parent_hash}")

    url = f"https://sourcify.dev/server/v2/contract/1/{ADDRESS}?fields=all"
    request = urllib.request.Request(url, headers={"User-Agent": "NCKH_BlockChain/0.1"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read()
    record = json.loads(payload)
    if record.get("match") != "match" or record.get("runtimeMatch") != "match":
        raise ValueError("Sourcify did not report an exact runtime match")
    sourcify_runtime = bytes.fromhex(record["runtimeBytecode"]["onchainBytecode"][2:])
    sourcify_hash = "0x" + keccak(sourcify_runtime).hex()
    if sourcify_runtime != parent_runtime or sourcify_hash != EXPECTED_CODE_HASH:
        raise ValueError("Sourcify runtime does not byte-match the parent-state witness")
    if len(record.get("sources", {})) != 1:
        raise ValueError("Unexpected Sourcify source count")

    OUTPUT.mkdir(parents=True)
    sources_dir = OUTPUT / "sources"
    sources_dir.mkdir()
    source_records = []
    for source_name, source_record in sorted(record["sources"].items()):
        content = source_record["content"].encode("utf-8")
        target = sources_dir / Path(source_name).name
        target.write_bytes(content)
        source_records.append({
            "source_name": source_name,
            "local_path": target.relative_to(ROOT).as_posix(),
            "bytes_utf8": len(content),
            "sha256_utf8": sha256(content),
            "keccak256_utf8": "0x" + keccak(content).hex(),
        })

    evidence = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "chain_id": 1,
        "implementation_address": ADDRESS,
        "implementation_code_hash": EXPECTED_CODE_HASH,
        "implementation_runtime_bytes": len(parent_runtime),
        "parent_witness": WITNESS.relative_to(ROOT).as_posix(),
        "parent_witness_sha256": sha256(witness_bytes),
        "parent_hash": witness["parent_hash"],
        "parent_state_root": witness["parent_state_root"],
        "parent_runtime_keccak256": parent_hash,
        "sourcify_url": url,
        "sourcify_match_id": record.get("matchId"),
        "sourcify_match": record.get("match"),
        "sourcify_runtime_match": record.get("runtimeMatch"),
        "sourcify_verified_at": record.get("verifiedAt"),
        "sourcify_runtime_bytes": len(sourcify_runtime),
        "sourcify_runtime_keccak256": sourcify_hash,
        "parent_and_sourcify_runtime_byte_equal": True,
        "compiler": record.get("compilation", {}).get("compiler"),
        "compiler_version": record.get("compilation", {}).get("compilerVersion"),
        "fully_qualified_name": record.get("compilation", {}).get("fullyQualifiedName"),
        "sources": source_records,
        "source_behavior_review": {
            "transfer_and_transferFrom_are_exact_amount": True,
            "transfer_and_transferFrom_have_whenNotPaused_modifier": True,
            "transfer_and_transferFrom_have_notBlacklisted_guards": True,
            "scope_consequence": "This implementation has administrator-controlled pause and blacklist behavior. Under the frozen holdout protocol's ordinary-transfer requirement, USDC candidates stay OUT_OF_SCOPE; recognizing this implementation hash does not promote them.",
        },
        "source_snapshot_sha256": sha256(payload),
        "qualification_limit": "Sourcify reports an exact runtime match and the returned on-chain runtime bytes equal the code captured in the parent-state witness. The archived compiler source is therefore tied to this implementation runtime. This does not establish token state at any other block or independently recompile the source.",
    }
    manifest_path = OUTPUT / "manifest.json"
    manifest_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "implementation": ADDRESS,
        "implementation_code_hash": EXPECTED_CODE_HASH,
        "runtime_match": True,
        "source_count": len(source_records),
        "manifest": manifest_path.relative_to(ROOT).as_posix(),
        "scope_consequence": evidence["source_behavior_review"]["scope_consequence"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
