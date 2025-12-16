from __future__ import annotations
from typing import List
import httpx
from aigw_pillars.core.types import RunContext
from .base import Embedder


class DeepSeekEmbedder(Embedder):
    """
    DeepSeek embeddings API may vary by account/region.
    Implemented as a thin HTTP adapter.
    """
    def __init__(self, api_key: str, endpoint: str, model: str):
        self.api_key = api_key
        self.endpoint = endpoint
        self.model = model

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                self.endpoint,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": self.model, "input": text},
            )
            r.raise_for_status()
            data = r.json()
            # adapt to provider response shape
            return data["data"][0]["embedding"]

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        return [await self.embed_query(ctx, t) for t in texts]
