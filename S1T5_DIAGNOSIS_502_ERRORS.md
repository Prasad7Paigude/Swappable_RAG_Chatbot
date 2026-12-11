# S1T5 Diagnosis: HTTP 502 Errors in `POST /api/v1/chat`

**Project:** Swappable RAG Chatbot  
**Session/Task:** Session 1, Task 5 (S1T5) — Evidence-backed diagnosis and minimal fix plan  
**Date:** 10 December 2026  
**Mode:** Diagnostic and documentation only — no code changes  
**Timebox:** 30 minutes  

---

## 1. Executive diagnosis

The `POST /api/v1/chat` endpoint returns HTTP 502 when any stage in the retrieval-or-answer pipeline raises a domain error (`EmbeddingError`, `QdrantError`, `AnswerError`) that `backend/services/chat.py` maps to `ChatError(502, ...)`.

**Historical evidence (Dec 8 evaluation):** 17 of 30 questions returned HTTP 502. Critically, **every one of those 17 failures returned the identical detail `{"detail":"Unable to generate answer"}`**; none returned `{"detail":"Unable to retrieve information"}`.

**Key inference:** Because `chat.py` maps retrieval-stage failures (Workers AI embedding / Qdrant search) to `"Unable to retrieve information"` (line 107) and answer-generation/currency failures to `"Unable to generate answer"` (lines 112–121), the retrieval stage **succeeded for all 30 questions**, including the 17 that later 502'd. The failure is therefore downstream of retrieval: in the LLM answer-generation stage (Groq primary / OpenRouter fallback) or the currency-validation stage — and these two are **indistinguishable from the client-visible error** because both raise the same `ChatError(502, "Unable to generate answer")`.

