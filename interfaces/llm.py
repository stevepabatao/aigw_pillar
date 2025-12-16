from __future__ import annotations
from typing import List, Protocol, Optional
from ..core.types import Message


class LLM(Protocol):
    """
    Minimal LLM interface. Wrap OpenAI, Azure OpenAI, Ollama, LangChain, etc.
    """

    async def generate(
        self,
        messages: List[Message],
        *,
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
    ) -> str: ...
