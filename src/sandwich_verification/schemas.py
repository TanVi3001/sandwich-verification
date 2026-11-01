"""Strict input models: synthetic fixtures and unresolved historical seeds differ."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Raw = Annotated[int, Field(strict=True, ge=0)]
Positive = Annotated[int, Field(strict=True, gt=0)]
Hash = Annotated[str, Field(pattern=r"^0x[0-9a-fA-F]{64}$")]
Name = Annotated[str, Field(pattern=r"^[A-Za-z0-9_.-]+$", min_length=1)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Account(Model):
    nonce: Raw
    balances: dict[Name, Raw]


class Pool(Model):
    token0: Name
    token1: Name
    reserve0: Positive
    reserve1: Positive

    @model_validator(mode="after")
    def different_tokens(self):
        if self.token0 == self.token1:
            raise ValueError("pool must contain distinct tokens")
        return self


class State(Model):
    pools: dict[Name, Pool]
    accounts: dict[Name, Account]


class Transaction(Model):
    tx_id: Name
    index: Raw
    sender: Name
    nonce: Raw
    operation: Literal["swap", "transfer"] = "swap"
    pool_id: Name | None = None
    token_in: Name
    token_out: Name | None = None
    amount_in_raw: Positive
    min_output_raw: Raw = 0
    recipient: Name | None = None
    # Abstract native fee, not measured gas, gas price, or an EVM estimate.
    fee_raw: Raw = 0

    @model_validator(mode="after")
    def operation_fields(self):
        if self.operation == "swap" and (self.pool_id is None or self.token_out is None):
            raise ValueError("swap needs pool_id and token_out")
        if self.operation == "transfer" and (
            self.recipient is None or self.pool_id is not None
            or self.token_out is not None or self.min_output_raw != 0
        ):
            raise ValueError("transfer needs recipient and cannot have swap fields")
        if self.token_in == "NATIVE" or self.token_out == "NATIVE":
            raise ValueError("NATIVE is reserved for abstract fees")
        return self


class Observation(Model):
    status: Literal["SUCCESS", "REVERT"]
    output_raw: Raw | None
    pools_after: dict[Name, Pool]

    @model_validator(mode="after")
    def revert_is_not_zero_output(self):
        if self.status == "REVERT" and self.output_raw is not None:
            raise ValueError("revert output must be null")
        return self


class SyntheticCase(Model):
    case_id: Name
    kind: Literal["SYNTHETIC_POOL_MODEL"]
    candidate_source: str
    sampling_group: Literal["synthetic"]
    intervention_spec_version: Literal["remove-suspects-v1"]
    hardfork: Literal["not-applicable-pool-model-v1"]
    token_behaviors: dict[Name, Literal["standard", "fee-on-transfer", "rebasing", "unknown"]]
    initial_state: State
    transactions: list[Transaction] = Field(min_length=1)
    victim_tx: Name
    suspected_attacker_txs: list[Name] = Field(min_length=1)
    linkage: Literal["same_sender", "independent_by_construction", "unknown"]
    observation_source: str
    observed: dict[Name, Observation]

    @model_validator(mode="after")
    def references(self):
        ids = [t.tx_id for t in self.transactions]
        indices = [t.index for t in self.transactions]
        if len(ids) != len(set(ids)) or indices != list(range(len(indices))):
            raise ValueError("IDs must be unique; indices must be a complete ordered prefix")
        if self.victim_tx not in ids or self.victim_tx in self.suspected_attacker_txs:
            raise ValueError("victim must exist and cannot be removed")
        victim = next(t for t in self.transactions if t.tx_id == self.victim_tx)
        if victim.operation != "swap":
            raise ValueError("victim must be a single-pool exact-input swap")
        if len(set(self.suspected_attacker_txs)) != len(self.suspected_attacker_txs):
            raise ValueError("duplicate suspect")
        if not set(self.suspected_attacker_txs) <= set(ids):
            raise ValueError("unknown suspect")
        if not set(self.observed) <= set(ids):
            raise ValueError("unknown observation")
        used = {t.token_in for t in self.transactions}
        used |= {t.token_out for t in self.transactions if t.token_out is not None}
        used |= {token for p in self.initial_state.pools.values() for token in (p.token0, p.token1)}
        if not used <= self.token_behaviors.keys():
            raise ValueError("every used token needs an explicit behavior declaration")
        return self


class SeedCase(Model):
    case_id: Name
    kind: Literal["ETHEREUM_SEED"]
    chain_id: Literal[1]
    candidate_source: str
    source_commit: str
    sampling_group: Literal[
        "published_seed", "detector_agreement", "detector_disagreement", "outside_detector",
        "pre_london_exploratory",
    ]
    intervention_spec_version: Literal["remove-suspects-v1"]
    victim_tx: Hash
    suspected_attacker_txs: list[Hash] = Field(min_length=1)
    block_hash: Hash | None = None
    block_number: Raw | None = None
    parent_hash: Hash | None = None
    hardfork: str | None = None
    scope_verified: Literal[False] = False
    note: str

    @model_validator(mode="after")
    def distinct_roles(self):
        if self.victim_tx in self.suspected_attacker_txs:
            raise ValueError("victim cannot be removed")
        if len(set(self.suspected_attacker_txs)) != len(self.suspected_attacker_txs):
            raise ValueError("duplicate suspect")
        return self


def load_case(path):
    import json
    from pathlib import Path

    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("case must be an object")
    models = {"ETHEREUM_SEED": SeedCase, "SYNTHETIC_POOL_MODEL": SyntheticCase}
    if data.get("kind") not in models:
        raise ValueError("unknown case kind")
    return models[data["kind"]].model_validate(data)
