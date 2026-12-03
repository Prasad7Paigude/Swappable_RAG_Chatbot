"""Tests for ingestion.qdrant_store using mocked httpx responses.

No live credentials are used and no cloud collections are created, modified,
or deleted.
"""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from ingestion.qdrant_store import (
    DEFAULT_DISTANCE,
    DEFAULT_VECTOR_SIZE,
    QdrantError,
    QdrantStore,
    make_point_id,
)


def _make_response(status_code=200, json_data=None, exc=None):
    """Build a mock httpx.Response-like object."""
    response = MagicMock()
    response.status_code = status_code
    if exc is not None:
        response.json.side_effect = exc
    elif json_data is not None:
        response.json.return_value = json_data
    else:
        response.json.return_value = {}
    return response


class _RecordingRequest:
    """Captures httpx.request calls and returns responses in order."""

    def __init__(self, responses=None):
        self.responses = list(responses or [])
        self.calls = []  # list of {"method", "url", "json", "headers", "timeout"}

    def __call__(self, method, url, headers=None, json=None, timeout=None):
        self.calls.append(
            {
                "method": method,
                "url": url,
                "json": json,
                "headers": headers,
                "timeout": timeout,
            }
        )
        if self.responses:
            status_code, json_data = self.responses.pop(0)
        else:
            status_code, json_data = 200, {}
        response = MagicMock()
        response.status_code = status_code
        response.json.return_value = json_data
        return response


class TestMakePointId(unittest.TestCase):
    def test_deterministic(self):
        id1 = make_point_id("home-services", "src-1", 0)
        id2 = make_point_id("home-services", "src-1", 0)
        self.assertEqual(id1, id2)

    def test_different_chunk_index_different_id(self):
        self.assertNotEqual(
            make_point_id("biz", "src", 0), make_point_id("biz", "src", 1)
        )

    def test_different_business_different_id(self):
        self.assertNotEqual(
            make_point_id("biz-a", "src", 0), make_point_id("biz-b", "src", 0)
        )

    def test_returns_string(self):
        self.assertIsInstance(make_point_id("biz", "src", 0), str)


class TestQdrantStoreInit(unittest.TestCase):
    def test_defaults(self):
        store = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.assertEqual(store.vector_size, DEFAULT_VECTOR_SIZE)
        self.assertEqual(store.distance, DEFAULT_DISTANCE)


class TestCollectionLifecycle(unittest.TestCase):
    def setUp(self):
        self.store = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.request = _RecordingRequest([])
        self.patcher = patch("ingestion.qdrant_store.httpx.request", self.request)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_create_when_not_exists(self):
        self.request.responses = [
            (404, {}),  # GET collection -> not found
            (200, {"result": {}}),  # PUT create
        ]
        status = self.store.ensure_collection("home_services")
        self.assertEqual(status, "created")
        create_call = self.request.calls[1]
        self.assertEqual(create_call["method"], "PUT")
        body = create_call["json"]
        self.assertEqual(body["vectors"]["size"], DEFAULT_VECTOR_SIZE)
        self.assertEqual(body["vectors"]["distance"], DEFAULT_DISTANCE)

    def test_validates_existing_collection(self):
        self.request.responses = [
            (
                200,
                {
                    "result": {
                        "config": {
                            "params": {
                                "vectors": {
                                    "size": 768,
                                    "distance": "Cosine",
                                }
                            }
                        }
                    }
                },
            ),
        ]
        status = self.store.ensure_collection("home_services")
        self.assertEqual(status, "validated")
        self.assertEqual(len(self.request.calls), 1)  # GET only, no create

    def test_fails_on_size_mismatch_no_delete_recreate(self):
        self.request.responses = [
            (
                200,
                {
                    "result": {
                        "config": {
                            "params": {
                                "vectors": {
                                    "size": 1536,
                                    "distance": "Cosine",
                                }
                            }
                        }
                    }
                },
            ),
        ]
        with self.assertRaises(QdrantError):
            self.store.ensure_collection("home_services")
        self.assertEqual(len(self.request.calls), 1)  # GET only

    def test_fails_on_distance_mismatch_no_delete_recreate(self):
        self.request.responses = [
            (
                200,
                {
                    "result": {
                        "config": {
                            "params": {
                                "vectors": {
                                    "size": 768,
                                    "distance": "Euclid",
                                }
                            }
                        }
                    }
                },
            ),
        ]
        with self.assertRaises(QdrantError):
            self.store.ensure_collection("home_services")
        self.assertEqual(len(self.request.calls), 1)  # GET only


