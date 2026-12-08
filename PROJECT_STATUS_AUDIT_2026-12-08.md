# Project Status Audit — Swappable RAG Chatbot

**Audit date:** 2026-12-08
**Repository:** https://github.com/Prasad7Paigude/Swappable_RAG_Chatbot
**Branch:** `main` (tracking `origin/main`)
**HEAD commit:** `f848887d55cd3bb443c34dc1ec3e975f4427b94e` — `feat(rag): complete swappable chatbot API and knowledge ingestion` (2026-12-04 19:27:38 +0530)
**Total commits inspected:** 8 (full history available, no shallow clone)
**Auditor:** OpenCode agent (Plan mode — inspection only)
**Hard constraint:** 4 sessions, 3 hours each, 12 hours maximum; ends end of Session 4. No fifth session or deadline extension.

---

## Status Legend (one status per item)

| Status | Meaning |
|---|---|
| DONE AND VERIFIED | Implemented AND verified with tests/deployment evidence |
| IMPLEMENTED BUT NOT VERIFIED | Code exists; not verified by tests or deployment |
| PARTIALLY DONE | Started; incomplete |
| NOT DONE | Not implemented |
| BLOCKED | Cannot proceed without an external decision/resource |
| FAILED | Implemented but verified broken |

---

## 1. Executive Summary

The Swappable RAG Chatbot engine has a complete, well-structured, well-tested codebase: FastAPI backend, tenant-scoped retrieval, Cloudflare Workers AI BGE Base embeddings (768 dims, CLS pooling), Qdrant vector storage, LLM answer generation with citation extraction and currency validation, and a standalone ingestion pipeline. All **263 unit tests pass** (verified by running `pytest tests/`).

**However, the system is not yet operational as a credible public demo.**

**Critical finding:** The evaluation artifact (`evaluation/results/evaluation_20261208_111508.json`) shows 17 of 30 questions returned HTTP 502. Critically, HS-001–HS-010 returned **real, correct knowledge-base answers** (e.g. ₹499 tap replacement, 08:00–20:00 hours), which proves the `home_services` Qdrant collection **existed and contained data at evaluation time**. The claim that "ingestion was never run / collection is empty" is **NOT supported by evidence**. The 502s are intermittent upstream failures (Qdrant / Workers AI / Groq) or transient issues — root cause is **UNKNOWN** from local artifacts (no provider logs available).

**Confirmed answer-quality issues:**
- HS-008: unnecessary refusal — KB (HE-PRC-001) documents "Water Tank Cleaning (≤ 2,000 L) = ₹1,199" but the chatbot refused.
- HS-027: invented per-kilogram price — KB (HE-PRC-003) documents "Refrigerant Recharge (R32/R410A) = ₹2,699 flat for up to 1.0 kg" but the answer said "₹2,699 per kg".

**Missing entirely (not implemented):** frontend/widget, custom-demo D1 cap/expiry, deployed backend, preset knowledge bases, complete README.

---

## 2. Current Repository and Git Status

| Property | Value |
|---|---|
| Repository | https://github.com/Prasad7Paigude/Swappable_RAG_Chatbot |
| Branch | `main` (tracking `origin/main`; no divergence) |
| HEAD commit | `f848887d` (2026-12-04) |
| Total commits | 8 (linear, full history) |
| Remote | `origin` → fetch + push (same 8 commits) |
| Tags | None |
| Deleted files in history | None |

### Modified tracked files (uncommitted — 8 files)
- `.gitignore` — added Wrangler/Cloudflare artifact exclusions
- `RAG_CHATBOT_PROJECT_REFERENCE.md` — hosting changed to Render Free (FIXED); added Section 10.6 (42-doc KB)
- `backend/services/chat.py` — added currency-validation guard (uncommitted)
- `ingestion/answer_service.py` — added currency validation, `[S{N}]` citation IDs, rewritten system prompt (uncommitted)
- `knowledge_bases/home_services/support/faq_booking_cancellation_and_payments.md` — 2-line change
- `knowledge_bases/home_services/support/faq_service_areas_and_pricing.md` — 2-line change
- `knowledge_bases/home_services/support/faq_warranties_and_maintenance_plans.md` — 2-line change
- `tests/test_answer_service.py` — +624 lines (currency validation tests)
- `tests/test_chat_api.py` — +90 lines (currency validation API tests)

