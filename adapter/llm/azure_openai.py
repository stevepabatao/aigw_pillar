from __future__ import annotations
from typing import List, Optional
from openai import AsyncAzureOpenAI
from aigw_pillars.core.types import Message
from .base import BaseLLMAdapter


class AzureOpenAIAdapter(BaseLLMAdapter):
    def __init__(
        self,
        endpoint: str,
        api_key: str,
        deployment: str,
        api_version: str = "2024-02-15-preview",
    ):
        self.client = AsyncAzureOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
        )
        self.deployment = deployment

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
            model=self.deployment,
            messages=self._normalize_messages(messages),
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content
