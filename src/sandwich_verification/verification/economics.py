"""Conditional token effects only; full net-profit criteria remain future work."""
from ..replay.pool import Execution
from ..schemas import SyntheticCase


def victim_effect(case: SyntheticCase, actual: Execution, counterfactual: Execution):
    if not actual.valid or not counterfactual.valid:
        raise ValueError("Invalid execution cannot support an output effect")
    a = next(step for step in actual.steps if step["tx_id"] == case.victim_tx)
    c = next(step for step in counterfactual.steps if step["tx_id"] == case.victim_tx)
    victim = next(tx for tx in case.transactions if tx.tx_id == case.victim_tx)
    comparable = a["status"] == c["status"] == "SUCCESS"
    return dict(conditional_on_intervention=True, unit="raw token units", token=victim.token_out,
        actual_status=a["status"], counterfactual_status=c["status"],
        actual_output_raw=a["output_raw"], counterfactual_output_raw=c["output_raw"],
        delta_output_raw=c["output_raw"] - a["output_raw"] if comparable else None,
        actual_victim_balances=actual.state.accounts[victim.sender].balances,
        counterfactual_victim_balances=counterfactual.state.accounts[victim.sender].balances)