### Untracked items (9)
- `.tmp_probe_openrouter.py` — temporary OpenRouter probe (live calls); **exclude from commit**
- `evaluation/` — dataset, runner, results (should be committed)
- `highlights.json` — empty `{"files": {}}` (exclude)
- `pyproject.toml` — project config; `requires-python >=3.13` but env is Python 3.12.10 (review before commit)
- `src/` — Cloudflare Workers ASGI stub (rejected hosting path; exclude)
- `tests/test_run_evaluation.py` — evaluation runner tests (should be committed)
- `wrangler.jsonc` — Cloudflare Wrangler config (rejected path; exclude)
- `PROJECT_DEVELOPMENT_HISTORY.md` — this investigation's history report (should be committed)
- `PROJECT_STATUS_AUDIT_2026-12-08.md` — this status audit (should be committed)

### Gitignored (not committed, contains secrets)
- `.env` — exists on disk with real credentials; **must never be committed**

---

## 3. Project Reference Version and Limitations

**Document:** `RAG_CHATBOT_PROJECT_REFERENCE.md` (working-tree version, modified but uncommitted)

**Key FIXED decisions (verified against code):**
- Backend: Python + FastAPI; hosting Render Free (was Cloudflare Python Workers, changed after `pywrangler sync` failed on Windows)
- Embeddings: Cloudflare Workers AI `@cf/baai/bge-base-en-v1.5`, 768 dims, CLS pooling (verified in `embedding_service.py`)
- Vector DB: Qdrant Cloud Free, one collection per business, 768 dims, cosine, REST API (verified in `qdrant_store.py`)
- LLM: Groq primary (`openai/gpt-oss-20b`), OpenRouter fallback (`openrouter/free`); configurable (verified in `answer_service.py`)
- Business separation: server-side `BUSINESS_COLLECTIONS = {"home-services": "home_services"}` (verified in `config.py`, `tenant.py`)
- Custom demo: 50 messages OR 7 days, server-side via D1 (**NOT implemented in code**)
- Evaluation: 30 questions (10/6/5/3/6) (verified in dataset)
- Public demo: fictional home-services business (HomeEase), 42 documents (verified in KB)

**Limitations identified in the reference itself (§10.6):**
1. Canonical spec filename mismatch: disk file is `canonical_business_spec (2).md` but manifest and all 42 document frontmatter reference `canonical_business_spec.md`. Documentation/reference mismatch only; does not affect ingestion.
2. **Outdated concern (not applicable to current code):** Reference §10.6 claims `Path.iterdir()` non-recursive discovery would find zero documents. **Verified false** — current `document_processor.py` uses recursive `folder.rglob("*")` (line 345) and correctly discovers all 42 documents in subdirectories. This reference issue is stale.
3. **Outdated concern (not applicable to current code):** Reference §10.6 claims frontmatter is not parsed/metadata not captured. **Verified false** — current code parses YAML frontmatter, strips it from chunk text, and preserves all 8 metadata fields on each chunk (verified in `document_processor.py` and `test_frontmatter.py`).

**Open decision (reference §22.1):** How a Render backend accesses Cloudflare D1 for custom-demo usage counts — Render does not receive a Cloudflare Worker D1 binding automatically. This is an implementation blocker for custom-demo enforcement, not yet resolved.

---

## 4. Milestone Audit (A–G)

### A. RAG Engine and Backend

