from __future__ import annotations
from typing import List, Optional
from openai import AsyncOpenAI
from aigw_pillars.core.types import RunContext
from .base import Embedder, EmbeddingConfig


class OpenAIEmbedder(Embedder):
    def __init__(self, api_key: str, model: str = "text-embedding-3-large"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        resp = await self.client.embeddings.create(model=self.model, input=text)
        return resp.data[0].embedding

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        resp = await self.client.embeddings.create(model=self.model, input=texts)
        return [d.embedding for d in resp.data]
