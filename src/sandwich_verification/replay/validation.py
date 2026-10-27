"""Gate all counterfactual calculations on complete original observations."""
from ..schemas import SyntheticCase
from .pool import Execution


def compare_original(case: SyntheticCase, replay: Execution) -> dict:
    required = {t.tx_id for t in case.transactions}
    missing = sorted(required - case.observed.keys())
    differences = []
    steps = {s["tx_id"]: s for s in replay.steps}
    for tx_id, expected in case.observed.items():
        actual = steps.get(tx_id)
        if actual is None:
            differences.append({"tx_id": tx_id, "field": "execution", "expected": "present", "actual": None})
            continue
        for key, value in expected.model_dump().items():
            if actual[key] != value:
                differences.append({"tx_id": tx_id, "field": key, "expected": value, "actual": actual[key]})
    return dict(matched=replay.valid and not missing and not differences,
                missing_observations=missing, differences=differences,
                checked_fields=["status", "output_raw", "pools_after"],
                unchecked_fields=["EVM gas", "EVM logs", "historical account balances", "state root"],
                observation_source=case.observation_source)
