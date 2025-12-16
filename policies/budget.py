from __future__ import annotations
from dataclasses import dataclass
from .policy import Policy
from ..core.errors import BudgetExceeded
from ..core.types import RunContext


@dataclass
class BudgetPolicy(Policy):
    """
    Caps:
      - tool calls
      - retrieval hops
      - total retrieved chars (cheap proxy for tokens)
      - total llm output chars (cheap proxy for tokens)
    You can integrate real token counting in your LLM adapter and update ctx.state counters.
    """

    name: str = "budget_policy"
    max_tool_calls: int = 12
    max_hops: int = 3
    max_retrieved_chars: int = 120_000
    max_llm_output_chars: int = 40_000

    async def before(self, ctx: RunContext) -> None:
        ctx.state.setdefault("counters", {})
        c = ctx.state["counters"]
        c.setdefault("tool_calls", 0)
        c.setdefault("hops", 0)
        c.setdefault("retrieved_chars", 0)
        c.setdefault("llm_output_chars", 0)

        ctx.state["limits"] = {
            "max_tool_calls": self.max_tool_calls,
            "max_hops": self.max_hops,
            "max_retrieved_chars": self.max_retrieved_chars,
            "max_llm_output_chars": self.max_llm_output_chars,
        }

    @staticmethod
    def bump(ctx: RunContext, key: str, inc: int = 1) -> None:
        ctx.state.setdefault("counters", {})
        ctx.state["counters"][key] = int(ctx.state["counters"].get(key, 0)) + inc

    @staticmethod
    def check(ctx: RunContext) -> None:
        limits = ctx.state.get("limits", {})
        c = ctx.state.get("counters", {})
        for k, lim in limits.items():
            # limits are max_*; counters are without max_
            counter_key = k.replace("max_", "")
            if lim is None:
                continue
            if int(c.get(counter_key, 0)) > int(lim):
                raise BudgetExceeded(f"Budget exceeded: {counter_key}={c.get(counter_key)} > {lim}")
