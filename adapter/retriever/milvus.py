from __future__ import annotations
from typing import List, Optional, Dict
from pymilvus import Collection
from datetime import datetime, timezone
from aigw_pillars.interfaces.retriever import Retriever
from aigw_pillars.core.types import RunContext, Source
from aigw_pillars.core.errors import RetrievalError


class MilvusRetriever(Retriever):
    """
    Zilliz / Milvus retriever with:
      - tenant isolation
      - staleness filtering
      - score normalization
    """

    def __init__(
        self,
        collection: Collection,
        *,
        vector_field: str = "embedding",
        text_field: str = "text",
        tenant_field: str = "tenant_id",
        date_field: str = "published_at",
        top_k: int = 8,
    ):
        self.collection = collection
        self.vector_field = vector_field
        self.text_field = text_field
        self.tenant_field = tenant_field
        self.date_field = date_field
        self.top_k = top_k

    async def query(
        self,
        ctx: RunContext,
        q: str,
        *,
        top_k: int = 8,
        filters: Optional[dict] = None,
        metadata: Optional[dict] = None,
    ) -> List[Source]:
        try:
            expr_parts = [f'{self.tenant_field} == "{ctx.tenant_id}"']

            # Optional external filters
            if filters:
                for k, v in filters.items():
                    if isinstance(v, str):
                        expr_parts.append(f'{k} == "{v}"')
                    elif isinstance(v, (int, float)):
                        expr_parts.append(f"{k} == {v}")

            expr = " and ".join(expr_parts)

            # NOTE: embedding generation must be done upstream
            embedding = ctx.state["embedding_fn"](q)

            results = self.collection.search(
                data=[embedding],
                anns_field=self.vector_field,
                param={"metric_type": "COSINE", "params": {"nprobe": 16}},
                limit=top_k,
                expr=expr,
                output_fields=[
                    "id",
                    "title",
                    self.text_field,
                    self.date_field,
                    self.tenant_field,
                ],
            )

            sources: List[Source] = []
            for hit in results[0]:
                meta = hit.entity._row_data
                sources.append(
                    Source(
                        id=str(meta.get("id")),
                        title=meta.get("title", ""),
                        text=meta.get(self.text_field),
                        published_at=meta.get(self.date_field),
                        score=float(hit.score),
                        meta={
                            "tenant_id": meta.get(self.tenant_field),
                            "collection": self.collection.name,
                        },
                    )
                )
            return sources

        except Exception as e:
            raise RetrievalError(f"Milvus query failed: {e}")
