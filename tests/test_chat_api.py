"""Tests for the chat API endpoint and orchestration layer.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import os
import unittest
from typing import Any, Dict, List
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.services.chat import ChatError, _instantiate_services, _safe_error_category, handle_chat
from ingestion.answer_service import AnswerError
from ingestion.qdrant_store import QdrantError


def _make_chunk(
    content="content",
    source_filename="a.md",
    source_title="Title A",
    source_id="src-a",
    chunk_index=0,
    score=0.9,
):
    chunk = MagicMock()
    chunk.source_id = source_id
    chunk.source_filename = source_filename
    chunk.source_title = source_title
    chunk.content = content
    chunk.chunk_index = chunk_index
    chunk.score = score
    return chunk


def _make_generated(answer: str, sources: List[str]) -> MagicMock:
    gen = MagicMock()
    gen.answer = answer
    gen.sources = sources
    gen.provider = "groq"
    gen.model = "openai/gpt-oss-20b"
    return gen


class TestHandleChatOrchestration(unittest.TestCase):
    """Direct tests of handle_chat with injected mocks (no cloud calls)."""

    def _call(
        self,
        business_id="home-services",
        message="Do you offer emergency plumbing?",
        history=None,
        **services,
    ):
        return handle_chat(business_id, message, history, **services)

    def test_successful_answer_and_sources(self):
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Emergency plumbing is available 24 hours.", "emergency.md", "Emergency Policy", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated("Yes. Emergency plumbing is available.", ["Emergency Policy"])
        result = self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(result["answer"], "Yes. Emergency plumbing is available.")
        self.assertEqual(result["sources"], [{"title": "Emergency Policy"}])
        self.assertIsInstance(result["request_id"], str)
        retrieval.retrieve.assert_called_once_with("Do you offer emergency plumbing?", "home-services")

    def test_unknown_business_id_rejected_before_cloud_calls(self):
        retrieval = MagicMock()
        answer = MagicMock()
        with self.assertRaises(ChatError) as ctx:
            self._call(business_id="unknown-biz", retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 400)
        retrieval.retrieve.assert_not_called()
        answer.generate.assert_not_called()

    def test_empty_business_id_rejected_before_cloud_calls(self):
        retrieval = MagicMock()
        answer = MagicMock()
        with self.assertRaises(ChatError) as ctx:
            self._call(business_id="", retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 400)
        retrieval.retrieve.assert_not_called()

    def test_empty_message_rejected(self):
        retrieval = MagicMock()
        answer = MagicMock()
        with self.assertRaises(ChatError) as ctx:
            self._call(message="", retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 400)

    def test_retrieval_failure_returns_safe_502(self):
        retrieval = MagicMock()
        retrieval.retrieve.side_effect = QdrantError("search failed")
        answer = MagicMock()
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to retrieve information")
        answer.generate.assert_not_called()

    def test_provider_failure_returns_safe_502(self):
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [_make_chunk()]
        answer = MagicMock()
        answer.generate.side_effect = AnswerError("provider down")
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to generate answer")

    def test_empty_retrieval_produces_refusal_with_no_sources(self):
        retrieval = MagicMock()
        retrieval.retrieve.return_value = []
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "I couldn't find that information in the details I have. Please contact the business directly to confirm.",
            [],
        )
        result = self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(result["sources"], [])
        answer.generate.assert_called_once()
        _, kwargs = answer.generate.call_args
        self.assertIn("history", kwargs)

    def test_history_passed_to_answer_service(self):
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [_make_chunk()]
        answer = MagicMock()
        answer.generate.return_value = _make_generated("Answer.", ["T"])
        history = [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]
        self._call(history=history, retrieval_service=retrieval, answer_service=answer)
        _, kwargs = answer.generate.call_args
        self.assertEqual(kwargs["history"], history)

    def test_history_truncated_to_six(self):
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [_make_chunk()]
        answer = MagicMock()
        answer.generate.return_value = _make_generated("Answer.", ["T"])
        long_history = [{"role": "user", "content": f"msg {i}"} for i in range(10)]
        self._call(history=long_history, retrieval_service=retrieval, answer_service=answer)
        _, kwargs = answer.generate.call_args
        self.assertEqual(len(kwargs["history"]), 6)
        self.assertEqual(kwargs["history"][0]["content"], "msg 4")

    def test_supported_currency_claim_returns_normal_response(self):
        """Validated currency claim passes through normally."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "The tap replacement costs ₹499.", ["Pricing"]
        )
        result = self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(result["answer"], "The tap replacement costs ₹499.")
        self.assertEqual(result["sources"], [{"title": "Pricing"}])

    def test_unsupported_currency_claim_raises_502(self):
        """Unsupported currency amount in answer raises ChatError(502)."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "The tap replacement costs ₹1,499.", ["Pricing"]
        )
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to validate answer")

    def test_unsupported_currency_claim_no_misleading_sources(self):
        """Validation failure does not return the rejected answer's sources."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "The tap replacement costs ₹1,499.", ["Pricing"]
        )
        with self.assertRaises(ChatError):
            self._call(retrieval_service=retrieval, answer_service=answer)
        # If we reach here, no response was constructed — sources never leaked.

    def test_refusal_bypasses_currency_validation(self):
        """Refusal response (empty sources) bypasses validation unchanged."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "I couldn't find that information in the details I have. Please contact the business directly to confirm.",
            [],
        )
        result = self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(result["sources"], [])
        self.assertIn("contact the business", result["answer"])

    def test_currency_validation_runs_with_empty_sources(self):
        """Currency validator runs even when sources list is empty.
        Refusal passes naturally because REFUSAL_TEXT has no currency."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "I couldn't find that information in the details I have. Please contact the business directly to confirm.",
            [],
        )
        result = self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(result["sources"], [])
        self.assertIn("contact the business", result["answer"])

    def test_unsupported_currency_with_empty_sources_raises_502(self):
        """Unsupported currency amount fails even when sources list is empty."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [
            _make_chunk("Tap / Faucet Replacement ₹499.", "pricing.md", "Pricing", "s1"),
        ]
        answer = MagicMock()
        answer.generate.return_value = _make_generated(
            "The tap replacement costs ₹1,499.",
            [],
        )
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to validate answer")

    def test_currency_and_generation_failures_are_distinguishable(self):
        """Generation and currency-validation failures use distinct messages."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [_make_chunk()]

        # Generation failure → "Unable to generate answer".
        gen_answer = MagicMock()
        gen_answer.generate.side_effect = AnswerError("provider down")
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=gen_answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to generate answer")

        # Currency-validation failure → "Unable to validate answer".
        cur_answer = MagicMock()
        cur_answer.generate.return_value = _make_generated(
            "The tap replacement costs ₹1,499.", ["Pricing"]
        )
        with self.assertRaises(ChatError) as ctx:
            self._call(retrieval_service=retrieval, answer_service=cur_answer)
        self.assertEqual(ctx.exception.status_code, 502)
        self.assertEqual(ctx.exception.message, "Unable to validate answer")

    def test_failure_logged_with_stage_and_provider(self):
        """Failures are logged with stage/provider, without secrets."""
        retrieval = MagicMock()
        retrieval.retrieve.return_value = [_make_chunk()]
        answer = MagicMock()
        answer.generate.side_effect = AnswerError("provider down")
        answer.default_provider = "groq"

        with self.assertLogs("backend.services.chat", level="WARNING") as logs:
            with self.assertRaises(ChatError):
                self._call(retrieval_service=retrieval, answer_service=answer)

        logged = "\n".join(logs.output)
        self.assertIn("stage=generation", logged)
        self.assertIn("provider=groq", logged)
        self.assertIn("request_id=", logged)
        self.assertNotIn("sk-", logged)
        self.assertNotIn("Bearer", logged)


