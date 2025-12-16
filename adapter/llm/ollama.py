from __future__ import annotations
from typing import List, Optional
import httpx
from aigw_pillars.core.types import Message
from .base import BaseLLMAdapter


class OllamaAdapter(BaseLLMAdapter):
    def __init__(self, model: str, base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    async def generate(
        self,
        messages: List[Message],
        *,
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
    ) -> str:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": self._normalize_messages(messages),
                    "options": {"temperature": temperature},
                },
                timeout=60,
            )
            resp.raise_for_status()
            return resp.json()["message"]["content"]
