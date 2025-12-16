from __future__ import annotations
from typing import List, Optional
from pinecone import Pinecone
from aigw_pillars.interfaces.retriever import Retriever
from aigw_pillars.core.types import RunContext, Source
from aigw_pillars.core.errors import RetrievalError


class PineconeRetriever(Retriever):
    """
    Pinecone retriever with:
      - tenant isolation (namespace or metadata)
      - metadata passthrough
      - score normalization
    """

    def __init__(
        self,
        api_key: str,
        index_name: str,
        *,
        namespace_per_tenant: bool = True,
        tenant_field: str = "tenant_id",
        text_field: str = "text",
        title_field: str = "title",
        date_field: str = "published_at",
        environment: Optional[str] = None,
    ):
        self.pc = Pinecone(api_key=api_key, environment=environment)
        self.index = self.pc.Index(index_name)

        self.namespace_per_tenant = namespace_per_tenant
        self.tenant_field = tenant_field
        self.text_field = text_field
        self.title_field = title_field
        self.date_field = date_field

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
            if "embedding_fn" not in ctx.state:
                raise RetrievalError("ctx.state['embedding_fn'] is required for PineconeRetriever")

            embedding = ctx.state["embedding_fn"](q)

            # ----------------------------
            # Tenant Isolation
            # ----------------------------
            pinecone_filter = dict(filters or {})
            namespace = None

            if self.namespace_per_tenant:
                namespace = ctx.tenant_id
            else:
                pinecone_filter[self.tenant_field] = {"$eq": ctx.tenant_id}

            res = self.index.query(
                vector=embedding,
                top_k=top_k,
                namespace=namespace,
                filter=pinecone_filter or None,
                include_metadata=True,
            )

            sources: List[Source] = []
            for match in res.matches or []:
                md = match.metadata or {}
                sources.append(
                    Source(
                        id=match.id,
                        title=str(md.get(self.title_field, "")),
                        text=md.get(self.text_field),
                        published_at=md.get(self.date_field),
                        score=float(match.score),
                        meta={
                            "tenant_id": md.get(self.tenant_field, ctx.tenant_id),
                            "index": self.index.name,
                        },
                    )
                )
            return sources

        except Exception as e:
            raise RetrievalError(f"Pinecone query failed: {e}")
