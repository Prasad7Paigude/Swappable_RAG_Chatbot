# Project Development History — Swappable RAG Chatbot

**Source:** `https://github.com/Prasad7Paigude/Swappable_RAG_Chatbot`
**Primary branch:** `main`
**Remote:** `origin` → `https://github.com/Prasad7Paigude/Swappable_RAG_Chatbot.git`
**Audit date:** 2026-12-08
**Auditor:** OpenCode agent (Plan mode — inspection only)

---

## 1. Repository History Coverage and Limitations

| Property | Value |
|---|---|
| Total commits available | **8** (from initial commit to HEAD `f848887d55cd3bb443c34dc1ec3e975f4427b94e`) |
| History depth | **Complete** — full history available locally; no shallow-clone limitation |
| Remote tracking | `origin/main` tracks the same 8 commits; no local/remote divergence |
| Branches | `main` only (no feature branches, no merges) |
| Tags | None |
| Authors | `Prasad7Paigude` / `Prasad Paigude` (two email identities used) |
| Date range | 2026-11-30 16:26 to 2026-12-04 19:27 (+0530) |
| Deleted files in history | None — `git log --all --diff-filter=D` returns no entries |
| Reflog | Not relied upon; all evidence is from permanent commit history |

The repository history is **complete and linear**. All 8 commits are available. No commits were skipped or excluded from this investigation.

---

## 2. Chronological Commit Table

| # | Commit hash | Date (IST) | Author | Subject | Changed files |
|---|---|---|---|---|---|
| 1 | `26a142c6` | 2026-11-30 16:26:32 | Prasad Paigude | Initial commit | `README.md` (1 line) |
| 2 | `dc7da528` | 2026-11-30 17:32:39 | Prasad7Paigude | chore(project): initialize repository with env template and gitignore | `.env.example`, `.gitignore`, `AGENTS.md` (1194 lines), `RAG_CHATBOT_PROJECT_REFERENCE.md` (1817 lines), `test.py` (26-line Groq probe) |
| 3 | `34e99f88` | 2026-12-01 17:19:11 | Prasad7Paigude | feat(backend): add minimal FastAPI health endpoint | `backend/main.py`, `backend/requirements.txt` |
| 4 | `183dfca2` | 2026-12-01 18:55:38 | Prasad7Paigude | feat(integrations): add external API connection smoke tests | `.env.example`, `backend/services/connections.py`, `backend/test_connections.py` |
| 5 | `0077e040` | 2026-12-03 18:00:34 | Prasad7Paigude | feat(rag): implement embeddings and Qdrant ingestion pipeline | `ingestion/__init__.py`, `ingestion/config.py`, `ingestion/document_processor.py`, `ingestion/embedding_service.py`, `ingestion/ingest.py`, `ingestion/qdrant_store.py`, `backend/requirements.txt`, `tests/__init__.py`, `tests/test_document_processor.py`, `tests/test_embedding_service.py`, `tests/test_ingest.py`, `tests/test_qdrant_store.py` |
| 6 | `8cce18b2` | 2026-12-03 18:09:35 | Prasad7Paigude | feat(rag): add business-isolated retrieval service | `ingestion/retrieval_service.py`, `tests/test_retrieval_service.py` |
| 7 | `3aa4ac42` | 2026-12-03 18:37:24 | Prasad7Paigude | feat(rag): add grounded answer generation service | `ingestion/answer_service.py`, `tests/test_answer_service.py` |
| 8 | `f848887d` | 2026-12-04 19:27:38 | Prasad7Paigude | feat(rag): complete swappable chatbot API and knowledge ingestion | `backend/main.py`, `backend/services/chat.py`, `backend/services/tenant.py`, `ingestion/document_processor.py`, `ingestion/ingest.py`, `backend/__init__.py`, `backend/requirements.txt`, `.env.example`, 42 knowledge-base documents under `knowledge_bases/home_services/`, `knowledge_bases/DOCUMENT_MANIFEST.md`, `knowledge_bases/DOCUMENT_STANDARD.md`, `knowledge_bases/_reference/home_services/canonical_business_spec (2).md`, `tests/test_chat_api.py`, `tests/test_cors.py`, `tests/test_frontmatter.py`, `tests/test_tenant_isolation.py` |

Working-tree state at audit time: **8 tracked files modified** (uncommitted) and **9 untracked items** (see Section 5 below). The uncommitted changes include the currency-validation feature added after commit `f848887d`.

