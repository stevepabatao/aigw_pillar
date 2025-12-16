from __future__ import annotations
from typing import List, Optional
from aigw_pillars.interfaces.llm import LLM
from aigw_pillars.core.types import Message, RunContext
from aigw_pillars.policies.budget import BudgetPolicy


class BaseLLMAdapter(LLM):
    """
    Common logic:
      - budget tracking
      - message normalization
    """

    def _count_chars(self, text: str) -> int:
        return len(text or "")

    def _bump_output(self, ctx: RunContext, text: str):
        BudgetPolicy.bump(ctx, "llm_output_chars", self._count_chars(text))
        BudgetPolicy.check(ctx)

    def _normalize_messages(self, messages: List[Message]):
        return [{"role": m.role, "content": m.content} for m in messages]
