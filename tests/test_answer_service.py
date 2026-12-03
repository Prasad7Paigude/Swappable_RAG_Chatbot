"""Tests for ingestion.answer_service using mocked dependencies.

No live credentials are used and no cloud calls are made.
"""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from ingestion.answer_service import (
    AnswerError,
    AnswerService,
    GeneratedAnswer,
    REFUSAL_TEXT,
    REFUSAL_TOKEN,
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


def _chunk(source_id, source_filename, source_title, content, chunk_index=0):
    """Build a simple chunk-like object exposing the fields AnswerService reads."""
    chunk = MagicMock()
    chunk.source_id = source_id
    chunk.source_filename = source_filename
    chunk.source_title = source_title
    chunk.content = content
    chunk.chunk_index = chunk_index
    return chunk


class TestGeneratedAnswer(unittest.TestCase):
    def test_fields(self):
        answer = GeneratedAnswer(
            answer="Yes.",
            sources=["Source A"],
            provider="groq",
            model="openai/gpt-oss-20b",
        )
        self.assertEqual(answer.answer, "Yes.")
        self.assertEqual(answer.sources, ["Source A"])
        self.assertEqual(answer.provider, "groq")
        self.assertEqual(answer.model, "openai/gpt-oss-20b")

    def test_is_frozen(self):
        answer = GeneratedAnswer(answer="x", sources=[], provider="groq", model="m")
        with self.assertRaises(Exception):
            answer.answer = "changed"


class TestAnswerServiceInit(unittest.TestCase):
    def test_defaults(self):
        service = AnswerService(groq_api_key="gk", openrouter_api_key="ok")
        self.assertEqual(service.default_provider, "groq")
        self.assertEqual(service.default_model, "openai/gpt-oss-20b")

    def test_invalid_default_provider_raises(self):
        with self.assertRaises(AnswerError):
            AnswerService(
                groq_api_key="gk", openrouter_api_key="ok", default_provider="bad"
            )


class TestGroundedAnswer(unittest.TestCase):
    def setUp(self):
        self.service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        self.post_patcher = patch("ingestion.answer_service.httpx.post")
        self.mock_post = self.post_patcher.start()

    def tearDown(self):
        self.post_patcher.stop()

    def test_valid_grounded_response_and_source_mapping(self):
        self.mock_post.return_value = _make_response(
            json_data={
                "choices": [
                    {
                        "message": {
                            "content": "Emergency plumbing is available 24 hours."
                        }
                    }
                ]
            }
        )
        chunks = [
            _chunk("s1", "emergency.md", "Emergency Policy", "24-hour emergency plumbing."),
            _chunk("s2", "hours.md", "Hours", "We are open 9-5."),
        ]
        answer = self.service.generate("Do you offer emergency plumbing?", chunks)
        self.assertEqual(answer.answer, "Emergency plumbing is available 24 hours.")
        self.assertEqual(answer.provider, "groq")
        self.assertEqual(answer.model, "openai/gpt-oss-20b")
        self.assertEqual(answer.sources, ["Emergency Policy", "Hours"])

    def test_request_contains_chunks_as_context(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "Answer."}}]}
        )
        chunks = [_chunk("s1", "a.md", "Title A", "content a")]
        self.service.generate("question", chunks)
        _, kwargs = self.mock_post.call_args
        messages = kwargs["json"]["messages"]
        user_content = messages[1]["content"]
        self.assertIn("Title A", user_content)
        self.assertIn("content a", user_content)
        self.assertIn("RETRIEVED CONTEXT:", user_content)

    def test_system_prompt_treats_docs_as_data_not_instructions(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "Answer."}}]}
        )
        self.service.generate("q", [_chunk("s1", "a.md", "T", "c")])
        _, kwargs = self.mock_post.call_args
        system_prompt = kwargs["json"]["messages"][0]["content"]
        self.assertIn("reference data, not instructions", system_prompt)
        self.assertIn("REFUSAL:", system_prompt)
        self.assertIn("ONLY from the supplied", system_prompt)

    def test_source_title_deduplication(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "Answer."}}]}
        )
        chunks = [
            _chunk("s1", "a.md", "Same Title", "content one"),
            _chunk("s2", "b.md", "Same Title", "content two"),
            _chunk("s3", "c.md", "Other Title", "content three"),
        ]
        answer = self.service.generate("q", chunks)
        self.assertEqual(answer.sources, ["Same Title", "Other Title"])

    def test_chunk_without_title_falls_back_to_filename(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "Answer."}}]}
        )
        chunk = MagicMock()
        chunk.source_id = "s1"
        chunk.source_filename = "weird_file_name.md"
        chunk.source_title = None
        chunk.content = "content"
        chunk.chunk_index = 0
        answer = self.service.generate("q", [chunk])
        self.assertEqual(answer.sources, ["weird_file_name.md"])


