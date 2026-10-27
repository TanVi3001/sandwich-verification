import json
from pathlib import Path

from ..schemas import SeedCase, SyntheticCase


def import_candidates(path: Path) -> list[SeedCase | SyntheticCase]:
    """Accept one manifest, a JSON array or one complete manifest per JSONL line."""
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".jsonl":
        records = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        payload = json.loads(text)
        records = payload if isinstance(payload, list) else [payload]
    models = {"ETHEREUM_SEED": SeedCase, "SYNTHETIC_POOL_MODEL": SyntheticCase}
    result = []
    for record in records:
        if not isinstance(record, dict) or record.get("kind") not in models:
            raise ValueError("Candidate must be a complete supported manifest")
        result.append(models[record["kind"]].model_validate(record))
    return result
