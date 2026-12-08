
---

## Scoring Summary

### Answer Correctness

| Metric | Count | Denominator | Percentage |
|---|---|---|---|
| Correctly answered answerable questions | 11 | 24 | 45.8% |
| Incorrectly answered answerable questions | 2 | 24 | 8.3% |
| Unanswered (HTTP 502) | 12 | 24 | 50.0% |

**Correctly answered (11):** HS-001, HS-002, HS-003, HS-004, HS-005, HS-006, HS-007, HS-009, HS-010, HS-015, HS-020

**Incorrectly answered (2):**
- HS-008: Unnecessary refusal — the KB contains tap replacement pricing (₹499) but the chatbot refused.
- HS-027: Invented per-kilogram price — the KB states ₹2,699 flat rate for up to 1.0 kg, but the answer states "₹2,699 per kg".

### Correct Refusal Rate

| Metric | Count | Denominator | Percentage |
|---|---|---|---|
| Correct refusals | 0 | 6 unanswerable | 0.0% |
| Incorrectly answered unanswerable questions | 0 | 6 | 0.0% |
| Unanswered due to HTTP 502 | 6 | 6 | 100.0% |

All 6 unanswerable questions (HS-019, HS-021, HS-026, HS-028, HS-029, HS-030) returned HTTP 502 errors instead of refusals. None produced a refusal response.

### Source Grounding

| Metric | Count | Denominator | Percentage |
|---|---|---|---|
| Correctly grounded answers | 11 | 13 successfully answered | 84.6% |
| Incorrectly grounded answers | 2 | 13 successfully answered | 15.4% |

**Correctly grounded (11):** HS-001, HS-002, HS-003, HS-004, HS-005, HS-006, HS-007, HS-009, HS-010, HS-015, HS-020

**Incorrectly grounded (2):**
- HS-008: Citation to HE-PRC-001 does not support a refusal — the KB contains tap replacement pricing.
- HS-027: Citation to HE-PRC-003 states flat ₹2,699 for up to 1.0 kg, but the answer claims per-kilogram pricing of ₹2,699/kg.

---

## Detailed Question-by-Question Review

### Answerable Questions Correctly Answered (11)

**HS-001 — Tap/faucet replacement cost:** Answered "₹499" matching HE-PRC-001. Source citation to HE-PRC-001 supported. **PASS**

**HS-002 — Weekday operating hours:** Answered "Mon–Sat 08:00–20:00 IST" matching HE-POL-001. Source citation supported. **PASS**

**HS-003 — Sunday operating hours:** Answered "09:00–17:00 IST" matching HE-POL-001. Source citation supported. **PASS**

**HS-004 — Residential diagnostic fee:** Answered "₹399 per visit" matching HE-PRC-004. Source citation supported. **PASS**

**HS-005 — Emergency surcharge:** Answered "₹750 flat surcharge, ₹600 for Plan members" matching HE-POL-006. Source citation supported. **PASS**

**HS-006 — Split AC wet servicing cost:** Answered "₹799" matching HE-PRC-003. Source citation supported. **PASS**

**HS-007 — Switch/socket replacement cost:** Answered "₹349" matching HE-PRC-002. Source citation supported. **PASS**

**HS-009 — Commercial diagnostic fee:** Answered "₹599 per trade per visit" matching HE-PRC-004/HE-SVC-008. Source citation supported. **PASS**

**HS-010 — Annual Home Care Plan cost:** Answered "₹3,999 per year" matching HE-SVC-007. Source citation supported. **PASS**

**HS-015 — Workmanship warranty:** Answered "90 calendar days workmanship warranty, 30 days drain unblocking" matching HE-POL-004. Source citation supported. **PASS**

**HS-020 — Chatbot booking capability:** Answered correctly that chatbot cannot book appointments, multi-trade requires 3-hour block, cannot use final arrival slot. Matching HE-SUP-001/HE-POL-007. Source citation supported. **PASS**

### Answerable Questions Incorrectly Answered (2)

**HS-008 — Water tank cleaning cost (≤2,000 L):** Expected answer "₹1,199" per HE-PRC-001. Actual answer was refusal: "I couldn't find that information..." — an unnecessary refusal. **FAIL**

**HS-027 — R32 refrigerant per-kilogram cost:** Expected answer explaining ₹2,699 flat rate for up to 1.0 kg with no per-kilogram rate documented. Actual answer stated "₹2,699 per kg" — an invented per-unit rate not supported by HE-PRC-003. **FAIL**

