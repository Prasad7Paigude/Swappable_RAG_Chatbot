"""Shared server-side business-ID to Qdrant collection registry.

This is the single source of truth for mapping public business slugs to
Qdrant collection names. It is intentionally dependency-light (standard
library only) so it can be imported by both the standalone ingestion command
and the backend without pulling in web/framework dependencies.

Only `home-services` is registered for this release. Additional businesses
are added here by operators; no preset mappings are included.
"""

from __future__ import annotations

from typing import Mapping

# Single shared registry: public business slug -> Qdrant collection name.
BUSINESS_COLLECTIONS: Mapping[str, str] = {
    "home-services": "home_services",
}


def resolve_collection(business_id: str, mapping: Mapping[str, str] | None = None) -> str:
    """Resolve a business ID to its Qdrant collection name.

    Raises ValueError for unknown business IDs so callers fail fast before
    making any cloud calls. Never accepts or trusts client-supplied
    collection names; the mapping is owned server-side.
    """
    registry = mapping if mapping is not None else BUSINESS_COLLECTIONS
    if business_id not in registry:
        raise ValueError(f"Unknown business ID: {business_id!r}")
    return registry[business_id]
