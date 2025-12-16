from __future__ import annotations
from typing import List
from ..core.types import RunContext, Source, Message
from ..interfaces.llm import LLM
from ..policies.budget import BudgetPolicy


def _dedupe_sources(sources: List[Source]) -> List[Source]:
    seen = set()
    out = []
    for s in sources:
        key = (s.url or "", s.chunk_id or "", (s.text or "")[:120])
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
    return out


async def preprocess_context(llm: LLM, ctx: RunContext, sources: List[Source], *, max_sources: int = 12) -> List[Source]:
    """
    Compresses/cleans retrieved context.
    Baseline behavior:
      - dedupe
      - cap count
      - optionally summarize long chunks (safe token usage)
    """
    sources = _dedupe_sources(sources)
    sources = sources[:max_sources]

    # track retrieved chars budget
    BudgetPolicy.bump(ctx, "retrieved_chars", sum(len(s.text or "") for s in sources))
    BudgetPolicy.check(ctx)

    # Optional lightweight compression for very long chunks:
    compressed: List[Source] = []
    for s in sources:
        txt = s.text or ""
        if len(txt) <= 2500:
            compressed.append(s)
            continue

        prompt = (
            "Summarize the following text into 6-10 bullet points, preserving factual details.\n"
            "Do NOT invent facts. Keep URLs/titles as-is if mentioned.\n\n"
            f"TEXT:\n{txt}"
        )
        summ = await llm.generate([Message(role="user", content=prompt)], temperature=0.0, metadata={"pillar": "context_preprocess"})
        BudgetPolicy.bump(ctx, "llm_output_chars", len(summ))
        BudgetPolicy.check(ctx)

        ns = Source(
            id=s.id,
            title=s.title,
            url=s.url,
            published_at=s.published_at,
            chunk_id=s.chunk_id,
            text=summ,
            score=s.score,
            meta=s.meta,
        )
        compressed.append(ns)

    return compressed
