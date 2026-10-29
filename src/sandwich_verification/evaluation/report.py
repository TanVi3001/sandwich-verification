import hashlib
import json
import platform
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path: Path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def new_directory(root: Path, label: str):
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "_" + label + "_" + uuid.uuid4().hex[:8]
    path = root / name
    path.mkdir(parents=True, exist_ok=False)
    return path


def git_state(root: Path):
    def git(*args):
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
        return result.stdout.strip() if result.returncode == 0 else None
    try:
        return {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))}
    except OSError:
        return {"commit": None, "dirty": None}


def save_run(root: Path, case_path: Path, report: dict, elapsed_seconds: float, effective_config: dict | None = None):
    output = new_directory(root / "artifacts" / "runs", report["case_id"])
    # Keep a byte-exact input snapshot alongside the derived report.
    with (output / "case.json").open("xb") as stream:
        stream.write(case_path.read_bytes())
    write_json(output / "report.json", report)
    sources = {str(p.relative_to(root)).replace("\\", "/"): digest(p)
               for p in sorted((root / "src").rglob("*.py"))}
    config = {"intervention": report["intervention_spec_version"], "backend": report["kind"],
              "case_sha256": digest(output / "case.json"), "source_sha256": sources,
              "effective_config": effective_config}
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    write_json(output / "manifest.json", dict(created_at_utc=timestamp(),
        case_sha256=config["case_sha256"], report_sha256=digest(output / "report.json"),
        config_hash=config_hash, config=config, git=git_state(root),
        python=platform.python_version(), elapsed_seconds=elapsed_seconds,
        elapsed_scope="case validation and pool-model verification only; excludes artifact serialization"))
    return output


def read_run(directory: Path):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    report = json.loads((directory / "report.json").read_text(encoding="utf-8"))
    if digest(directory / "report.json") != manifest["report_sha256"]:
        raise ValueError("Run report checksum mismatch")
    if digest(directory / "case.json") != manifest["case_sha256"]:
        raise ValueError("Run input checksum mismatch")
    return report, manifest
