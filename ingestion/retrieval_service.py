"""Retrieval layer for the swappable RAG chatbot engine.

Embeds a user query using the same Workers AI BGE Base / CLS pooling /
768-dimensional configuration as ingestion, then searches only the Qdrant
collection resolved for the validated business ID. Returns the top matching
chunks with their source metadata and similarity scores.

Business isolation is guaranteed server-side: the caller supplies a public
business ID only, never a collection name. The business ID is resolved
through the shared registry in ``ingestion.config`` before any cloud call.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .config import BUSINESS_COLLECTIONS, resolve_collection
from .embedding_service import EmbeddingError, EmbeddingService
from .qdrant_store import QdrantError, QdrantStore

DEFAULT_TOP_K = 5


@dataclass(frozen=True)
class RetrievedChunk:
    """A single chunk returned by retrieval, with source metadata and score."""

    content: str
    source_filename: str
    source_title: str
    source_id: str
    chunk_index: int
    score: float


class RetrievalError(RuntimeError):
    """Raised for invalid retrieval input (e.g. empty query)."""


class RetrievalService:
    """Server-side retrieval scoped to a single business collection."""

    def __init__(
        self,
        embedding_service: EmbeddingService,
        qdrant_store: QdrantStore,
    ) -> None:
        self.embedding_service = embedding_service
        self.qdrant_store = qdrant_store

    def retrieve(
        self,
        query: str,
        business_id: str,
        top_k: int = DEFAULT_TOP_K,
    ) -> List[RetrievedChunk]:
        """Return the top ``top_k`` chunks most relevant to ``query``.

        The business ID is resolved to a collection through the shared
        registry before any cloud call, so unknown business IDs fail fast
        and a caller can never point retrieval at another business's
        collection.
        """
        if not isinstance(query, str) or not query.strip():
            raise RetrievalError("Query must be a non-empty string")
        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise RetrievalError("top_k must be a positive integer")

        # Resolve the business ID server-side before any cloud call.
        collection_name = resolve_collection(business_id, BUSINESS_COLLECTIONS)

        # Embed the query with the same configuration used at ingestion time.
        query_vector = self.embedding_service.embed_text(query)

        data = self.qdrant_store._request(
            "POST",
            f"{self.qdrant_store._collection_url(collection_name)}/points/query",
            json={
                "query": query_vector,
                "limit": top_k,
                "with_payload": True,
                "with_vector": False,
            },
        )
        status = self.qdrant_store._status(data)
        if status not in (200,):
            raise QdrantError(f"Search failed: HTTP {status}")

        result = data.get("result", {}) if isinstance(data, dict) else {}
        points = result.get("points", []) if isinstance(result, dict) else []
        if not isinstance(points, list):
            points = []

        chunks: List[RetrievedChunk] = []
        for point in points:
            if not isinstance(point, dict):
                continue
            payload = point.get("payload", {}) if isinstance(point, dict) else {}
            chunks.append(
                RetrievedChunk(
                    content=payload.get("content", ""),
                    source_filename=payload.get("source_filename", ""),
                    source_title=payload.get("source_title", ""),
                    source_id=payload.get("source_id", ""),
                    chunk_index=payload.get("chunk_index", 0),
                    score=point.get("score", 0.0),
                )
            )
        return chunks
