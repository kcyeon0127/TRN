"""Simple registry/helper utilities for configuration-driven components."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Type

import yaml


class Registry(dict):
    """Minimal plugin registry mapping names to callables."""

    def register(self, name: str) -> Callable[[Callable], Callable]:
        def decorator(func: Callable) -> Callable:
            self[name] = func
            return func

        return decorator

    def build(self, name: str, *args: Any, **kwargs: Any) -> Any:
        if name not in self:
            raise KeyError(f"Component '{name}' not found in registry")
        return self[name](*args, **kwargs)


@dataclass(slots=True)
class ConfigRegistry:
    """Thin wrapper around nested dictionaries loaded from YAML."""

    data: Dict[str, Any]

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ConfigRegistry":
        with Path(path).open("r", encoding="utf-8") as f:
            return cls(yaml.safe_load(f))

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def __getitem__(self, key: str) -> Any:  # noqa: D401 simple forwarder
        return self.data[key]


__all__ = ["Registry", "ConfigRegistry"]
