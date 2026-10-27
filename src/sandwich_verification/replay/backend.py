"""Execution boundary. Only the synthetic pool backend is implemented."""
from typing import Protocol

from ..schemas import SyntheticCase
from .pool import Execution, execute


class ReplayBackend(Protocol):
    name: str

    def replay(self, case: SyntheticCase, removed: frozenset[str] = frozenset()) -> Execution: ...


class PoolModelBackend:
    name = "pool-model"

    def replay(self, case: SyntheticCase, removed: frozenset[str] = frozenset()) -> Execution:
        if not isinstance(case, SyntheticCase):
            raise ValueError("The pool backend cannot execute historical Ethereum transactions")
        return execute(case, removed)


def backend_capabilities():
    return {"pool-model": True, "historical-evm": False}
