"""Chat endpoint orchestration for the swappable RAG chatbot engine.

Thin business-logic layer for ``POST /api/v1/chat``. Wires together the
existing tenant resolution, retrieval, and answer-generation services,
enforces server-side business isolation, and returns a serializable response
dict.

No retrieval, embedding, or answer-generation logic is duplicated here;
all external calls go through the existing service classes.
"""

from __future__ import annotations

import logging
import os
import re
import uuid
from typing import Any, Dict, List, Optional

from backend.services.tenant import UnknownBusinessError, resolve_business_collection
from ingestion.answer_service import (
    AnswerError,
    AnswerService,
    GeneratedAnswer,
    validate_currency_claims,
)
from ingestion.config import BUSINESS_COLLECTIONS
from ingestion.embedding_service import EmbeddingError, EmbeddingService
from ingestion.qdrant_store import QdrantError, QdrantStore
from ingestion.retrieval_service import RetrievalError, RetrievalService

MAX_HISTORY = 6


def _safe_error_category(exc: BaseException) -> str:
    """Return a safe error category for logging, never leaking secret text.

    The exception message may contain credentials or upstream internals (for
    example a test-injected ``QdrantError("API key sk-12345 leaked")``), so we
    derive a category from it internally and log only the category, never the
    raw message.
    """
    text = str(exc).lower()
    if "429" in text or "rate-limited" in text or "rate limit" in text:
        return "rate_limit"
    if "connection" in text or "timeout" in text or "timed out" in text:
        return "connection_timeout"
    if (
        "api key" in text
        or "missing api key" in text
        or "authentication" in text
        or "unauthorized" in text
        or "401" in text
        or "403" in text
    ):
        return "authentication"
    # Expose the upstream HTTP status code (for non-2xx provider responses)
    # so failed requests can be correlated with provider dashboards. Status
    # codes are not secrets.
    status_match = re.search(r"http (\d{3})", text)
    if status_match:
        return f"upstream_http_{status_match.group(1)}"
    return "upstream_failure"

logger = logging.getLogger(__name__)


class ChatError(Exception):
    """Raised for chat-level failures that should become safe HTTP errors."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(message)


def _instantiate_services() -> tuple[EmbeddingService, QdrantStore, RetrievalService, AnswerService]:
    """Build the RAG service chain from environment configuration.

    Credentials and provider/model selection are read from environment
    variables only; no cloud calls are made during construction.
    Groq is the default provider unless DEFAULT_LLM_PROVIDER is set.
    """
    embedding_service = EmbeddingService()
    qdrant_store = QdrantStore()
    retrieval_service = RetrievalService(embedding_service, qdrant_store)
    answer_service = AnswerService(
        groq_api_key=os.environ.get("GROQ_API_KEY", ""),
        openrouter_api_key=os.environ.get("OPENROUTER_API_KEY", ""),
        default_provider=os.environ.get("DEFAULT_LLM_PROVIDER", "groq"),
        default_model=os.environ.get("DEFAULT_LLM_MODEL"),
    )
    return embedding_service, qdrant_store, retrieval_service, answer_service


def handle_chat(
    business_id: str,
    message: str,
    history: Optional[List[Dict[str, str]]] = None,
    *,
    retrieval_service: RetrievalService | None = None,
    answer_service: AnswerService | None = None,
) -> Dict[str, Any]:
    """Run the full chat flow for one business-scoped request.

    Returns a dict with ``answer``, ``sources`` (list of ``{"title"}``), and
    ``request_id``. Raises :class:`ChatError` on known service failures so
    the HTTP layer can map them to safe status codes.

    Unknown business IDs are rejected before any service is instantiated or
    any cloud call is made.
    """
    # Resolve the tenant server-side before any service instantiation or
    # cloud call. The client supplies only a public business slug, never a
    # Qdrant collection name.
    try:
        resolve_business_collection(business_id, BUSINESS_COLLECTIONS)
    except UnknownBusinessError as exc:
        raise ChatError(400, f"Unknown or invalid business ID: {exc.business_id!r}") from exc

    # Defensive message validation (the route also validates).
    if not isinstance(message, str) or not message.strip():
        raise ChatError(400, "Message must be a non-empty string")

    # Truncate history to the most recent MAX_HISTORY entries (defensive;
    # the route rejects more than six with HTTP 422 before reaching here).
    effective_history = list(history or [])[-MAX_HISTORY:]

    # Use injected services when provided (for testing); otherwise instantiate
    # from environment configuration. No cloud calls happen here.
    if retrieval_service is None or answer_service is None:
        _, _, default_retrieval, default_answer = _instantiate_services()
        if retrieval_service is None:
            retrieval_service = default_retrieval
        if answer_service is None:
            answer_service = default_answer

    request_id = str(uuid.uuid4())

    # Retrieve only from the resolved business collection (tenant isolation).
    try:
        chunks = retrieval_service.retrieve(message, business_id)
    except (RetrievalError, QdrantError, EmbeddingError) as exc:
        logger.warning(
            "chat_failure request_id=%s stage=retrieval error_category=%s",
            request_id,
            _safe_error_category(exc),
        )
        raise ChatError(502, "Unable to retrieve information") from exc

    # Generate a grounded answer from retrieved content.
    try:
        generated = answer_service.generate(message, chunks, history=effective_history)
    except AnswerError as exc:
        provider = getattr(answer_service, "default_provider", None)
        provider_str = provider if isinstance(provider, str) else "unknown"
        logger.warning(
            "chat_failure request_id=%s stage=generation provider=%s error_category=%s",
            request_id,
            provider_str,
            _safe_error_category(exc),
        )
        raise ChatError(502, "Unable to generate answer") from exc

    # Currency validation runs on every generated answer, including
    # refusals. A refusal passes naturally because REFUSAL_TEXT contains
    # no currency claim.
    if not validate_currency_claims(
        generated.answer, chunks
    ):
        logger.warning(
            "chat_failure request_id=%s stage=currency_validation error=validation_failed",
            request_id,
        )
        raise ChatError(502, "Unable to validate answer")

    sources = [{"title": title} for title in (generated.sources or [])]
    return {
        "answer": generated.answer,
        "sources": sources,
        "request_id": request_id,
    }