| Item | Status | Evidence |
|---|---|---|
| FastAPI `/api/v1/health` | DONE AND VERIFIED | `backend/main.py:54`; `tests/test_chat_api.py::test_health_endpoint_still_functional` passes |
| FastAPI `POST /api/v1/chat` | DONE AND VERIFIED | `backend/main.py:59`; schema + validation tests pass |
| LLM provider config (Groq primary, OpenRouter fallback) | DONE AND VERIFIED | `ingestion/answer_service.py:29-32`; `test_provider_and_model_selection` passes |
| Provider/model configurable via env | DONE AND VERIFIED | `_instantiate_services()` reads `DEFAULT_LLM_PROVIDER`/`DEFAULT_LLM_MODEL`; tests pass |
| Embedding provider (Workers AI BGE Base, 768, CLS) | DONE AND VERIFIED | `ingestion/embedding_service.py:24-26`; pooling test passes |
| Vector DB (Qdrant REST, one collection/business) | DONE AND VERIFIED | `ingestion/qdrant_store.py`; collection lifecycle tests pass |
| Retrieval + context construction | DONE AND VERIFIED | `ingestion/retrieval_service.py`; `DEFAULT_TOP_K=5`; isolation tests pass |
| Prompt grounding + refusal behavior | DONE AND VERIFIED (unit level) | Rewritten system prompt in working tree; refusal tests pass; **not verified end-to-end** (502s block live refusals) |
| Source citation + attribution | DONE AND VERIFIED (unit level) | `[S{N}]` citation IDs validated/mapped; tests pass; **not verified end-to-end** |
| Output validation (currency guard) | IMPLEMENTED BUT NOT VERIFIED | Uncommitted in working tree; unit tests pass; not tested against live provider |
| Error handling + timeouts | DONE AND VERIFIED (unit level) | `ChatError` 400/502 mapping; sanitized error messages; no secret leakage tests pass |
| Environment-variable configuration | DONE AND VERIFIED | `.env.example` documents all required vars; code reads env only |
| API request validation | DONE AND VERIFIED | Pydantic models; `test_chat_api.py` 422/400 tests pass |
| Business ID validation (allowlist) | DONE AND VERIFIED | `tenant.py` rejects unknown IDs before cloud calls; tests pass |
| Per-business KB isolation | DONE AND VERIFIED (unit level) | Server-side collection resolution; cross-business tests pass; **not verified against live Qdrant** |

### B. Knowledge Ingestion

| Item | Status | Evidence |
|---|---|---|
| Standalone folder-based ingestion CLI | DONE AND VERIFIED | `ingestion/ingest.py`; `python -m ingestion.ingest --source ... --business-id ...`; tests pass |
| Supported formats (.md, .txt) | DONE AND VERIFIED | `SUPPORTED_EXTENSIONS = {".txt", ".md"}`; tests pass |
| Document parsing + cleaning | DONE AND VERIFIED | `document_processor.py`; `clean_text`; tests pass |
| YAML frontmatter parsing + metadata preservation | DONE AND VERIFIED | All 8 fields preserved; frontmatter stripped from chunk text; tests pass |
| Chunking with overlap | DONE AND VERIFIED | `split_text()`; overlap tests pass |
| Embedding + vector upsert | DONE AND VERIFIED (mocked) | `embed_texts` + `upsert_points`; tests use mocks, no live Qdrant |
| Duplicate/idempotent chunk handling | DONE AND VERIFIED | Deterministic UUID5 `make_point_id`; `test_repeated_ingestion_idempotent_same_ids` passes |
| Stale chunk reconciliation | DONE AND VERIFIED (mocked) | `scroll_points` + `delete_points` after upsert; ordering tested |
| Ingestion validation + reporting | DONE AND VERIFIED | JSON report printed; no secrets; tests pass |
| HomeEase KB contents | DONE AND VERIFIED (content exists) | 42 documents under `knowledge_bases/home_services/`; manifest matches; **NOT ingested in this environment** |
| Other preset KBs (restaurant, cake_shop, boutique_hotel) | NOT DONE | No folders or documents exist |

**Critical caveat:** Ingestion has not been run in this audit environment (no Qdrant/Workers AI credentials available, and live ingestion is not permitted). Whether the production `home_services` collection currently exists/populated is UNKNOWN — the evaluation artifact proves it existed at some point, but its current state cannot be verified locally.

### C. HomeEase Public Demo

| Item | Status | Evidence |
|---|---|---|
| Document count (42) | DONE AND VERIFIED | `DOCUMENT_MANIFEST.md`; 42 `.md` files across company(4)/services(8)/pricing(6)/policies(7)/operations(6)/support(6)/safety(5) |
| Internal consistency of business info | PARTIALLY DONE | All docs derive from canonical spec; HS-008/HS-027 show the KB itself is consistent (the errors are in answer generation/retrieval, not KB content) |
| Prices, policies, hours, service areas, edge cases | DONE AND VERIFIED (content exists) | Verified HE-PRC-001 (₹1,199 water tank cleaning), HE-PRC-003 (₹2,699 flat R32), HE-POL-001 (hours), etc. |
| Evidence of successful ingestion | UNKNOWN | Evaluation artifact proves a populated collection existed at eval time; current production collection state cannot be verified locally |
| Correct collection selection during chat | DONE AND VERIFIED (unit level) | `tenant.py` + `retrieval_service.py` resolve `home-services` → `home_services`; tests pass |