---

## 3. Feature Development Timeline

### 2026-11-30 — Project initialization
- `26a142c6`: Empty repository bootstrap (`README.md` only).
- `dc7da528`: Project foundation — `.env.example` (placeholder env vars), `.gitignore`, `AGENTS.md` operating contract, `RAG_CHATBOT_PROJECT_REFERENCE.md` master product/architecture reference, `test.py` (a 26-line Groq connectivity probe script, not part of the engine).

### 2026-12-01 — Backend and integration scaffolding
- `34e99f88`: Minimal FastAPI backend with `GET /api/v1/health` (`backend/main.py`) plus `backend/requirements.txt` (fastapi, uvicorn, httpx, python-dotenv, pyyaml). First functional backend code.
- `183dfca2`: External API connection smoke tests (`backend/services/connections.py`, `backend/test_connections.py`). These test Groq, OpenRouter, Workers AI, and Qdrant connectivity **independently with live calls**. They live under `backend/`, not `tests/`, and are **not** collected by `pytest tests/`.

### 2026-12-03 — Core RAG pipeline (three commits in ~37 minutes)
- `0077e040`: Embeddings (`ingestion/embedding_service.py` — Cloudflare Workers AI BGE Base, 768 dims, CLS pooling), Qdrant storage (`ingestion/qdrant_store.py` — REST API, deterministic UUID5 point IDs, stale-point reconciliation), shared config (`ingestion/config.py` — `BUSINESS_COLLECTIONS = {"home-services": "home_services"}`), ingestion CLI (`ingestion/ingest.py`), document processing (`ingestion/document_processor.py` — recursive `rglob("*")`, YAML frontmatter parsing/stripping, chunking, metadata preservation). Test suite added.
- `8cce18b2`: Business-isolated retrieval (`ingestion/retrieval_service.py` — resolves business ID to collection server-side before any cloud call, embeds query via Workers AI BGE Base/CLS, queries Qdrant with `DEFAULT_TOP_K = 5`, returns `RetrievedChunk` objects).
- `3aa4ac42`: Grounded answer generation (`ingestion/answer_service.py` — original version: system prompt instructing retrieval-only answers, `REFUSAL:` token convention, `[Source: {title}]` citation format, provider selection Groq primary/OpenRouter fallback). Test suite added (27 tests).

### 2026-12-04 — Backend API and ingestion completion
- `f848887d`: Completed the swappable chatbot API and knowledge ingestion. Added `backend/main.py` (FastAPI app with `GET /api/v1/health` and `POST /api/v1/chat`), `backend/services/chat.py` (orchestration: tenant resolution → retrieval → answer generation), `backend/services/tenant.py` (business-ID → collection resolution), and `ingestion/document_processor.py` updates. Added 42 HomeEase knowledge-base documents under `knowledge_bases/home_services/` plus governance files (`DOCUMENT_MANIFEST.md`, `DOCUMENT_STANDARD.md`, canonical spec). Added `tests/test_chat_api.py`, `tests/test_cors.py`, `tests/test_frontmatter.py`, `tests/test_tenant_isolation.py`.

---

## 4. Architecture Evolution by Subsystem

### 4.1 Ingestion pipeline
- **Original (commit `0077e040`):** Standalone CLI (`ingestion/ingest.py`) with document processing, embeddings, Qdrant upsert, stale-point reconciliation, deterministic UUID5 point IDs (`make_point_id`), `ensure_collection` (create-or-validate, never auto-delete/recreate).
- **Current:** Same architecture, extended in `f848887d` with full frontmatter metadata preservation (all 8 YAML fields), status filtering (skips `draft`/`deprecated`), business-ID mismatch abort, and the 42-document HomeEase knowledge base.
- **Reliability:** Deterministic IDs make re-ingestion idempotent; stale-point deletion only runs after a successful upsert (tested in `test_ingest.py` and `test_qdrant_store.py`).

### 4.2 Retrieval layer
- **Original (commit `8cce18b2`):** `DEFAULT_TOP_K = 5`, cosine distance, `with_payload: True`, `with_vector: False`, server-side business-ID resolution before any cloud call.
- **Current:** Unchanged. `RetrievedChunk` dataclass carries `content`, `source_filename`, `source_title`, `source_id`, `chunk_index`, `score`.
- **Assessment:** Simple and correct. No score threshold — all top-5 results returned regardless of relevance. Fixed `top_k=5` with no tunability.

