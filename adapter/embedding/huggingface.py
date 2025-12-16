from __future__ import annotations
from typing import List
import httpx
from aigw_pillars.core.types import RunContext
from .base import Embedder


class HuggingFaceEmbedder(Embedder):
    """
    Uses HF Inference API. For best quality/price, consider running SentenceTransformers locally instead.
    """
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def embed_query(self, ctx: RunContext, text: str) -> List[float]:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                f"https://api-inference.huggingface.co/pipeline/feature-extraction/{self.model}",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"inputs": text},
            )
            r.raise_for_status()
            vec = r.json()
            # some models return 2D; flatten by mean pooling if needed
            if vec and isinstance(vec[0], list):
                # mean pool
                return [sum(col) / len(col) for col in zip(*vec)]
            return vec

    async def embed_texts(self, ctx: RunContext, texts: List[str]) -> List[List[float]]:
        return [await self.embed_query(ctx, t) for t in texts]