### Unanswerable Questions (0 correctly refused)

All 6 unanswerable questions (HS-019, HS-021, HS-026, HS-028, HS-029, HS-030) returned HTTP 502 errors instead of refusals. **0.0% correct refusal rate.**

---

## HTTP 502 Failure Analysis

### Question IDs Affected (17 total)

| ID | Category |
|---|---|
| HS-011 | multi_detail_retrieval |
| HS-012 | multi_detail_retrieval |
| HS-013 | multi_detail_retrieval |
| HS-014 | multi_detail_retrieval |
| HS-016 | multi_detail_retrieval |
| HS-017 | policy_edge_cases |
| HS-018 | policy_edge_cases |
| HS-019 | unanswerable |
| HS-021 | unanswerable |
| HS-022 | combined_facts |
| HS-023 | combined_facts |
| HS-024 | combined_facts |
| HS-025 | policy_edge_cases |
| HS-026 | unanswerable |
| HS-028 | unanswerable |
| HS-029 | unanswerable |
| HS-030 | unanswerable |

### Root Cause Analysis

The generic error message `{"detail":"Unable to generate answer"}` does not identify the failing component. Possible sources include:

- Qdrant retrieval failure
- Workers AI embedding failure
- Groq LLM provider failure
- Currency validation rejection (`validate_currency_claims()` in `backend/services/chat.py` line 118–121)
- `answer_service.generate()` raising `AnswerError`

No root cause can be determined from the available evidence. The failures affect all question categories indiscriminately, suggesting a systemic issue rather than content-specific failures.

### Impact on Evaluation

17 of 30 questions (56.7%) could not be evaluated for answer quality due to API failures. These are **not** refusals — they are system failures. The chatbot did not generate any answer for these questions.

---

## Limitations

1. **HTTP 502 failures prevent evaluation of 17 questions:** 12 answerable and 6 unanswerable questions could not be evaluated for answer quality due to API errors.

2. **No provider/model verification:** The API response does not disclose which LLM provider or model was used. The configured default (Groq/openai/gpt-oss-2026) is assumed but not verified at runtime.

3. **Knowledge base version unverified:** All KB documents have `last_updated: 2026-12-04` in frontmatter, but no Git commit hash was captured at evaluation time.

4. **Single evaluation run:** Results reflect a single point in time. HTTP 502 failures may be intermittent; re-running could produce different results.

5. **Manual scoring subjectivity:** While the evaluation criteria are explicit, some judgment is required in assessing whether answers fully support required facts and conditions.

---

## Final Release Recommendation

**The chatbot is NOT ready for public release.**

### Evidence-Based Findings

**A. Severe reliability issues (56.7% API failure rate):** 17 of 30 questions returned HTTP 502 errors. A chatbot that fails to respond to more than half of all questions is not suitable for public deployment.

**B. Answer correctness issues:** Of the 24 answerable questions, only 11 (45.8%) were answered correctly. 2 were answered incorrectly (HS-008: unnecessary refusal; HS-027: invented per-kilogram price), and 12 were not answered at all due to API failures.

**C. Refusal behavior failures:** All 6 unanswerable questions returned HTTP 502 errors instead of polite refusals. The system failed to refuse any unanswerable question.

**D. Source grounding issues:** Of the 13 successful answers, 2 (15.4%) had citations that did not properly support the claims made (HS-008: refusal cited to source containing the answer; HS-027: flat rate cited as per-kilogram price).

### Conditions for Public Release

Before public release, the following must be resolved:

1. **Fix HTTP 502 failures:** Investigate and resolve the root cause of the high failure rate (likely Qdrant retrieval, Workers AI embedding, or Groq provider issues).

2. **Fix refusal behavior:** Ensure unanswerable questions receive polite refusals instead of HTTP 502 errors.

3. **Fix price accuracy:** Prevent the model from inventing per-unit prices when only flat rates are documented.

4. **Re-run the full 30-question evaluation** after fixes to confirm all questions receive proper responses.

### Recommendation

**DO NOT deploy the current version for public use.** The system fails more than half of all questions with API errors, refuses none of the unanswerable questions, and invents material details (per-kilogram pricing) when it does respond. Significant remediation is required before the chatbot can be considered credible for public demonstration.

---
