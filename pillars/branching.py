from __future__ import annotations
from typing import Any, Dict, List
import json
from ..interfaces.llm import LLM
from ..core.types import RunContext, Message


async def plan_with_branching(llm: LLM, ctx: RunContext, user_query: str, *, max_plans: int = 4) -> List[Dict[str, Any]]:
    """
    Produces multiple independent plans/hypotheses.
    Output is structured JSON to reduce prompt brittleness.
    """
    schema = {
        "plans": [
            {
                "hypothesis": "string",
                "retrieval_queries": ["string", "..."],
                "tool_calls": [{"name": "string", "args": {"k": "v"}}],
                "notes": "string",
            }
        ]
    }
    prompt = (
        "You are an agent planner. Produce multiple independent approaches.\n"
        "Return VALID JSON ONLY with key 'plans'.\n"
        f"User question: {user_query}\n"
        f"Max plans: {max_plans}\n"
        f"JSON schema example: {json.dumps(schema)}"
    )
    raw = await llm.generate([Message(role="user", content=prompt)], temperature=0.3, metadata={"pillar": "branching"})
    try:
        data = json.loads(raw)
        plans = data.get("plans", [])
    except Exception:
        # fallback: single plan
        plans = [{
            "hypothesis": "default",
            "retrieval_queries": [user_query],
            "tool_calls": [],
            "notes": "fallback plan (JSON parse failed)",
        }]

    cleaned = []
    for p in plans[:max_plans]:
        cleaned.append({
            "hypothesis": str(p.get("hypothesis", "hypothesis")),
            "retrieval_queries": list(p.get("retrieval_queries", [user_query])) or [user_query],
            "tool_calls": list(p.get("tool_calls", [])) or [],
            "notes": str(p.get("notes", "")),
        })
    return cleaned or [{
        "hypothesis": "default",
        "retrieval_queries": [user_query],
        "tool_calls": [],
        "notes": "",
    }]
