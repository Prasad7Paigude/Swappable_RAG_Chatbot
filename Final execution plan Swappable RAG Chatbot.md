# **Final execution plan: Swappable RAG Chatbot**

Plan agreed

10–19 December 2026

27 working hours

**Schedule:** 9 sequential working sessions × 3 hours, with one flexible day off inside the date window. Each session is one phase, and we execute its tasks one at a time through OpenCode.

**Date rule:** We start on 10 December. The flexible day off pauses the sequence; it does not remove a session. The ninth session may therefore fall on 19 December. If all nine sessions finish by 18 December, the 19th remains the release buffer.

## **1. Final architecture**

**Four business configurations**

One shared frontend application

**HomeEase**

home-services

**Restaurant**

restaurant

**Cake shop**

cake-shop

**Hotel / resort**

hotel

**One reusable React widget**

Four URLs, selected by business_id

**One FastAPI backend**

Validates business ID and resolves collection server-side

HomeEase collection

Restaurant collection

Cake-shop collection

Hotel collection

The intended widget URLs:

```
/widget?business_id=home-services
/widget?business_id=restaurant
/widget?business_id=cake-shop
/widget?business_id=hotel
```

A client website embeds the relevant URL with a copy-paste iframe snippet. We will not build four frontend applications, four complete demo websites, a JavaScript SDK, or advanced iframe auto-resizing.

**Security boundary:** The browser sends a business ID only. The backend validates it against its allowlist and selects the Qdrant collection. The browser must never select a collection directly.

## **2. Session-by-session execution**

### **Session 1 — 10 December: Diagnose the existing backend**

180 minutes

**Goal:** Establish the actual causes of the 502 errors and a reliable baseline before changing code.

| Task                                                               | Time   |
| ------------------------------------------------------------------ | ------ |
| Inspect backend, configuration and request flow                    | 30 min |
| Reproduce and trace 502 errors                                     | 45 min |
| Inspect Workers AI, Groq and Qdrant responses and failure handling | 40 min |
| Verify collection state, retrieval and existing ingestion output   | 35 min |
| Produce evidence-backed diagnosis and minimal fix plan             | 30 min |

**Deliverable:** Diagnosis report separating confirmed causes, hypotheses and unknowns, with the smallest required fixes.

**Acceptance:** Baseline tests and current behavior recorded; no speculative refactoring or unrelated code changes.

**Worst-case contingency:** If logs do not expose the cause, add only scoped, sanitized diagnostics. Do not randomly change providers or rewrite the backend.

### **Session 2 — 11 December: Backend reliability and LLM provider migration**

180 minutes (restored scope per 14 December update)

**Goal:** Verify deployed provider diagnostics, investigate and fix the confirmed backend failures (HS-014 retrieval failure, HS-001 citation extraction failure), migrate to Gemini as sole LLM provider, add regression tests, and implement D1/custom-demo enforcement. Run smoke tests.

| Task                                                                              | Time   |
| --------------------------------------------------------------------------------- | ------ |
| Verify deployed provider diagnostics (deployed commit identity, health endpoint)  | 50 min |
| Bounded live reproduction: HS-014, HS-011/HS-012, HS-001 against deployed backend | 35 min |
| Fix confirmed backend failures: citation extraction, HS-014 retrieval             | 45 min |
| Regression tests for provider failure categorization and citation extraction      | 35 min |
| D1 connectivity and custom-demo enforcement (server-side cap/expiry)              | 15 min |

**Deliverable:** Gemini as sole active LLM provider, confirmed backend failures fixed, verified deployed diagnostics, regression tests; smoke tests. Custom demos remain disabled until D1 cap/expiry enforcement is implemented and tested.

**Provider decision (approved 13 December 2026):** Groq primary + OpenRouter fallback is superseded by Gemini as the sole active LLM provider. Reason: repeated Groq HTTP 502 failures (intermittent `upstream_failure` in generation stage, root cause unconfirmed without provider dashboard access) and unresolved OpenRouter authentication/configuration problems (HTTP 401 "User not found" for both local key sources). Gemini verified via direct API call: `gemini-3.5-flash-lite` returns HTTP 200 with grounded answers. `gemini-2.5-flash-lite` is unavailable for new users (HTTP 404); Google recommends `gemini-3.5-flash-lite` as replacement. No automatic provider failover. Provider/model configured externally via `GEMINI_API_KEY` and `GEMINI_MODEL`.

