from ..schemas import SyntheticCase
from ..verification.intervention import removal_set
from .backend import ReplayBackend
from .pool import Execution


def replay_counterfactual(case: SyntheticCase, backend: ReplayBackend) -> Execution:
    return backend.replay(case, removal_set(case))
