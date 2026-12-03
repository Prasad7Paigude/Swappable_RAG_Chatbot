"""Qdrant Cloud storage for RAG vectors using the REST API.

Provides safe collection creation/validation, deterministic point upserts,
and paginated stale-point reconciliation. Never deletes or recreates a
collection automatically; never deletes points before a replacement upsert
succeeds.
"""

from __future__ import annotations

import os
import uuid
from typing import Iterable

import httpx

QDRANT_URL_ENV = "QDRANT_URL"
QDRANT_API_KEY_ENV = "QDRANT_API_KEY"

DEFAULT_VECTOR_SIZE = 768
DEFAULT_DISTANCE = "Cosine"


class QdrantError(RuntimeError):
    """Raised when a Qdrant request fails or returns invalid data."""


def make_point_id(business_id: str, source_id: str, chunk_index: int) -> str:
    """Return a deterministic UUID5 point ID for a document chunk.

    The same business ID + source ID + chunk index always yields the same ID,
    so re-ingestion upserts (overwrites) existing points instead of
    duplicating them.
    """
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{business_id}:{source_id}:{chunk_index}"))


class QdrantStore:
    """Client for Qdrant collections via REST API."""

    def __init__(
        self,
        qdrant_url: str | None = None,
        api_key: str | None = None,
        vector_size: int = DEFAULT_VECTOR_SIZE,
        distance: str = DEFAULT_DISTANCE,
        timeout: float = 60.0,
    ) -> None:
        self.qdrant_url = (qdrant_url or os.environ.get(QDRANT_URL_ENV, "")).rstrip("/")
        self.api_key = api_key or os.environ.get(QDRANT_API_KEY_ENV, "")
        self.vector_size = vector_size
        self.distance = distance
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        return {
            "api-key": self.api_key,
            "Content-Type": "application/json",
        }

    def _collection_url(self, collection_name: str) -> str:
        return f"{self.qdrant_url}/collections/{collection_name}"

    def _points_url(self, collection_name: str) -> str:
        return f"{self._collection_url(collection_name)}/points"

    def _request(self, method: str, url: str, json: dict | None = None) -> dict:
        try:
            response = httpx.request(
                method, url, headers=self._headers(), json=json, timeout=self.timeout
            )
        except httpx.RequestError as exc:
            raise QdrantError(f"Connection error: {type(exc).__name__}") from exc
        try:
            data = response.json()
        except ValueError:
            data = {}
        if not isinstance(data, dict):
            data = {}
        # Always record the HTTP status code so callers can distinguish
        # success (2xx) from failure without relying on response body shape.
        data["_status_code"] = response.status_code
        return data

    def _status(self, data: dict) -> int | None:
        return data.get("_status_code") if isinstance(data, dict) else None

    def collection_exists(self, collection_name: str) -> bool:
        """Return True if the collection exists (GET returns 200)."""
        data = self._request("GET", self._collection_url(collection_name))
        status = self._status(data)
        if status is not None:
            return status == 200
        return isinstance(data, dict) and data.get("result") is not None

    def ensure_collection(self, collection_name: str) -> str:
        """Ensure the collection exists with the configured vector size/distance.

        If it does not exist, creates it. If it exists, validates dimensions
        and distance and raises on mismatch. Never deletes or recreates
        automatically. Returns "created" or "validated".
        """
        data = self._request("GET", self._collection_url(collection_name))
        status = self._status(data)

        if status == 404 or (
            isinstance(data, dict)
            and data.get("result") is None
            and status not in (200, None)
        ):
            # Collection does not exist; create it.
            create_data = self._request(
                "PUT",
                self._collection_url(collection_name),
                json={"vectors": {"size": self.vector_size, "distance": self.distance}},
            )
            create_status = self._status(create_data)
            if create_status not in (200, 201):
                raise QdrantError(f"Create failed: HTTP {create_status}")
            return "created"

        if status == 200 or (
            isinstance(data, dict) and data.get("result") is not None
        ):
            result = data.get("result", {}) if isinstance(data, dict) else {}
            config = result.get("config", {}) if isinstance(result, dict) else {}
            params = config.get("params", {}) if isinstance(config, dict) else {}
            vectors = params.get("vectors", {}) if isinstance(params, dict) else {}
            size = vectors.get("size")
            distance = vectors.get("distance")
            if size != self.vector_size or distance != self.distance:
                raise QdrantError(
                    f"Collection {collection_name!r} has size={size}, distance={distance!r}; "
                    f"expected size={self.vector_size}, distance={self.distance}"
                )
            return "validated"

        raise QdrantError(f"Unexpected status checking collection: HTTP {status}")

    def upsert_points(self, collection_name: str, points: Iterable[dict]) -> int:
        """Upsert points (id, vector, payload) into the collection.

        Returns the number of points upserted.
        """
        point_list = list(points)
        if not point_list:
            return 0
        data = self._request(
            "PUT",
            self._points_url(collection_name),
            json={"points": point_list},
        )
        status = self._status(data)
        if status not in (200, 201):
            raise QdrantError(f"Upsert failed: HTTP {status}")
        return len(point_list)

    def scroll_points(self, collection_name: str, business_id: str) -> list[str]:
        """Scroll all points in the collection and return IDs for the target business.

        Paginates through all points using next_page_offset. Filters to points
        whose payload.business_id matches the target business, so stale-point
        reconciliation never touches another business's points.
        """
        ids: list[str] = []
        offset = None
        limit = 100
        while True:
            body: dict = {"limit": limit, "with_payload": True, "with_vector": False}
            if offset is not None:
                body["offset"] = offset
            data = self._request(
                "POST",
                f"{self._collection_url(collection_name)}/points/scroll",
                json=body,
            )
            result = data.get("result", {}) if isinstance(data, dict) else {}
            points = result.get("points", []) if isinstance(result, dict) else []
            for point in points:
                payload = point.get("payload", {}) if isinstance(point, dict) else {}
                if payload.get("business_id") == business_id:
                    point_id = point.get("id")
                    if point_id is not None:
                        ids.append(str(point_id))
            next_offset = result.get("next_page_offset") if isinstance(result, dict) else None
            if not next_offset:
                break
            offset = next_offset
        return ids

    def delete_points(self, collection_name: str, point_ids: Iterable[str]) -> int:
        """Delete points by ID. Returns the number of points deleted."""
        id_list = [str(i) for i in point_ids]
        if not id_list:
            return 0
        data = self._request(
            "POST",
            f"{self._collection_url(collection_name)}/points/delete",
            json={"points": id_list, "wait": True},
        )
        status = self._status(data)
        if status not in (200, 202):
            raise QdrantError(f"Delete failed: HTTP {status}")
        return len(id_list)
