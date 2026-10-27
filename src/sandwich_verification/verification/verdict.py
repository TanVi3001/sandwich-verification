from ..schemas import SeedCase, SyntheticCase
from ..replay.validation import compare_original
from ..replay.actual import replay_actual
from ..replay.backend import PoolModelBackend, ReplayBackend
from ..replay.counterfactual import replay_counterfactual
from .economics import victim_effect
from .scope import check_scope


def verify(case: SyntheticCase | SeedCase, backend: ReplayBackend | None = None) -> dict:
    result = dict(case_id=case.case_id, kind=case.kind,
                  intervention_spec_version=case.intervention_spec_version,
                  verdict="INCONCLUSIVE", reason_codes=[], effect=None,
                  actual_replay=None, original_comparison=None, counterfactual_execution=None,
                  evidence_level="NONE", intent_inferred=False)
    scope = check_scope(case)
    if not scope.supported:
        result.update(reason_codes=list(scope.reason_codes), detail=scope.detail)
        return result
    backend = backend or PoolModelBackend()
    actual = replay_actual(case, backend)
    result["actual_replay"] = actual.as_dict()
    if not actual.valid:
        result["reason_codes"] = [actual.reason_code]
        return result
    comparison = compare_original(case, actual)
    result["original_comparison"] = comparison
    if not comparison["matched"]:
        result["reason_codes"] = ["INSUFFICIENT_EVIDENCE" if comparison["missing_observations"]
                                  else "ORIGINAL_REPLAY_MISMATCH"]
        return result
    counterfactual = replay_counterfactual(case, backend)
    result["counterfactual_execution"] = counterfactual.as_dict()
    if not counterfactual.valid:
        result["reason_codes"] = [counterfactual.reason_code]
        return result
    result["effect"] = victim_effect(case, actual, counterfactual)
    # Task 00 measures an effect only. Full economic/linkage criteria have not
    # been preregistered or implemented, so it cannot certify a sandwich.
    result.update(evidence_level="SYNTHETIC_CONDITIONAL_EFFECT",
                  reason_codes=["INSUFFICIENT_EVIDENCE"],
                  detail="Pool-model effect only; no EVM validation, net-profit pricing or attack-intent conclusion.")
    return result