### D. Frontend and Widget

| Item | Status | Evidence |
|---|---|---|
| Public sample page (`/`) | NOT DONE | No frontend code in repository |
| Functional chat widget | NOT DONE | No widget code |
| Widget iframe route `/widget?business_id=home-services` | NOT DONE | No route exists |
| API integration | NOT DONE | No frontend to integrate |
| Source display | NOT DONE | No frontend |
| Loading and error states | NOT DONE | No frontend |
| Responsive behavior | NOT DONE | No frontend |
| CORS configuration | DONE AND VERIFIED (backend only) | `backend/main.py:20-28` single origin; `tests/test_cors.py` passes |
| Deployment status | NOT DONE | No frontend deployed |
| Surrounding page = non-functional sample UI | NOT DONE | No page exists |

### E. Custom-Demo Controls

| Item | Status | Evidence |
|---|---|---|
| 50-message cap | NOT DONE | No D1 code, no usage tracking |
| 7-day expiry | NOT DONE | No expiry logic |
| Server-side enforcement | NOT DONE | No D1 integration |
| Atomic conditional update | NOT DONE | No D1 code |
| D1 integration / backend connectivity | NOT DONE | No D1 client code; **cannot infer D1 works from schema/config** (none exists) |
| Public-demo exemption | NOT DONE | No enforcement code exists |
| Behavior after expiry / cap exhaustion | NOT DONE | No code |

### F. Evaluation

| Item | Status | Evidence |
|---|---|---|
| Evaluation dataset (30 questions) | DONE AND VERIFIED | `evaluation/questions/home_services_questions.json`; counts match reference (10/6/5/3/6); `test_run_evaluation.py` validates counts |
| Question categories and counts | DONE AND VERIFIED | Dataset metadata and `validate_dataset()` confirm 30 total |
| Evaluation runner | DONE AND VERIFIED (mocked) | `evaluation/run_evaluation.py`; dry-run + mocked execution tests pass |
| Automated tests | DONE AND VERIFIED | 263 tests pass (`pytest tests/ -q`); all mocked, no live calls |
| Raw evaluation results | DONE AND VERIFIED (artifact exists) | `evaluation/results/evaluation_20261208_111508.json` — 30 results, 13 HTTP 200, 17 HTTP 502 |
| Manual evaluation report | DONE AND VERIFIED (artifact exists) | `evaluation/results/manual_review_20261208.md` |
| Correctness recalculation | DONE AND VERIFIED | Recalculated from raw results: 11/24 answerable correct (45.8%); HS-008 + HS-027 incorrect |
| Correct-refusal recalculation | DONE AND VERIFIED | 0/6 unanswerable correctly refused (all 6 were HTTP 502, not refusals) |
| Source-grounding assessment | DONE AND VERIFIED | 11/13 correctly grounded; HS-008 + HS-027 incorrectly grounded |
| Failed question IDs | DONE AND VERIFIED | 502: HS-011, HS-012, HS-013, HS-014, HS-016, HS-017, HS-018, HS-019, HS-021, HS-022, HS-023, HS-024, HS-025, HS-026, HS-028, HS-029, HS-030 |
| Provider and model info | UNKNOWN | Results artifact does not record provider/model; configured default is Groq/openai/gpt-oss-20b (not verified at runtime) |
| Embedding model | Workers AI `@cf/baai/bge-base-en-v1.5` (configured, not verified per-request) | |
| Knowledge-base version | UNKNOWN | All docs `last_updated: 2026-12-04`; no commit hash captured at eval time |
| Dataset/report inconsistencies | NONE FOUND | Manual report matches raw results |

