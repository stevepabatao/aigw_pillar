from __future__ import annotations
from typing import List
from ..core.types import RunContext, Source
from ..interfaces.retriever import Retriever
from ..policies.budget import BudgetPolicy
from .query_expansion import expand_query


async def multi_hop_retrieve(
    retriever: Retriever,
    ctx: RunContext,
    user_query: str,
    plans: List[dict],
    *,
    top_k: int = 8,
    hops: int = 2,
) -> List[Source]:
    """
    Multi-hop retrieval:
      hop 1: plan queries + expansions
      hop 2..N: refine using best snippets
    """
    all_sources: List[Source] = []

    initial_queries: List[str] = []
    for p in plans:
        initial_queries.extend(p.get("retrieval_queries", []))
    initial_queries = [q for q in initial_queries if isinstance(q, str) and q.strip()]
    if not initial_queries:
        initial_queries = [user_query]

    # Expand queries
    variants = await expand_query(ctx.state.get("llm_for_query_expansion") or ctx.state.get("_llm") or None, ctx, user_query, n=4) \
        if False else []  # Keep expansion inside branching in baseline; set True if you store LLM in ctx.state.
    # In baseline, rely on plan queries; you can enable true expansion by injecting llm into ctx.state.

    queries = initial_queries + variants
    queries = list(dict.fromkeys([q.strip() for q in queries if q.strip()]))

    current_queries = queries[:6]
    for hop in range(1, hops + 1):
        BudgetPolicy.bump(ctx, "hops", 1)
        BudgetPolicy.check(ctx)

        hop_sources: List[Source] = []
        for q in current_queries:
            res = await retriever.query(
                ctx,
                q,
                top_k=top_k,
                filters={"tenant_id": ctx.tenant_id},
                metadata={"pillar": "multi_hop", "hop": hop},
            )
            hop_sources.extend(res)

        # merge
        all_sources.extend(hop_sources)
        # refine queries using top snippets (cheap heuristic)
        hop_sources.sort(key=lambda s: (s.score or 0.0), reverse=True)
        snippets = " ".join([(s.text or "")[:240] for s in hop_sources[:3]])
        if snippets.strip():
            current_queries = [f"{user_query} {snippets[:220]}"][:2]
        else:
            current_queries = [user_query]

    # final rank
    all_sources.sort(key=lambda s: (s.score or 0.0), reverse=True)
    # dedupe by id
    seen = set()
    uniq = []
    for s in all_sources:
        if s.id in seen:
            continue
        seen.add(s.id)
        uniq.append(s)
    return uniq[: max(12, top_k)]
