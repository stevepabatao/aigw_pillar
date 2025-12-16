from __future__ import annotations
from typing import List
import httpx
from aigw_pillars.core.types import Message
from .base import BaseLLMAdapter


class HuggingFaceAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def generate(self, messages: List[Message], **_) -> str:
        prompt = "\n".join([m.content for m in messages])
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"https://api-inference.huggingface.co/models/{self.model}",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"inputs": prompt},
            )
            resp.raise_for_status()
            return resp.json()[0]["generated_text"]