**Evaluation metric recalculation (from raw results):**
- Total: 30; HTTP 200: 13; HTTP 502: 17
- Answerable: 24; Correct: 11 (HS-001, HS-002, HS-003, HS-004, HS-005, HS-006, HS-007, HS-009, HS-010, HS-015, HS-020); Incorrect: 2 (HS-008, HS-027); Unanswered (502): 12
- Answer correctness = 11/24 = 45.8%
- Unanswerable: 6; Correct refusals: 0 (all 6 returned 502); Correct refusal rate = 0/6 = 0.0%
- Source grounding (of 13 HTTP 200): Correct 11 (84.6%), Incorrect 2 (HS-008, HS-027)

### G. Documentation and Publishing

| Item | Status | Evidence |
|---|---|---|
| README.md | PARTIALLY DONE | Exists but is 1 line (`# Swappable_RAG_Chatbot`) |
| RAG_CHATBOT_PROJECT_REFERENCE.md | DONE AND VERIFIED | Comprehensive (1261 lines, working-tree version) |
| AGENTS.md | DONE AND VERIFIED | Comprehensive (1194 lines) |
| Architecture write-up | NOT DONE | No separate architecture doc |
| Setup instructions | NOT DONE | Not present as a standalone doc |
| Environment-variable documentation | PARTIALLY DONE | `.env.example` has placeholder names; no narrative setup doc |
| Ingestion instructions | PARTIALLY DONE | CLI docstring in `ingestion/ingest.py`; no standalone doc |
| Evaluation instructions | PARTIALLY DONE | `run_evaluation.py` main() help; no standalone doc |
| Custom-demo procedure | NOT DONE | Referenced in reference §12 but no separate file |
| Demo clip | NOT DONE | Not recorded |
| LinkedIn / X drafts | NOT DONE | Not present |
| Resume-ready project description | NOT DONE | Not present |

---

## 5. Test Suite Verification (executed)

**Command:** `python -m pytest tests/ -q --tb=short`
**Result:** 263 passed, 1 warning (StarletteDeprecationWarning about httpx/testclient), 2.55s
**All tests use mocks — no live LLM, embedding, Qdrant, or external calls were made.**

Per-file test inventory (11 test files):
- `test_answer_service.py`, `test_chat_api.py`, `test_cors.py`, `test_document_processor.py`, `test_embedding_service.py`, `test_frontmatter.py`, `test_ingest.py`, `test_qdrant_store.py`, `test_retrieval_service.py`, `test_run_evaluation.py`, `test_tenant_isolation.py`

**Note:** The existing (unverified) audit claimed "263 tests across 12 test files." Verified: **263 tests across 11 test files.** The count 263 is correct; "12" is incorrect.

**Not run / cannot run:**
- `backend/test_connections.py` and `backend/services/connections.py` (live-connection smoke tests under `backend/`, not collected by `pytest tests/`, require live credentials) — NOT RUN
- Any test contacting Qdrant Cloud, Workers AI, Groq, OpenRouter, or Render — NOT RUN (not permitted by audit rules)
- `__pycache__/` artifacts exist (including `run_evaluation.cpython-312.pyc`) indicating prior execution, but are caches, not test evidence.

**Untested behavior (important):**
- End-to-end RAG against live Qdrant (collection may or may not exist in production)
- Custom-demo D1 cap/expiry enforcement (no code exists)
- Frontend/widget behavior
- CORS against an actual browser origin
- Deployment to Render Free
- `pyproject.toml` requires Python >=3.13; environment is 3.12.10 — deployment compatibility UNKNOWN

---

## 6. Previously Observed Failures — Verification

### F1: "30-question deployed evaluation executed"
**Status: CONFIRMED.** Artifact `evaluation/results/evaluation_20261208_111508.json` exists with 30 results, generated 2026-12-08T11:15:08Z.

### F2: "13 requests returned HTTP 200"
**Status: CONFIRMED.** Counted from raw results: HS-001, HS-002, HS-003, HS-004, HS-005, HS-006, HS-007, HS-008, HS-009, HS-010, HS-015, HS-020, HS-027 = 13.

### F3: "17 requests returned HTTP 502"
**Status: CONFIRMED.** Counted from raw results: HS-011, HS-012, HS-013, HS-014, HS-016, HS-017, HS-018, HS-019, HS-021, HS-022, HS-023, HS-024, HS-025, HS-026, HS-028, HS-029, HS-030 = 17.

