from __future__ import annotations
from typing import Any, Dict, List
import json
from ..interfaces.llm import LLM
from ..core.types import RunContext, Message, Source
from ..policies.budget import BudgetPolicy


def _sources_block(sources: List[Source]) -> str:
    lines = []
    for i, s in enumerate(sources, start=1):
        lines.append(f"[{i}] {s.title} ({s.url or 'no-url'})")
        if s.text:
            lines.append(s.text[:900])
    return "\n".join(lines)


async def ensemble_judge(
    llm: LLM,
    ctx: RunContext,
    user_query: str,
    sources: List[Source],
    tool_outputs: Dict[str, Any],
    plans: List[dict],
    *,
    max_candidates: int = 4,
) -> Dict[str, Any]:
    """
    Generates candidate answers (one per plan) then uses LLM judge to pick best.
    """
    src_txt = _sources_block(sources)

    candidates: List[str] = []
    for p in plans[:max_candidates]:
        prompt = (
            "Answer the user question using ONLY the provided sources.\n"
            "If sources are insufficient, say what is missing.\n"
            f"User question: {user_query}\n\n"
            f"SOURCES:\n{src_txt}\n\n"
            f"TOOL_OUTPUTS (may be empty): {json.dumps(tool_outputs)[:4000]}\n\n"
            f"PLAN_HYPOTHESIS: {p.get('hypothesis')}\n"
        )
        ans = await llm.generate([Message(role="user", content=prompt)], temperature=0.1, metadata={"pillar": "candidate_answer"})
        BudgetPolicy.bump(ctx, "llm_output_chars", len(ans))
        BudgetPolicy.check(ctx)
        candidates.append(ans)

    judge_prompt = (
        "You are a strict evaluator. Choose the best candidate.\n"
        "Criteria: correctness, faithfulness to sources, completeness, clarity.\n"
        "Return VALID JSON ONLY: {\"best_index\": <int>, \"reason\": \"...\"}\n\n"
        f"User question: {user_query}\n\n"
        f"SOURCES:\n{src_txt}\n\n"
        "CANDIDATES:\n" + "\n\n---\n\n".join([f"#{i}: {c}" for i, c in enumerate(candidates)]) +
        "\n"
    )
    raw = await llm.generate([Message(role="user", content=judge_prompt)], temperature=0.0, metadata={"pillar": "parallel_eval_judge"})
    BudgetPolicy.bump(ctx, "llm_output_chars", len(raw))
    BudgetPolicy.check(ctx)

    try:
        j = json.loads(raw)
        idx = int(j.get("best_index", 0))
        idx = max(0, min(idx, len(candidates) - 1))
        return {"best_answer": candidates[idx], "judge": j, "candidates": candidates}
    except Exception:
        # fallback
        return {"best_answer": candidates[0] if candidates else "", "judge": {"parse_failed": True, "raw": raw[:400]}, "candidates": candidates}
