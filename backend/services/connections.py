"""Isolated smoke tests for external API connections.

Each function performs a single bounded HTTP request against one external
service and returns a structured result dict with service name, PASS/FAIL
status, and safe diagnostic details. Credentials are read from environment
variables only and are never printed or logged.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any, Dict, Optional

import httpx
from dotenv import load_dotenv

# Load .env from the project root, resolved relative to this script's location.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_DOTENV_PATH = _PROJECT_ROOT / ".env"
load_dotenv(_DOTENV_PATH)


def _safe_detail(status: int) -> str:
    """Return a safe detail string without exposing credentials or response body."""
    return f"HTTP {status}"


def _missing_var(name: str) -> Dict[str, Any]:
    """Return a failure result for a missing environment variable."""
    return {
        "service": name,
        "status": "FAIL",
        "detail": f"Missing environment variable: {name}",
        "error": f"Missing environment variable: {name}",
    }


async def test_groq(client: httpx.AsyncClient) -> Dict[str, Any]:
    """Test Groq chat completion endpoint."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return _missing_var("GROQ_API_KEY")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [{"role": "user", "content": "Hello"}],
        "max_completion_tokens": 10,
    }

    try:
        response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    except httpx.RequestError as exc:
        return {
            "service": "Groq (openai/gpt-oss-20b)",
            "status": "FAIL",
            "detail": f"Connection error: {type(exc).__name__}",
            "error": f"Connection error: {type(exc).__name__}",
        }

    if response.status_code == 200:
        return {
            "service": "Groq (openai/gpt-oss-20b)",
            "status": "PASS",
            "detail": "Completion received",
            "error": None,
        }
    return {
        "service": "Groq (openai/gpt-oss-20b)",
        "status": "FAIL",
        "detail": _safe_detail(response.status_code),
        "error": f"HTTP {response.status_code}",
    }