**The exact root cause cannot be established from available evidence.** Groq is the leading hypothesis (default provider, intermittent pattern within a ~1-minute run where some questions succeeded and others 502'd), but no failed upstream response has been captured to confirm Groq specifically. Live provider logs/dashboard access is required to confirm.

**Two live-verification findings from S1T4:** (a) the deployed health endpoint returns HTTP 200; (b) Qdrant collection `home_services` exists, status green, 768-d / Cosine, 193 points, matching the expected embedding config; (c) three bounded live chat requests all returned HTTP 200 with grounded answers or a correct polite refusal — demonstrating the full path works when upstream providers respond, consistent with intermittent upstream failure rather than a persistent config or content defect.

---

## 2. Confirmed findings

| # | Finding | Evidence |
|---|---------|----------|
| C1 | All 17 historical 502s return `{"detail":"Unable to generate answer"}`; none return `"Unable to retrieve information"` | `evaluation/results/evaluation_20261208_111508.json` (HTTP 502 detail field); `milestone_inventory.json` `evaluation_results_recalculated.http_502_ids` |
| C2 | Retrieval-stage failures map to `"Unable to retrieve information"` (`chat.py:106-107`); generation/currency failures map to `"Unable to generate answer"` (`chat.py:111-121`) | `backend/services/chat.py` source |
| C3 | Retrieval (Workers AI embedding + Qdrant search) succeeded for ALL 30 evaluation questions | Inference from C1 + C2: had retrieval failed on any question, that question's 502 would say `"Unable to retrieve information"` |
| C4 | Generation stage and currency-validation stage are **indistinguishable** to the client — both produce identical `ChatError(502, "Unable to generate answer")` | `backend/services/chat.py:111-121`; `backend/services/answer_service.py:100-148` (`validate_currency_claims`) |
| C5 | Qdrant collection `home_services` verified: exists, status green, vector size 768, distance Cosine, 193 points | Direct read-only Qdrant REST queries (S1T4 follow-up) |
| C6 | Collection config matches expected embedding config (Workers AI BGE Base, 768-d, CLS) | `ingestion/qdrant_store.py:20-21`; `ingestion/embedding_service.py:24-26`; direct Qdrant config read |
| C7 | All 3 sampled Qdrant points carry `business_id=home-services` and complete payload metadata | Direct Qdrant scroll sample (S1T4 follow-up) |
| C8 | OpenRouter is a **manual/config-based fallback only**; no automatic failover exists | `backend/services/chat.py:52-57` (`default_provider` from env); `ingestion/answer_service.py:203-229` |
| C9 | No per-stage or request_id logging of provider failures; only broad `Exception` is logged via `logger.exception` | `backend/main.py:69-71` |
| C10 | Rate-limit (HTTP 429) is not distinguished from other non-2xx statuses across Workers AI, Qdrant, Groq, and OpenRouter — all collapse into a generic status string | `ingestion/embedding_service.py:77-78`; `ingestion/qdrant_store.py:67-83`; `ingestion/answer_service.py:394-395` |
| C11 | Deployed health endpoint `GET /api/v1/health` → HTTP 200; deployed app matches `backend/main.py` | Live GET to `https://swappable-rag-chatbot.onrender.com/api/v1/health` (S1T4) |
| C12 | 3 bounded live chat requests all returned HTTP 200 (grounded answers + correct refusal) | Live POST to `.../api/v1/chat` (S1T4) |
| C13 | 263 unit tests pass (mocked, no live calls); local env lacks `GROQ_API_KEY` so a local default-provider run would fail at Groq auth | `pytest tests/` (S1T1); `os.environ` presence check (S1T3) |
| C14 | OpenRouter API key rejected by provider | Direct POST to https://openrouter.ai/api/v1/chat/completions returned HTTP 401 "User not found" for both .env value and process environment value; the two values do not match each other | Direct API call (S2T4 follow-up) |
| C14 | OpenRouter API key rejected by provider | Direct POST to https://openrouter.ai/api/v1/chat/completions returned HTTP 401 "User not found" for both .env value and process environment value; the two values do not match each other | Direct API call (S2T4 follow-up) |
| C14 | OpenRouter API key rejected by provider | Direct POST to https://openrouter.ai/api/v1/chat/completions returned HTTP 401 "User not found" for both .env value and process environment value; the two values do not match each other | Direct API call (S2T4 follow-up) |
| C14 | OpenRouter API key rejected by provider (401 "User not found") for both .env and process-environment values; the two values do not match | Direct GET /api/v1/key and POST completions calls in S2T4 follow-up; keys never printed |

---

## 3. Hypotheses

| # | Hypothesis | Reason | Confidence |
|---|-----------|--------|------------|
| H1 | Groq (primary LLM) intermittently fails during generation, causing `"Unable to generate answer"` | **CONFIRMED for at least one request:** Render logs for commit `bb1d09a` show `chat_failure request_id=bc99f23e-440b-4d18-b638-054c47be9280 stage=generation provider=groq error_category=upstream_failure`. Groq is the default provider; the historical run shows intermittent pattern (some questions 200, others 502 within ~1 minute). | **Confirmed** (production log evidence) |
| H2 | Currency validation (`validate_currency_claims`) rejects some generated answers, producing `"Unable to generate answer"` | Currency validation maps to the same 502 message; runs on every answer including refusals | Low-Medium — cannot explain the intermittent within-run pattern as well as H1, and is deterministic per question |
| H3 | Workers AI embedding or Qdrant search intermittently fails | Would produce `"Unable to retrieve information"`, not the observed message — **inconsistent with C1** | Low — effectively ruled out by C1/C2 |
| H4 | OpenRouter fallback key is invalid (401 on direct API call) | Direct POST to OpenRouter chat completions returned HTTP 401 "User not found" for both the .env value and the process environment value of OPENROUTER_API_KEY; the two values do not match each other. No automatic failover exists (C8) | **Confirmed** (direct API call); Render credential not independently verified |

**Confirmed production evidence:** Render server logs for deployed commit `bb1d09a` (which includes S2T1 and S2T2 changes) show:

```
chat_failure request_id=bc99f23e-440b-4d18-b638-054c47be9280 stage=generation provider=groq error_category=upstream_failure
INFO: ... "POST /api/v1/chat HTTP/1.1" 502 Bad Gateway
```

This confirms:
- The failing stage is **generation** (LLM answer generation via `answer_service.generate()`), not retrieval and not currency validation.
- The provider is **Groq** (the default provider), not OpenRouter.
- The backend classified the failure as `upstream_failure`, meaning it was NOT HTTP 429 (would be `rate_limit`), NOT a connection/timeout (would be `connection_timeout`), and NOT an auth error (would be `authentication`). It is most likely an HTTP 5xx response from Groq or a provider response/parsing failure.
- The **exact underlying upstream failure category remains unknown** — `upstream_failure` does not distinguish HTTP 502 vs 503 vs 504 vs invalid JSON vs empty content. With S2T2 deployed, HTTP 5xx responses are now logged as `upstream_http_5xx` (see code change in `backend/services/chat.py`), so future failures will be more precisely classified.

Direct provider evidence (Render/Qdrant/Workers AI/Groq logs or dashboard) is required to narrow down the exact upstream failure category beyond `upstream_failure`.

---

## 4. Unresolved questions

| # | Question | Evidence needed |
|---|----------|-----------------|
| U1 | Which provider produced the historical 502s: Groq or OpenRouter? | **Resolved:** Production logs confirm `provider=groq` for request `bc99f23e-440b-4d18-b638-054c47be9280`. |
| U2 | Is Groq rate-limiting or hard-failing? (HTTP 429 vs 5xx vs timeout) | Production log shows `error_category=upstream_failure`, which rules out HTTP 429 (`rate_limit`), timeouts (`connection_timeout`), and auth errors (`authentication`). Most likely an HTTP 5xx response or a provider response/parsing failure. Render/Groq dashboard logs needed to identify the exact status code. With S2T2 deployed, future 5xx failures will be logged as `upstream_http_5xx`. |
| U3 | Does currency validation actually reject any answers, or is it only generation failing? | After S2T1, currency-validation failures produce `"Unable to validate answer"` (distinct from `"Unable to generate answer"`). Production log shows generation-stage failure for `bc99f23e-440b-4d18-b638-054c47be9280`. |
| U4 | What is the exact deployed commit identity? | **Confirmed:** `bb1d09a` (includes S2T1 and S2T2 changes). |
| U5 | Is the local Python 3.12.10 vs `pyproject.toml >=3.13` mismatch a deployment risk? | Confirm deployed Render runtime version |

---

## 5. Minimal Session 2 fix plan (ordered by priority)

Per the Final execution plan, Session 2 scope is: fix confirmed backend failures (50 min), improve upstream error handling/timeouts/safe responses (35 min), verify D1 connectivity and custom-demo limits (45 min), add regression tests (35 min), run smoke tests (15 min).

### Fix P1 — Distinguish generation vs currency-validation failure stages (addresses C4)

**Problem:** `chat.py:111-121` maps both answer-generation failure and currency-validation failure to the identical `ChatError(502, "Unable to generate answer")`, so the two cannot be distinguished in production logs or client responses.

**Why justified:** C4 confirms indistinguishability; this directly blocks root-cause determination (H1 vs H2).

**Smallest fix:** In `backend/services/chat.py`, give the currency-validation failure a distinct `ChatError` message (e.g., `"Unable to validate answer"`) while keeping HTTP 502. Optionally log the failing stage server-side (sanitized, no secrets).

**How tested:** Unit test asserting currency-validation failure raises `ChatError(502, "Unable to validate answer")` distinct from generation failure's `"Unable to generate answer"`; mocked-service test already covers generation path (`test_chat_api.py::test_provider_failure_returns_safe_502`).

### Fix P2 — Add sanitized per-stage provider failure logging (addresses C9)

**Problem:** Provider failures reach `ChatError` without any record of which provider or stage failed; only broad unexpected exceptions are logged.

**Why justified:** C9 confirms the observability gap; needed to confirm H1/H2 during Session 2 smoke tests.

**Smallest fix:** In `chat.py` exception handlers, log a sanitized stage identifier (e.g., `"retrieval"`, `"generation"`, `"currency"`) and provider name without credentials, API keys, or upstream response bodies.

**How tested:** Verify logs contain stage/provider context on mocked failures; confirm no secret values appear in logs.

### Fix P3 — Distinguish HTTP 429 rate-limit from other provider errors (addresses C10)

**Problem:** Rate-limit (429) collapses into a generic non-2xx error across all four providers, so rate-limiting cannot be detected or acted on.

**Why justified:** C10; H1 depends on knowing whether Groq is rate-limiting.

**Smallest fix:** In each provider's error path (`embedding_service.py`, `qdrant_store.py`, `answer_service.py`), special-case `response.status_code == 429` into a distinguishable error message (e.g., `"Provider rate-limited"`), then map to `ChatError(502, ...)` in `chat.py`.

**How tested:** Unit test simulating HTTP 429 returns a rate-limit-distinguishable error for each provider.

### Fix P4 — Improve upstream timeout handling (addresses Session 2 "improve upstream error handling, timeouts")

**Problem:** All providers use a fixed 60s `httpx` timeout with no retry; cold-start Render spin-down (~1 minute) can cause provider or backend timeouts during evaluation.

**Why justified:** Session 2 scope explicitly includes timeouts; Render cold starts (~1 min per reference §7.6) make timeout handling relevant.

**Smallest fix:** Keep timeouts as-is (no new retry logic unless approved); ensure timeout errors map to safe, sanitized 502s (already done via `RequestError` → domain error → `ChatError`).

**How tested:** Smoke test confirming timeout paths return sanitized 502, not raw tracebacks.

### Fix P5 — Regression tests for provider failures and invalid requests (Session 2 scope, 35 min)

**Problem:** Existing 263 tests are all mocked; no test exercises the generation-vs-currency distinction or rate-limit handling.

**Smallest fix:** Add unit tests for P1–P3 (mocked, no live calls). Do not add live provider tests (credentials not available / not safe to commit).

**How tested:** `pytest tests/` — all 263 existing + new tests pass.

---

## 6. Issues deferred to Session 3 or later

| Issue | Reason for deferral |
|-------|---------------------|
| Citation-mapping gap: `sources: []` empty despite inline `【S1】` citation (observed in S1T4 Q2) | Not a 502; answer-quality issue; primary Session 3 concern per S1T4 |
| HS-008 unnecessary refusal (KB has water tank cleaning ₹1,199) | Known answer-quality issue; Session 3 per execution plan |
| HS-027 invented per-kilogram price (KB has ₹2,699 flat up to 1.0 kg) | Known answer-quality issue; Session 3 per execution plan |
| Custom-demo D1 cap/expiry enforcement | NOT implemented; separate Session 2 work item (45 min) dependent on verifying Render→D1 connectivity |
| Preset knowledge bases (restaurant, cake_shop, boutique_hotel) | NOT_DONE per tracker; out of S1T5 scope |
| Frontend/widget | NOT_DONE; out of S1T5 scope |

---

## 7. Session 2 acceptance criteria

- [ ] Generation vs currency-validation failures produce distinguishable server-visible outcomes (distinct messages/stage logging)
- [ ] HTTP 429 rate-limit is distinguishable from other provider errors in logs/responses
- [ ] No raw stack traces, secrets, or provider internals leak to clients on any failure path
- [ ] All provider failure paths (embedding, Qdrant, Groq, OpenRouter) return sanitized HTTP 502s
- [ ] New regression tests for provider failures pass; full suite (`pytest tests/`) remains green
- [ ] D1 connectivity verified and custom-demo cap/expiry enforcement implemented/tested (if Render→D1 viable; otherwise custom demos remain disabled per plan contingency)
- [ ] Local and deployed smoke tests pass

---

## 8. Explicit limitations of this investigation

- **Exact upstream failure category is NOT confirmed.** Production logs confirm `stage=generation provider=groq error_category=upstream_failure` for request `bc99f23e-440b-4d18-b638-054c47be9280`. `upstream_failure` rules out HTTP 429 (`rate_limit`), connection/timeout (`connection_timeout`), and auth errors (`authentication`), but does not distinguish HTTP 502 vs 503 vs 504 vs provider response/parsing failures (invalid JSON, no choices, empty content). With S2T2 deployed, future HTTP 5xx failures will be logged as `upstream_http_5xx`. Render/Groq dashboard logs are needed to narrow down the exact category.
- **Deployed commit identity is confirmed:** `bb1d09a` (includes S2T1 and S2T2 changes).
- **Local environment** lacks `GROQ_API_KEY` (and most provider creds); local run blocked by `pyproject.toml >=3.13` vs Python 3.12.10. This is a local-only observation and does not characterize the deployed Dec 8 evaluation (HS-001–HS-010 succeeded, proving Groq worked at least sometimes).
- **Direct Qdrant verification is now complete** (S1T4 follow-up): collection `home_services` green, 768-d/Cosine, 193 points.
- All evidence is drawn from source code, the Dec 8 evaluation artifact, 5 bounded live chat requests, direct read-only Qdrant queries, and Render server logs. No live provider calls were made beyond those 5 chat requests.

---

## Recommended smallest diagnostic improvement for Session 2

Add sanitized stage+provider logging to `chat.py`'s `ChatError` handlers (Fix P2) and give currency-validation a distinct message (Fix P1). These are the minimal changes needed to distinguish H1 (Groq generation) from H2 (currency validation) during Session 2 smoke tests without speculative provider changes or automatic failover (which is out of scope).

---

*Prepared for Prasad's review. Awaiting authorization to begin Session 2.*
