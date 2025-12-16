from __future__ import annotations
from typing import Dict, List
from ..core.types import RunContext, Source
from ..interfaces.retriever import Retriever


async def sharded_query(
    shards: Dict[str, Retriever],
    ctx: RunContext,
    q: str,
    *,
    top_k: int = 8,
    filters: dict | None = None,
) -> List[Source]:
    hits: List[Source] = []
    for shard_name, retriever in shards.items():
        shard_filters = dict(filters or {})
        shard_filters["shard"] = shard_name
        res = await retriever.query(ctx, q, top_k=top_k, filters=shard_filters, metadata={"pillar": "sharded_retrieval"})
        hits.extend(res)
    hits.sort(key=lambda s: (s.score or 0.0), reverse=True)
    return hits[:top_k]

