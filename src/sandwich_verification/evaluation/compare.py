from pathlib import Path

from .report import read_run


def compare_runs(reference: Path, candidate: Path):
    left, left_manifest = read_run(reference)
    right, right_manifest = read_run(candidate)
    if left_manifest["case_sha256"] != right_manifest["case_sha256"]:
        raise ValueError("Cannot compare different case inputs")
    for field in ("case_id", "kind", "intervention_spec_version"):
        if left[field] != right[field]:
            raise ValueError("Comparison requires the same case, backend kind and intervention")
    fields = ("verdict", "reason_codes", "effect", "actual_replay", "counterfactual_execution")
    differences = {field: {"reference": left[field], "candidate": right[field]}
                   for field in fields if left[field] != right[field]}
    return dict(case_id=left["case_id"], same_input=True, identical=not differences,
                differences=differences, note="Agreement between runs does not establish ground truth.")
