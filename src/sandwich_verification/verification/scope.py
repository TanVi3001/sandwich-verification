from dataclasses import dataclass

from ..schemas import SeedCase, SyntheticCase


@dataclass(frozen=True)
class ScopeCheck:
    supported: bool
    reason_codes: tuple[str, ...] = ()
    detail: str = ""


def check_scope(case: SyntheticCase | SeedCase) -> ScopeCheck:
    if isinstance(case, SeedCase):
        return ScopeCheck(False, ("MISSING_STATE", "INSUFFICIENT_EVIDENCE"),
            "Historical seed only. Archive state, scope checks and an EVM replay backend are required.")
    if any(behavior != "standard" for behavior in case.token_behaviors.values()):
        return ScopeCheck(False, ("OUT_OF_SCOPE",), "Unsupported or unknown token behavior")
    return ScopeCheck(True)
