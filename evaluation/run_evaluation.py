"""Standalone evaluation runner for the HomeEase RAG chatbot.

Loads the 30-question evaluation dataset and sends each question to the
deployed /api/v1/chat endpoint. Results are saved as JSON for manual
evaluation - the runner does not perform any automatic scoring.

Default mode is a dry run: validates the dataset and reports counts without
making any HTTP requests. Actual execution requires --execute.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "evaluation" / "questions" / "home_services_questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

DEFAULT_BASE_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT = 30.0

EXPECTED_COUNTS = {
    "direct_factual": 10,
    "multi_detail_retrieval": 6,
    "policy_edge_cases": 5,
    "combined_facts": 3,
    "unanswerable": 6,
}
EXPECTED_TOTAL = 30


class EvaluationError(Exception):
    """Raised for evaluation configuration or validation failures."""


def load_dataset(path: Path = DATASET_PATH) -> Dict[str, Any]:
    """Load the evaluation dataset JSON."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_dataset(dataset: Dict[str, Any]) -> None:
    """Validate dataset structure and question counts."""
    metadata = dataset.get("metadata", {})
    questions = dataset.get("questions", [])

    if metadata.get("total_questions") != EXPECTED_TOTAL:
        raise EvaluationError(
            f"Expected {EXPECTED_TOTAL} total questions, got "
            f"{metadata.get('total_questions')}"
        )

    if len(questions) != EXPECTED_TOTAL:
        raise EvaluationError(
            f"Expected {EXPECTED_TOTAL} question entries, got {len(questions)}"
        )

    actual_counts: Dict[str, int] = {}
    for q in questions:
        cat = q.get("category", "unknown")
        actual_counts[cat] = actual_counts.get(cat, 0) + 1

    for category, expected in EXPECTED_COUNTS.items():
        if actual_counts.get(category, 0) != expected:
            raise EvaluationError(
                f"Category {category}: expected {expected} questions, "
                f"got {actual_counts.get(category, 0)}"
            )

    # Validate required fields per question
    for q in questions:
        qid = q.get("id", "unknown")
        for field in ("id", "category", "question", "expected_behavior"):
            if not q.get(field):
                raise EvaluationError(f"Question {qid} missing required field: {field}")


def dry_run(dataset: Dict[str, Any]) -> None:
    """Validate the dataset and print a summary without making any HTTP requests."""
    questions = dataset["questions"]
    metadata = dataset["metadata"]

    print("=== Swappable RAG Chatbot - Evaluation Dry Run ===")
    print()
    print(f"Dataset: {metadata.get('dataset_name')}")
    print(f"Version: {metadata.get('version')}")
    print(f"Business ID: {metadata.get('business_id')}")
    print(f"Knowledge base: {metadata.get('knowledge_base_directory')}")
    print()
    print(f"Total questions: {len(questions)}")
    print("Category distribution:")
    for cat in (
        "direct_factual",
        "multi_detail_retrieval",
        "policy_edge_cases",
        "combined_facts",
        "unanswerable",
    ):
        count = sum(1 for q in questions if q.get("category") == cat)
        print(f"  {cat}: {count}")
    print()
    print("Dry run complete. No HTTP requests were made.")
    print()
    print("To execute against a live backend:")
    print("  RAG_EVAL_BASE_URL=https://your-api.onrender.com python evaluation/run_evaluation.py --execute")


def run_evaluation(
    base_url: str,
    dataset: Dict[str, Any],
    timeout: float = DEFAULT_TIMEOUT,
) -> List[Dict[str, Any]]:
    """Execute the full evaluation against the deployed backend.

    Sends one POST /api/v1/chat request per question and records results.
    Does not retry on failures. Continues after individual failures.
    """
    questions = dataset["questions"]
    business_id = dataset["metadata"].get("business_id", "home-services")
    results: List[Dict[str, Any]] = []

    client = httpx.Client(base_url=base_url, timeout=timeout)

    try:
        for index, q in enumerate(questions, start=1):
            qid = q.get("id", "unknown")
            question = q.get("question", "")
            category = q.get("category", "unknown")
            expected = q.get("expected_behavior", "unknown")

            entry: Dict[str, Any] = {
                "index": index,
                "question_id": qid,
                "category": category,
                "question": question,
                "expected_behavior": expected,
                "http_status": None,
                "answer": None,
                "sources": None,
                "request_id": None,
                "timestamp_utc": None,
                "error": None,
            }

            try:
                timestamp = datetime.now(timezone.utc).isoformat()
                entry["timestamp_utc"] = timestamp

                response = client.post(
                    "/api/v1/chat",
                    json={
                        "business_id": business_id,
                        "message": question,
                    },
                )

                entry["http_status"] = response.status_code

                if response.status_code == 200:
                    body = response.json()
                    entry["answer"] = body.get("answer")
                    entry["sources"] = body.get("sources")
                    entry["request_id"] = body.get("request_id")
                else:
                    entry["error"] = {
                        "status_code": response.status_code,
                        "detail": response.text,
                    }
            except httpx.TimeoutException as exc:
                entry["error"] = {
                    "type": type(exc).__name__,
                    "message": str(exc),
                }
            except httpx.RequestError as exc:
                entry["error"] = {
                    "type": type(exc).__name__,
                    "message": str(exc),
                }

            results.append(entry)
            print(f"[{index:2d}/{len(questions)}] {qid}: status={entry['http_status']}")

    finally:
        client.close()

    return results


def save_results(results: List[Dict[str, Any]], output_dir: Path = RESULTS_DIR) -> Path:
    """Save evaluation results as JSON. Returns the output file path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"evaluation_{timestamp}.json"

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_questions": len(results),
        "results": results,
    }

    with open(output_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)

    return output_path


def print_summary(results: List[Dict[str, Any]]) -> None:
    """Print a concise execution summary."""
    total = len(results)
    succeeded = sum(1 for r in results if r.get("http_status") == 200)
    failed = total - succeeded

    print()
    print("=== Evaluation Summary ===")
    print(f"Total questions: {total}")
    print(f"Successful (HTTP 200): {succeeded}")
    print(f"Failed: {failed}")
    print()

    # Show failures
    failures = [r for r in results if r.get("http_status") != 200]
    if failures:
        print("Failures:")
        for r in failures:
            print(f"  {r['question_id']} ({r['category']}): "
                  f"status={r.get('http_status')} error={r.get('error')}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate the HomeEase RAG chatbot API.",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute against the live backend (default is dry run).",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("RAG_EVAL_BASE_URL", DEFAULT_BASE_URL),
        help="Backend base URL (default: http://127.0.0.1:8000).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="Request timeout in seconds (default: 30.0).",
    )
    parser.add_argument(
        "--dataset",
        default=str(DATASET_PATH),
        help="Path to the evaluation dataset JSON.",
    )
    args = parser.parse_args()

    dataset = load_dataset(Path(args.dataset))
    validate_dataset(dataset)

    if args.execute:
        print(f"=== Executing evaluation against {args.base_url} ===")
        print()
        results = run_evaluation(args.base_url, dataset, timeout=args.timeout)
        output_path = save_results(results)
        print_summary(results)
        print(f"\nResults saved to: {output_path}")
    else:
        dry_run(dataset)


if __name__ == "__main__":
    main()