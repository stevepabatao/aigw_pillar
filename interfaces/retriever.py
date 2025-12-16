from __future__ import annotations
from typing import List, Protocol, Optional
from ..core.types import RunContext, Source


class Retriever(Protocol):
    async def query(
        self,
        ctx: RunContext,
        q: str,
        *,
        top_k: int = 8,
        filters: Optional[dict] = None,
        metadata: Optional[dict] = None,
    ) -> List[Source]: ...
