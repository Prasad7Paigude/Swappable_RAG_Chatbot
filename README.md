# Swappable RAG Chatbot

A business-isolated Retrieval-Augmented Generation (RAG) API for answering customer questions from a selected organization's own documents.

The project combines document ingestion, vector retrieval, Gemini answer generation, server-side tenant routing, source attribution, and basic factual-value validation. The included knowledge base demonstrates the engine with a fictional home-services business called **HomeEase Services**.

> This is a software demonstration project, not a fine-tuned model. Answers are generated from retrieved business documents at query time.

## Overview

The repository provides:

- A FastAPI chat and health-check API.
- Recursive Markdown and plain-text document ingestion.
- Cloudflare Workers AI embeddings using BGE Base EN v1.5.
- Qdrant collections for business-specific vector storage.
- Server-side business-ID-to-collection allowlisting.
- Gemini-based answer generation with citation IDs.
- Integer-currency validation against retrieved evidence.
- A 30-question HomeEase evaluation dataset and runner.
- Unit tests covering ingestion, retrieval, isolation, API behavior, and answer generation.

The public demo is not yet implemented in this repository, and no production deployment is verified. Frontend/widget code, custom-demo usage controls, preset knowledge bases, and deployment configuration are still outstanding.

## Architecture

```text
Knowledge-base files
        |
        v
Document processor
cleaning -> frontmatter parsing -> chunking
        |
        v
Cloudflare Workers AI embeddings
768-dimensional BGE Base vectors
        |
        v
Qdrant collection
one collection per registered business
        |
        v
POST /api/v1/chat
tenant validation -> query embedding -> top-k retrieval
        |
        v
Gemini answer generation
evidence grounding -> citation mapping -> currency validation
        |
        v
JSON answer + source titles + request ID
```

### Business isolation

Public API callers provide a `business_id`, not a Qdrant collection name. The shared server-side registry currently defines:

| Public business ID | Qdrant collection |
|---|---|
| `home-services` | `home_services` |

The registry is defined in `ingestion/config.py` and reused by ingestion and chat handling. Unknown business IDs are rejected before external service calls.

### Answer grounding

Retrieved chunks are supplied to Gemini as the only factual evidence. Conversation history is used only as conversational context. The prompt requires exact evidence-based values and a refusal when the retrieved documents do not support an answer.

Generated citations use request-local IDs such as `[S1]` and `[S2]`. The API separately returns source titles for citations accepted by the answer service.

## Included knowledge base

The `knowledge_bases/home_services/` directory contains 42 Markdown documents describing a fictional HomeEase Services business. Coverage includes:

- Company profile and service areas
- Plumbing, electrical, and HVAC services
- Pricing and payment policies
- Booking and cancellation rules
- Warranties and maintenance plans
- Operational procedures
- Customer support FAQs
- Safety and escalation policies

The knowledge base is sample data. It is not based on, or a representation of, a real business, and its fictional contact details must not be treated as real service channels.

## Technology

| Component | Technology |
|---|---|
| API | Python, FastAPI, Pydantic |
| LLM | Google Gemini Developer API |
| Embeddings | Cloudflare Workers AI, `@cf/baai/bge-base-en-v1.5` |
| Vector database | Qdrant Cloud or compatible Qdrant REST deployment |
| Vector configuration | 768 dimensions, cosine distance, CLS pooling |
| Document formats | Markdown (`.md`) and plain text (`.txt`) |
| Testing | Python `unittest` and `pytest`-compatible test modules |

The project declares Python `>=3.13` in `pyproject.toml`. The backend dependency list is in `backend/requirements.txt`.

## Prerequisites

- Python 3.13 or newer, as required by `pyproject.toml`
- A Gemini API key
- A Cloudflare account ID and Workers AI API token
- A Qdrant deployment URL and API key
- Network access to Gemini, Cloudflare Workers AI, and Qdrant

Create credentials in the providers' own consoles. Do not commit credentials to source control.

## Local setup

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/Prasad7Paigude/Swappable_RAG_Chatbot.git
cd Swappable_RAG_Chatbot

python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip install pytest pyyaml
```

The project does not currently provide a lock file or a complete install-all script. Install test dependencies separately when running the test suite.

### 2. Configure environment variables

Copy `.env.example` to a local environment file and replace placeholder values:

```bash
cp .env.example .env
```

The FastAPI process itself reads environment variables directly. Export the variables in the shell or use an environment loader supported by the process manager.

Required variables:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Authenticates Gemini answer generation |
| `GEMINI_MODEL` | Gemini model ID; default is `gemini-3.5-flash-lite` |
| `CLOUDFLARE_API_TOKEN` | Authenticates Cloudflare Workers AI |
| `CLOUDFLARE_ACCOUNT_ID` | Identifies the Cloudflare account |
| `EMBEDDING_MODEL` | Workers AI embedding model |
| `EMBEDDING_DIMENSIONS` | Embedding vector size; expected default is `768` |
| `EMBEDDING_POOLING` | Embedding pooling mode; expected default is `cls` |
| `QDRANT_URL` | Qdrant REST base URL |
| `QDRANT_API_KEY` | Authenticates Qdrant |
| `PUBLIC_FRONTEND_ORIGIN` | Exact browser origin allowed by CORS |

Do not use `WORKERS_AI_*` variable names for this application. The code reads `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.

### 3. Ingest the knowledge base

```bash
python -m ingestion.ingest \
  --source ./knowledge_bases/home_services \
  --business-id home-services
```

The ingestion command:

1. Resolves the business ID against the server-side allowlist.
2. Recursively discovers `.md` and `.txt` files.
3. Parses YAML frontmatter and rejects document business-ID mismatches.
4. Skips documents marked `draft` or `deprecated`.
5. Splits documents into overlapping chunks.
6. Generates 768-dimensional embeddings.
7. Creates or validates the target Qdrant collection.
8. Upserts deterministic point IDs.
9. Deletes stale points for that business after a successful upsert.