### 4.3 Answer generation layer — MAJOR EVOLUTION
- **Original (commit `3aa4ac42`):** Concise system prompt ("answers ONLY from retrieved context… reply with REFUSAL:"), `[Source: {title}]` citation format, `_extract_sources(chunks)` returned titles for ALL retrieved chunks (not just cited ones), no citation-ID validation.
- **Current (working tree, uncommitted):** Rewritten detailed system prompt with explicit rules (never invent prices, preserve exact values/units, associate values with correct service, handle ambiguity/contradiction with REFUSAL, multi-detail without filling gaps). Citation format changed from `[Source: {title}]` to `[S{index}]` IDs. New methods `_assign_citation_ids`, `_extract_citations`, `_map_citations_to_sources` validate cited IDs against the assigned set and reject unknown IDs. Output no longer includes inline "Sources" section in answer body.
- **Why changed:** Stronger grounding and citation integrity; citation IDs are machine-validatable.

### 4.4 Currency validation — NEW IN WORKING TREE (uncommitted)
- **Introduced:** After commit `f848887d`, in the uncommitted working-tree changes to `backend/services/chat.py` and `ingestion/answer_service.py`.
- **What:** `validate_currency_claims(answer, chunks)` — extracts integer currency amounts (₹, INR, Rs., rupees) from the answer and requires each to appear in retrieved chunk evidence. Rejects decimal amounts entirely. Fail-closed (returns False on any error).
- **Wired in:** `handle_chat()` calls it on every generated answer (including refusals) and raises `ChatError(502, "Unable to generate answer")` if validation fails.
- **Tests:** Added to `tests/test_answer_service.py` (16 currency validation tests) and `tests/test_chat_api.py` (currency-related API tests).
- **Risk:** Runs on refusals too (wasted but harmless since REFUSAL_TEXT has no currency). Can turn a valid answer into a 502 if the model emits a currency amount not in evidence (e.g. HS-027-style invented price would be caught here — but only if the answer reaches validation; if retrieval/generation already failed with 502, validation never runs).

### 4.5 Chat API layer
- **Original:** `GET /api/v1/health` only (`34e99f88`).
- **Current:** `GET /api/v1/health` + `POST /api/v1/chat` (`f848887d`), Pydantic request/response models, CORS with single configured origin (`PUBLIC_FRONTEND_ORIGIN`), no wildcard, `docs_url`/`redoc_url`/`openapi_url` disabled.
- **Validation:** `business_id` (non-empty), `message` (1-2000 chars), `history` (max 6, roles user/assistant, non-empty content).

### 4.6 Tenant / business isolation
- **Original:** `ingestion/config.py` `BUSINESS_COLLECTIONS` registry (`0077e040`).
- **Current:** `backend/services/tenant.py` `resolve_business_collection()` reuses the same registry as the single source of truth; rejects unknown/empty/non-string/bool IDs with `UnknownBusinessError` → HTTP 400 before any cloud call. Client never supplies a collection name.

### 4.7 Frontend / widget
- **Never implemented.** No React/Vite/TypeScript code exists in the repository. `src/main.py` is a Cloudflare Workers ASGI stub (health endpoint only) from the **rejected** hosting path (reference §7.6: `pywrangler sync` failed on Windows; Render Free selected instead). `wrangler.jsonc` configures this rejected path. No iframe route, no sample page, no widget.

### 4.8 Custom-demo controls (D1 cap/expiry)
- **Never implemented.** No D1 client code, no usage tracking, no expiry logic, no atomic conditional update. Documented in the reference (§7.7, §12.3, §12.4) but zero code exists.

### 4.9 Deployment
- **Never deployed.** Backend target was Render Free; no evidence of a deployed service in the repository. Evaluation was run against some backend (URL not recorded in the results artifact) that had a populated `home_services` Qdrant collection (evidence: HS-001–HS-010 returned real KB answers).

---

## 5. Working-Tree State at Audit Time (uncommitted / untracked)

