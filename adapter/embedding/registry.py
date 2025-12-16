from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from .base import Embedder, EmbeddingConfig


@dataclass
class EmbeddingProvider:
    name: str
    embedder: Embedder
    config: EmbeddingConfig


class EmbeddingRegistry:
    def __init__(self):
        self._providers: dict[str, EmbeddingProvider] = {}

    def register(self, provider: EmbeddingProvider) -> None:
        self._providers[provider.name] = provider

    def get(self, name: str) -> EmbeddingProvider:
        if name not in self._providers:
            raise KeyError(f"Unknown embedding provider: {name}")
        return self._providers[name]
