from __future__ import annotations
from typing import List
from ..interfaces.llm import LLM
from ..core.types import RunContext, Message


async def expand_query(llm: LLM, ctx: RunContext, user_query: str, *, n: int = 4) -> List[str]:
    """
    Generates query variants. Used by multi-hop + hybrid retrieval.
    """
    prompt = (
        "Generate concise search query variants for the user question.\n"
        f"Question: {user_query}\n"
        f"Return {n} variants, one per line, no numbering."
    )
    out = await llm.generate([Message(role="user", content=prompt)], temperature=0.2, metadata={"pillar": "query_expansion"})
    variants = [v.strip() for v in out.splitlines() if v.strip()]
    # Deduplicate, keep order
    seen = set()
    uniq = []
    for v in variants:
        if v.lower() not in seen:
            uniq.append(v)
            seen.add(v.lower())
    return uniq[:n] if uniq else [user_query]
