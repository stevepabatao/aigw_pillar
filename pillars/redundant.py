from __future__ import annotations
from typing import List
from ..core.types import Source


def redundant_merge(primary: List[Source], secondary: List[Source], *, top_k: int = 12) -> List[Source]:
    """
    Redundant execution pillar: merge from multiple retrieval passes.
    """
    by_id = {s.id: s for s in primary}
    for s in secondary:
        if s.id not in by_id:
            by_id[s.id] = s
    merged = list(by_id.values())
    merged.sort(key=lambda s: (s.score or 0.0), reverse=True)
    return merged[:top_k]
