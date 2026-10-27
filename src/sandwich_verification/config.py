"""Strict YAML config; secrets stay in the referenced environment variable."""
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import Field

from .schemas import Model, Name, Positive


class RpcConfig(Model):
    url_env: Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9_]*$")] = "ETH_RPC_URL"
    timeout_seconds: Annotated[int, Field(strict=True, ge=1, le=120)] = 20
    max_transactions: Annotated[int, Field(strict=True, ge=1, le=1000)] = 200


class SamplingConfig(Model):
    seed: Annotated[int, Field(strict=True, ge=0)] = 42
    pilot_target: Positive = 30


class EvmConfig(Model):
    max_witness_rpc_calls: Annotated[int, Field(strict=True, ge=0, le=5000)] = 1000


class Config(Model):
    project_name: Name = "sandwich-verification"
    backend: Literal["pool-model"] = "pool-model"
    intervention_spec_version: Literal["remove-suspects-v1"] = "remove-suspects-v1"
    demo_fixtures: str = "tests/fixtures/synthetic"
    rpc: RpcConfig = Field(default_factory=RpcConfig)
    sampling: SamplingConfig = Field(default_factory=SamplingConfig)
    evm: EvmConfig = Field(default_factory=EvmConfig)


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject ambiguous configuration instead of silently accepting the last key."""


def _mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in result:
            raise ValueError("YAML keys must be unique strings")
        result[key] = loader.construct_object(value_node)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def _read(path: Path):
    try:
        result = yaml.load(path.read_text(encoding="utf-8-sig"), Loader=UniqueKeyLoader)
    except yaml.YAMLError:
        raise ValueError("Invalid YAML configuration") from None
    if not isinstance(result, dict):
        raise ValueError("YAML configuration must be a mapping")
    return result


def _merge(base, update):
    result = dict(base)
    for key, value in update.items():
        if isinstance(result.get(key), dict) and isinstance(value, dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config(root: Path, override: Path | None = None) -> Config:
    default = root / "configs" / "default.yaml"
    data = _read(default) if default.exists() else {}
    if override is not None:
        path = override if override.is_absolute() else root / override
        data = _merge(data, _read(path))
    return Config.model_validate(data)