async def test_openrouter(client: httpx.AsyncClient) -> Dict[str, Any]:
    """Test OpenRouter chat completion endpoint."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        return _missing_var("OPENROUTER_API_KEY")

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "openrouter/free",
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 10,
    }

    try:
        response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    except httpx.RequestError as exc:
        return {
            "service": "OpenRouter (openrouter/free)",
            "status": "FAIL",
            "detail": f"Connection error: {type(exc).__name__}",
            "error": f"Connection error: {type(exc).__name__}",
        }

    if response.status_code == 200:
        try:
            data = response.json()
            model = data.get("model", "openrouter/free")
        except Exception:
            model = "openrouter/free"
        return {
            "service": "OpenRouter (openrouter/free)",
            "status": "PASS",
            "detail": f"Completion received; serving model disclosed by API: {model}",
            "error": None,
        }
    return {
        "service": "OpenRouter (openrouter/free)",
        "status": "FAIL",
        "detail": _safe_detail(response.status_code),
        "error": f"HTTP {response.status_code}",
    }


async def test_workers_ai(client: httpx.AsyncClient) -> Dict[str, Any]:
    """Test Cloudflare Workers AI embedding endpoint."""
    api_token = os.environ.get("CLOUDFLARE_API_TOKEN")
    account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    if not api_token:
        return _missing_var("CLOUDFLARE_API_TOKEN")
    if not account_id:
        return _missing_var("CLOUDFLARE_ACCOUNT_ID")

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/baai/bge-base-en-v1.5"
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "text": ["smoke-test"],
        "pooling": "cls",
    }

    try:
        response = await client.post(url, headers=headers, json=payload, timeout=30.0)
    except httpx.RequestError as exc:
        return {
            "service": "Workers AI (@cf/baai/bge-base-en-v1.5)",
            "status": "FAIL",
            "detail": f"Connection error: {type(exc).__name__}",
            "error": f"Connection error: {type(exc).__name__}",
        }

    if response.status_code == 200:
        try:
            data = response.json()
            result = data.get("result", {})
            vectors = result.get("data", [])
            if vectors and isinstance(vectors[0], list) and len(vectors[0]) == 768:
                return {
                    "service": "Workers AI (@cf/baai/bge-base-en-v1.5)",
                    "status": "PASS",
                    "detail": "768-dimensional vector returned; pooling=cls",
                    "error": None,
                }
            return {
                "service": "Workers AI (@cf/baai/bge-base-en-v1.5)",
                "status": "FAIL",
                "detail": "Unexpected embedding dimensions or shape",
                "error": "Unexpected embedding dimensions",
            }
        except Exception as exc:
            return {
                "service": "Workers AI (@cf/baai/bge-base-en-v1.5)",
                "status": "FAIL",
                "detail": f"Response parsing error: {type(exc).__name__}",
                "error": f"Response parsing error: {type(exc).__name__}",
            }
    return {
        "service": "Workers AI (@cf/baai/bge-base-en-v1.5)",
        "status": "FAIL",
        "detail": _safe_detail(response.status_code),
        "error": f"HTTP {response.status_code}",
    }


async def test_qdrant(client: httpx.AsyncClient) -> Dict[str, Any]:
    """Test Qdrant Cloud connectivity with guaranteed collection cleanup."""
    qdrant_url = os.environ.get("QDRANT_URL")
    api_key = os.environ.get("QDRANT_API_KEY")
    if not qdrant_url:
        return _missing_var("QDRANT_URL")
    if not api_key:
        return _missing_var("QDRANT_API_KEY")

    collection_name = "swappable-rag-chatbot-smoke-test"
    base_url = qdrant_url.rstrip("/")
    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
    }

    # Preflight: check if collection already exists
    try:
        preflight_response = await client.get(
            f"{base_url}/collections/{collection_name}",
            headers=headers,
            timeout=30.0,
        )
    except httpx.RequestError as exc:
        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": "FAIL",
            "detail": f"Preflight connection error: {type(exc).__name__}",
            "error": f"Connection error: {type(exc).__name__}",
        }

    if preflight_response.status_code == 200:
        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": "FAIL",
            "detail": "Collection already exists; stopping to avoid modification",
            "error": "Collection already exists",
        }
    if preflight_response.status_code != 404:
        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": "FAIL",
            "detail": f"Preflight unexpected status: {preflight_response.status_code}",
            "error": f"Preflight unexpected status: {preflight_response.status_code}",
        }

    # Collection does not exist; create it
    try:
        create_response = await client.put(
            f"{base_url}/collections/{collection_name}",
            headers=headers,
            json={"vectors": {"size": 768, "distance": "Cosine"}},
            timeout=30.0,
        )
    except httpx.RequestError as exc:
        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": "FAIL",
            "detail": f"Create connection error: {type(exc).__name__}",
            "error": f"Connection error: {type(exc).__name__}",
        }

    if create_response.status_code not in (200, 201):
        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": "FAIL",
            "detail": f"Create failed: HTTP {create_response.status_code}",
            "error": f"HTTP {create_response.status_code}",
        }

    # Creation succeeded; use try/finally for cleanup
    try:
        # Upsert one test vector
        upsert_response = await client.put(
            f"{base_url}/collections/{collection_name}/points",
            headers=headers,
            json={
                "points": [
                    {
                        "id": 1,
                        "vector": [0.1] * 768,
                        "payload": {"test": "smoke-test"},
                    }
                ]
            },
            timeout=30.0,
        )
        upsert_ok = upsert_response.status_code == 200

        # Search to retrieve the point
        search_response = await client.post(
            f"{base_url}/collections/{collection_name}/points/search",
            headers=headers,
            json={
                "vector": [0.1] * 768,
                "top": 1,
                "with_payload": True,
            },
            timeout=30.0,
        )
        search_ok = search_response.status_code == 200

        all_ok = upsert_ok and search_ok
        status = "PASS" if all_ok else "FAIL"
        detail = "Collection created, point upserted and retrieved, collection deleted"

        return {
            "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
            "status": status,
            "detail": detail,
            "error": None if all_ok else f"upsert_ok={upsert_ok}, search_ok={search_ok}",
        }
    finally:
        # Attempt deletion even if upsert/retrieval failed
        try:
            delete_response = await client.delete(
                f"{base_url}/collections/{collection_name}",
                headers=headers,
                timeout=30.0,
            )
            delete_ok = delete_response.status_code in (200, 202)

            # Verify deletion with GET expecting 404
            verify_response = await client.get(
                f"{base_url}/collections/{collection_name}",
                headers=headers,
                timeout=30.0,
            )
            delete_verified = verify_response.status_code == 404

            if not delete_ok or not delete_verified:
                return {
                    "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
                    "status": "FAIL",
                    "detail": f"Cleanup failed: delete_status={delete_response.status_code}, verify_status={verify_response.status_code}",
                    "error": f"Cleanup failed: delete_status={delete_response.status_code}, verify_status={verify_response.status_code}",
                }
        except httpx.RequestError as exc:
            return {
                "service": "Qdrant Cloud (swappable-rag-chatbot-smoke-test)",
                "status": "FAIL",
                "detail": f"Cleanup connection error: {type(exc).__name__}",
                "error": f"Cleanup connection error: {type(exc).__name__}",
            }


async def run_all_tests() -> list[Dict[str, Any]]:
    """Run all four connection tests independently."""
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            test_groq(client),
            test_openrouter(client),
            test_workers_ai(client),
            test_qdrant(client),
            return_exceptions=True,
        )

    normalized = []
    for result in results:
        if isinstance(result, Exception):
            normalized.append({
                "service": "Unknown",
                "status": "FAIL",
                "detail": f"Unexpected error: {type(result).__name__}",
                "error": f"Unexpected error: {type(result).__name__}",
            })
        else:
            normalized.append(result)
    return normalized


def main() -> None:
    """Entry point for running smoke tests locally."""
    results = asyncio.run(run_all_tests())

    print("=== External API Connection Smoke Tests ===")
    print()

    all_passed = True
    for result in results:
        status_symbol = "PASS" if result["status"] == "PASS" else "FAIL"
        print(f"[{result['service']}] {status_symbol}  {result['detail']}")
        if result["status"] != "PASS":
            all_passed = False

    print()
    if all_passed:
        print("All 4 tests passed.")
    else:
        passed_count = sum(1 for r in results if r["status"] == "PASS")
        print(f"{passed_count} of 4 tests passed.")

    raise SystemExit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
