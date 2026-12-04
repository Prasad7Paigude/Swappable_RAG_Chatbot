"""CORS tests for the chat API.

Verifies that only the configured frontend origin is allowed (no wildcard),
and that preflight requests are handled correctly. These tests mirror the
CORS configuration applied in backend/main.py.
"""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

CONFIGURED_ORIGIN = "https://demo.pages.dev"
UNCONFIGURED_ORIGIN = "https://evil.example.com"


def _make_app(origin: str) -> FastAPI:
    """Build a FastAPI app with the same CORS configuration as main.py."""
    app = FastAPI()
    if origin:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[origin],
            allow_methods=["GET", "POST", "OPTIONS"],
            allow_headers=["Content-Type"],
            allow_credentials=False,
        )

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok"}

    @app.post("/api/v1/chat")
    def chat():
        return {"answer": "x", "sources": [], "request_id": "r"}

    return app


class TestCORS(unittest.TestCase):
    def test_allows_configured_origin_preflight(self):
        with patch.dict(os.environ, {"PUBLIC_FRONTEND_ORIGIN": CONFIGURED_ORIGIN}):
            app = _make_app(CONFIGURED_ORIGIN)
            client = TestClient(app)
            response = client.options(
                "/api/v1/chat",
                headers={
                    "Origin": CONFIGURED_ORIGIN,
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "Content-Type",
                },
            )
            self.assertEqual(
                response.headers.get("access-control-allow-origin"), CONFIGURED_ORIGIN
            )

    def test_allows_configured_origin_actual_request(self):
        with patch.dict(os.environ, {"PUBLIC_FRONTEND_ORIGIN": CONFIGURED_ORIGIN}):
            app = _make_app(CONFIGURED_ORIGIN)
            client = TestClient(app)
            response = client.post(
                "/api/v1/chat",
                json={"business_id": "home-services", "message": "Hi"},
                headers={"Origin": CONFIGURED_ORIGIN},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response.headers.get("access-control-allow-origin"), CONFIGURED_ORIGIN
            )

    def test_rejects_unconfigured_origin_preflight(self):
        with patch.dict(os.environ, {"PUBLIC_FRONTEND_ORIGIN": CONFIGURED_ORIGIN}):
            app = _make_app(CONFIGURED_ORIGIN)
            client = TestClient(app)
            response = client.options(
                "/api/v1/chat",
                headers={
                    "Origin": UNCONFIGURED_ORIGIN,
                    "Access-Control-Request-Method": "POST",
                },
            )
            # Unconfigured origin must not be reflected back.
            self.assertNotEqual(
                response.headers.get("access-control-allow-origin"), UNCONFIGURED_ORIGIN
            )

    def test_no_origin_configured_means_no_cors(self):
        with patch.dict(os.environ, {}, clear=True):
            app = _make_app("")
            client = TestClient(app)
            response = client.options(
                "/api/v1/chat",
                headers={
                    "Origin": CONFIGURED_ORIGIN,
                    "Access-Control-Request-Method": "POST",
                },
            )
            self.assertIsNone(response.headers.get("access-control-allow-origin"))


if __name__ == "__main__":
    unittest.main()
