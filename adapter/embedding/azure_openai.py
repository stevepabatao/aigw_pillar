from __future__ import annotations
from typing import List
from openai import AsyncAzureOpenAI
from aigw_pillars.core.types import RunContext
from .base import Embedder


class AzureOpenAIEmbedder(Embedder):
    def __init__(self, endpoint: str, api_key: str, deployment: str, api_version: str = "2024-02-15-preview"):
        self.client = AsyncAzureOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
        )
        self.deployment = deployment

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        resp = await self.client.embeddings.create(model=self.deployment, input=text)
        return resp.data[0].embedding

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        resp = await self.client.embeddings.create(model=self.deployment, input=texts)
        return [d.embedding for d in resp.data]
