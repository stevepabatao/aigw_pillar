from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Protocol
from aigw_pillars.core.types import RunContext


class Embedder(Protocol):
    async def embed_query(self, ctx: RunContext, text: str) -> List[float]: ...
    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]: ...


@dataclass
class EmbeddingConfig:
    expected_dim: Optional[int] = None  # set to 3072 for text-embedding-3-large
    normalize: bool = False