### F4: "Manual review recorded 11/24 answerable correct"
**Status: CONFIRMED.** Recalculated: HS-001, HS-002, HS-003, HS-004, HS-005, HS-006, HS-007, HS-009, HS-010, HS-015, HS-020 = 11 correct out of 24 answerable.

### F5: "Manual review recorded 0/6 correct refusals; all 6 unanswerable were HTTP 502"
**Status: CONFIRMED.** HS-019, HS-021, HS-026, HS-028, HS-029, HS-030 all returned HTTP 502, not refusals. Correct refusal rate = 0/6.

### F6: "HS-027 incorrectly described ₹2,699 as per-kilogram refrigerant price"
**Status: CONFIRMED ROOT CAUSE.**
- KB evidence: `knowledge_bases/home_services/pricing/hvac_standard_pricing_schedule.md` (HE-PRC-003): "Refrigerant Recharge (R32 / R410A) | ₹2,699 | ...full refrigerant charge up to 1.0 kg for 1 unit" — flat rate, no per-kg rate.
- Evaluation result: HS-027 answer = "The per-kilogram cost of R32 refrigerant gas is ₹2,699 per kg."
- Classification: **Model hallucination / poor grounding.** The system prompt explicitly prohibits inventing prices and requires preserving exact values and units. The model converted a documented flat rate into a per-unit rate not supported by HE-PRC-003.
- The uncommitted currency-validation (`validate_currency_claims`) would catch this pattern *if* the answer amount isn't in evidence — but ₹2,699 IS in evidence, so the validator checks only amount presence, not service-to-price association. HS-027's "per kg" unit is a non-numeric claim the validator does not check. **The currency guard does not prevent HS-027.**

