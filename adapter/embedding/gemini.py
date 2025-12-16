from __future__ import annotations
from typing import List
import google.generativeai as genai
from aigw_pillars.core.types import RunContext
from .base import Embedder


class GeminiEmbedder(Embedder):
    def __init__(self, api_key: str, model: str = "text-embedding-004"):
        genai.configure(api_key=api_key)
        self.model = model

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        # Gemini embeddings use embed_content
        res = genai.embed_content(model=self.model, content=text)
        return res["embedding"]

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        return [await self.embed_query(ctx, t) for t in texts]
