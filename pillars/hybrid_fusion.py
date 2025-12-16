from __future__ import annotations
from typing import Dict, List
from ..core.types import Source


def rrf_fusion(lists: List[List[Source]], *, k: int = 60, top_k: int = 12) -> List[Source]:
    """
    Reciprocal Rank Fusion for merging ranked lists (vector + keyword + sharded, etc.).
    """
    scores: Dict[str, float] = {}
    src_by_id: Dict[str, Source] = {}

    for lst in lists:
        for rank, src in enumerate(lst, start=1):
            src_by_id[src.id] = src
            scores[src.id] = scores.get(src.id, 0.0) + 1.0 / (k + rank)

    merged = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [src_by_id[_id] for _id, _ in merged[:top_k]]

