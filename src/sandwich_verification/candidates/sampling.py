"""Deterministic stratified selection; no prevalence or train/test claim."""
import hashlib
from collections import defaultdict

from ..schemas import SeedCase, SyntheticCase


def event_key(case: SeedCase | SyntheticCase):
    if isinstance(case, SeedCase):
        return (case.kind, case.chain_id, case.victim_tx.lower())
    return (case.kind, case.case_id)


def sample_candidates(cases, limit: int, seed: int = 42):
    if type(limit) is not int or limit < 1 or type(seed) is not int or seed < 0:
        raise ValueError("limit must be positive and seed nonnegative integers")
    groups, ids, events = defaultdict(list), set(), set()
    for case in cases:
        key = event_key(case)
        if case.case_id in ids or key in events:
            raise ValueError("Duplicate case or victim event; reconcile sources before sampling")
        ids.add(case.case_id)
        events.add(key)
        groups[case.sampling_group].append(case)
    for group in groups.values():
        group.sort(key=lambda case: hashlib.sha256(f"{seed}:{case.case_id}".encode()).digest())
    selected = []
    positions = {name: 0 for name in groups}
    while len(selected) < min(limit, len(ids)):
        for name in sorted(groups):
            position = positions[name]
            if position < len(groups[name]):
                selected.append(groups[name][position])
                positions[name] += 1
                if len(selected) == limit:
                    break
    return selected
