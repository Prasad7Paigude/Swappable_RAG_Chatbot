"""Tests for ingestion.embedding_service using mocked httpx responses.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from ingestion.embedding_service import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_EMBEDDING_DIMENSIONS,
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_EMBEDDING_POOLING,
    EmbeddingError,
    EmbeddingService,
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


class _RecordingPost:
    """Captures httpx.post calls and returns configured responses."""

    def __init__(self, response):
        self.response = response
        self.calls = []  # list of {"url", "json", "headers", "timeout"}

    def __call__(self, url, headers=None, json=None, timeout=None):
        self.calls.append(
            {"url": url, "json": json, "headers": headers, "timeout": timeout}
        )
        return self.response


class TestEmbeddingServiceInit(unittest.TestCase):
    def test_defaults_from_constants(self):
        service = EmbeddingService(api_token="tok", account_id="acct")
        self.assertEqual(service.model, DEFAULT_EMBEDDING_MODEL)
        self.assertEqual(service.dimensions, DEFAULT_EMBEDDING_DIMENSIONS)
        self.assertEqual(service.pooling, DEFAULT_EMBEDDING_POOLING)
        self.assertEqual(service.batch_size, DEFAULT_BATCH_SIZE)
        self.assertIn("@cf/baai/bge-base-en-v1.5", service._base_url)
        self.assertIn("acct", service._base_url)

    def test_missing_token_raises(self):
        service = EmbeddingService(api_token="", account_id="acct")
        with self.assertRaises(EmbeddingError) as ctx:
            service._embed_batch(["hello"])
        self.assertIn("CLOUDFLARE_API_TOKEN", str(ctx.exception))

    def test_missing_account_raises(self):
        service = EmbeddingService(api_token="tok", account_id="")
        with self.assertRaises(EmbeddingError) as ctx:
            service._embed_batch(["hello"])
        self.assertIn("CLOUDFLARE_ACCOUNT_ID", str(ctx.exception))


class TestEmbedBatch(unittest.TestCase):
    def setUp(self):
        self.service = EmbeddingService(api_token="tok", account_id="acct")
        self.post = _RecordingPost(
            _make_response(json_data={"result": {"data": [[0.1] * 768]}})
        )
        self.patcher = patch("ingestion.embedding_service.httpx.post", self.post)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_returns_768_d_vectors_in_order(self):
        self.post.response = _make_response(
            json_data={"result": {"data": [[0.1] * 768, [0.2] * 768]}}
        )
        vectors = self.service._embed_batch(["alpha", "beta"])
        self.assertEqual(len(vectors), 2)
        self.assertEqual(len(vectors[0]), DEFAULT_EMBEDDING_DIMENSIONS)
        self.assertEqual(len(vectors[1]), DEFAULT_EMBEDDING_DIMENSIONS)
        self.assertEqual(vectors[0], [0.1] * DEFAULT_EMBEDDING_DIMENSIONS)

    def test_sends_cls_pooling(self):
        self.service._embed_batch(["hello"])
        self.assertEqual(self.post.calls[0]["json"]["pooling"], DEFAULT_EMBEDDING_POOLING)

    def test_model_in_url(self):
        self.service._embed_batch(["hello"])
        self.assertIn(DEFAULT_EMBEDDING_MODEL, self.post.calls[0]["url"])

    def test_validates_vector_count(self):
        with self.assertRaises(EmbeddingError):
            self.service._embed_batch(["alpha", "beta"])  # 2 texts, 1 vector => error

    def test_validates_each_dimension(self):
        self.post.response = _make_response(
            json_data={"result": {"data": [[0.1] * 512, [0.2] * 512]}}
        )
        with self.assertRaises(EmbeddingError):
            self.service._embed_batch(["alpha", "beta"])

    def test_http_error_raises(self):
        self.post.response = _make_response(status_code=500)
        with self.assertRaises(EmbeddingError):
            self.service._embed_batch(["hello"])

    def test_rate_limited_429_is_distinguishable(self):
        """HTTP 429 from Workers AI becomes a distinguishable EmbeddingError."""
        self.post.response = _make_response(status_code=429)
        with self.assertRaises(EmbeddingError) as ctx:
            self.service._embed_batch(["hello"])
        self.assertIn("rate-limited", str(ctx.exception))
        self.assertIn("HTTP 429", str(ctx.exception))

    def test_malformed_json_raises(self):
        self.post.response = _make_response(exc=ValueError("bad json"))
        with self.assertRaises(EmbeddingError):
            self.service._embed_batch(["hello"])

    def test_empty_result_data_raises(self):
        self.post.response = _make_response(json_data={"result": {}})
        with self.assertRaises(EmbeddingError):
            self.service._embed_batch(["hello"])


class TestEmbedTextsBatching(unittest.TestCase):
    def setUp(self):
        self.service = EmbeddingService(api_token="tok", account_id="acct", batch_size=2)
        self.post = _RecordingPost(
            _make_response(json_data={"result": {"data": [[0.1] * 768]}})
        )
        self.patcher = patch("ingestion.embedding_service.httpx.post", self.post)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_bounded_batches(self):
        # batch_size=2, 3 texts => two calls: [t1, t2] and [t3]
        captured = []

        def make_batch_response(url, headers=None, json=None, timeout=None):
            captured.append({"json": json})
            n = len(json["text"]) if json else 0
            return _make_response(
                json_data={
                    "result": {
                        "data": [[0.1] * DEFAULT_EMBEDDING_DIMENSIONS] * n
                    }
                }
            )

        with patch(
            "ingestion.embedding_service.httpx.post", side_effect=make_batch_response
        ):
            vectors = self.service.embed_texts(["t1", "t2", "t3"])
        self.assertEqual(len(vectors), 3)
        self.assertEqual(len(captured), 2)
        self.assertEqual(len(captured[0]["json"]["text"]), 2)
        self.assertEqual(len(captured[1]["json"]["text"]), 1)

    def test_empty_input(self):
        self.assertEqual(self.service.embed_texts([]), [])

    def test_embed_text_single(self):
        self.post.response = _make_response(
            json_data={"result": {"data": [[0.5] * 768]}}
        )
        vector = self.service.embed_text("single")
        self.assertEqual(len(vector), DEFAULT_EMBEDDING_DIMENSIONS)
        self.assertEqual(vector, [0.5] * DEFAULT_EMBEDDING_DIMENSIONS)
