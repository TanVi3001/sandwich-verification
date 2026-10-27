"""Maintainer tool: construct synthetic observations with a rational oracle.

This script intentionally does not import the implementation under evaluation.
It is NOT historical evidence. Versioned observations must not be regenerated
as a way to accept a failing replay comparison.
"""
import copy
import json
from fractions import Fraction
from pathlib import Path

U = 10**6
ROOT = Path(__file__).resolve().parents[1]


def oracle(case):
    state = copy.deepcopy(case["initial_state"])
    observed = {}
    for tx in case["transactions"]:
        a = state["accounts"][tx["sender"]]
        assert a["nonce"] == tx["nonce"]
        a["nonce"] += 1
        a["balances"]["NATIVE"] -= tx.get("fee_raw", 0)
        amount, token = tx["amount_in_raw"], tx["token_in"]
        success = a["balances"][token] >= amount
        out = None
        if tx.get("operation", "swap") == "transfer":
            if success:
                a["balances"][token] -= amount
                state["accounts"][tx["recipient"]]["balances"][token] += amount
                out = amount
        else:
            p = state["pools"][tx["pool_id"]]
            forward = token == p["token0"]
            key_in, key_out = ("reserve0", "reserve1") if forward else ("reserve1", "reserve0")
            # Independent expression: dy = y - xy/(x + dx * 0.997).
            x, y = p[key_in], p[key_out]
            rational = y - Fraction(x * y, 1) / (x + Fraction(amount * 997, 1000))
            quote = rational.numerator // rational.denominator
            success = success and quote > 0 and quote >= tx.get("min_output_raw", 0)
            if success:
                out = quote
                p[key_in] += amount
                p[key_out] -= quote
                a["balances"][token] -= amount
                a["balances"][tx["token_out"]] += quote
        observed[tx["tx_id"]] = dict(status="SUCCESS" if success else "REVERT",
            output_raw=out, pools_after=copy.deepcopy(state["pools"]))
    return observed


def tx(name, sender, nonce, token="X", amount=100*U, minimum=0):
    return dict(tx_id=name, index=0, sender=sender, nonce=nonce, operation="swap", pool_id="P",
                token_in=token, token_out="Y" if token == "X" else "X", amount_in_raw=amount,
                min_output_raw=minimum, fee_raw=1)


def base(name, middle=None, independent=False, minimum=0):
    balances = {"X": 1000*U, "Y": 1000*U, "NATIVE": 1000}
    accounts = {actor: dict(nonce=0, balances=copy.deepcopy(balances))
                for actor in ("attacker", "victim", "background", "other")}
    front_output = (100*U*997*1000*U)//(1000*U*1000+100*U*997)
    transactions = [tx("front", "attacker", 0)]
    if middle:
        transactions.append(middle)
    transactions += [tx("victim", "victim", 0, minimum=minimum),
                     tx("back", "other" if independent else "attacker", 0 if independent else 1,
                        token="Y", amount=front_output)]
    case = dict(case_id=name, kind="SYNTHETIC_POOL_MODEL", sampling_group="synthetic",
        candidate_source="Locally constructed model; S1-S5 mechanisms from the supplied Notion research note",
        intervention_spec_version="remove-suspects-v1", hardfork="not-applicable-pool-model-v1",
        token_behaviors={"X": "standard", "Y": "standard"},
        initial_state=dict(pools={"P": dict(token0="X", token1="Y", reserve0=1000*U, reserve1=1000*U)},
                           accounts=accounts), transactions=transactions, victim_tx="victim",
        suspected_attacker_txs=["front", "back"],
        linkage="independent_by_construction" if independent else "same_sender",
        observation_source="Synthetic rational oracle in scripts/build_fixtures.py; not EVM or chain receipts",
        observed={})
    return case


def finish(case):
    for i, transaction in enumerate(case["transactions"]):
        transaction["index"] = i
    case["observed"] = oracle(case)
    return case


def fixtures():
    cases = [finish(base("S01_adjacent")),
             finish(base("S02_background_sell", tx("middle", "background", 0, token="Y"))),
             finish(base("S03_background_buy", tx("middle", "background", 0))),
             finish(base("S04_independent_actors", independent=True)),
             finish(base("S05_actual_revert", minimum=80*U))]
    nonce = base("S06_nonce_dependency")
    nonce["transactions"].insert(1, dict(tx_id="dependent", index=1, sender="attacker", nonce=1,
        operation="transfer", recipient="background", token_in="X", amount_in_raw=1, fee_raw=1))
    nonce["transactions"][-1]["nonce"] = 2
    cases.append(finish(nonce))
    funding = base("S07_funding_dependency")
    funding["initial_state"]["accounts"]["victim"]["balances"]["X"] = 0
    funding["transactions"][0] = dict(tx_id="front", index=0, sender="attacker", nonce=0,
        operation="transfer", recipient="victim", token_in="X", amount_in_raw=100*U, fee_raw=1)
    cases.append(finish(funding))
    missing = finish(base("S08_missing_state"))
    del missing["initial_state"]["accounts"]["victim"]["balances"]["X"]
    cases.append(missing)
    unsupported = finish(base("S09_unsupported_token"))
    unsupported["token_behaviors"]["Y"] = "fee-on-transfer"
    cases.append(unsupported)
    unobserved = finish(base("S10_missing_observation"))
    del unobserved["observed"]["victim"]
    cases.append(unobserved)
    mismatch = finish(base("S11_original_mismatch"))
    mismatch["observed"]["victim"]["output_raw"] += 1
    cases.append(mismatch)
    cases.append(finish(base("S12_branch_change", tx("middle", "background", 0, amount=50*U, minimum=40*U))))
    independent = base("S13_independent_pool", tx("middle", "background", 0))
    independent["initial_state"]["pools"]["Q"] = dict(token0="W", token1="Z", reserve0=1000*U, reserve1=1000*U)
    independent["token_behaviors"].update(W="standard", Z="standard")
    independent["initial_state"]["accounts"]["background"]["balances"].update(W=1000*U, Z=0)
    independent["transactions"][1].update(pool_id="Q", token_in="W", token_out="Z")
    cases.append(finish(independent))
    return cases


if __name__ == "__main__":
    directory = ROOT / "tests" / "fixtures" / "synthetic"
    directory.mkdir(parents=True, exist_ok=True)
    for case in fixtures():
        # Exclusive creation: never replace versioned evidence implicitly.
        with (directory / f'{case["case_id"]}.json').open("x", encoding="utf-8") as stream:
            json.dump(case, stream, indent=2, sort_keys=True)
            stream.write("\n")
    print(f"Created {len(fixtures())} synthetic fixtures")