### Modified tracked files (not committed)
- `.gitignore` — added `node_modules/`, `.wrangler/`, `.venv-workers/`, `python_modules/`, `pylock.toml`, `src/vendor/` entries.
- `RAG_CHATBOT_PROJECT_REFERENCE.md` — backend hosting changed from "Cloudflare Python Workers primary; Render Free fallback" to "Render Free (FIXED)"; added Section 10.6 documenting the 42-document HomeEase knowledge base; updated hosting/runtime wording throughout.
- `backend/services/chat.py` — added `validate_currency_claims` call (currency guard) after answer generation.
- `ingestion/answer_service.py` — added currency patterns, `validate_currency_claims()`, rewritten system prompt, `[S{N}]` citation-ID system.
- `knowledge_bases/home_services/support/faq_booking_cancellation_and_payments.md` — 2-line change.
- `knowledge_bases/home_services/support/faq_service_areas_and_pricing.md` — 2-line change.
- `knowledge_bases/home_services/support/faq_warranties_and_maintenance_plans.md` — 2-line change.
- `tests/test_answer_service.py` — +624 lines (currency validation tests).
- `tests/test_chat_api.py` — +90 lines (currency validation API tests).

### Untracked items
- `.tmp_probe_openrouter.py` — temporary OpenRouter connectivity probe (live calls). **Should not be committed.**
- `evaluation/` — dataset (`questions/home_services_questions.json`), runner (`run_evaluation.py`), results (`results/evaluation_20261208_111508.json`, `results/manual_review_20261208.md`), `__pycache__/`.
- `highlights.json` — empty `{"files": {}}`.
- `pyproject.toml` — project config; `requires-python = ">=3.13"` (environment has Python 3.12.10 — a mismatch).
- `src/` — `src/main.py` Cloudflare Workers ASGI stub (rejected hosting path).
- `tests/test_run_evaluation.py` — evaluation runner tests.
- `wrangler.jsonc` — Cloudflare Wrangler config for the rejected Workers path.
- `PROJECT_DEVELOPMENT_HISTORY.md` and `PROJECT_STATUS_AUDIT_2026-12-08.md` — prior (unverified) audit artifacts, replaced by this investigation.

### Gitignored (not shown in status)
- `.env` (exists on disk with real secrets — **must not be committed**), `.venv/`, `__pycache__/`, `.pytest_cache/`, `.venv-worker/`, `python_modules/`, `pylock.toml`.

---

## 6. Deleted or Abandoned Work

- **No files were ever deleted** from the repository (`git log --all --diff-filter=D` is empty).
- **Abandoned / not implemented (documented in reference, zero code):**
  - Cloudflare Python Workers backend (`src/main.py` stub only; rejected hosting path).
  - Cloudflare Pages frontend (no React/Vite code).
  - Cloudflare D1 custom-demo storage (no D1 code).
  - cron-job.org keep-alive (not configured).
  - Frontend React/Vite widget and sample page (not built).
  - Preset knowledge bases: restaurant, cake_shop, boutique_hotel (no folders, no documents).
  - Custom-demo D1 cap/expiry enforcement (no code).
