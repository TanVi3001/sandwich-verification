from ..schemas import SyntheticCase


def removal_set(case: SyntheticCase) -> frozenset[str]:
    if case.intervention_spec_version != "remove-suspects-v1":
        raise ValueError("Unsupported intervention")
    removed = frozenset(case.suspected_attacker_txs)
    if case.victim_tx in removed or not removed <= {tx.tx_id for tx in case.transactions}:
        raise ValueError("Invalid removal targets")
    return removed


def retained_transactions(case: SyntheticCase):
    removed = removal_set(case)
    return [tx for tx in case.transactions if tx.tx_id not in removed]
