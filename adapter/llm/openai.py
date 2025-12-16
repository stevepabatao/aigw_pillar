from __future__ import annotations
from typing import List, Optional
from openai import AsyncOpenAI
from aigw_pillars.core.types import Message, RunContext
from .base import BaseLLMAdapter


class OpenAIAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def generate(
        self,
        messages: List[Message],
        *,
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
    ) -> str:
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=self._normalize_messages(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            stop=stop,
        )
        text = resp.choices[0].message.content
        return text
