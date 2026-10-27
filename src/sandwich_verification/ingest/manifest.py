"""Checksums and immutable writes used by historical source snapshots."""
import json
from pathlib import Path

from ..evaluation.report import digest, new_directory, timestamp, write_json

__all__ = ["check_bundle", "digest", "new_directory", "timestamp", "write_json"]


def check_bundle(directory: Path):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    failures = []
    base = directory.resolve()
    entries = manifest.get("files", {})
    if not entries:
        return {"valid": False, "failures": ["manifest has no file checksums"]}
    for relative, expected in entries.items():
        path = (base / relative).resolve()
        if not path.is_relative_to(base) or not path.is_file() or digest(path) != expected:
            failures.append(relative)
    return {"valid": not failures, "failures": failures, "checked_files": len(entries)}
