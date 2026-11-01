#!/usr/bin/env python3
"""Register one prefiltered API3 candidate for exploratory scope review."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = "0x0b38210ea11411557c13457d4da7dc6ea731b88a"
SCREEN = ROOT / "data/manifests/aflashbot-unregistered-token-residual-screen-20261101.json"
SOURCE_REVIEW = ROOT / "data/manifests/token-source-runtime-review-20261101T123045Z.json"
SOURCE_MANIFEST = ROOT / "data/research/token-sources/sourcify-candidate-0b38210e-20261101T123045Z/manifest.json"
ARCHIVE = ROOT / "data/raw/a-flashbot-in-the-pan-imc22/sandwich_results.zip"
CASE_ID = "AF_IMC22_API3_11548270_1d2a5d32"
BLOCK_HASH = "0xa08c729345f3a872fb5900d3396314b7f539952472e7bd717b37199818d6f437"
PARENT_HASH = "0xad59d41816b288413aa113d7c4586cc68ab7ea7f1395ce61a7559800d7ed6670"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"


def write(path: str, value) -> None:
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    screen = json.loads(SCREEN.read_text(encoding="utf-8"))
    candidate = next((row for row in screen["deterministic_candidate_examples_for_source_review"]
                      if row["token"].lower() == TOKEN), None)
    if not candidate:
        raise SystemExit("API3 candidate absent from leakage-filtered discovery frame")
    review = json.loads(SOURCE_REVIEW.read_text(encoding="utf-8"))["tokens"][0]
    source = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    if (review["address"].lower() != TOKEN or review["sourcify_match"] != "match"
            or review["sourcify_runtime_match"] != "match"):
        raise SystemExit("API3 source/runtime match is not verified")

    with zipfile.ZipFile(ARCHIVE) as archive, archive.open("sandwich_results.json") as stream:
        raw_line = next(line for index, line in enumerate(stream, 1) if index == candidate["source_line_number"])
    source_line_sha256 = hashlib.sha256(raw_line).hexdigest()

    registry_path = ROOT / "data/manifests/token-scope-registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entry = {
        "address": TOKEN,
        "name": "API3",
        "source_verified": True,
        "sourcify_match": "match",
        "sourcify_runtime_match": "match",
        "expected_runtime_code_hash": review["runtime_code_hash"],
        "source_url": review["sourcify_api"],
        "source_evidence": "Sourcify v2 source and runtime matches; standard OpenZeppelin ERC20 transfer path manually reviewed.",
        "review_manifest": str(SOURCE_MANIFEST.relative_to(ROOT)).replace("\\", "/"),
        "review_manifest_sha256": review["manifest_sha256"],
        "source_snapshot_sha256": review["manifest_sha256"],
        "runtime_transformation": source["runtime_transformation"],
        "source_files": source["source_files"],
        "transfer_review": (
            "Api3Token inherits OpenZeppelin ERC20 without overriding transfer, transferFrom, _transfer, "
            "or _beforeTokenTransfer. The inherited transfer path subtracts and adds the exact amount and "
            "emits Transfer. DAO-gated minting and caller-authorized burning are separate methods; no fee, "
            "pause, blacklist, or conditional ordinary-transfer hook was found."
        ),
    }
    existing = next((item for item in registry["tokens"] if item["address"].lower() == TOKEN), None)
    if existing and existing != entry:
        raise SystemExit("API3 registry entry differs; refusing overwrite")
    if not existing:
        registry["tokens"].append(entry)
    registry["registry_version"] = "2026-11-01.3"
    registry["reviewed_at_utc"] = "2026-11-01T12:35:00Z"
    snapshot_path = ROOT / "data/manifests/token-scope-registry-2026-11-01.3.json"
    if not snapshot_path.exists():
        write("data/manifests/token-scope-registry-2026-11-01.3.json", registry)
    write("data/manifests/token-scope-registry.json", registry)

    case = {
        "case_id": CASE_ID,
        "kind": "ETHEREUM_SEED",
        "chain_id": 1,
        "candidate_source": "A Flashbot in the Pan (IMC 2022), published sandwich_results.json",
        "source_commit": "c94ac4b70c5e2cc0683dee31062cb0468810898a",
        "sampling_group": "pre_london_exploratory",
        "intervention_spec_version": "remove-suspects-v1",
        "victim_tx": candidate["victim_tx"],
        "suspected_attacker_txs": [candidate["source_role_hashes"][0], candidate["source_role_hashes"][2]],
        "block_hash": BLOCK_HASH,
        "block_number": candidate["block_number"],
        "parent_hash": PARENT_HASH,
        "hardfork": "berlin",
        "scope_verified": False,
        "note": "Post-hoc external feasibility only. Detector roles are hypotheses; no ground-truth label or ownership claim.",
    }
    metadata = {
        "pair": candidate["pool"],
        "path": [WETH, TOKEN],
        "recipient": candidate["source_role_signers"][1],
        "victim_method": "swapExactETHForTokens",
        "primary_stratum": "background_same_pool_swap",
        "source_role_indices": [0, 49, 56],
        "source_role_hashes": candidate["source_role_hashes"],
        "source_role_signers": candidate["source_role_signers"],
        "source_dataset": "A Flashbot in the Pan (IMC 2022)",
        "source_artifact_member": "sandwich_results.json",
        "source_line_number": candidate["source_line_number"],
        "source_line_sha256": source_line_sha256,
        "selection_policy": "minimum SHA256 of aflashbot-unregistered-token-screen-v1:<victim_tx> within filtered API3 nominations",
        "selection_key_sha256": candidate["selection_key_sha256"],
        "selection_class": "post_hoc_external_feasibility_only",
        "confirmatory_holdout_eligible": False,
        "screen_manifest": str(SCREEN.relative_to(ROOT)).replace("\\", "/"),
    }
    pool_path = "data/manifests/aflashbot-api3-feasibility-20261101.jsonl"
    scope_input_path = "data/manifests/aflashbot-api3-scope-input-20261101.jsonl"
    (ROOT / pool_path).write_text(json.dumps(case, sort_keys=True) + "\n", encoding="utf-8")
    (ROOT / scope_input_path).write_text(json.dumps({"case": case, "metadata": metadata}, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"registry_version": registry["registry_version"], "case_id": CASE_ID,
                      "pool_path": pool_path, "scope_input_path": scope_input_path,
                      "source_line_sha256": source_line_sha256}, indent=2))


if __name__ == "__main__":
    main()
