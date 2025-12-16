from __future__ import annotations
from typing import List
import httpx
from aigw_pillars.core.types import Message
from .base import BaseLLMAdapter


class DeepSeekAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str = "deepseek-chat"):
        self.api_key = api_key
        self.model = model

    async def generate(self, messages: List[Message], **_) -> str:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.deepseek.com/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": self._normalize_messages(messages),
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