- **`test.py`** (root, commit `dc7da528`): A 26-line Groq probe using `gpt-oss-120b` (a different model than the engine's `gpt-oss-20b`). Scratch script, not integrated into the engine or test suite.
- **`backend/test_connections.py` and `backend/services/connections.py`** (commit `183dfca2`): Live-connection smoke tests under `backend/` — not collected by `pytest tests/`; make live external calls, so they cannot run in this audit environment.

---

## 7. Regression and Removal Timeline

No regressions or removals are visible in the 8-commit history — every commit adds functionality, nothing is removed or reverted.

Potential issues in the current code (not linked to a specific regression commit, as they are present from introduction):
1. **No score threshold on Qdrant queries** — all top-5 results returned regardless of relevance (`retrieval_service.py`, commit `8cce18b2`). Could return irrelevant chunks or miss relevant ones.
2. **Fixed `DEFAULT_TOP_K = 5`** — not tunable from the API.
3. **Currency validation runs on every answer including refusals** (working tree, uncommitted) — harmless but unnecessary computation.
4. **`validate_currency_claims` does not verify service-to-price association** — an amount appearing anywhere in any chunk passes validation even if it belongs to a different service (documented limitation in `answer_service.py`; tested by `test_amount_in_unrelated_chunk_passes`).

---

## 8. Evaluation History

- `evaluation/questions/home_services_questions.json` — 30-question dataset, version 1.0, created 2026-12-05. Distribution: 10 direct_factual, 6 multi_detail_retrieval, 5 policy_edge_cases, 3 combined_facts, 6 unanswerable. Untracked.
- `evaluation/run_evaluation.py` — standalone runner; dry-run by default, `--execute` sends one POST per question to `/api/v1/chat`. Untracked.
- `evaluation/results/evaluation_20261208_111508.json` — single execution, 2026-12-08T11:15:08Z. 13 HTTP 200, 17 HTTP 502. Untracked.
- `evaluation/results/manual_review_20261208.md` — manual scoring report. Untracked.
- `tests/test_run_evaluation.py` — mocked tests for the runner (no live calls).

The evaluation was executed **once** (12-08). No earlier evaluation runs exist in the repository.

---

## 9. Critical Commit References

| Commit | Significance |
|---|---|
| `f848887d` | HEAD. Complete chatbot API + ingestion pipeline + 42-document HomeEase KB. Current committed state. |
| `3aa4ac42` | Grounded answer generation — original system prompt, `REFUSAL:` token, `[Source: {title}]` citations. Later superseded by uncommitted currency-validation changes. |
| `8cce18b2` | Business-isolated retrieval — server-side business-ID → collection, `DEFAULT_TOP_K = 5`. |
| `0077e040` | Embeddings + Qdrant ingestion — foundational data pipeline, deterministic UUID5 IDs, stale-point reconciliation. |
| `34e99f88` | Minimal FastAPI health endpoint — the only backend endpoint that existed before the full chat API. |
| `dc7da528` | Project foundation — `AGENTS.md`, `RAG_CHATBOT_PROJECT_REFERENCE.md`, `.env.example`, `.gitignore`. |

---

## 10. Historical Lessons for the Remaining 12-Hour (4-Session) Schedule

1. **The RAG codebase is complete and tested but never proven end-to-end against a populated Qdrant collection in this repository.** All 263 unit tests pass with mocks; no cloud calls are made. The evaluation artifact shows a backend *did* answer real KB questions (HS-001–HS-010), so a `home_services` collection existed at evaluation time — but there is **no local evidence** of when/how ingestion was run or against which Qdrant instance. This is an UNKNOWN to resolve.

2. **The 17 HTTP 502 failures are NOT explained by a missing Qdrant collection.** If the collection were absent, *all* retrieval calls would fail with 502. Since HS-001–HS-010 succeeded, the collection had data. The 502s are intermittent upstream failures (Qdrant / Workers AI / Groq) or transient rate-limiting. Root cause cannot be determined from local artifacts (no Render/Qdrant/Workers AI logs available).

3. **HS-008 (unnecessary refusal) and HS-027 (invented per-kilogram price) are confirmed from the KB:** HE-PRC-001 documents "Water Tank Cleaning (≤ 2,000 L) = ₹1,199"; HE-PRC-003 documents "Refrigerant Recharge (R32/R410A) = ₹2,699 up to 1.0 kg" (flat rate, no per-kg rate). HS-027's "₹2,699 per kg" is an invented material detail, confirmed by comparing the answer to the source.

4. **All 6 unanswerable questions returned 502, not refusals.** The refusal path (`REFUSAL:` → `REFUSAL_TEXT`, empty sources) exists and is tested, but it only triggers when retrieval returns chunks *and* the model emits `REFUSAL:`, or when retrieval returns empty. With 502s, neither path is reached. Fixing the 502s is a prerequisite to measuring refusal behavior.

5. **Currency validation (uncommitted) would have caught HS-027's invented ₹2,699/kg** — *if* the answer had reached validation. It did (HS-027 was HTTP 200), but the validation was not active at evaluation time. The uncommitted change adds this guard.

6. **Frontend/widget and custom-demo D1 controls are entirely absent.** These are P0/P1 gaps requiring new code, not fixes to existing code.

7. **`pyproject.toml` requires Python >=3.13** but the local environment is Python 3.12.10. This is a potential deployment/build compatibility issue (untracked file, may not reflect the deployed Render environment).

---

## 11. Reproduction Information

To reproduce this investigation:
```
cd D:\Desktop\Projects\Swappable_RAG_Chatbot
git log --all --format="%H %ai %an <%ae> %s"
git log --all --stat
git log --all --diff-filter=D          # confirms no deleted files
git status --short --branch           # shows modified + untracked
git diff                              # shows uncommitted currency-validation changes
python -m pytest tests/ -q            # 263 passed (verified)
```
No cloud calls, no ingestion, no deployment are required to reproduce the inspection results above.
