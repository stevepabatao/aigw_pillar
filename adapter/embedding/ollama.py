from __future__ import annotations
from typing import List
import httpx
from aigw_pillars.core.types import RunContext
from .base import Embedder


class OllamaEmbedder(Embedder):
    def __init__(self, model: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(f"{self.base_url}/api/embeddings", json={"model": self.model, "prompt": text})
            r.raise_for_status()
            return r.json()["embedding"]

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        # Ollama embeddings endpoint is per-prompt; batch by looping
        out = []
        for t in texts:
            out.append(await self.embed_query(ctx, t))
        return out
