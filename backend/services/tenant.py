"""Server-side business-ID to Qdrant collection resolution for the backend.

This is the single backend-facing tenant-resolution primitive. It reuses
``ingestion.config.BUSINESS_COLLECTIONS`` and ``resolve_collection`` as the
single source of truth so business-to-collection mapping is defined in one
place and shared by ingestion and the backend.

The client sends only a public ``business_id`` slug, never a Qdrant
collection name. Unknown or invalid business IDs raise
``UnknownBusinessError`` before any cloud call is made, so a caller can
never point retrieval at another business's collection.
"""

from __future__ import annotations

from typing import Mapping

from ingestion.config import BUSINESS_COLLECTIONS, resolve_collection


class UnknownBusinessError(ValueError):
    """Raised when a business ID is unknown, missing, or invalid."""

    def __init__(self, business_id: object) -> None:
        self.business_id = business_id
        super().__init__(f"Unknown business ID: {business_id!r}")


def resolve_business_collection(
    business_id: object, mapping: Mapping[str, str] | None = None
) -> str:
    """Resolve a public business ID to its Qdrant collection name.

    Validates that ``business_id`` is a non-empty string (whitespace-only
    values are rejected) before delegating to ``ingestion.config``. Raises
    ``UnknownBusinessError`` for invalid or unknown IDs so the API layer
    can map them to safe HTTP errors without exposing ingestion internals.
    """
    registry = mapping if mapping is not None else BUSINESS_COLLECTIONS

    if not isinstance(business_id, str) or isinstance(business_id, bool):
        raise UnknownBusinessError(business_id)
    if not business_id or not business_id.strip():
        raise UnknownBusinessError(business_id)

    try:
        return resolve_collection(business_id, registry)
    except ValueError as exc:
        raise UnknownBusinessError(business_id) from exc
