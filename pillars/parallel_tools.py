from __future__ import annotations
import asyncio
from typing import Any, Dict, List, Tuple
from ..interfaces.tools import Tool
from ..core.types import RunContext
from ..core.errors import ToolError
from ..policies.budget import BudgetPolicy


async def run_tools_parallel(
    tools: Dict[str, Tool],
    ctx: RunContext,
    plans: List[dict],
    *,
    timeout_s: float = 20.0,
) -> Dict[str, Any]:
    calls: List[Tuple[str, dict]] = []
    for p in plans:
        for c in p.get("tool_calls", []):
            if not isinstance(c, dict):
                continue
            name = c.get("name")
            args = c.get("args", {})
            if name in tools:
                calls.append((name, args))

    async def _run_one(name: str, args: dict) -> Tuple[str, Any]:
        BudgetPolicy.bump(ctx, "tool_calls", 1)
        BudgetPolicy.check(ctx)
        try:
            out = await asyncio.wait_for(tools[name].run(args, metadata={"trace_id": ctx.trace_id, "tenant_id": ctx.tenant_id}), timeout=timeout_s)
            return name, out
        except Exception as e:
            return name, ToolError(f"tool={name} failed: {e}")

    results = await asyncio.gather(*[_run_one(n, a) for (n, a) in calls], return_exceptions=False)

    out: Dict[str, Any] = {}
    for name, payload in results:
        if isinstance(payload, Exception):
            out.setdefault("_errors", []).append(str(payload))
        else:
            out.setdefault(name, []).append(payload)
    return out

