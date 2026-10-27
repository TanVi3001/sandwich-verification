from ..schemas import SyntheticCase
from .backend import ReplayBackend
from .pool import Execution


def replay_actual(case: SyntheticCase, backend: ReplayBackend) -> Execution:
    return backend.replay(case)
