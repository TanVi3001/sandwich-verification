"""A bounded integer pool/account model. Not an Ethereum execution client."""
from dataclasses import dataclass, field

from ..schemas import State, SyntheticCase, Transaction


class ModelError(Exception):
    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code


def amount_out(amount: int, reserve_in: int, reserve_out: int) -> int:
    if any(type(n) is not int or n <= 0 for n in (amount, reserve_in, reserve_out)):
        raise ValueError("amount and reserves must be positive integers")
    return amount * 997 * reserve_out // (reserve_in * 1000 + amount * 997)


@dataclass
class Execution:
    state: State
    steps: list[dict] = field(default_factory=list)
    valid: bool = True
    reason_code: str | None = None
    detail: str | None = None

    def as_dict(self):
        return dict(valid=self.valid, reason_code=self.reason_code, detail=self.detail,
                    steps=self.steps, final_state=self.state.model_dump())


def apply(state: State, tx: Transaction) -> tuple[State, dict]:
    if tx.sender not in state.accounts:
        raise ModelError("MISSING_STATE", f"sender {tx.sender} is absent")
    sender = state.accounts[tx.sender]
    if tx.nonce != sender.nonce:
        raise ModelError("PROTOCOL_INVALID", f"nonce mismatch at {tx.tx_id}")
    if "NATIVE" not in sender.balances or tx.token_in not in sender.balances:
        raise ModelError("MISSING_STATE", f"incomplete balances at {tx.tx_id}")
    if sender.balances["NATIVE"] < tx.fee_raw:
        raise ModelError("PROTOCOL_INVALID", f"insufficient fee balance at {tx.tx_id}")
    if tx.operation == "swap":
        if tx.pool_id not in state.pools:
            raise ModelError("MISSING_STATE", f"pool {tx.pool_id} is absent")
        pool = state.pools[tx.pool_id]
        if {tx.token_in, tx.token_out} != {pool.token0, pool.token1}:
            raise ModelError("OUT_OF_SCOPE", "swap is not the declared single pool pair")
        if tx.token_out not in sender.balances:
            raise ModelError("MISSING_STATE", "output balance must be explicit, even if zero")
    elif tx.recipient not in state.accounts or tx.token_in not in state.accounts[tx.recipient].balances:
        raise ModelError("MISSING_STATE", "recipient balance is absent")

    # Fee and nonce survive a model execution revert. Input/pool mutations do not.
    charged = state.model_copy(deep=True)
    charged.accounts[tx.sender].nonce += 1
    charged.accounts[tx.sender].balances["NATIVE"] -= tx.fee_raw
    updated = charged.model_copy(deep=True)
    account = updated.accounts[tx.sender]
    status, output, detail = "SUCCESS", None, None
    if account.balances[tx.token_in] < tx.amount_in_raw:
        status, detail = "REVERT", "insufficient token balance"
    elif tx.operation == "transfer":
        account.balances[tx.token_in] -= tx.amount_in_raw
        updated.accounts[tx.recipient].balances[tx.token_in] += tx.amount_in_raw
        output = tx.amount_in_raw
    else:
        pool = updated.pools[tx.pool_id]
        forward = tx.token_in == pool.token0
        rin, rout = (pool.reserve0, pool.reserve1) if forward else (pool.reserve1, pool.reserve0)
        quote = amount_out(tx.amount_in_raw, rin, rout)
        if quote == 0 or quote < tx.min_output_raw:
            status, detail = "REVERT", "minimum output not reached"
        else:
            output = quote
            account.balances[tx.token_in] -= tx.amount_in_raw
            account.balances[tx.token_out] += output
            new_in, new_out = rin + tx.amount_in_raw, rout - output
            pool.reserve0, pool.reserve1 = (new_in, new_out) if forward else (new_out, new_in)
    final = charged if status == "REVERT" else updated
    return final, dict(tx_id=tx.tx_id, index=tx.index, status=status, output_raw=output,
                       fee_raw=tx.fee_raw, detail=detail,
                       pools_after={k: p.model_dump() for k, p in final.pools.items()})


def execute(case: SyntheticCase, removed: frozenset[str] = frozenset()) -> Execution:
    if not removed <= {t.tx_id for t in case.transactions} or case.victim_tx in removed:
        raise ValueError("invalid intervention target")
    result = Execution(case.initial_state.model_copy(deep=True))
    for tx in case.transactions:
        if tx.tx_id in removed:
            continue
        try:
            result.state, step = apply(result.state, tx)
            result.steps.append(step)
        except ModelError as error:
            result.valid, result.reason_code, result.detail = False, error.code, str(error)
            break
    return result