### F7: "HS-008 discrepancy in manual report"
**Status: CONFIRMED as unnecessary refusal.**
- KB evidence: `knowledge_bases/home_services/pricing/plumbing_standard_pricing_schedule.md` (HE-PRC-001): "Water Tank Cleaning (≤ 2,000 L) | ₹1,199".
- Evaluation result: HS-008 returned HTTP 200 with the refusal text and empty sources.
- Classification: **LIKELY CAUSE — retrieval returned empty or low-score results for the water-tank-cleaning query** (vector search did not surface HE-PRC-001's cleaning row), causing the answer service to refuse. Alternatively, the model refused despite having evidence. Cannot distinguish from local artifacts. The KB content itself is correct and consistent.

### F8: "17 HTTP 502s — root cause"
**Status: UNKNOWN.**
- Evidence: HS-001–HS-010 succeeded with real KB answers, proving the `home_services` Qdrant collection **existed and had data** at evaluation time. A missing/empty collection would cause *all* retrieval calls to 502, which did not happen.
- Therefore the existing audit's claim ("Qdrant collection empty or unavailable → all retrieval fails → 502s") is **NOT supported by evidence** and is likely INCORRECT.
- The 502s are intermittent and affect all categories indiscriminately (multi-detail, policy, combined, unanswerable all fail; some questions in each category succeed). This pattern indicates transient upstream failures (Qdrant query, Workers AI embedding, or Groq completion) or rate-limiting, not a content-specific or config issue.
- Cannot determine the exact failing component without Render server logs, Qdrant Cloud dashboard, or Workers AI dashboard. None are available locally.
- Making another live request to investigate is **not permitted** by audit rules.

---

## 7. Technical Debt and Risks

| Risk | Severity | Evidence |
|---|---|---|
| Intermittent HTTP 502s (root cause unknown) | CRITICAL | 17/30 eval questions failed; system unusable for public demo |
| No ingested KB verifiable in this environment | CRITICAL | Cannot confirm production `home_services` collection state; ingestion not run locally |
| No frontend / widget | HIGH | No chat widget, no sample page, no iframe route |
| No custom-demo D1 enforcement | HIGH | Custom demos cannot be protected; reference requires D1 but no code exists |
| Backend not deployed | HIGH | No evidence of a live Render service |
| `pyproject.toml` Python >=3.13 vs env 3.12.10 | MEDIUM | Potential build/deployment mismatch; pyproject.toml is untracked |
| Currency validation runs on refusals (harmless) | LOW | `validate_currency_claims` on REFUSAL_TEXT (no currency) passes; wasted computation only |
| Currency guard doesn't check service-to-price association | MEDIUM | Documented limitation; HS-027's "per kg" unit not caught by amount-presence check |
| No startup API-key validation | MEDIUM | Services fail only on first use, not at startup |
| Cron-job.org keep-alive not verified | MEDIUM | Referenced in reference §7.6 but not configured/verified |
| `.env` contains real secrets on disk | HIGH (if committed) | `.env` is gitignored; must remain excluded from commits |

---

## 8. Remaining Work — P0 / P1 / P2

Estimates are in minutes, realistic (not squeezed). 12 hours = 720 minutes total across 4 sessions.

### P0 — Essential for a defensible working project

| Task | Estimate (min) | Dependencies |
|---|---|---|
| Determine why 502s occur (check deployed backend status, Qdrant collection, provider creds) | 60 | Access to Render/Qdrant/Workers AI dashboards or logs; Prasad credentials |
| Ensure `home_services` Qdrant collection is populated (run ingestion against Qdrant Cloud) | 45 | Qdrant URL + API key; Workers AI token + account ID |
| Re-run 30-question evaluation end-to-end | 15 | Ingestion complete; backend reachable |
| Fix HS-008 (unnecessary refusal on water tank cleaning) | 45 | Retrieval tuning (top_k/score threshold) or prompt adjustment; requires live testing |
| Fix HS-027 (invented per-kilogram price) | 30 | Prompt engineering in `answer_service.py` system prompt (already detailed; may need explicit "flat rate vs per-unit" instruction) |
| Re-run evaluation after fixes | 15 | Fixes deployed |
| Commit + push all verified work | 30 | Git access; no secrets |

**P0 subtotal: ~240 minutes (4 hours)**

### P1 — Important if time permits

| Task | Estimate (min) | Dependencies |
|---|---|---|
| Build minimal frontend widget + sample page (React/Vite or static HTML) | 120 | Backend reachable; CORS origin configured |
| Deploy widget to Cloudflare Pages or serve static from Render | 60 | Frontend code; deployment target |
| Configure cron-job.org keep-alive | 30 | Backend deployed and responding |
| Complete README (setup, architecture, env, ingestion, evaluation, limitations) | 60 | None |
| Add `.env.example` verification + `.gitignore` check | 15 | None |

**P1 subtotal: ~285 minutes (4.75 hours)**

### P2 — Cut or postpone under 12-hour limit

| Task | Reason |
|---|---|
| Custom-demo D1 cap/expiry enforcement | No code exists; requires D1 + Render-D1 access resolution (open decision); not needed for public demo; can be added later |
| Preset knowledge bases (restaurant, cake_shop, boutique_hotel) | Not needed for public demo; protect home-services demo first |
| Advanced frontend polish / animations | Not needed for credible demo |
| Demo clip, LinkedIn/X drafts, resume description | Publishing polish; defer until core works |
| Admin panel, upload UI, dashboard | Explicitly out of scope |
| Streaming, voice, file upload | Explicitly out of scope |

---

## 9. P0/P1/P2 Summary Under 12-Hour Limit

- **Total P0: ~4 hours.** Feasible within 12 hours if backend/Qdrant access is available.
- **Total P1: ~4.75 hours.** Only if P0 completes early.
- **P2 cut entirely.** Custom-demo D1, presets, polish, publishing — all postponed.
- **Critical path:** (1) resolve 502 root cause, (2) populate Qdrant collection, (3) fix HS-008/HS-027, (4) re-run evaluation. These must complete in Sessions 1–2. Sessions 3–4: frontend widget (P1) and README (P1), then commit/push.

**Hard stop:** End of Session 4. No fifth session. If P0 is not complete by end of Session 2, cut P1 and protect the working backend API.

---

## 10. Dependencies and Blockers

- **Blocker:** Qdrant URL + API key, Workers API token + account ID, Groq API key needed to run ingestion and verify the live backend. These are in `.env` (gitignored, not accessible to this audit). Prasad must provide or confirm access.
- **Blocker:** Render dashboard access needed to confirm whether `https://swappable-rag-chatbot.onrender.com` (or similar) is live and what env vars are set.
- **Open decision:** Render backend → Cloudflare D1 access for custom-demo enforcement (reference §22.1 #7). Not solvable without D1 binding or an alternative API; deferred to P2.
- **Dependency:** `pyproject.toml` requires Python >=3.13; local env is 3.12.10. Confirm the deployed Render runtime version before relying on pyproject.toml.

---

## 11. Facts Requiring Your Confirmation

1. Are the Qdrant URL/API key, Workers AI token/account ID, and Groq API key configured in the deployed Render backend? (Needed to verify ingestion and fix 502s.)
2. Is the Render backend currently live? What is its exact URL?
3. Was ingestion ever run against Qdrant Cloud, and is the `home_services` collection currently populated? (Evidence suggests yes at eval time, but current state is UNKNOWN.)
4. Should the uncommitted currency-validation changes (chat.py, answer_service.py, tests) be committed as part of this phase?
5. Should `pyproject.toml` be committed given the Python >=3.13 vs local 3.12.10 mismatch?
6. What is the desired approach for custom-demo D1 enforcement given Render has no automatic D1 binding? (Deferred to P2, but a direction is useful.)

---

## 12. Commands and Evidence Used During Audit

| Command | Purpose | Result |
|---|---|---|
| `git status --short --branch` | Working tree state | 8 modified, 9 untracked, branch `main` |
| `git log --all --format=...` | Full commit history | 8 commits, Nov 30 – Dec 4, linear |
| `git log --all --diff-filter=D` | Deleted files | None found |
| `git branch -a` / `git remote -v` / `git tag` | Branches, remotes, tags | `main` only; `origin` tracks same 8 commits; no tags |
| `git diff` (tracked files) | Uncommitted changes | Currency validation + reference doc updates |
| `git show --stat <commit>` (all 8) | Per-commit file changes | Documented in PROJECT_DEVELOPMENT_HISTORY.md |
| `python -m pytest tests/ -q` | Test suite | **263 passed**, 0 failed, 11 test files |
| `python -m unittest` | (attempted) | Produced unexpected output; pytest used instead |
| Read all source files | Code verification | backend/main.py, chat.py, tenant.py; ingestion/*.py; all tests |
| Read evaluation artifacts | Results verification | `evaluation_20261208_111508.json`, `manual_review_20261208.md`, `home_services_questions.json`, `run_evaluation.py` |
| Read KB pricing docs | HS-008/HS-027 verification | HE-PRC-001 (₹1,199 water tank cleaning), HE-PRC-003 (₹2,699 flat R32 up to 1.0 kg) |
| Read manifest / reference | KB + config verification | DOCUMENT_MANIFEST.md (42 docs); RAG_CHATBOT_PROJECT_REFERENCE.md (working-tree version) |
| Read `.env.example`, `.gitignore`, `pyproject.toml`, `wrangler.jsonc`, `src/main.py` | Config verification | Env var names documented; `.env` gitignored; pyproject requires Python >=3.13 |

**No live API calls, no ingestion, no Qdrant/D1 mutations, no deployment were performed** (per audit rules). All findings are based on repository inspection, Git history, test execution, and static artifact review.

---

## 13. Can the Next Phase Be Planned?

**YES WITH CONDITIONS.** Conditions: (1) Prasad confirms Qdrant/Workers AI/Groq credentials and Render backend access; (2) the 502 root cause can be investigated with provider logs/dashboard; (3) the uncommitted currency-validation changes are approved for commit. Without credential access, P0 tasks involving live verification cannot proceed.

---

## 14. Is the System Working as Planned?

**PARTIALLY.**
- **Working:** Backend API (health + chat) with full request validation, tenant isolation, retrieval, answer generation, citation mapping, refusal path, currency validation (unit level); ingestion pipeline; 263 unit tests; 42-document HomeEase KB.
- **Not working / not verified:** End-to-end RAG against live Qdrant (502s block it); custom-demo D1 enforcement (no code); frontend/widget (no code); deployment (no evidence).
- **Broken:** Live chat returns HTTP 502 for the majority of evaluation questions; root cause unknown.

---

## 15. Recommended Next Input

"Provide Qdrant URL/API key, Workers AI token/account ID, and Groq API key (or confirm they are set in the Render backend), and confirm whether the Render backend is live, so I can investigate the HTTP 502 root cause and proceed with ingestion and evaluation re-run."
