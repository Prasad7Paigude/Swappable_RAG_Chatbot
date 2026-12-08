"""Tests for evaluation/run_evaluation.py.

All tests use mocked HTTP responses. No live API, LLM, embedding, or Qdrant calls.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add the project root to sys.path so we can import evaluation.run_evaluation
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.run_evaluation import (
    DATASET_PATH,
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    EXPECTED_COUNTS,
    EXPECTED_TOTAL,
    EvaluationError,
    dry_run,
    load_dataset,
    run_evaluation,
    save_results,
    validate_dataset,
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


class TestLoadDataset(unittest.TestCase):
    def test_load_dataset_returns_dict(self):
        result = load_dataset()
        self.assertIsInstance(result, dict)
        self.assertIn("metadata", result)
        self.assertIn("questions", result)

    def test_load_dataset_has_questions(self):
        result = load_dataset()
        self.assertEqual(len(result["questions"]), EXPECTED_TOTAL)


class TestValidateDataset(unittest.TestCase):
    def test_validate_valid_dataset(self):
        dataset = load_dataset()
        validate_dataset(dataset)  # should not raise

    def test_validate_wrong_total(self):
        dataset = load_dataset()
        dataset["metadata"]["total_questions"] = 29
        with self.assertRaises(EvaluationError):
            validate_dataset(dataset)

    def test_validate_wrong_category_count(self):
        dataset = load_dataset()
        # Change one direct_factual question to policy_edge_cases
        for q in dataset["questions"]:
            if q["id"] == "HS-001":
                q["category"] = "policy_edge_cases"
                break
        with self.assertRaises(EvaluationError):
            validate_dataset(dataset)

    def test_validate_missing_required_field(self):
        dataset = load_dataset()
        for q in dataset["questions"]:
            if q["id"] == "HS-001":
                del q["question"]
                break
        with self.assertRaises(EvaluationError):
            validate_dataset(dataset)


class TestDryRun(unittest.TestCase):
    def test_dry_run_makes_no_http_requests(self):
        dataset = load_dataset()
        with patch("evaluation.run_evaluation.httpx.Client") as mock_client:
            dry_run(dataset)
            mock_client.assert_not_called()

    def test_dry_run_prints_summary(self):
        dataset = load_dataset()
        with patch("builtins.print") as mock_print:
            dry_run(dataset)
            # Should print at least once
            self.assertTrue(mock_print.called)


class TestRunEvaluation(unittest.TestCase):
    def setUp(self):
        self.dataset = load_dataset()

    def test_successful_response_parsing(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "answer": "The tap replacement costs ₹499.",
            "sources": [{"title": "Plumbing Standard Pricing Schedule"}],
            "request_id": "abc-123",
        }

        mock_client = MagicMock()
        mock_client.post.return_value = mock_response

        with patch("evaluation.run_evaluation.httpx.Client", return_value=mock_client):
            results = run_evaluation("http://localhost:8000", self.dataset, timeout=5.0)

        self.assertEqual(len(results), EXPECTED_TOTAL)
        self.assertEqual(results[0]["http_status"], 200)
        self.assertEqual(results[0]["answer"], "The tap replacement costs ₹499.")
        self.assertEqual(results[0]["sources"], [{"title": "Plumbing Standard Pricing Schedule"}])
        self.assertEqual(results[0]["request_id"], "abc-123")
        self.assertIsNone(results[0]["error"])
        self.assertIsNotNone(results[0]["timestamp_utc"])

    def test_http_error_handling(self):
        mock_response = MagicMock()
        mock_response.status_code = 502
        mock_response.text = "Unable to retrieve information"

        mock_client = MagicMock()
        mock_client.post.return_value = mock_response

        with patch("evaluation.run_evaluation.httpx.Client", return_value=mock_client):
            results = run_evaluation("http://localhost:8000", self.dataset, timeout=5.0)

        self.assertEqual(len(results), EXPECTED_TOTAL)
        for r in results:
            self.assertEqual(r["http_status"], 502)
            self.assertEqual(r["error"]["status_code"], 502)
            self.assertEqual(r["error"]["detail"], "Unable to retrieve information")
            self.assertIsNone(r["answer"])

    def test_timeout_handling(self):
        import httpx

        mock_client = MagicMock()
        mock_client.post.side_effect = httpx.TimeoutException("Request timed out")

        with patch("evaluation.run_evaluation.httpx.Client", return_value=mock_client):
            results = run_evaluation("http://localhost:8000", self.dataset, timeout=5.0)

        self.assertEqual(len(results), EXPECTED_TOTAL)
        for r in results:
            self.assertIsNone(r["http_status"])
            self.assertIsNotNone(r["error"])
            self.assertEqual(r["error"]["type"], "TimeoutException")
            self.assertIn("timed out", r["error"]["message"].lower())

    def test_continues_after_individual_failure(self):
        import httpx

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "answer": "Answer",
            "sources": [{"title": "Source"}],
            "request_id": "req-1",
        }

        mock_client = MagicMock()
        # First call times out, rest succeed
        mock_client.post.side_effect = [
            httpx.TimeoutException("timeout"),
            mock_response,
        ] + [mock_response] * (EXPECTED_TOTAL - 2)

        with patch("evaluation.run_evaluation.httpx.Client", return_value=mock_client):
            results = run_evaluation("http://localhost:8000", self.dataset, timeout=5.0)

        self.assertEqual(len(results), EXPECTED_TOTAL)
        self.assertIsNotNone(results[0]["error"])  # First one timed out
        self.assertEqual(results[1]["http_status"], 200)  # Second one succeeded
        self.assertEqual(results[-1]["http_status"], 200)  # Last one succeeded


class TestSaveResults(unittest.TestCase):
    def test_save_results_creates_file(self):
        results = [
            {
                "question_id": "HS-001",
                "category": "direct_factual",
                "question": "Test question",
                "expected_behavior": "answer",
                "http_status": 200,
                "answer": "Test answer",
                "sources": [{"title": "Test Source"}],
                "request_id": "abc-123",
                "timestamp_utc": "2026-12-05T00:00:00+00:00",
                "error": None,
            }
        ]

        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp)
            result_path = save_results(results, output_dir=output_dir)

            self.assertTrue(result_path.exists())
            self.assertTrue(result_path.name.startswith("evaluation_"))
            self.assertTrue(result_path.name.endswith(".json"))

            with open(result_path) as fh:
                saved = json.load(fh)

            self.assertEqual(saved["total_questions"], 1)
            self.assertEqual(len(saved["results"]), 1)
            self.assertEqual(saved["results"][0]["question_id"], "HS-001")
            self.assertEqual(saved["results"][0]["answer"], "Test answer")


if __name__ == "__main__":
    unittest.main()