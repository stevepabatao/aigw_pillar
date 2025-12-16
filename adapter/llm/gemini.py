from __future__ import annotations
from typing import List
import google.generativeai as genai
from aigw_pillars.core.types import Message
from .base import BaseLLMAdapter


class GeminiAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str = "gemini-1.5-pro"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    async def generate(self, messages: List[Message], **_) -> str:
        prompt = "\n".join([m.content for m in messages])
        resp = await self.model.generate_content_async(prompt)
        return resp.text
