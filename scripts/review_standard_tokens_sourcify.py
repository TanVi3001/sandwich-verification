"""Archive Sourcify source/runtime evidence for additional standard ERC-20 tokens.

This script only builds evidence snapshots. Transfer semantics still require the
review recorded in the output manifest and the historical scope gate for each
candidate's parent state.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import urllib.request

from eth_hash.auto import keccak

ROOT = Path(__file__).resolve().parents[1]
RPC = "https://eth-mainnet.public.blastapi.io"
TOKENS = {
    "aave": ("0x7fc66500c84a76ad7e9c93437bfc5ac33e2ddae9", "Aave Token (AAVE)"),
    "audio": ("0x18aaa7115705e8be94bffebde57af9bfc265b998", "Audius (AUDIO)"),
    "bnt": ("0x1f573d6fb3f13d689ff844b4ce37794d79a7ff1c", "Bancor Network Token (BNT)"),
    "dai": ("0x6b175474e89094c44da98b954eedeac495271d0f", "Dai Stablecoin (DAI)"),
    "enj": ("0xf629cbd94d3791c9250152bd8dfbdf380e2a3b9c", "Enjin Coin (ENJ)"),
    "gno": ("0x6810e776880c02933d47db1b9fc05908e5386b96", "Gnosis (GNO)"),
    "grt": ("0xc944e90c64b2c07662a292be6244bdf05cda44a7", "The Graph (GRT)"),
    "lrc": ("0xbbbbca6a901c926f240b89eacb641d8aec7aeafd", "Loopring (LRC)"),
    "link": ("0x514910771af9ca656af840dff83e8264ecf986ca", "Chainlink Token (LINK)"),
    "mana": ("0x0f5d2fb29fb7d3cfee444a200298f468908cc942", "Decentraland (MANA)"),
    "mkr": ("0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2", "Maker (MKR)"),
    "nmr": ("0x1776e1f26f98b1a5df9cd347953a26dd3cb46671", "Numeraire (NMR)"),
    "ogn": ("0x8207c1ffc5b6804f6024322ccf34f29c3541ae26", "OriginToken (OGN)"),
    "oneinch": ("0x111111111117dc0aa78b770fa6a738034120c302", "1INCH Token (1INCH)"),
    "rlc": ("0x607f4c5bb672230e8672085532f7e901544a7375", "iExec RLC (RLC)"),
    "rpl": ("0xd33526068d116ce69f19a9ee46f0bd304f21a51f", "Rocket Pool Protocol (RPL)"),
    "rsr": ("0x8762db106b2c2a0bccb3a80d1ed41273552616e8", "Reserve Rights (RSR)"),
    "sand": ("0x3845badade8e6dff049820680d1f14bd3903a5d0", "The Sandbox (SAND)"),
    "sushi": ("0x6b3595068778dd592e39a122f4f5a5cf09c90fe2", "SushiToken (SUSHI)"),
    "yfi": ("0x0bc529c00c6401aef6d220be8c6ea1667f6ad93e", "yearn.finance (YFI)"),
    "comp": ("0xc00e94cb662c3520282e6f5717214004a7f26888", "Compound (COMP)"),
    "crv": ("0xd533a949740bb3306d119cc777fa900ba034cd52", "Curve DAO Token (CRV)"),
    "zrx": ("0xe41d2489571d322189246dafa5ebde1f4699f498", "0x Protocol Token (ZRX)"),
    "bat": ("0x0d8775f648430679a709e98d2b0cb6250d2887ef", "Basic Attention Token (BAT)"),
    "shib": ("0x95ad61b0a150d79219dcf64e1e6cc01f0b64c4ce", "Shiba Inu (SHIB)"),
    "usdt": ("0xdac17f958d2ee523a2206206994597c13d831ec7", "Tether USD (USDT)"),
}


def fetch_json(url: str, payload: dict | None = None) -> dict:
    body = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(url, data=body,
                                    headers={"Content-Type": "application/json", "User-Agent": "NCKH_BlockChain/0.1"})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_source_path(source_name: str) -> Path:
    normalized = source_name.replace("\\", "/")
    # Sourcify can return build-host absolute paths. Keep those paths relative
    # to the local snapshot root; never let a rooted source name escape it.
    nix_match = re.fullmatch(r"/nix/store/[A-Za-z0-9]+-dss/(.+)", normalized)
    if nix_match:
        normalized = nix_match.group(1)
    elif normalized.startswith("/contracts/"):
        # Sourcify may preserve a source root as /contracts/...; keep the
        # whitelisted subtree relative to the local snapshot directory.
        normalized = normalized.removeprefix("/")
    elif normalized.startswith("/"):
        # Other Unix build hosts (for example /Users/... or /home/...) are
        # preserved under a synthetic relative prefix.
        normalized = "_absolute_" + normalized
    elif re.match(r"^[A-Za-z]:/", normalized):
        # Convert a Windows drive root into a path component so it cannot be
        # interpreted as a drive-qualified destination on Windows.
        normalized = "_absolute_/" + normalized[0] + normalized[2:]
    path = Path(*normalized.split("/"))
    if (normalized.startswith("/") or ":" in normalized or ".." in normalized.split("/")
            or not re.fullmatch(r"[A-Za-z0-9_./@-]+", normalized)):
        raise ValueError(f"Unsafe Sourcify source path: {source_name}")
    return path

def prove_runtime_identity(metadata: dict, address: str) -> tuple[str, str, dict]:
    bytecode = metadata["runtimeBytecode"]
    onchain = bytes.fromhex(bytecode["onchainBytecode"].removeprefix("0x"))
    compiled = bytes.fromhex(bytecode["recompiledBytecode"].removeprefix("0x"))
    transformations = bytecode.get("transformations") or []
    if isinstance(transformations, dict):
        transformations = [transformations]
    if not transformations:
        if onchain != compiled:
            raise ValueError(f"Runtime bytes differ without Sourcify transformations for {address}")
        transformation = {"type": "none", "reason": "byte_for_byte_equal"}
    else:
        reasons = {item.get("reason") for item in transformations}
        if reasons == {"cborAuxdata"} and len(transformations) == 1:
            transformation = transformations[0]
            if transformation.get("type") != "replace":
                raise ValueError(f"Unexpected runtime transformation for {address}: {transformation}")
            offset = int(transformation["offset"])
            expected_aux = bytecode.get("transformationValues", {}).get("cborAuxdata", {}).get("1")
            if not isinstance(expected_aux, str):
                raise ValueError(f"Sourcify CBOR metadata bytes missing for {address}")
            expected_aux_bytes = bytes.fromhex(expected_aux.removeprefix("0x"))
            if onchain[:offset] != compiled[:offset] or onchain[offset:] != expected_aux_bytes:
                raise ValueError(f"Compiled runtime differs outside CBOR auxdata for {address}")
        elif reasons == {"immutable"}:
            references = bytecode.get("immutableReferences") or {}
            immutable_values = bytecode.get("transformationValues", {}).get("immutables", {})
            expected_refs = {
                (str(immutable_id), int(reference["start"]), int(reference["length"]))
                for immutable_id, items in references.items() for reference in items
            }
            observed_refs = set()
            normalized_onchain = bytearray(onchain)
            for item in transformations:
                if item.get("type") != "replace":
                    raise ValueError(f"Unexpected runtime transformation for {address}: {item}")
                immutable_id = str(item.get("id"))
                offset = int(item["offset"])
                reference_rows = [row for row in references.get(immutable_id, [])
                                  if int(row["start"]) == offset]
                if len(reference_rows) != 1:
                    raise ValueError(f"Sourcify immutable reference is ambiguous for {address}")
                length = int(reference_rows[0]["length"])
                key = (immutable_id, offset, length)
                observed_refs.add(key)
                expected_value = immutable_values.get(immutable_id)
                if not isinstance(expected_value, str):
                    raise ValueError(f"Sourcify immutable value missing for {address}")
                value_bytes = bytes.fromhex(expected_value.removeprefix("0x"))
                if len(value_bytes) != length or onchain[offset:offset + length] != value_bytes:
                    raise ValueError(f"On-chain immutable value differs from Sourcify evidence for {address}")
                normalized_onchain[offset:offset + length] = compiled[offset:offset + length]
            if observed_refs != expected_refs or bytes(normalized_onchain) != compiled:
                raise ValueError(f"Compiled runtime differs outside Sourcify immutable references for {address}")
            transformation = {"type": "verified_immutable_replacements",
                              "references": [dict(id=i, offset=o, length=n)
                                             for i, o, n in sorted(observed_refs)]}
        else:
            raise ValueError(f"Unsupported or mixed Sourcify runtime transformations for {address}: {transformations}")
    actual = fetch_json(RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_getCode", "params": [address, "latest"]})
    rpc_code = bytes.fromhex(actual["result"].removeprefix("0x"))
    if rpc_code != onchain:
        raise ValueError(f"Current public-RPC runtime differs from Sourcify snapshot for {address}")
    digest = "0x" + keccak(onchain).hex()
    return digest, actual["result"], transformation


def main() -> None:
    global RPC
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--token", action="append", choices=sorted(TOKENS),
                        help="configured token slug(s) to review; defaults to all configured tokens")
    parser.add_argument("--candidate", action="append", default=[], metavar="ADDRESS",
                        help="additional Ethereum token address; source/runtime only, transfer behavior still needs review")
    parser.add_argument("--rpc-url", default=RPC,
                        help="read-only Ethereum RPC used to check source/runtime identity")
    args = parser.parse_args()
    RPC = args.rpc_url
    if args.token is None and not args.candidate:
        selected = [(slug, *TOKENS[slug]) for slug in TOKENS]
    else:
        selected = [(slug, *TOKENS[slug]) for slug in (args.token or [])]
        for address in args.candidate:
            address = address.lower()
            if not re.fullmatch(r"0x[0-9a-f]{40}", address):
                parser.error(f"Invalid Ethereum address: {address}")
            selected.append((f"candidate-{address[2:10]}", address,
                             f"External candidate {address}"))
        if len({address.lower() for _, address, _ in selected}) != len(selected):
            parser.error("The same token was selected more than once")
    created = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    all_entries = []
    for slug, address, name in selected:
        address = address.lower()
        url = f"https://sourcify.dev/server/v2/contract/1/{address}?fields=all"
        response = fetch_json(url)
        if response.get("address", "").lower() != address or response.get("runtimeMatch") not in {"exact_match", "match"}:
            raise ValueError(f"Sourcify runtime lookup did not verify {address}")
        code_hash, runtime_code, transformation = prove_runtime_identity(response, address)
        target_dir = ROOT / "data" / "research" / "token-sources" / f"sourcify-{slug}-{created}"
        target_dir.mkdir(parents=True, exist_ok=False)
        source_records = []
        source_root = target_dir / "sources"
        source_root.mkdir()
        for source_name, source in sorted(response["sources"].items()):
            content = source.get("content")
            if not isinstance(content, str):
                raise ValueError(f"Sourcify source content missing: {address} {source_name}")
            destination = source_root / safe_source_path(source_name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content, encoding="utf-8", newline="")
            source_records.append({"original_name": source_name, "path": destination.relative_to(ROOT).as_posix(),
                                  "bytes": destination.stat().st_size, "sha256": sha256(destination)})
        metadata_path = target_dir / "metadata.json"
        metadata_path.write_text(json.dumps(response["metadata"], indent=2, sort_keys=True) + "\n", encoding="utf-8")
        runtime_path = target_dir / "runtime-bytecode.json"
        runtime_path.write_text(json.dumps({"address": address, "runtime_code": runtime_code,
                                            "runtime_code_sha256": hashlib.sha256(bytes.fromhex(runtime_code[2:])).hexdigest(),
                                            "runtime_code_keccak256": code_hash}, indent=2, sort_keys=True) + "\n",
                                encoding="utf-8")
        entry = {
            "address": address, "name": name, "sourcify_match": response.get("match"),
            "sourcify_runtime_match": response.get("runtimeMatch"),
            "sourcify_verified_at": response.get("verifiedAt"), "compiler": response["compilation"].get("compilerVersion"),
            "contract": response["compilation"].get("fullyQualifiedName"),
            "runtime_transformation": transformation,
            "runtime_code_hash": code_hash, "sourcify_api": url,
            "source_files": source_records,
            "metadata_path": metadata_path.relative_to(ROOT).as_posix(), "metadata_sha256": sha256(metadata_path),
            "runtime_snapshot_path": runtime_path.relative_to(ROOT).as_posix(), "runtime_snapshot_sha256": sha256(runtime_path),
        }
        manifest_path = target_dir / "manifest.json"
        manifest_path.write_text(json.dumps(entry, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        all_entries.append({**entry, "manifest_path": manifest_path.relative_to(ROOT).as_posix(),
                            "manifest_sha256": sha256(manifest_path)})
    summary = ROOT / "data" / "manifests" / f"token-source-runtime-review-{created}.json"
    summary.write_text(json.dumps({"created_at_utc": datetime.now(timezone.utc).isoformat(),
                                   "chain_id": 1, "source": "Sourcify API v2 full contract response",
                                   "runtime_rpc": RPC, "tokens": all_entries,
                                   "review_limitation": "Source semantics were manually reviewed; each research candidate still needs parent-state code proof and protocol scope review."},
                                  indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary.relative_to(ROOT).as_posix(),
                      "tokens": [{"address": row["address"], "code_hash": row["runtime_code_hash"],
                                  "match": row["sourcify_match"], "runtime_match": row["sourcify_runtime_match"],
                                  "sources": [item["path"] for item in row["source_files"]]}
                                 for row in all_entries]}, indent=2))


if __name__ == "__main__":
    main()
