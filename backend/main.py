import logging
import os
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.services.chat import ChatError, handle_chat

app = FastAPI(
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# CORS: allow only the configured frontend origin (no wildcard).
# Rejects all other origins so the iframe widget can only be embedded
# from the intended deployment.
frontend_origin = os.environ.get("PUBLIC_FRONTEND_ORIGIN", "")
if frontend_origin:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[frontend_origin],
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
        allow_credentials=False,
    )

logger = logging.getLogger(__name__)


class ChatMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    business_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=2000)
    history: Optional[List[ChatMessage]] = Field(default=None, max_length=6)


class Source(BaseModel):
    title: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]
    request_id: str


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = handle_chat(
            business_id=request.business_id,
            message=request.message,
            history=[m.model_dump() for m in (request.history or [])],
        )
    except ChatError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except Exception as exc:  # unexpected - log safely server-side, generic client message
        logger.exception("Unexpected error in /api/v1/chat")
        raise HTTPException(status_code=500, detail="Internal server error") from exc
    return ChatResponse(**result)
