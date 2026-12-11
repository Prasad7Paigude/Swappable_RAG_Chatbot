"""Embedding service for Cloudflare Workers AI BGE Base with CLS pooling.

Generates embeddings for text chunks using the Workers AI REST API.
Reads credentials from environment variables only; never logs or prints
them. Validates response shape, vector count, and dimensions so an
incompatible embedding space is never written to Qdrant.
"""

from __future__ import annotations

import os
from typing import Iterable, List

import httpx

DEFAULT_BATCH_SIZE = 16

EMBEDDING_MODEL_ENV = "EMBEDDING_MODEL"
EMBEDDING_DIMENSIONS_ENV = "EMBEDDING_DIMENSIONS"
EMBEDDING_POOLING_ENV = "EMBEDDING_POOLING"
CLOUDFLARE_API_TOKEN_ENV = "CLOUDFLARE_API_TOKEN"
CLOUDFLARE_ACCOUNT_ID_ENV = "CLOUDFLARE_ACCOUNT_ID"

DEFAULT_EMBEDDING_MODEL = "@cf/baai/bge-base-en-v1.5"
DEFAULT_EMBEDDING_DIMENSIONS = 768
DEFAULT_EMBEDDING_POOLING = "cls"


class EmbeddingError(RuntimeError):
    """Raised when an embedding request fails or returns invalid data."""


class EmbeddingService:
    """Client for Cloudflare Workers AI text embeddings."""

    def __init__(
        self,
        api_token: str | None = None,
        account_id: str | None = None,
        model: str | None = None,
        dimensions: int | None = None,
        pooling: str | None = None,
        batch_size: int = DEFAULT_BATCH_SIZE,
        timeout: float = 60.0,
    ) -> None:
        self.api_token = api_token or os.environ.get(CLOUDFLARE_API_TOKEN_ENV, "")
        self.account_id = account_id or os.environ.get(CLOUDFLARE_ACCOUNT_ID_ENV, "")
        self.model = model or os.environ.get(EMBEDDING_MODEL_ENV, DEFAULT_EMBEDDING_MODEL)
        self.dimensions = dimensions or int(
            os.environ.get(EMBEDDING_DIMENSIONS_ENV, DEFAULT_EMBEDDING_DIMENSIONS)
        )
        self.pooling = pooling or os.environ.get(EMBEDDING_POOLING_ENV, DEFAULT_EMBEDDING_POOLING)
        self.batch_size = max(1, batch_size)
        self.timeout = timeout
        self._base_url = (
            f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        if not self.api_token:
            raise EmbeddingError(f"Missing environment variable: {CLOUDFLARE_API_TOKEN_ENV}")
        if not self.account_id:
            raise EmbeddingError(f"Missing environment variable: {CLOUDFLARE_ACCOUNT_ID_ENV}")
        payload = {"text": texts, "pooling": self.pooling}
        try:
            response = httpx.post(
                self._base_url, headers=self._headers(), json=payload, timeout=self.timeout
            )
        except httpx.RequestError as exc:
            raise EmbeddingError(f"Connection error: {type(exc).__name__}") from exc
        if response.status_code == 429:
            raise EmbeddingError("Provider rate-limited: HTTP 429")
        if response.status_code != 200:
            raise EmbeddingError(f"HTTP {response.status_code}")
        try:
            data = response.json()
        except ValueError as exc:
            raise EmbeddingError("Response is not valid JSON") from exc
        result = data.get("result", {}) if isinstance(data, dict) else {}
        vectors = result.get("data", []) if isinstance(result, dict) else []
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            got = len(vectors) if isinstance(vectors, list) else type(vectors).__name__
            raise EmbeddingError(f"Expected {len(texts)} vectors, got {got}")
        validated: List[List[float]] = []
        for index, vector in enumerate(vectors):
            if not isinstance(vector, list) or len(vector) != self.dimensions:
                got = len(vector) if isinstance(vector, list) else "invalid"
                raise EmbeddingError(
                    f"Vector {index} has {got} dimensions, expected {self.dimensions}"
                )
            validated.append([float(v) for v in vector])
        return validated

    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        """Embed an iterable of texts in bounded batches.

        Returns vectors in the same order as the input texts. A single
        request never contains more than ``batch_size`` texts.
        """
        text_list = list(texts)
        if not text_list:
            return []
        vectors: List[List[float]] = []
        for start in range(0, len(text_list), self.batch_size):
            batch = text_list[start : start + self.batch_size]
            vectors.extend(self._embed_batch(batch))
        return vectors

    def embed_text(self, text: str) -> List[float]:
        """Embed a single text and return its vector."""
        return self.embed_texts([text])[0]
