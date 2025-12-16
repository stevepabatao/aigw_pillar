from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Optional, Any, List
import logging

from ..core.types import RunContext, RunResult, Message
from ..core.tracing import Tracer
from ..interfaces.llm import LLM
from ..interfaces.retriever import Retriever
from ..interfaces.tools import Tool
from ..policies.policy import Policy, compose
from ..policies.budget import BudgetPolicy
from ..policies.hitl import HumanInTheLoop

from ..pillars.branching import plan_with_branching
from ..pillars.multi_hop import multi_hop_retrieve
from ..pillars.context_preprocess import preprocess_context
from ..pillars.parallel_tools import run_tools_parallel
from ..pillars.parallel_eval import ensemble_judge

log = logging.getLogger("aigw_pillars")


@dataclass
class RunnerConfig:
    max_plans: int = 4
    retrieval_top_k: int = 8
    retrieval_hops: int = 2
    preprocess_max_sources: int = 12
    tool_timeout_s: float = 20.0


@dataclass
class Runner:
    llm: LLM
    retriever: Retriever
    tools: Dict[str, Tool]
    policies: List[Policy]
    tracer: Optional[Tracer] = None
    config: RunnerConfig = RunnerConfig()

    async def run(self, ctx: RunContext, user_query: str) -> RunResult:
        tracer = self.tracer or Tracer()
        ctx.state["user_query"] = user_query
        ctx.state["_llm"] = self.llm  # optional for pillars that want it

        async def core(ctx: RunContext) -> RunResult:
            root = tracer.start_span("runner", trace_id=ctx.trace_id, tenant_id=ctx.tenant_id, bot_id=ctx.bot_id)

            # HITL checkpoint after brief/planning (optional)
            # Caller can set ctx.flags["hitl_enabled"]=True and ctx.flags["hitl_after_planning"]=True
            sp_plan = tracer.start_span("branching", trace_id=root.trace_id, parent=root)
            plans = await plan_with_branching(self.llm, ctx, user_query, max_plans=self.config.max_plans)
            tracer.end_span(sp_plan, plan_count=len(plans))
            if ctx.flags.get("hitl_enabled") and ctx.flags.get("hitl_after_planning"):
                HumanInTheLoop.pause(ctx, "planning", {"plans": plans})

            sp_ret = tracer.start_span("multi_hop_retrieve", trace_id=root.trace_id, parent=root)
            sources = await multi_hop_retrieve(
                self.retriever,
                ctx,
                user_query,
                plans,
                top_k=self.config.retrieval_top_k,
                hops=self.config.retrieval_hops,
            )
            tracer.end_span(sp_ret, source_count=len(sources))

            sp_pre = tracer.start_span("context_preprocess", trace_id=root.trace_id, parent=root)
            sources = await preprocess_context(self.llm, ctx, sources, max_sources=self.config.preprocess_max_sources)
            tracer.end_span(sp_pre, pre_source_count=len(sources))

            if ctx.flags.get("hitl_enabled") and ctx.flags.get("hitl_after_retrieval"):
                HumanInTheLoop.pause(ctx, "retrieval", {"sources": [s.__dict__ for s in sources]})

            sp_tools = tracer.start_span("parallel_tools", trace_id=root.trace_id, parent=root)
            tool_outputs = await run_tools_parallel(self.tools, ctx, plans, timeout_s=self.config.tool_timeout_s)
            tracer.end_span(sp_tools, tool_keys=list(tool_outputs.keys()))

            sp_eval = tracer.start_span("parallel_eval", trace_id=root.trace_id, parent=root)
            judged = await ensemble_judge(self.llm, ctx, user_query, sources, tool_outputs, plans)
            tracer.end_span(sp_eval, has_judge=bool(judged.get("judge")))

            answer = judged.get("best_answer", "")
            BudgetPolicy.bump(ctx, "llm_output_chars", len(answer))
            BudgetPolicy.check(ctx)

            tracer.end_span(root, ok=True)
            return RunResult(
                answer=answer,
                sources=sources,
                meta={
                    "plans": plans,
                    "tool_outputs": tool_outputs,
                    "judge": judged.get("judge"),
                    "candidates_count": len(judged.get("candidates", [])),
                    "counters": ctx.state.get("counters", {}),
                },
            )

        return await compose(self.policies, core)(ctx)