**Confirmed production evidence (S2T3):** Render server logs for commit `bb1d09a` show `chat_failure request_id=bc99f23e-440b-4d18-b638-054c47be9280 stage=generation provider=groq error_category=upstream_failure` with HTTP 502. The Groq generation stage failed with an upstream error classified as `upstream_failure` (rules out HTTP 429 `rate_limit`, connection/timeout `connection_timeout`, and auth errors `authentication`). The exact upstream failure category remains unknown. Root cause not confirmed — provider logs/dashboard access required. This reliability issue is being addressed by provider migration to Gemini rather than by fixing Groq.

**Confirmed production evidence (S2T4):** Deployed commit `75f1146` confirmed live via `GET /api/v1/health → 200`. Bounded live chat tests: HS-014 → 502 reproduced; HS-011 → 200 with answer; HS-001 → 200 with answer; HS-029 → 200 with proper refusal. Failures are intermittent; no persistent code defect found. OpenRouter live testing: direct `GET /api/v1/key` returned HTTP 401 "User not found" for both local key sources; the two values do not match each other.

**Confirmed production evidence (14 December focused validation):** Deployed backend `https://swappable-rag-chatbot.onrender.com` health → HTTP 200 `{"status":"ok"}`. HS-001 → HTTP 200, answer contains ₹499 and `[S1, S2, S3]` inline citations but `sources: []` (citation extraction bug — `_extract_citations` regex does not match comma-separated groups). HS-011 → HTTP 200 with answer + sources (PASS). HS-014 ×3 → HTTP 200 refusals with `sources: []` (retrieval returns zero chunks against production Qdrant despite HE-PRC-004/HE-POL-007 being indexed — deployed code appears to be stale relative to commit `e0e5083`). HS-029 → HTTP 200 proper refusal (PASS). Read-only Qdrant inspection confirms collection `home_services` green, 768-d/Cosine, 193 points, with HE-PRC-004 (6 chunks), HE-POL-007 (6 chunks), HE-PRC-001 (6 chunks) all indexed with full payload metadata. Local HS-014 retrieval returns 5 relevant chunks — confirming local code works and deployed code does not match `e0e5083`.

**Custom-demo rule (unchanged):** 50 total messages OR 7 days, whichever occurs first. Public HomeEase demo is exempt. Enforcement must be server-side. D1 connectivity and custom-demo enforcement are now part of Session 2 scope (restored per 14 December update); custom demos remain disabled until server-side limits are implemented and tested.

**Acceptance:** Expected failures produce safe, distinguishable responses; regression tests for provider failure categorization and citation extraction pass; full test suite green; local smoke tests pass; HS-014 retrieves evidence and answers correctly; HS-001 returns valid source objects. Deployed smoke tests require a new Render deployment (not manually triggered without approval). Custom-demo enforcement is not implemented and not claimed until D1 cap/expiry is built.

### **Session 3 — 12 December: Grounded answers and refusal quality**

180 minutes

**Goal:** Prevent unsupported claims and unnecessary refusals.

| Task                                                           | Time   |
| -------------------------------------------------------------- | ------ |
| Inspect retrieval quality and answerability decisions          | 35 min |
| Fix prompt and context handling using failed-question evidence | 40 min |
| Fix price, quantity, unit and policy accuracy issues           | 35 min |
| Validate source citations and refusal behavior                 | 35 min |
| Add regression tests for known failures and edge cases         | 35 min |

**Deliverable:** Answers grounded in retrieved content, with appropriate refusals and source references.

**Known failures to address:**

- HS-008: unnecessary refusal despite relevant tank-cleaning information.
- HS-027: incorrect claim that ₹2,699 is a per-kilogram price.

**Acceptance:** No invented price units, relevant evidence supports claims, unknown questions are politely refused, and supported portions of multipart questions are answered.

**Worst-case contingency:** Do not add a complex verification framework or change the LLM just to improve a few evaluation cases. Fix the demonstrated causes and report remaining limitations.

### **Session 4 — 13 December: Production-grade ingestion pipeline**

180 minutes

**Goal:** Make future business information reliably addable and retrievable.

