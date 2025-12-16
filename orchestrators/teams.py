from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Awaitable, Dict, Any, List
from ..core.types import RunContext

AgentFn = Callable[[RunContext, Dict[str, Any]], Awaitable[Dict[str, Any]]]


@dataclass
class Team:
    """
    Hierarchical teams pillar: planner -> workers -> critic (or any ordering).
    """
    planner: AgentFn
    workers: List[AgentFn]
    critic: AgentFn | None = None

    async def run(self, ctx: RunContext, input: Dict[str, Any]) -> Dict[str, Any]:
        plan = await self.planner(ctx, dict(input))
        ctx.state["team_plan"] = plan

        results = []
        for w in self.workers:
            results.append(await w(ctx, plan))
        ctx.state["team_workers"] = results

        if self.critic:
            critique = await self.critic(ctx, {"plan": plan, "results": results})
            ctx.state["team_critique"] = critique
            return {"plan": plan, "results": results, "critique": critique}

        return {"plan": plan, "results": results}