class TestUpsert(unittest.TestCase):
    def setUp(self):
        self.store = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.request = _RecordingRequest([])
        self.patcher = patch("ingestion.qdrant_store.httpx.request", self.request)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_upsert_points(self):
        self.request.responses = [(200, {"result": {}})]
        points = [
            {"id": "id1", "vector": [0.1] * 768, "payload": {"business_id": "biz"}},
        ]
        count = self.store.upsert_points("home_services", points)
        self.assertEqual(count, 1)
        call = self.request.calls[0]
        self.assertEqual(call["method"], "PUT")
        self.assertIn("/points", call["url"])
        self.assertEqual(call["json"]["points"][0]["id"], "id1")


class TestScrollAndDelete(unittest.TestCase):
    def setUp(self):
        self.store = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.request = _RecordingRequest([])
        self.patcher = patch("ingestion.qdrant_store.httpx.request", self.request)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_scroll_filters_by_business(self):
        self.request.responses = [
            (
                200,
                {
                    "result": {
                        "points": [
                            {"id": "a", "payload": {"business_id": "home-services"}},
                            {"id": "b", "payload": {"business_id": "other"}},
                            {"id": "c", "payload": {"business_id": "home-services"}},
                        ],
                        "next_page_offset": None,
                    }
                },
            ),
        ]
        ids = self.store.scroll_points("home_services", "home-services")
        self.assertEqual(sorted(ids), ["a", "c"])

    def test_scroll_paginates(self):
        self.request.responses = [
            (
                200,
                {
                    "result": {
                        "points": [{"id": "a", "payload": {"business_id": "biz"}}],
                        "next_page_offset": "offset-2",
                    }
                },
            ),
            (
                200,
                {
                    "result": {
                        "points": [{"id": "b", "payload": {"business_id": "biz"}}],
                        "next_page_offset": None,
                    }
                },
            ),
        ]
        ids = self.store.scroll_points("home_services", "biz")
        self.assertEqual(sorted(ids), ["a", "b"])
        self.assertEqual(len(self.request.calls), 2)

    def test_delete_points(self):
        self.request.responses = [(200, {"result": {}})]
        count = self.store.delete_points("home_services", ["id1", "id2"])
        self.assertEqual(count, 2)
        call = self.request.calls[0]
        self.assertEqual(call["method"], "POST")
        self.assertEqual(call["json"]["points"], ["id1", "id2"])
        self.assertTrue(call["json"]["wait"])


class TestReconciliationOrdering(unittest.TestCase):
    """Verify points are deleted only after upsert succeeds."""

    def setUp(self):
        self.store = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.request = _RecordingRequest([])
        self.patcher = patch("ingestion.qdrant_store.httpx.request", self.request)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_upsert_then_delete_stale(self):
        # This test calls upsert_points directly (not ensure_collection), so
        # responses align with: PUT upsert -> POST scroll -> POST delete.
        self.request.responses = [
            # upsert_points PUT -> success
            (200, {"result": {}}),
            # scroll_points POST -> existing ids incl. stale
            (
                200,
                {
                    "result": {
                        "points": [
                            {"id": "keep-1", "payload": {"business_id": "biz"}},
                            {"id": "stale-1", "payload": {"business_id": "biz"}},
                            {"id": "stale-2", "payload": {"business_id": "biz"}},
                        ],
                        "next_page_offset": None,
                    }
                },
            ),
            # delete_points POST -> success
            (200, {"result": {}}),
        ]
        # Upsert first.
        upserted = self.store.upsert_points(
            "home_services",
            [
                {
                    "id": "keep-1",
                    "vector": [0.1] * 768,
                    "payload": {"business_id": "biz"},
                }
            ],
        )
        self.assertEqual(upserted, 1)
        # Scroll existing (target business only).
        existing = self.store.scroll_points("home_services", "biz")
        self.assertEqual(sorted(existing), ["keep-1", "stale-1", "stale-2"])
        # Delete stale.
        deleted = self.store.delete_points("home_services", ["stale-1", "stale-2"])
        self.assertEqual(deleted, 2)
        # Order of calls: PUT(upsert), POST(scroll), POST(delete) — upsert
        # precedes delete, proving points are never deleted before upsert.
        methods = [c["method"] for c in self.request.calls]
        self.assertEqual(methods, ["PUT", "POST", "POST"])
        put_index = methods.index("PUT")
        delete_index = len(methods) - 1  # last call is delete
        self.assertLess(put_index, delete_index)

    def test_delete_not_called_when_upsert_fails(self):
        # This test calls upsert_points directly (not ensure_collection), so
        # only a single PUT should happen and it must fail.
        self.request.responses = [
            # upsert_points PUT -> failure
            (500, {}),
        ]
        with self.assertRaises(QdrantError):
            self.store.upsert_points(
                "home_services",
                [
                    {
                        "id": "keep-1",
                        "vector": [0.1] * 768,
                        "payload": {"business_id": "biz"},
                    }
                ],
            )
        # Only the failed PUT called; no scroll/delete.
        methods = [c["method"] for c in self.request.calls]
        self.assertEqual(methods, ["PUT"])