| Task                                                            | Time   |
| --------------------------------------------------------------- | ------ |
| Audit supported files, loaders, cleaning and chunking           | 30 min |
| Verify deterministic IDs and repeat-ingestion behavior          | 35 min |
| Validate embedding dimensions, metadata and collection mapping  | 35 min |
| Test additions, modifications and deletions                     | 40 min |
| Test failure reporting, recovery and final ingestion validation | 40 min |

**Deliverable:** Generic folder-based ingestion pipeline with explicit failure reporting.

**Non-negotiable ingestion contract:**

- Every supported file is ingested or produces a specific, actionable error.
- Invalid files are not silently ignored.
- Re-ingesting unchanged content creates no duplicates.
- New and modified content becomes retrievable.
- Deleted content is reconciled safely.
- Failed processing does not silently leave the chatbot inconsistent.
- Embedding dimensions, metadata, collection mapping and stored points are validated.
- Failed runs exit unsuccessfully and provide diagnostic information.

**Acceptance:** All lifecycle cases are demonstrated with evidence. We do not claim external services can never fail; we require their failures to be visible and recoverable.

**Worst-case contingency:** If existing functionality already passes these tests, leave it untouched. Verification is a valid outcome.

### **Session 5 — 14 December: HomeEase end-to-end evaluation**

180 minutes

**Goal:** Establish whether the deployed RAG system is ready for public demonstration.

| Task                                                          | Time   |
| ------------------------------------------------------------- | ------ |
| Review the 30-question evaluation dataset                     | 20 min |
| Verify HomeEase collection and re-ingest if necessary         | 25 min |
| Run all 30 questions against the live backend                 | 40 min |
| Manually evaluate accuracy, refusals, grounding and citations | 55 min |
| Fix critical issues and rerun affected regression tests       | 40 min |

**Deliverable:** Reproducible evaluation report.

**Evaluation targets, not promised results:**

- All 30 questions accounted for.
- Zero unexplained 502 errors.
- 6/6 unanswerable questions correctly refused.
- 24/24 answerable questions answered correctly.
- No unsupported material claims.
- Relevant, valid source citations.

If targets are missed, record the actual results. Do not manipulate denominators or report only successful HTTP responses.

**Worst-case contingency:** Fix critical issues only. If the core system is still unreliable, pause preset expansion.

### **Session 6 — 15 December: Restaurant preset**

180 minutes

**Goal:** Prove the same engine works with restaurant-specific information.

| Task                                                            | Time   |
| --------------------------------------------------------------- | ------ |
| Define canonical restaurant facts and policies                  | 25 min |
| Create a compact, consistent document set                       | 55 min |
| Validate prices, menu, hours, booking and cancellation policies | 30 min |
| Ingest into its independent Qdrant collection                   | 30 min |
| Run factual, edge-case and refusal tests                        | 40 min |

**Deliverable:** Restaurant knowledge base with verified retrieval and tenant isolation.

**Worst-case contingency:** Keep the document set compact. Do not expand it at the expense of core reliability.

### **Session 7 — 16 December: Cake-shop and hotel presets**

180 minutes

**Goal:** Complete the other two presets without taking time from frontend integration.

| Task                                                          | Time   |
| ------------------------------------------------------------- | ------ |
| Define cake-shop facts and create compact documents           | 45 min |
| Ingest and test cake-shop knowledge base                      | 30 min |
| Define hotel facts and create compact documents               | 45 min |
| Ingest and test hotel knowledge base                          | 30 min |
| Verify all four business-to-collection mappings and isolation | 30 min |

**Deliverable:** Four independently configured business knowledge bases in total.

Use approximately 6–8 carefully designed documents for each additional preset. The aim is to demonstrate domain swappability, not build three more large collections.

**Worst-case contingency:** If the core backend or ingestion gates are still failing, preset expansion pauses. Do not create unverified collections just to meet the schedule.

### **Session 8 — 17 December: Frontend and reusable widget integration**

180 minutes

**Goal:** Build one reusable widget and make it embeddable on separate websites.