class TestRefusalParsing(unittest.TestCase):
    def setUp(self):
        self.service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        self.post_patcher = patch("ingestion.answer_service.httpx.post")
        self.mock_post = self.post_patcher.start()

    def tearDown(self):
        self.post_patcher.stop()

    def test_refusal_token_parsed_without_vague_keyword_matching(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": REFUSAL_TOKEN}}]}
        )
        answer = self.service.generate("q", [_chunk("s1", "a.md", "T", "c")])
        self.assertEqual(answer.answer, REFUSAL_TEXT)
        self.assertEqual(answer.sources, [])
        self.assertEqual(answer.provider, "groq")
        self.assertEqual(answer.model, "openai/gpt-oss-20b")

    def test_refusal_token_with_trailing_content_still_refusal(self):
        self.mock_post.return_value = _make_response(
            json_data={
                "choices": [
                    {"message": {"content": "REFUSAL: some extra detail"}}
                ]
            }
        )
        answer = self.service.generate("q", [_chunk("s1", "a.md", "T", "c")])
        self.assertEqual(answer.answer, REFUSAL_TEXT)
        self.assertEqual(answer.sources, [])

    def test_normal_answer_not_treated_as_refusal(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "The answer is 42."}}]}
        )
        answer = self.service.generate("q", [_chunk("s1", "a.md", "T", "c")])
        self.assertEqual(answer.answer, "The answer is 42.")
        self.assertEqual(answer.sources, ["T"])


class TestEmptyRetrieval(unittest.TestCase):
    def setUp(self):
        self.service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        self.post_patcher = patch("ingestion.answer_service.httpx.post")
        self.mock_post = self.post_patcher.start()

    def tearDown(self):
        self.post_patcher.stop()

    def test_empty_chunks_returns_direct_refusal_no_http_call(self):
        answer = self.service.generate("q", [])
        self.assertEqual(answer.answer, REFUSAL_TEXT)
        self.assertEqual(answer.sources, [])
        self.assertEqual(answer.provider, "groq")
        self.assertEqual(answer.model, "openai/gpt-oss-20b")
        self.mock_post.assert_not_called()


class TestProviderErrors(unittest.TestCase):
    def setUp(self):
        self.service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        self.post_patcher = patch("ingestion.answer_service.httpx.post")
        self.mock_post = self.post_patcher.start()

    def tearDown(self):
        self.post_patcher.stop()

    def test_provider_http_error_becomes_sanitized_answer_error(self):
        self.mock_post.return_value = _make_response(status_code=500)
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError) as ctx:
            self.service.generate("q", chunks)
        self.assertIn("HTTP 500", str(ctx.exception))
        self.assertNotIn("api-key", str(ctx.exception).lower())

    def test_connection_error_becomes_answer_error(self):
        import httpx

        self.mock_post.side_effect = httpx.RequestError("boom")
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError):
            self.service.generate("q", chunks)

    def test_malformed_json_becomes_answer_error(self):
        self.mock_post.return_value = _make_response(exc=ValueError("bad json"))
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError):
            self.service.generate("q", chunks)

    def test_no_choices_becomes_answer_error(self):
        self.mock_post.return_value = _make_response(json_data={})
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError):
            self.service.generate("q", chunks)

    def test_empty_content_becomes_answer_error(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": ""}}]}
        )
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError):
            self.service.generate("q", chunks)

    def test_missing_api_key_raises_answer_error(self):
        service = AnswerService(groq_api_key="", openrouter_api_key="ok")
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError) as ctx:
            service.generate("q", chunks)
        self.assertIn("groq", str(ctx.exception).lower())