class TestSafeErrorCategory(unittest.TestCase):
    """Tests for _safe_error_category: status codes exposed, secrets never logged."""

    def test_http_429_is_rate_limit(self):
        self.assertEqual(_safe_error_category(AnswerError("Provider rate-limited: HTTP 429")), "rate_limit")

    def test_http_502_is_upstream_http_502(self):
        self.assertEqual(_safe_error_category(AnswerError("Provider error: HTTP 502")), "upstream_http_502")

    def test_http_503_is_upstream_http_503(self):
        self.assertEqual(_safe_error_category(AnswerError("Provider error: HTTP 503")), "upstream_http_503")

    def test_http_504_is_upstream_http_504(self):
        self.assertEqual(_safe_error_category(AnswerError("Provider error: HTTP 504")), "upstream_http_504")

    def test_connection_timeout_is_connection_timeout(self):
        self.assertEqual(_safe_error_category(AnswerError("Connection error: ReadTimeout")), "connection_timeout")

    def test_missing_api_key_is_authentication(self):
        self.assertEqual(_safe_error_category(AnswerError("Missing API key for provider: groq")), "authentication")

    def test_generic_error_is_upstream_failure(self):
        self.assertEqual(_safe_error_category(AnswerError("Something unexpected")), "upstream_failure")

    def test_no_secret_leaked_in_category(self):
        exc = AnswerError("Connection error: API key sk-12345abcdef leaked")
        self.assertEqual(_safe_error_category(exc), "connection_timeout")


