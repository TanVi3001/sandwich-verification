#!/usr/bin/env python3
"""Register and prepare one post-hoc A Flashbot StarLink feasibility case.

This candidate is deliberately labeled feasibility-only: selection is based on
an external published candidate dataset and a source-reviewed token expansion,
not the pre-registered random holdout frame.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = "0x8e6cd950ad6ba651f6dd608dc70e5886b1aa6b24"
TOKEN_HASH = "0x576a27e817960897670108ca686de7a699ac2138544f4e8f6cce8819d9719230"
TOKEN_DIR = "data/research/token-sources/sourcify-candidate-8e6cd950-20261101T120315Z"
TOKEN_MANIFEST = f"{TOKEN_DIR}/manifest.json"
SOURCE_REVIEW = "data/manifests/token-source-runtime-review-20261101T120315Z.json"
CASE_ID = "AF_IMC22_STARLINK_12739371_896f7fc6"
VICTIM = "0x896f7fc6b16fe82e514549e524fbdfc6cebea8e35d40adf85bf1b97ea9a8dd53"
FRONT = "0x1e3d68d47b288c6dcadb80e82d518a88526b749cdfcac93038fd63b6ebb9a851"
BACK = "0x3f32e2c9a6ec050c4adaa0c7a9b7e674c513e2279f318b128a5b4ca26c10ded0"
BLOCK_HASH = "0xc4fc6ea525676b817c86683bd123d27b98e0d5c54b20a6c17eaa6aeb88819d0c"
PARENT_HASH = "0x5eaba717e5118b676118bcbffad16a30a3f0607a2ab5fb4f095f181ed740b006"
POOL = "0xa5e9c917b4b821e4e0a5bbefce078ab6540d6b5e"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
RECIPIENT = "0x9b0726e95e72eb6f305b472828b88d2d2bdd41c7"


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def write_json(path: str, value) -> None:
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    source_review = read_json(SOURCE_REVIEW)
    source_token = source_review["tokens"][0]
    source_manifest = read_json(TOKEN_MANIFEST)
    if source_token["runtime_code_hash"].lower() != TOKEN_HASH:
        raise SystemExit("source/runtime review hash changed")
    if source_manifest["runtime_code_hash"].lower() != TOKEN_HASH:
        raise SystemExit("archived source manifest hash changed")

    registry_path = ROOT / "data/manifests/token-scope-registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    existing = next((row for row in registry["tokens"] if row["address"].lower() == TOKEN), None)
    token_entry = {
        "address": TOKEN,
        "name": "StarLink",
        "source_verified": True,
        "sourcify_match": "exact_match",
        "sourcify_runtime_match": "exact_match",
        "expected_runtime_code_hash": TOKEN_HASH,
        "source_url": source_token["sourcify_api"],
        "source_evidence": (
            "Sourcify exact_match and runtimeMatch; recompiled runtime differs only at the verified "
            "immutable-reference position. Source reviewed for exact-amount ERC20 transfer behavior. "
            "Historical candidates still require a parent-state code proof."
        ),
        "review_manifest": TOKEN_MANIFEST,
        "review_manifest_sha256": source_token["manifest_sha256"],
        "source_snapshot_sha256": source_token["manifest_sha256"],
        "runtime_transformation": source_token["runtime_transformation"],
        "source_files": source_manifest["source_files"],
        "transfer_review": (
            "StarLink inherits OpenZeppelin ERC20. transfer and transferFrom call _transfer, which "
            "subtracts and adds the same amount and emits Transfer; _beforeTokenTransfer is empty. "
            "No fee, pause, blacklist, or conditional transfer hook was found in the reviewed source."
        ),
    }
    if existing and existing != token_entry:
        raise SystemExit("StarLink already has a different registry entry; refusing overwrite")
    if not existing:
        registry["tokens"].append(token_entry)
    if registry.get("registry_version") in {None, "2026-11-01.1", "2026-11-01.2"}:
        registry["registry_version"] = "2026-11-01.2"
        registry["reviewed_at_utc"] = "2026-11-01T12:30:00Z"
    elif registry.get("registry_version") < "2026-11-01.2":
        raise SystemExit("unexpected older token registry version")
    snapshot = json.loads(json.dumps(registry))
    snapshot["tokens"] = [item for item in snapshot["tokens"] if item["address"].lower() != "0x0b38210ea11411557c13457d4da7dc6ea731b88a"]
    snapshot["registry_version"] = "2026-11-01.2"
    snapshot["reviewed_at_utc"] = "2026-11-01T12:30:00Z"
    snapshot_path = ROOT / "data/manifests/token-scope-registry-2026-11-01.2.json"
    if not snapshot_path.exists():
        write_json("data/manifests/token-scope-registry-2026-11-01.2.json", snapshot)
    write_json("data/manifests/token-scope-registry.json", registry)

    case = {
            "case_id": CASE_ID,
            "kind": "ETHEREUM_SEED",
            "chain_id": 1,
            "candidate_source": "A Flashbot in the Pan (IMC 2022), published sandwich_results.json",
            "source_commit": "c94ac4b70c5e2cc0683dee31062cb0468810898a",
            "sampling_group": "pre_london_exploratory",
            "intervention_spec_version": "remove-suspects-v1",
            "victim_tx": VICTIM,
            "suspected_attacker_txs": [FRONT, BACK],
            "block_hash": BLOCK_HASH,
            "block_number": 12739371,
            "parent_hash": PARENT_HASH,
            "hardfork": "berlin",
            "scope_verified": False,
            "note": (
                "Post-hoc external feasibility candidate. Published detector roles are hypotheses, "
                "not ground truth; excluded from random holdout and all confirmatory quotas."
            ),
        }
    metadata = {
            "pair": POOL,
            "path": [WETH, TOKEN],
            "recipient": RECIPIENT,
            "victim_method": "swapExactETHForTokens",
            "primary_stratum": "adjacent",
            "source_role_indices": [0, 1, 2],
            "source_role_hashes": [FRONT, VICTIM, BACK],
            "source_role_signers": ["0x83b4f74296738d8c2e15bd7c1f4a19df122354f5",
                                    RECIPIENT, "0x83b4f74296738d8c2e15bd7c1f4a19df122354f5"],
            "source_dataset": "A Flashbot in the Pan (IMC 2022)",
            "source_artifact_member": "sandwich_results.json",
            "source_line_number": 648092,
            "source_line_sha256": "8eb72a7b4c039b23a41e5bf359023db5c3415a98d762fbee0f140424aff778ce",
            "selection_policy": "deterministic minimum SHA256 of aflashbot-starlink-feasibility-v1:<victim_tx>",
            "selection_key_sha256": "04cbdea0513f57ffa23209b8adc40fb60538a9552c439fc8b1c8e8dedcc3a833",
            "selection_class": "post_hoc_external_feasibility_only",
            "confirmatory_holdout_eligible": False,
    }
    pool_path = "data/manifests/aflashbot-starlink-feasibility-20261101.jsonl"
    scope_input_path = "data/manifests/aflashbot-starlink-scope-input-20261101.jsonl"
    (ROOT / pool_path).write_text(json.dumps(case, sort_keys=True) + "\n", encoding="utf-8")
    scope_input = {"case": case, "metadata": metadata}
    (ROOT / scope_input_path).write_text(json.dumps(scope_input, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"registry_version": registry["registry_version"], "token": TOKEN,
                      "candidate_case_id": CASE_ID, "candidate_path": pool_path,
                      "scope_input_path": scope_input_path}, indent=2))


if __name__ == "__main__":
    main()