For a valid run, the target collection and embedding dimensions must match the configured values.

### 4. Start the API

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

The API does not enable Swagger UI or ReDoc; `docs_url`, `redoc_url`, and `openapi_url` are disabled.

## API

### Health check

```http
GET /api/v1/health
```

Example:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Response:

```json
{
  "status": "ok"
}
```

### Chat

```http
POST /api/v1/chat
Content-Type: application/json
```

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "business_id": "home-services",
    "message": "What are the standard operating hours?",
    "history": []
  }'
```

Request fields:

| Field | Type | Constraints |
|---|---|---|
| `business_id` | string | Required; must match a server allowlist entry |
| `message` | string | Required; 1–2000 characters |
| `history` | array | Optional; at most 6 messages |

History entries require a `role` of `user` or `assistant` and non-empty content with a maximum of 2000 characters per message.

Example success response:

```json
{
  "answer": "The supplied information describes standard operating hours.",
  "sources": [
    {
      "title": "Standard Operating Hours and Public Holiday Schedule"
    }
  ],
  "request_id": "00000000-0000-0000-0000-000000000000"
}
```

The exact answer and source list depend on retrieval and the configured provider/model.

### Error responses

| Status | Meaning |
|---|---|
| `400` | Unknown business ID, invalid input, or chat-level validation failure |
| `422` | FastAPI/Pydantic request validation failure |
| `502` | Retrieval, Gemini generation, or answer-validation failure |
| `500` | Unexpected server error |

Error bodies intentionally avoid exposing credentials or upstream internals.

## Evaluation

A 30-question HomeEase dataset is included at `evaluation/questions/home_services_questions.json`.

Run the dataset validation and dry run:

```bash
python evaluation/run_evaluation.py
```

Execute it against a running API:

```bash
RAG_EVAL_BASE_URL=http://127.0.0.1:8000 \
python evaluation/run_evaluation.py --execute
```

Results are written to `evaluation/results/`.

The evaluation runner makes no automatic correctness judgment. It collects HTTP status, answers, sources, request IDs, and errors for manual review.

An earlier evaluation produced and stored 30 result records. Its HTTP 502 failures and answer-quality findings are recorded in `evaluation/results/manual_review_20261208.md`; they should be treated as evidence of known reliability and quality risks, not as current deployment metrics.

## Testing

Run the test suite:

```bash
python -m pytest tests/ -q
```

Tests cover:

- API health and chat routes
- CORS behavior
- Tenant and collection isolation
- Document processing and frontmatter
- Chunking and deterministic point IDs
- Embedding response validation
- Qdrant collection and reconciliation behavior
- Retrieval result construction
- Gemini prompt/citation behavior
- Currency-claim validation
- Evaluation dataset validation

Most tests use mocks and make no live external calls.

Live provider smoke tests are separate and require credentials:

```bash
python backend/test_connections.py
```

## Project status

Implemented and represented in the repository:

- FastAPI health and chat endpoints
- Server-side business-ID allowlisting
- 42-document HomeEase knowledge base
- Standalone ingestion CLI
- Cloudflare Workers AI embeddings
- Qdrant REST storage and retrieval
- Gemini answer generation
- Citation mapping and currency validation
- Evaluation dataset and runner

Not implemented or not verified:

- Public React/Vite sample page and iframe widget
- Custom-demo 50-message/7-day controls
- Other preset knowledge bases
- Confirmed public deployment
- Long-term provider and embedding reliability verification
- License file

The project should be considered a backend/RAG implementation in active development, not a production-ready hosted service.

## Security and operational notes

- Never commit `.env`, `.dev.vars`, API keys, or Cloudflare/Qdrant credentials.
- Restrict `PUBLIC_FRONTEND_ORIGIN` to the exact browser origin that may call the API.
- Keep collection names server-controlled; never accept them from the client.
- Re-ingestion replaces or reconciles points by deterministic chunk IDs.
- Stale-point deletion occurs only after successful upsert.
- API errors return generic messages and avoid logging raw exception text that could contain credentials.
- The fictional knowledge base contains illustrative contact details and should not be used for real emergency or legal guidance.

## Repository layout

```text
backend/
  main.py                 # FastAPI application
  services/chat.py        # Chat orchestration
  services/tenant.py      # Business-ID validation
  requirements.txt        # Backend dependencies

ingestion/
  config.py               # Business-to-Qdrant mapping
  document_processor.py   # Parsing and chunking
  embedding_service.py    # Cloudflare embeddings
  qdrant_store.py         # Qdrant REST operations
  retrieval_service.py    # Business-scoped retrieval
  answer_service.py       # Gemini generation and citation logic
  ingest.py               # Standalone ingestion CLI

knowledge_bases/
  home_services/          # Fictional HomeEase documents
  DOCUMENT_MANIFEST.md    # Knowledge-base inventory
  DOCUMENT_STANDARD.md    # Document authoring rules

evaluation/
  questions/              # Evaluation dataset
  run_evaluation.py       # Dataset runner
  results/                # Stored evaluation artifacts

tests/                    # Unit and mocked integration tests
```

## Contributing

Contributions should preserve:

- Server-controlled tenant routing
- Evidence-grounded answers
- No fine-tuning claims
- No invented business facts
- No secret or credential logging
- Deterministic, idempotent ingestion
- Clear separation between implemented and not-yet-implemented features

Before adding a new business, add its public ID and collection mapping to `ingestion/config.py`, add reviewed source documents, ingest them, and add business-specific evaluation coverage.

## License

No license file is present in the repository. All rights remain with the repository owner unless a license is added.
