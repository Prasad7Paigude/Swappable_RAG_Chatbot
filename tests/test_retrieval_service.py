"""Tests for ingestion.retrieval_service using mocked dependencies.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from ingestion.config import BUSINESS_COLLECTIONS
from ingestion.embedding_service import EmbeddingError, EmbeddingService
from ingestion.qdrant_store import QdrantError, QdrantStore
from ingestion.retrieval_service import (
    DEFAULT_TOP_K,
    RetrievedChunk,
    RetrievalError,
    RetrievalService,
)


def _make_chunk(
    content="content",
    source_filename="a.md",
    source_title="Title A",
    source_id="src-a",
    chunk_index=0,
    score=0.9,
):
    return RetrievedChunk(
        content=content,
        source_filename=source_filename,
        source_title=source_title,
        source_id=source_id,
        chunk_index=chunk_index,
        score=score,
    )


class TestRetrievedChunk(unittest.TestCase):
    def test_fields_and_defaults(self):
        chunk = _make_chunk()
        self.assertEqual(chunk.content, "content")
        self.assertEqual(chunk.source_filename, "a.md")
        self.assertEqual(chunk.source_title, "Title A")
        self.assertEqual(chunk.source_id, "src-a")
        self.assertEqual(chunk.chunk_index, 0)
        self.assertEqual(chunk.score, 0.9)

    def test_is_frozen(self):
        chunk = _make_chunk()
        with self.assertRaises(Exception):
            chunk.content = "changed"


class TestRetrievalServiceInit(unittest.TestCase):
    def test_stores_services(self):
        embed = EmbeddingService(api_token="tok", account_id="acct")
        qdrant = QdrantStore(qdrant_url="http://q.example", api_key="key")
        service = RetrievalService(embed, qdrant)
        self.assertIs(service.embedding_service, embed)
        self.assertIs(service.qdrant_store, qdrant)


class TestRetrieveSuccess(unittest.TestCase):
    def setUp(self):
        self.embed = EmbeddingService(api_token="tok", account_id="acct")
        self.qdrant = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.service = RetrievalService(self.embed, self.qdrant)
        self.embed_patcher = patch.object(
            EmbeddingService, "embed_text", return_value=[0.1] * 768
        )
        self.request_patcher = patch.object(QdrantStore, "_request")
        self.mock_embed = self.embed_patcher.start()
        self.mock_request = self.request_patcher.start()
        self.mock_request.return_value = {
            "_status_code": 200,
            "result": {
                "points": [
                    {
                        "id": "pid-1",
                        "score": 0.92,
                        "payload": {
                            "business_id": "home-services",
                            "source_filename": "a.md",
                            "source_title": "Title A",
                            "source_id": "src-a",
                            "chunk_index": 0,
                            "content": "chunk content a",
                        },
                    },
                    {
                        "id": "pid-2",
                        "score": 0.85,
                        "payload": {
                            "business_id": "home-services",
                            "source_filename": "b.txt",
                            "source_title": "B",
                            "source_id": "src-b",
                            "chunk_index": 1,
                            "content": "chunk content b",
                        },
                    },
                ]
            },
        }

    def tearDown(self):
        self.embed_patcher.stop()
        self.request_patcher.stop()

    def test_returns_chunks_with_metadata_and_scores(self):
        chunks = self.service.retrieve("emergency plumbing", "home-services", top_k=5)
        self.assertEqual(len(chunks), 2)
        self.assertIsInstance(chunks[0], RetrievedChunk)
        self.assertEqual(chunks[0].content, "chunk content a")
        self.assertEqual(chunks[0].source_filename, "a.md")
        self.assertEqual(chunks[0].source_title, "Title A")
        self.assertEqual(chunks[0].source_id, "src-a")
        self.assertEqual(chunks[0].chunk_index, 0)
        self.assertEqual(chunks[0].score, 0.92)
        self.assertEqual(chunks[1].content, "chunk content b")
        self.assertEqual(chunks[1].score, 0.85)

    def test_embedding_called_with_query(self):
        self.service.retrieve("emergency plumbing", "home-services")
        self.mock_embed.assert_called_once_with("emergency plumbing")

    def test_default_top_k_is_five(self):
        self.service.retrieve("q", "home-services")
        _, kwargs = self.mock_request.call_args
        self.assertEqual(kwargs["json"]["limit"], DEFAULT_TOP_K)

    def test_request_uses_resolved_collection(self):
        self.service.retrieve("q", "home-services")
        _, kwargs = self.mock_request.call_args
        url = kwargs["url"] if "url" in kwargs else self.mock_request.call_args[0][1]
        self.assertIn("/collections/home_services/points/query", url)
        self.assertNotIn("/collections/unknown/points/query", url)

    def test_request_body_shape(self):
        self.service.retrieve("q", "home-services", top_k=3)
        _, kwargs = self.mock_request.call_args
        body = kwargs["json"]
        self.assertEqual(body["query"], [0.1] * 768)
        self.assertEqual(body["limit"], 3)
        self.assertTrue(body["with_payload"])
        self.assertFalse(body["with_vector"])


class TestRetrieveErrors(unittest.TestCase):
    def setUp(self):
        self.embed = EmbeddingService(api_token="tok", account_id="acct")
        self.qdrant = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.service = RetrievalService(self.embed, self.qdrant)
        self.embed_patcher = patch.object(
            EmbeddingService, "embed_text", return_value=[0.1] * 768
        )
        self.request_patcher = patch.object(QdrantStore, "_request")
        self.mock_embed = self.embed_patcher.start()
        self.mock_request = self.request_patcher.start()

    def tearDown(self):
        self.embed_patcher.stop()
        self.request_patcher.stop()

    def test_empty_query_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("", "home-services")

    def test_whitespace_query_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("   \n\t ", "home-services")

    def test_non_string_query_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve(None, "home-services")  # type: ignore[arg-type]

    def test_top_k_zero_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("q", "home-services", top_k=0)

    def test_top_k_negative_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("q", "home-services", top_k=-3)

    def test_top_k_float_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("q", "home-services", top_k=2.5)

    def test_top_k_bool_raises(self):
        with self.assertRaises(RetrievalError):
            self.service.retrieve("q", "home-services", top_k=True)

    def test_unknown_business_id_no_cloud_calls(self):
        with self.assertRaises(ValueError):
            self.service.retrieve("q", "unknown-biz")
        self.mock_embed.assert_not_called()
        self.mock_request.assert_not_called()

    def test_embedding_error_propagates(self):
        self.mock_embed.side_effect = EmbeddingError("embed failed")
        with self.assertRaises(EmbeddingError):
            self.service.retrieve("q", "home-services")
        self.mock_request.assert_not_called()

    def test_qdrant_error_propagates(self):
        self.mock_request.return_value = {"_status_code": 500, "result": {}}
        with self.assertRaises(QdrantError):
            self.service.retrieve("q", "home-services")


class TestRetrieveEmptyResults(unittest.TestCase):
    def setUp(self):
        self.embed = EmbeddingService(api_token="tok", account_id="acct")
        self.qdrant = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.service = RetrievalService(self.embed, self.qdrant)
        self.embed_patcher = patch.object(
            EmbeddingService, "embed_text", return_value=[0.1] * 768
        )
        self.request_patcher = patch.object(QdrantStore, "_request")
        self.mock_embed = self.embed_patcher.start()
        self.mock_request = self.request_patcher.start()

    def tearDown(self):
        self.embed_patcher.stop()
        self.request_patcher.stop()

    def test_empty_points_returns_empty_list(self):
        self.mock_request.return_value = {
            "_status_code": 200,
            "result": {"points": []},
        }
        chunks = self.service.retrieve("q", "home-services")
        self.assertEqual(chunks, [])

    def test_missing_points_key_returns_empty_list(self):
        self.mock_request.return_value = {"_status_code": 200, "result": {}}
        chunks = self.service.retrieve("q", "home-services")
        self.assertEqual(chunks, [])


class TestCrossBusinessIsolation(unittest.TestCase):
    def setUp(self):
        self.embed = EmbeddingService(api_token="tok", account_id="acct")
        self.qdrant = QdrantStore(qdrant_url="http://q.example", api_key="key")
        self.service = RetrievalService(self.embed, self.qdrant)
        self.embed_patcher = patch.object(
            EmbeddingService, "embed_text", return_value=[0.1] * 768
        )
        self.request_patcher = patch.object(QdrantStore, "_request")
        self.mock_embed = self.embed_patcher.start()
        self.mock_request = self.request_patcher.start()
        self.mock_request.return_value = {
            "_status_code": 200,
            "result": {"points": []},
        }

    def tearDown(self):
        self.embed_patcher.stop()
        self.request_patcher.stop()

    def test_home_services_uses_home_services_collection(self):
        self.service.retrieve("q", "home-services")
        url = self.mock_request.call_args[0][1]
        self.assertIn("/collections/home_services/points/query", url)

    def test_only_registered_businesses_can_be_queried(self):
        # registry contains only home-services; others fail before any call.
        for bid in ["restaurant", "cake_shop", "boutique_hotel", "unknown"]:
            with self.assertRaises(ValueError):
                self.service.retrieve("q", bid)
        self.mock_embed.assert_not_called()
        self.mock_request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
