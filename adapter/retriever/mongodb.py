from __future__ import annotations
from typing import List, Optional
from pymongo.collection import Collection
from aigw_pillars.interfaces.retriever import Retriever
from aigw_pillars.core.types import RunContext, Source
from aigw_pillars.core.errors import RetrievalError


class MongoDBAtlasRetriever(Retriever):
    """
    MongoDB Atlas Vector Search retriever.

    Requirements:
      - Atlas cluster
      - Vector Search index
      - Embedding field stored as array<float>
    """

    def __init__(
        self,
        collection: Collection,
        *,
        vector_index_name: str = "vector_index",
        embedding_field: str = "embedding",
        text_field: str = "text",
        title_field: str = "title",
        tenant_field: str = "tenant_id",
        date_field: str = "published_at",
    ):
        self.collection = collection
        self.vector_index_name = vector_index_name
        self.embedding_field = embedding_field
        self.text_field = text_field
        self.title_field = title_field
        self.tenant_field = tenant_field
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
                raise RetrievalError("ctx.state['embedding_fn'] is required for MongoDBAtlasRetriever")

            embedding = ctx.state["embedding_fn"](q)

            # ----------------------------
            # Tenant Isolation (HARD)
            # ----------------------------
            filter_doc = {self.tenant_field: ctx.tenant_id}
            if filters:
                filter_doc.update(filters)

            pipeline = [
                {
                    "$vectorSearch": {
                        "index": self.vector_index_name,
                        "path": self.embedding_field,
                        "queryVector": embedding,
                        "numCandidates": top_k * 10,
                        "limit": top_k,
                        "filter": filter_doc,
                    }
                },
                {
                    "$project": {
                        "score": {"$meta": "vectorSearchScore"},
                        self.text_field: 1,
                        self.title_field: 1,
                        self.date_field: 1,
                        self.tenant_field: 1,
                    }
                },
            ]

            docs = list(self.collection.aggregate(pipeline))

            sources: List[Source] = []
            for d in docs:
                sources.append(
                    Source(
                        id=str(d.get("_id")),
                        title=str(d.get(self.title_field, "")),
                        text=d.get(self.text_field),
                        published_at=d.get(self.date_field),
                        score=float(d.get("score", 0.0)),
                        meta={
                            "tenant_id": d.get(self.tenant_field),
                            "collection": self.collection.name,
                        },
                    )
                )
            return sources

        except Exception as e:
            raise RetrievalError(f"MongoDB Atlas query failed: {e}")