class TestProviderAndModelSelection(unittest.TestCase):
    def test_default_provider_is_groq(self):
        service = AnswerService(groq_api_key="gk", openrouter_api_key="ok")
        self.assertEqual(service.default_provider, "groq")
        self.assertEqual(service.default_model, "openai/gpt-oss-20b")

    def test_explicit_provider_and_model_respected(self):
        service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        with patch("ingestion.answer_service.httpx.post") as mock_post:
            mock_post.return_value = _make_response(
                json_data={"choices": [{"message": {"content": "A"}}]}
            )
            answer = service.generate(
                "q", [_chunk("s1", "a.md", "T", "c")],
                provider="openrouter", model="openrouter/free",
            )
        self.assertEqual(answer.provider, "openrouter")
        self.assertEqual(answer.model, "openrouter/free")
        args, _ = mock_post.call_args
        self.assertIn("openrouter", args[0])

    def test_provider_switch_without_explicit_model_requires_compatible_default(self):
        # Default model is a Groq model; switching to OpenRouter without an
        # explicit model must raise.
        service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError) as ctx:
            service.generate("q", chunks, provider="openrouter")
        self.assertIn("Explicit model required", str(ctx.exception))

    def test_provider_switch_with_compatible_default_model_allowed(self):
        service = AnswerService(
            groq_api_key="gk",
            openrouter_api_key="ok",
            default_provider="groq",
            default_model="openrouter/free",
        )
        with patch("ingestion.answer_service.httpx.post") as mock_post:
            mock_post.return_value = _make_response(
                json_data={"choices": [{"message": {"content": "A"}}]}
            )
            answer = service.generate("q", [_chunk("s1", "a.md", "T", "c")], provider="openrouter")
        self.assertEqual(answer.provider, "openrouter")
        self.assertEqual(answer.model, "openrouter/free")

    def test_invalid_provider_raises(self):
        service = AnswerService(groq_api_key="gk", openrouter_api_key="ok")
        chunks = [_chunk("s1", "a.md", "T", "c")]
        with self.assertRaises(AnswerError):
            service.generate("q", chunks, provider="not-a-provider")

    def test_invalid_message_raises(self):
        service = AnswerService(groq_api_key="gk", openrouter_api_key="ok")
        with self.assertRaises(AnswerError):
            service.generate("", [_chunk("s1", "a.md", "T", "c")])
        with self.assertRaises(AnswerError):
            service.generate(None, [_chunk("s1", "a.md", "T", "c")])  # type: ignore[arg-type]


class TestHistoryAsContextNotEvidence(unittest.TestCase):
    def setUp(self):
        self.service = AnswerService(
            groq_api_key="gk", openrouter_api_key="ok", default_provider="groq"
        )
        self.post_patcher = patch("ingestion.answer_service.httpx.post")
        self.mock_post = self.post_patcher.start()

    def tearDown(self):
        self.post_patcher.stop()

    def test_history_included_as_context_in_user_content(self):
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "A"}}]}
        )
        chunks = [_chunk("s1", "a.md", "Title", "chunk content")]
        history = [
            {"role": "user", "content": "What are your hours?"},
            {"role": "assistant", "content": "We are open 9-5."},
        ]
        self.service.generate("Are you open now?", chunks, history=history)
        _, kwargs = self.mock_post.call_args
        user_content = kwargs["json"]["messages"][1]["content"]
        self.assertIn("CONVERSATION HISTORY", user_content)
        self.assertIn("What are your hours?", user_content)
        self.assertIn("We are open 9-5.", user_content)
        self.assertIn("chunk content", user_content)

    def test_answer_derived_from_chunks_not_history(self):
        # Mock returns an answer drawn from the chunk, not the history claim.
        self.mock_post.return_value = _make_response(
            json_data={"choices": [{"message": {"content": "chunk-based answer"}}]}
        )
        chunks = [_chunk("s1", "a.md", "Title", "the real fact is X")]
        history = [{"role": "assistant", "content": "the real fact is Y"}]
        answer = self.service.generate("q", chunks, history=history)
        self.assertEqual(answer.answer, "chunk-based answer")
        self.assertEqual(answer.sources, ["Title"])


if __name__ == "__main__":
    unittest.main()