class TestChatAPIHTTP(unittest.TestCase):
    """HTTP-level tests using FastAPI TestClient with mocked services."""

    def setUp(self):
        self.client = TestClient(app)
        self.instantiate_patcher = patch("backend.services.chat._instantiate_services")
        self.mock_instantiate = self.instantiate_patcher.start()
        self.mock_retrieval = MagicMock()
        self.mock_answer = MagicMock()
        self.mock_instantiate.return_value = (
            MagicMock(),  # embedding
            MagicMock(),  # qdrant
            self.mock_retrieval,
            self.mock_answer,
        )

    def tearDown(self):
        self.instantiate_patcher.stop()

    def _post(self, payload: Dict[str, Any]):
        return self.client.post("/api/v1/chat", json=payload)

    def test_successful_request_response_schema(self):
        self.mock_retrieval.retrieve.return_value = [
            _make_chunk("content", "a.md", "Title A", "s1"),
        ]
        self.mock_answer.generate.return_value = _make_generated("Yes.", ["Title A"])
        response = self._post({
            "business_id": "home-services",
            "message": "Do you offer emergency plumbing?",
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("answer", data)
        self.assertIn("sources", data)
        self.assertIn("request_id", data)
        self.assertEqual(data["answer"], "Yes.")
        self.assertEqual(data["sources"], [{"title": "Title A"}])
        self.assertIsInstance(data["request_id"], str)

    def test_unknown_business_id_rejected_http_400(self):
        response = self._post({
            "business_id": "unknown-biz",
            "message": "Hello",
        })
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn("detail", data)
        self.mock_retrieval.retrieve.assert_not_called()

    def test_empty_business_id_http_422(self):
        response = self._post({
            "business_id": "",
            "message": "Hello",
        })
        self.assertEqual(response.status_code, 422)
        self.mock_retrieval.retrieve.assert_not_called()

    def test_empty_message_http_422(self):
        response = self._post({
            "business_id": "home-services",
            "message": "",
        })
        self.assertEqual(response.status_code, 422)
        self.mock_retrieval.retrieve.assert_not_called()

    def test_oversized_message_http_422(self):
        response = self._post({
            "business_id": "home-services",
            "message": "x" * 2001,
        })
        self.assertEqual(response.status_code, 422)

    def test_more_than_six_history_http_422(self):
        history = [{"role": "user", "content": f"msg {i}"} for i in range(7)]
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
            "history": history,
        })
        self.assertEqual(response.status_code, 422)

    def test_exactly_six_history_allowed(self):
        self.mock_retrieval.retrieve.return_value = [_make_chunk()]
        self.mock_answer.generate.return_value = _make_generated("Answer.", ["T"])
        history = [{"role": "user", "content": f"msg {i}"} for i in range(6)]
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
            "history": history,
        })
        self.assertEqual(response.status_code, 200)

    def test_invalid_history_role_http_422(self):
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
            "history": [{"role": "system", "content": "not allowed"}],
        })
        self.assertEqual(response.status_code, 422)

    def test_history_empty_content_http_422(self):
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
            "history": [{"role": "user", "content": ""}],
        })
        self.assertEqual(response.status_code, 422)

    def test_history_missing_role_http_422(self):
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
            "history": [{"content": "no role"}],
        })
        self.assertEqual(response.status_code, 422)

    def test_retrieval_failure_safe_http_502(self):
        self.mock_retrieval.retrieve.side_effect = QdrantError("search failed")
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
        })
        self.assertEqual(response.status_code, 502)
        data = response.json()
        self.assertNotIn("search failed", str(data))
        self.assertNotIn("stack", str(data).lower())
        self.assertNotIn("traceback", str(data).lower())

    def test_provider_failure_safe_http_502(self):
        self.mock_retrieval.retrieve.return_value = [_make_chunk()]
        self.mock_answer.generate.side_effect = AnswerError("provider down")
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
        })
        self.assertEqual(response.status_code, 502)
        data = response.json()
        self.assertNotIn("provider down", str(data))

    def test_no_secret_or_internal_detail_leaks(self):
        self.mock_retrieval.retrieve.side_effect = QdrantError("API key sk-12345 leaked")
        response = self._post({
            "business_id": "home-services",
            "message": "Hello",
        })
        self.assertEqual(response.status_code, 502)
        data = response.json()
        self.assertNotIn("sk-12345", str(data))
        self.assertNotIn("API key", str(data))

    def test_cross_business_isolation_uses_resolved_collection(self):
        self.mock_retrieval.retrieve.return_value = [_make_chunk(content="home content", source_title="Home")]
        self.mock_answer.generate.return_value = _make_generated("Answer.", ["Home"])
        self._post({
            "business_id": "home-services",
            "message": "Hello",
        })
        args, _ = self.mock_retrieval.retrieve.call_args
        self.assertEqual(args[1], "home-services")

    def test_health_endpoint_still_functional(self):
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class TestProviderModelConfiguration(unittest.TestCase):
    """Provider/model selection wired from environment variables."""

    def test_default_provider_and_model_when_env_absent(self):
        # With no LLM env vars, Gemini default and its model apply.
        with patch.dict(os.environ, {}, clear=True):
            _, _, _, answer_service = _instantiate_services()
        self.assertEqual(answer_service.default_provider, "gemini")
        self.assertEqual(answer_service.default_model, "gemini-3.5-flash-lite")

    def test_gemini_model_read_from_env(self):
        with patch.dict(
            os.environ,
            {
                "GEMINI_MODEL": "gemini-3.5-flash-lite",
            },
        ):
            _, _, _, answer_service = _instantiate_services()
        self.assertEqual(answer_service.default_provider, "gemini")
        self.assertEqual(answer_service.default_model, "gemini-3.5-flash-lite")

    def test_instantiate_services_ignores_legacy_provider_env(self):
        # Legacy DEFAULT_LLM_PROVIDER is no longer read; Gemini is always used.
        with patch.dict(
            os.environ,
            {
                "DEFAULT_LLM_PROVIDER": "not-a-provider",
                "DEFAULT_LLM_MODEL": "something-else",
                "GROQ_API_KEY": "stale-key",
                "OPENROUTER_API_KEY": "stale-key",
            },
        ):
            _, _, _, answer_service = _instantiate_services()
        self.assertEqual(answer_service.default_provider, "gemini")
        self.assertEqual(answer_service.default_model, "gemini-3.5-flash-lite")


if __name__ == "__main__":
    unittest.main()
