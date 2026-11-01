"""Remove sampled blocks already present in prior ArbiNet full-block screens."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screen", type=Path, help="Current full-block screen manifest")
    parser.add_argument("--exclude-block-screen", type=Path, action="append", default=[],
                        help="Prior full-block screen; all of its block numbers are excluded")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    current = read(args.screen)
    prior = []
    excluded_blocks = set()
    for path in args.exclude_block_screen:
        manifest = read(path)
        numbers = {int(row["block_number"]) for row in manifest.get("blocks", [])}
        excluded_blocks.update(numbers)
        prior.append({"path": str(path).replace("\\", "/"), "sha256": digest(path),
                      "block_count": len(numbers)})

    all_blocks = current.get("blocks", [])
    retained = [row for row in all_blocks if int(row["block_number"]) not in excluded_blocks]
    retained_numbers = {int(row["block_number"]) for row in retained}
    leads = [lead for lead in current.get("position_only_router02_leads", [])
             if int(lead["block_number"]) in retained_numbers]
    output = {
        **current,
        "parent_screen_manifest": str(args.screen).replace("\\", "/"),
        "parent_screen_manifest_sha256": digest(args.screen),
        "excluded_prior_block_screens": prior,
        "excluded_prior_block_count": len(excluded_blocks),
        "excluded_current_block_count": len(all_blocks) - len(retained),
        "sampled_block_count": len(retained),
        "blocks": retained,
        "matched_positive_transactions_in_sampled_blocks": sum(
            len(row.get("source_positive_transactions", [])) for row in retained),
        "position_only_router02_leads": leads,
        "block_overlap_filter_run": True,
        "scope_gate_run": False,
        "original_replay_run": False,
        "counterfactual_run": False,
        "confirmatory_eligible": False,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"prior_block_union": len(excluded_blocks),
                      "current_blocks_before": len(all_blocks),
                      "overlapping_blocks_removed": len(all_blocks) - len(retained),
                      "retained_blocks": len(retained), "retained_position_leads": len(leads),
                      "manifest": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