| Task                                                                   | Time   |
| ---------------------------------------------------------------------- | ------ |
| Create or complete the shared React widget UI using the existing stack | 45 min |
| Implement business-specific configuration and four widget URLs         | 35 min |
| Connect the widget to the FastAPI chat endpoint                        | 35 min |
| Add loading, error, refusal and source-display states                  | 30 min |
| Verify iframe embedding, responsive layout and cross-origin behavior   | 35 min |

**Deliverable:** Four working widget URLs powered by one shared frontend.

**Website integration:** Copy-paste iframe snippet, for example:

```
<iframe
  src="https://YOUR-FRONTEND-DOMAIN/widget?business_id=restaurant"
  title="Restaurant assistant"
  width="380"
  height="600"
  style="border:0;border-radius:16px;"
  loading="lazy"
></iframe>
```

**Acceptance:** All four URLs load the right business configuration, send the correct business ID, call the real API, and show answers, sources, refusals and errors correctly.

**Worst-case contingency:** Cut animations and visual polish. Keep the widget functional and responsive.

### **Session 9 — 18 December, or 19 December if the flexible day off shifts the schedule: Final integration, release and documentation**

180 minutes

**Goal:** Verify the complete system and prepare a defensible release candidate.

| Task                                                       | Time   |
| ---------------------------------------------------------- | ------ |
| Test all four widget URLs against the deployed backend     | 35 min |
| Test cross-business isolation and custom-demo restrictions | 30 min |
| Test on a second device and different network              | 25 min |
| Complete README, architecture and ingestion documentation  | 40 min |
| Final GitHub sync, release checklist and demo recording    | 50 min |

**Deliverable:** Tested, documented, integrated release candidate.

**Acceptance:** All critical release gates have evidence, the documentation matches the actual implementation, no secrets are exposed, and known limitations are recorded.

**Release contingency:** The final 50 minutes are not permission to push or deploy without approval. Confirm any external GitHub or deployment action before carrying it out.

### **19 December: Release buffer, if available**

If all nine sessions finish by 18 December, use the 19th for release-blocking fixes and final verification only.

If the flexible day off has shifted the sessions, Session 9 takes priority. Do not extend the project beyond 19 December by default.

## **3. Release acceptance checklist**

| Area         | Required result                                              |
| ------------ | ------------------------------------------------------------ |
| Backend      | No unexplained failures                                      |
| RAG          | Grounded answers and correct refusals                        |
| Ingestion    | Idempotent, validated, explicit failure reporting            |
| HomeEase     | 30-question evaluation completed and reported honestly       |
| Presets      | Three additional independent knowledge bases                 |
| Isolation    | No cross-business retrieval                                  |
| Frontend     | One reusable responsive widget                               |
| Integration  | Four configurable iframe URLs                                |
| Custom demos | Server-side cap and expiry before any custom demo is enabled |
| Release      | Second-device and different-network testing                  |

## **4. What we cut if time runs short**

**Cut or reduce first:**

1. Visual polish and animations.
2. Demo recording and social publishing.
3. Long-form documentation.
4. Number of documents in the additional presets.

**Do not cut:**

- Grounding and refusal correctness.
- Tenant isolation.
- Ingestion validation and recovery.
- Regression tests.
- Working widget-to-backend integration.
- Custom-demo enforcement before custom demos are enabled.

If backend or ingestion reliability is still failing, preset expansion pauses. A frontend must not disguise a broken RAG system.

## **5. Daily execution protocol**

Each session follows the same process:

1. I give you a short session plan and the first OpenCode task.
2. OpenCode inspects before changing anything, states intended files and smallest fix, then executes only that task.
3. **Every OpenCode prompt will explicitly instruct it to update the shared progress tracker** (`milestone_inventory.json`), including status, implementation notes, actual time, evidence, blockers and next action. `milestone_inventory.json` is the ONLY progress tracker; do not create or use any Excel workbook or additional tracker.
4. You review the result and update your own tracker notes/sign-off.
5. At session end, `milestone_inventory.json` is the current version of record. Avoid simultaneous edits: OpenCode updates during its work, you reconcile after the task/session.
6. I review the updated tracker, reconcile the three sets of notes, and return the next session's priorities.
7. `milestone_inventory.json` is the source of truth. Avoid simultaneous edits: OpenCode updates during its work, you reconcile after the task/session, and the committed copy becomes the current version.

**Done does not mean “the code was written.”** A task is Done only when its expected result has been verified and evidence is recorded.