# Swappable RAG Chatbot Engine + Free Custom Demo
## Master Project Reference for Prasad and OpenCode Agents

**Project owner:** Prasad  
**Brand:** AIsthetic  
**Project window:** 25 November to 6 December 2026  
**Document prepared:** 30 November 2026  
**Status:** Working source of truth for project execution  
**Purpose:** Give Prasad and OpenCode agents one detailed, consistent reference for the product goal, fixed decisions, architecture, constraints, implementation plan, quality bar, and delivery process.

> **Important:** This is the project reference document, not `AGENTS.md`. Agent-specific operating instructions, tool permissions, coding conventions, and mandatory workflow rules will be written separately in `AGENTS.md`. If this document and a later explicitly approved decision conflict, record the change in the Decision Log and update this document.

---

# 1. How to Use This Document

1. Read this document before making project changes.
2. Treat sections marked **FIXED** as decisions already made. Do not reopen them without a concrete blocker or strong new evidence.
3. Treat sections marked **PROVISIONAL** as the current implementation choice. Validate them while building, but do not start another broad technology-selection exercise.
4. Treat sections marked **OPEN** as unresolved. Do not silently make a material product or commercial decision on Prasad's behalf.
5. Protect the deadline: **6 December 2026**. If behind, reduce scope in the stated priority order. Do not assume the deadline can be extended.
6. Do not add features because they are technically interesting. The project is deliberately small.
7. Preserve the distinction between:
   - the public sample demo,
   - the reusable RAG engine,
   - the private, prospect-specific custom demo,
   - the paid production integration.
8. Keep claims measurable and defensible. Never invent client results, testimonials, evaluation scores, or delivery guarantees.
9. Never describe this project as fine-tuning. It is retrieval over business content, with an LLM generating answers from retrieved evidence.
10. Keep this document updated when a decision is finalized or an implementation fact materially changes. Do not let the document become a wish list.

## Decision labels

- **FIXED:** Explicitly agreed. Do not change casually.
- **PROVISIONAL:** Selected as the current path, subject to implementation verification.
- **OPEN:** Requires a decision from Prasad.
- **LATER:** Explicitly outside this release.

---

# 2. Project Summary

## 2.1 One-line definition

Build one swappable Retrieval-Augmented Generation (RAG) chatbot engine that can serve separate business knowledge bases, demonstrate the capability through one public fictional business and a small number of industry presets, and support a free custom demo only after a prospect replies.

## 2.2 The problem being solved

A generic chatbot demo proves that a chatbot can work, but it does not help a business owner imagine the chatbot answering questions about their own services, prices, opening hours, policies, or edge cases.

Building a separate chatbot for every industry or every cold prospect is not scalable for a solo developer with limited time.

The project therefore needs one reusable engine with isolated knowledge bases. The same application code should answer from different businesses' content based on a server-controlled business identifier.

## 2.3 Desired outcomes

The project must deliver three kinds of value:

1. **Credible live demo:** A prospect can open a public page and use a working chatbot, not merely watch a video.
2. **Swappable per-business system:** The same backend and ingestion process can serve another business by adding its documents and configuring its business-to-collection mapping.
3. **Career and portfolio proof:** A deployed RAG project with an explainable architecture, repeatable ingestion, source-grounded answers, correct refusals, tenant separation, and reproducible evaluation.

## 2.4 Product components

1. **Reusable RAG engine**
   - Load and clean documents.
   - Split documents into chunks.
   - Generate embeddings.
   - Store vectors in a business-specific collection.
   - Retrieve relevant chunks for a question.
   - Generate an answer grounded in retrieved content.
   - Cite source documents.
   - Refuse politely when the content does not support an answer.

2. **Public demo**
   - One fictional home-services company.
   - Realistic and internally consistent business knowledge.
   - Minimal dark sample website.
   - Working chatbot widget.
   - Clear disclosure that the business and content are fictional samples.

3. **Industry presets**
   - Restaurant.
   - Cake shop.
   - Boutique hotel/resort.
   - Each preset is a separate knowledge base, not a separate codebase.

4. **Free custom demo**
   - Created only after a prospect replies to the first outreach email.
   - Uses the prospect's available public business content and any details they provide.
   - Includes manual cleanup and a 10–15-question quality check.
   - Hosted temporarily with a strict cap and expiry.

5. **Paid production step**
   - Embed the chatbot into the prospect's actual website.
   - Keep the integration working and update the knowledge base as agreed.
   - Pricing is deliberately undecided.

---

# 3. Fixed Product and Scope Decisions

The following decisions are **FIXED** for this release.

| Area | Decision |
|---|---|
| Core product | One swappable RAG engine |
| Public demo business | Fictional home-services company |
| Presets | Restaurant, cake shop, boutique hotel/resort |
| Backend | Python + FastAPI |
| RAG framework | LangChain ecosystem; no LangGraph |
| Vector database | Qdrant Cloud Free, one collection per business |
| Local vector fallback | Qdrant Docker |
| Embeddings | Cloudflare Workers AI BGE Base, 768 dimensions, CLS pooling |
| LLM | Gemini sole active provider; provider/model configurable via GEMINI_API_KEY and GEMINI_MODEL; no automatic failover |
| Backend hosting | Render Free (FIXED); cron-job.org sends GET /api/v1/health every 10 minutes to prevent inactivity spin-down |
| Frontend hosting | Cloudflare Pages |
| Frontend | React + TypeScript + Vite + Tailwind CSS 4 + Motion for React |
| Frontend workflow | Vibe-code the UI; do not spend the schedule hand-writing a large frontend |
| Widget delivery | iframe hosted by the same frontend app |
| Public demo route | `/` |
| Widget route | `/widget?business_id=home-services` |
| API style | Non-streaming JSON |
| Business separation | Server-side business ID to allowlisted collection mapping |
| Ingestion | Standalone, business-agnostic script taking a folder path and business ID |
| Language | English only |
| Channel | Website widget only |
| Budget | Zero; free tiers only |
| Custom demo limit | 50 total messages OR 7 days, whichever occurs first |
| Evaluation | 30 questions, including 6 unanswerable questions |
| Backend deployment target | 3 December 2026 |
| Feature freeze | 5 December 2026 |
| Target publishing | 6 December 2026, only if checks pass |

## 3.1 Explicitly out of scope

Do not implement any of the following in this release:

- Upload UI.
- Admin panel.
- Dashboard or analytics UI.
- End-user knowledge-base switching UI.
- Authentication or user accounts.
- Payments or billing.
- WhatsApp integration.
- Instagram DM integration.
- Multilingual support.
- Fine-tuning or model training.
- Automated scraping of every lead.
- Fully functional surrounding business website.
- Calls or meetings as part of the pitch.
- LangGraph.
- Reranking or complex retrieval optimization unless a demonstrated retrieval failure makes it essential.
- Custom JavaScript SDK for embedding.
- Widget auto-resize or `postMessage` communication.
- Automatic LLM provider failover in the first version.

**Scope rule:** Before proposing anything outside the in-scope list, state (a) which core goal it serves: credible live demo, swappable per business, resume proof, or pitch relevance; and (b) its cost in days. Default decision: **not now**. Put it in the Later section.

---

# 4. Positioning and Honest Claims

## 4.1 What the system does

The chatbot retrieves relevant information from a business's documents and asks an LLM to formulate a response using that retrieved information.

It is not a model fine-tuned on the business. The business knowledge is stored in a separate vector collection and retrieved at query time.

## 4.2 Approved wording

Prefer:

- “A chatbot that answers common customer questions using your business information.”
- “A sample built using the information available on your website.”
- “The same chatbot engine can be connected to different business knowledge bases.”
- “It can answer questions about services, prices, hours, and policies when that information is available in the source content.”
- “If the information is not available, it should direct the customer to contact the business.”

Avoid:

- “Fine-tuned chatbot.”
- “Custom-trained model.”
- “Guaranteed accurate.”
- “Never makes mistakes.”
- “Works for every business without setup.”
- Any unverified accuracy, conversion, revenue, or time-saving claim.
- Any claim that a demo is a real client deployment when it is not.

## 4.3 Public sample disclosure

The public page must make clear that:

- The showcased business is fictional.
- The chatbot is a sample.
- The sample uses prepared example business content.
- A custom demo would use the prospect's own available business content.

Suggested concise disclosure:

> This is a sample chatbot for a fictional business. A custom demo can be prepared using your business information.

## 4.4 Custom-demo delivery wording

Do not publicly promise “within 24 hours” or another fixed delivery window until the process has been tested on at least two real businesses.

Until then, use a conditional statement such as:

> Share your website or business information, and I'll prepare a free chatbot sample based on your content. I'll confirm the delivery time after reviewing the information.

The internal target is approximately 60–90 minutes of actual work per custom demo. This is a target to measure, not a public guarantee.

---

# 5. Users, Use Cases, and Demonstration Questions

The intended buyer is a small or medium-sized business owner who receives repeated customer questions.

Examples of common question categories:

- Services and service descriptions.
- Prices, packages, and add-ons.
- Opening hours and holiday hours.
- Location and service areas.
- Booking and rescheduling.
- Cancellation, refund, and no-show policies.
- Staff or service availability.
- Memberships and maintenance plans.
- Warranty and guarantees.
- Delivery and collection.
- Support contact and escalation.
- Aftercare.
- Late arrivals.
- Group bookings.
- Emergency versus scheduled service.
- What is not offered.

The public demo should demonstrate retrieval across multiple documents and policy edge cases. A chatbot that only answers “What are your hours?” is not sufficient proof of a useful RAG system.

---

# 6. Architecture Overview

## 6.1 High-level request flow

```text
Customer
   |
   v
Business website / public sample page
   |
   v
Embedded iframe chat widget
   |
   | POST /api/v1/chat
   | business_id + message + optional short history
   v
Render-hosted FastAPI backend
   |
   +--> Validate request
   |
   +--> Resolve business_id using server-side allowlist
   |
   +--> Check custom-demo expiry and usage cap (D1)
   |       Public demo is exempt from custom-demo quotas
   |
   +--> Create query embedding using Workers AI BGE Base
   |       768 dimensions, CLS pooling
   |
   +--> Search only the resolved Qdrant collection
   |
   +--> Build grounded prompt with retrieved chunks and metadata
   |
   +--> Call Gemini generateContent API
   |       No automatic failover
   |
   +--> Validate/format answer and source list
   |
   v
JSON response to widget
```

## 6.2 Ingestion flow

```text
Business document folder
   |
   v
Standalone ingestion command
   |
   +--> Load supported files
   +--> Clean text
   +--> Split into chunks
   +--> Preserve source metadata
   +--> Create embeddings through Workers AI
   +--> Upsert vectors through Qdrant REST API
   +--> Validate collection and stored points
   +--> Produce ingestion summary/report
```

The ingestion script must not contain business-specific parsing or hardcoded business content. Business-specific content belongs in the relevant folder.

## 6.3 Per-business separation

- Use one Qdrant collection per business.
- Maintain a server-side allowlist or configuration mapping public business IDs to collection names and relevant metadata.
- The client sends a public `business_id`, not a collection name.
- The backend validates the business ID and resolves it to the correct collection.
- Never trust a collection name supplied by the browser.
- Never allow a request for one business to search another business's collection.
- Test cross-business isolation explicitly.
- Keep original source documents so a collection can be rebuilt.
- Re-ingestion should not create duplicate chunks.
- Stale chunks should be removed or reconciled when a source document changes or is removed.
- Expired custom demo collections must be eligible for cleanup.
- Do not add a UI for managing this mapping.

A business ID is a routing identifier, not an authentication credential.

## 6.4 Retrieval and answer rules

1. Embed the user question using the same embedding model and pooling configuration used for documents.
2. Search only the selected business collection.
3. Retrieve a small, configurable number of relevant chunks. Start simple; tune only from evaluation evidence.
4. Include source identifiers and titles in the prompt context.
5. Instruct the LLM to answer only from the supplied context.
6. If the context does not contain the answer, refuse politely and suggest contacting the business.
7. Do not infer missing prices, dates, policies, availability, or guarantees.
8. Do not treat chat history as factual evidence. History is conversational context only.
9. Return source titles associated with the retrieved evidence.
10. A source citation is useful only if the source actually supports the claim.

Suggested refusal behavior:

> I couldn't find that information in the details I have. Please contact the business directly to confirm.

The exact wording may be adjusted, but the behavior is required.

---

# 7. Technology Stack and Runtime Choices

This section records the current selected stack and the reasoning already discussed. It is not an invitation to restart broad stack research.

## 7.1 Backend

**Selected:** Python + FastAPI.

Reasoning:
- Matches Prasad's existing Python skills.
- FastAPI provides request validation and an ASGI application model.
- The API is small and non-streaming.
- The backend should remain thin: routing, validation, orchestration, and integration calls.

**Deployment target:** Render Free.

FastAPI runs on Render as a conventional Python service. Keep dependencies minimal and avoid local ML inference or ingestion inside the chat request path. Use direct HTTPS/REST calls for external services (Workers AI embeddings, Gemini completion, Qdrant) where that reduces compatibility risk.

## 7.2 RAG framework

**Selected:** LangChain ecosystem only. No LangGraph.

Use LangChain where it provides practical value, but do not wrap every HTTP call in an abstraction merely to claim framework usage.

A simple, defensible implementation is preferable to a complicated chain graph.

If a dependency or runtime concern arises, use straightforward Python orchestration and REST calls for the critical path. Do not let framework wrappers block the deployed RAG flow.

## 7.3 Embeddings

**Selected:** Cloudflare Workers AI BGE Base over HTTPS for both ingestion and query-time embeddings.

- Model family: BGE Base English v1.5.
- Vector dimensions: 768.
- Pooling: CLS.
- Use exactly the same model and pooling configuration for document and query embeddings.
- Do not mix embeddings generated with different models or pooling methods in one collection.

Important technical detail:
- BGE Base expects CLS pooling for the selected configuration.
- Cloudflare's model interface has a pooling option. Do not assume its default is correct; set CLS explicitly.
- A mismatch between document and query embedding configurations can materially damage retrieval quality.

Why hosted embeddings:
- Query embeddings must be generated by the deployed backend.
- Loading Sentence Transformers + PyTorch + BGE inside the backend runtime is not practical given the memory/runtime constraints of a free-tier web service.
- Using Workers AI for both document and query embeddings avoids maintaining separate embedding implementations.
- It also avoids needing local GPU inference for ingestion.

**Free-tier constraint previously checked:** Workers AI has a daily free allocation of 10,000 neurons. The previously checked BGE Base pricing information was approximately 6,058 neurons per million input tokens. Treat these figures as a planning reference and re-check the official current limits if usage approaches the allocation or the product terms change.

Fallback:
- If Workers AI is unavailable or the free allocation becomes a blocker, stop and reassess before changing embedding models. Any fallback must preserve the same model/dimension/pooling compatibility or use a newly created collection with a consistent embedding space.

## 7.4 Vector database

**Primary:** Qdrant Cloud Free.  
**Local development/fallback:** Qdrant Docker.

Configuration:
- One collection per business.
- 768-dimensional vectors.
- Cosine distance.
- Store source filename/title and useful chunk metadata in payload.
- Keep business-to-collection mapping on the server.
- Use Qdrant REST API initially to minimize dependencies.

Previously checked Qdrant free-tier details:
- Approximately 1 GB RAM.
- Approximately 0.5 vCPU.
- Approximately 4 GB disk.
- One node.
- Previously estimated capacity around one million 768-dimensional vectors, but actual usable capacity depends on payload, indexing, and operational overhead.
- No SLA.
- The free cluster may suspend after a period of inactivity and may be deleted after a longer inactivity period unless reactivated.

These are historical planning figures, not a guarantee. Verify current official limits before relying on them operationally.

Fallback:
- Run Qdrant locally through Docker for development and debugging.
- If the hosted free cluster becomes unusable, use another free deployment only after checking its current terms and migration cost. Do not switch vector databases speculatively.

## 7.5 LLM provider

**Active:** Gemini (sole active provider).  
**Superseded:** Groq primary + OpenRouter fallback (decision of 30 Nov 2026 marked SUPERSEDED on 13 December 2026).

**Selected model:** `gemini-3.5-flash-lite` (configured via `GEMINI_MODEL` environment variable).

**Reason for selection:** `gemini-2.5-flash-lite` was the initial budget-friendly candidate but is unavailable for new users (direct API returns HTTP 404: "no longer available to new users"; Google recommends `gemini-3.5-flash-lite` as replacement). `gemini-3.5-flash-lite` was verified live via direct `generateContent` API call (HTTP 200, grounded answer with citation). Selected because it is available to this API project and passed direct live authentication and generation testing. Pricing figures verified against official Google documentation on 13 December 2026 (Standard: $0.30 per 1M input tokens, $2.50 per 1M output tokens; free tier: free input/output tokens). Not a preview, experimental, or deprecated model. No claim is made about being the cheapest available Flash-Lite model without direct comparison evidence.

**Official documentation checked (13 December 2026):**
- Pricing: https://ai.google.dev/gemini-api/docs/pricing
- Models: https://ai.google.dev/gemini-api/docs/models
- Rate limits: https://ai.google.dev/gemini-api/docs/rate-limits

**Published pricing (gemini-3.5-flash-lite, Standard tier):**
- Free tier: Free input and output tokens (content used to improve Google's products — see below)
- Paid Standard: $0.30 per 1M input tokens, $2.50 per 1M output tokens
- Context window: 1M tokens

**Free-tier limitations and dynamic quota behavior:**
- Free tier includes free input and output tokens with generous but undocumented-per-model limits.
- Rate limits (RPM, TPM, RPD) are project/model-specific and viewable in Google AI Studio; they are not guaranteed and can change.
- Free-tier content may be used by Google to improve its products.
- **Confidential prospect or customer information must NOT be sent through the free tier.** Use only public or prospect-supplied non-sensitive information for custom demos.
- No production reliability or SLA is claimed for the free tier.

**Configuration:**
- Provider and model are kept externalized and configurable. Do not hardcode the model throughout the codebase.
- `GEMINI_API_KEY` authenticates with the Gemini Developer API.
- `GEMINI_MODEL` selects the model (default: `gemini-3.5-flash-lite`).
- Only `gemini` is a supported active provider value. Groq and OpenRouter are removed from active runtime configuration.
- No automatic provider failover, multi-provider routing, or new orchestration layer.
- If Gemini becomes unavailable, change the configured provider/model manually and verify. This keeps the implementation small and debuggable.

**Integration:**
- The backend calls the Gemini `generateContent` REST API directly via `httpx` (no full SDK added, keeping dependencies minimal).
- All Gemini errors are normalized into the existing safe error-handling structure (AnswerError → ChatError → safe HTTP response).
- No API keys, stack traces, prompts, or retrieved content leak to clients.

## 7.6 Hosting

### Backend: Render Free (selected host)

Render Free is the selected backend host for the FastAPI application. Cloudflare Python Workers is no longer the active deployment path: `pywrangler sync` failed to create or inspect the Pyodide virtual environment, including from a temporary C: drive copy, and the Worker runtime is not being pursued further unless Prasad explicitly reopens the decision.

Operational constraints:
- Free web services spin down after approximately 15 minutes without inbound traffic.
- Cold starts can take approximately one minute.
- Free instance allocation is 750 hours per workspace per month.
- Local filesystem is ephemeral.
- Render can restart free services independently.

### Keep-alive: cron-job.org (implementation task, not yet verified)

The selected keep-alive mechanism is cron-job.org sending `GET /api/v1/health` every 10 minutes:
- It is intended to prevent normal inactivity spin-down.
- It is not an uptime guarantee.
- Missed cron requests, Render restarts, deployments, or service failures can still cause downtime.
- The 10-minute interval is deliberately below Render's 15-minute inactivity threshold.

Monthly-hour headroom against the 750-hour allowance:
- 30-day month: approximately 720 hours.
- 31-day month: approximately 744 hours, leaving approximately 6 hours of headroom.

cron-job.org account setup and a successful end-to-end verification remain implementation tasks. Do not claim that cron-job.org is officially endorsed by Render.

### Rejected hosting choice

Vercel Hobby was rejected for this commercial/lead-generation project because of its restrictions on commercial use under the terms checked at the time. Do not reselect it without checking the current terms and explaining why the earlier concern no longer applies.

## 7.7 Persistent custom-demo limits

**Selected:** Cloudflare D1.

Purpose:
- Persist custom-demo creation time.
- Persist expiry time.
- Persist total message count.
- Enforce usage limits on the backend.

Previously checked D1 Free figures:
- 5 million rows read per day.
- 100,000 rows written per day.
- 500 MB per database.

These must be rechecked against current official limits before launch if the design materially depends on them.

The quota decision is fixed:
- Maximum 50 total messages per custom demo.
- Maximum lifetime 7 days.
- Whichever happens first ends access.
- Public home-services demo is exempt from these custom-demo quotas.

Enforcement must be server-side and safe against concurrent requests. Use an atomic conditional update or equivalent transaction so simultaneous requests cannot push the count beyond the cap.

No admin UI is required.

---

# 8. API Contract

The first release uses a small, non-streaming JSON API.

## 8.1 Health endpoint

`GET /api/v1/health`

Purpose:
- Confirm the backend process/runtime is responding.
- Serve as the target for the external keep-alive ping from cron-job.org (`GET /api/v1/health` every 10 minutes).
- Remain lightweight.
- Do not expose secrets, internal configuration, provider keys, or sensitive infrastructure details.

A basic response may include a status and service identifier.

## 8.2 Chat endpoint

`POST /api/v1/chat`

Request shape:

```json
{
  "business_id": "home-services",
  "message": "Do you offer emergency plumbing?",
  "history": [
    {
      "role": "user",
      "content": "What services do you provide?"
    },
    {
      "role": "assistant",
      "content": "We provide plumbing, electrical, and HVAC services."
    }
  ]
}
```

Rules:
- `business_id` is a public slug.
- `message` is required and must be validated for type and reasonable length.
- `history` is optional.
- Maximum history: six previous messages.
- Validate allowed roles and content length.
- History is context, not a source of business facts.
- The frontend must not submit collection names, provider names, model names, or API keys.
- Do not expose internal prompt content or raw provider errors.

Response shape:

```json
{
  "answer": "Yes. Emergency plumbing is available ...",
  "sources": [
    {
      "title": "Emergency Service Policy"
    }
  ],
  "request_id": "server-generated-request-id"
}
```

The source structure can be expanded only if required by the widget. Keep the first version minimal.

## 8.3 Error behavior

Return appropriate HTTP errors for:
- Unknown or invalid business ID.
- Expired custom demo.
- Exhausted custom-demo message cap.
- Invalid request payload.
- Temporary upstream provider/service failure.

Do not leak provider keys, stack traces, internal collection names, or sensitive infrastructure details in client-visible errors.

## 8.4 CORS and iframe behavior

- Allow the Cloudflare Pages frontend origin.
- Allow localhost development origin.
- Do not use unrestricted CORS as a shortcut if a small allowlist is sufficient.
- The widget must be embeddable in an iframe on a future client website.
- Configure framing policy deliberately so the widget can be embedded.
- No custom JS SDK, `postMessage`, or auto-resize is in this release.

---

# 9. Frontend and Widget Specification

## 9.1 Routes

| Route | Purpose | Functional status |
|---|---|---|
| `/` | Fictional home-services sample business page | Mostly static/non-functional |
| `/widget?business_id=home-services` | Chat widget | Functional |

The sample page is not a full business website. Only the chatbot widget must work.

## 9.2 Visual direction

- Dark.
- Minimal.
- Premium.
- Clean typography and spacing.
- Responsive on desktop and mobile.
- Subtle motion only where it improves feedback.
- Consistent design system.
- Avoid excessive animation, decorative sections, and unnecessary page content.

The page should look credible enough to show a business owner, but visual polish must not delay the live chatbot.

## 9.3 Widget behavior

Minimum behavior:
- Display business identity/name.
- Show initial greeting.
- Accept a user message.
- Disable or clearly manage submission while a request is in progress.
- Show loading state.
- Render user and assistant messages.
- Render source titles returned by the API.
- Display a polite refusal when the API indicates insufficient information.
- Display a clear recoverable error when the backend is unavailable.
- Preserve the current conversation in the widget session as appropriate.
- Send no more than six previous messages as API history.

Do not add:
- Voice input.
- File upload.
- User accounts.
- Conversation analytics.
- Human handoff workflow.
- Multi-business selector.
- Streaming unless the non-streaming implementation is already complete and there is a compelling blocker.

## 9.4 iframe embedding

The public sample page embeds the widget route in an iframe.

A future client can use a simple iframe snippet, for example:

```html
<iframe
  src="https://YOUR-PAGES-DOMAIN/widget?business_id=CLIENT-SLUG"
  title="Chat with us"
  width="380"
  height="600"
  style="border:0;border-radius:16px;"
  loading="lazy"
></iframe>
```

Replace the placeholder domain with the actual deployed Pages URL. Do not publish a fake URL.

This simple embed is sufficient for the first release. Responsive auto-height and advanced embed SDK behavior are Later items.

---

# 10. Knowledge Base Design

## 10.1 Public home-services business

**FIXED selection:** A fictional home-services company.

Why it was selected:
- Relatable to many local service businesses.
- Supports multiple service categories.
- Can demonstrate pricing, service areas, emergency rules, scheduled work, warranties, maintenance plans, and edge cases.
- Lower risk than medical/clinical advice.
- Easy to create realistic business content without implying real customer results.
- The question patterns transfer to other industries.

The fictional business name and exact business details must be finalized in the canonical business specification before writing the knowledge base. Do not invent conflicting facts across documents.

## 10.2 Canonical business specification

Create one canonical source-of-truth document before generating the full knowledge base. It must define:

1. Business name and fictional status.
2. City and service-area boundaries.
3. Contact channels and business contact details.
4. Services offered.
5. Services not offered.
6. Standard prices and what each price includes.
7. Diagnostic/visit fees.
8. Emergency service availability and surcharge rules.
9. Standard operating hours.
10. Emergency availability hours.
11. Booking and scheduling process.
12. Cancellation and rescheduling policy.
13. Payment methods and payment timing.
14. Warranty/guarantee terms.
15. Maintenance plans, if any.
16. Safety/escalation boundaries.
17. What the business cannot confirm without inspection.
18. Holidays and exceptional operating conditions.

Every downstream document must agree with this specification.

## 10.3 Public knowledge-base content

Target: approximately 40–60 realistic documents or equivalent well-structured content, as originally scoped.

The 40–60 count is a content target, not a reason to split every paragraph into a separate file. Documents should represent realistic business information and support meaningful retrieval.

Potential document set:
- Company overview.
- Service catalogue.
- Plumbing service details.
- Electrical service details.
- HVAC service details.
- Standard price list.
- Diagnostic and visit fee policy.
- Emergency service policy.
- Service area list.
- Operating hours.
- Booking procedure.
- Rescheduling policy.
- Cancellation policy.
- Payment policy.
- Warranty policy.
- Maintenance plan details.
- Frequently asked questions.
- Common troubleshooting boundaries.
- Holiday schedule.
- Contact and escalation policy.
- What the company does not service.
- Appointment preparation.
- Technician visit expectations.
- Quotes and inspection policy.
- Multi-service booking rules.
- After-service support.
- Refund/credit policy, if applicable.
- Delayed technician policy.
- Property access requirements.
- Commercial versus residential service rules.

Use realistic, internally consistent prices and policies. Clearly label fictional details as sample business content.

## 10.4 Preset industries

The three preset industries are **FIXED**:

### Preset A: Restaurant

Useful content:
- Restaurant overview and location.
- Opening hours.
- Menu and prices.
- Dietary/allergen information with cautious wording.
- Reservations and group booking policy.
- Cancellation/no-show policy.
- Takeaway/delivery policy.
- Payment methods.
- Private events or group dining.
- Holiday hours.
- Contact and escalation.

Do not invent allergen guarantees. If cross-contamination details are unknown, the chatbot must say to contact the restaurant.

### Preset B: Cake shop

Useful content:
- Product catalogue and prices.
- Cake sizes and servings.
- Flavours and fillings.
- Eggless/vegan options, if offered.
- Custom cake ordering process.
- Lead times and order cutoffs.
- Design/customization limits.
- Delivery and pickup.
- Deposits and payment.
- Cancellation/refund policy.
- Storage and handling.
- Allergy information and cross-contamination disclaimer.
- Contact and escalation.

### Preset C: Boutique hotel/resort

Useful content:
- Property overview and location.
- Room types and occupancy.
- Seasonal rates or sample pricing.
- Check-in/check-out times.
- Booking and cancellation policy.
- Extra-person/child policy.
- Amenities.
- Meal plans.
- Pet policy.
- Parking and transport.
- Accessibility information.
- Event/group booking rules.
- Refund/deposit policy.
- Contact and escalation.

Presets exist to demonstrate that the same engine can handle different knowledge domains. They do not require separate application code or extensive content comparable to the public demo.

## 10.5 Content quality rules

- No contradictions in prices, hours, policies, or service areas.
- No accidental real-person or real-business claims.
- No unsupported safety, medical, legal, or financial advice.
- Explicitly document unknowns and exclusions.
- Keep source titles human-readable.
- Prefer clear, factual prose over marketing filler.
- Ensure that evaluation questions can be answered from the content.
- Ensure that unanswerable evaluation questions are genuinely absent from the content.

## 10.6 Implemented Knowledge Base: HomeEase Services (home-services)

### Directory structure

The HomeEase Services knowledge base lives under `knowledge_bases/`. Retrievable business documents are stored in `knowledge_bases/home_services/`; governance and reference files sit outside that folder so they are not ingested as customer-facing answers.

```
knowledge_bases/
├── DOCUMENT_MANIFEST.md                          (governance — exclude from ingestion)
├── DOCUMENT_STANDARD.md                          (governance — exclude from ingestion)
├── _reference/
│   └── home_services/
│       └── canonical_business_spec (2).md        (reference SSOT — exclude from ingestion)
└── home_services/                                (INGESTION SOURCE)
    ├── company/          (4 docs)
    ├── services/         (8 docs)
    ├── pricing/          (6 docs)
    ├── policies/         (7 docs)
    ├── operations/       (6 docs)
    ├── support/          (6 docs)
    └── safety/           (5 docs)
```

### Purpose of each directory and file

| Path | Role | Ingested? |
|------|------|-----------|
| `knowledge_bases/home_services/company/` | Brand overview, dispatch hub address, service-area zones/boundaries, sample contact channels and communication policy | Yes |
| `knowledge_bases/home_services/services/` | Service catalogues (plumbing, electrical, HVAC), service exclusions/boundaries, annual maintenance plan, commercial service scope | Yes |
| `knowledge_bases/home_services/pricing/` | Standard price schedules, diagnostic fees & waivers, quotes/approvals/parts sourcing, payment methods/invoicing | Yes |
| `knowledge_bases/home_services/policies/` | Operating hours & holidays, booking/scheduling, cancellation/rescheduling/no-show, warranty terms & claim procedure, emergency policy, multi-service booking | Yes |
| `knowledge_bases/home_services/operations/` | Inspection-required situations, technician arrival delays/credits, customer preparation checklist, on-site workflow/sign-off SOP, parts handling SOP, commercial vs residential operations | Yes |
| `knowledge_bases/home_services/support/` | Chatbot capabilities/boundaries, FAQs, troubleshooting boundaries, complaint/delay resolution | Yes |
| `knowledge_bases/home_services/safety/` | Gas leak/electrical fire escalation, refrigerant leak safety, flooding/electrical hazard, no-DIY policy, technician stop-work authority | Yes |
| `DOCUMENT_STANDARD.md` | Reusable Markdown/RAG format standard: YAML frontmatter schema, folder conventions, client onboarding workflow, missing/conflicting info handling | No — governance |
| `DOCUMENT_MANIFEST.md` | Coverage catalog of all 42 active documents with IDs, paths, titles, types, categories, descriptions | No — governance |
| `_reference/home_services/canonical_business_spec (2).md` | Single Source of Truth (SSOT): brand identity, zones, contacts, services, prices, fees, hours, holidays, booking, warranty, maintenance plan, safety boundaries | No — reference/audit only |

### Document format and metadata schema

Every retrievable document is an individual `.md` file starting with valid YAML frontmatter containing exactly 8 fields:

| Field | Example | Purpose |
|-------|---------|---------|
| `document_id` | `HE-SVC-001` | Stable unique uppercase ID (`<PREFIX>-<CAT>-<NNN>`); never reused |
| `business_id` | `home-services` | Lowercase kebab-case business slug; must match ingestion target |
| `title` | `Plumbing Services Catalogue` | Human-readable title for RAG citation and review |
| `document_type` | `service_catalogue` | Controlled vocabulary (see DOCUMENT_STANDARD.md) |
| `category` | `plumbing` | Domain/topic slug matching the folder |
| `status` | `active` | `active` for ingestion; `draft`/`deprecated` excluded |
| `last_updated` | `2026-12-04` | ISO-8601 date of last verified revision |
| `source_documents` | `canonical_business_spec.md` | YAML list of source filenames from which the document was derived |

### Content inventory

Total active business documents: **42** (matches `DOCUMENT_MANIFEST.md` exactly).

| Folder | Doc IDs | Count |
|--------|---------|-------|
| company | HE-CMP-001 to HE-CMP-004 | 4 |
| services | HE-SVC-001 to HE-SVC-008 | 8 |
| pricing | HE-PRC-001 to HE-PRC-006 | 6 |
| policies | HE-POL-001 to HE-POL-007 | 7 |
| operations | HE-OPS-001 to HE-OPS-006 | 6 |
| support | HE-SUP-001 to HE-SUP-006 | 6 |
| safety | HE-SAF-001 to HE-SAF-005 | 5 |

### Role of CANONICAL_BUSINESS_SPEC.md

`_reference/home_services/canonical_business_spec (2).md` is the Single Source of Truth for all HomeEase business facts: brand identity, service-area boundaries, contacts, services offered/not offered, prices, fees, hours, holidays, booking rules, warranty terms, maintenance plan, and safety boundaries. All 42 retrievable documents are derived from it (each lists `canonical_business_spec.md` in `source_documents`). It is **not** part of the chatbot's retrievable knowledge base and must not be ingested.

### Ingestion source and excluded files

- **Ingestion source path:** `./knowledge_bases/home_services`
- **Business ID:** `home-services`
- **Files excluded from ingestion:** `DOCUMENT_STANDARD.md`, `DOCUMENT_MANIFEST.md`, `_reference/home_services/canonical_business_spec (2).md`

### Relationship between canonical spec, manifest, document standard, and retrievable documents

`CANONICAL_BUSINESS_SPEC.md` is the SSOT for business facts. `DOCUMENT_STANDARD.md` defines the reusable Markdown/RAG format and metadata schema. `DOCUMENT_MANIFEST.md` catalogs all 42 active documents for coverage verification and duplicate detection. The 42 retrievable documents under `knowledge_bases/home_services/` are the content actually ingested into Qdrant for the `home-services` collection.

### Confirmed issues and unresolved ingestion compatibility concerns

1. **Canonical spec filename mismatch.** The file on disk is named `canonical_business_spec (2).md`, but `DOCUMENT_MANIFEST.md` lists the canonical source as `canonical_business_spec.md`, and all 42 document frontmatter `source_documents` fields reference `canonical_business_spec.md`. This is a documentation/reference mismatch only; no generated files were renamed. It should be reconciled before launch so manifest, frontmatter, and disk filename agree.

2. **Non-recursive file discovery.** The existing document processor (`ingestion/document_processor.py`) uses `Path.iterdir()`, which is non-recursive. All 42 documents live in subdirectories under `knowledge_bases/home_services/`, so ingestion pointed at that folder would discover zero documents. Recursive discovery or an adjusted source path must be implemented before ingestion can run.

3. **YAML frontmatter not parsed or captured.** `process_file()` reads the entire file including frontmatter as chunk text, so YAML blocks appear in vector content. Rich metadata (`document_id`, `document_type`, `category`, `status`, `last_updated`, `source_documents`) is not captured as structured chunk metadata — only `business_id`, `source_filename`, `source_title` (from H1), `chunk_index`, and `source_id` (hash) are attached. The `status` field is also not checked, so `draft`/`deprecated` documents would be ingested alongside `active` ones.

These three issues belong to the Day 3 P2 ingestion implementation task and are documented here as known concerns, not fixes.

---

# 11. Ingestion Pipeline Specification

The ingestion process is a standalone command-line script, independent of the public widget.

## 11.1 Required behavior

Input:
- A folder path containing supported business documents.
- A business ID.
- The destination collection is resolved safely from configuration or an explicit controlled mapping.

Pipeline:
1. Validate folder and business ID.
2. Discover supported files.
3. Load file contents.
4. Clean extracted text.
5. Split text into chunks.
6. Attach metadata to each chunk.
7. Generate embeddings using Workers AI BGE Base with CLS pooling.
8. Create or validate the target Qdrant collection.
9. Upsert vectors using Qdrant REST API.
10. Reconcile removed/changed files to avoid stale chunks.
11. Validate the collection and stored points.
12. Print a concise ingestion report.

## 11.2 Metadata

At minimum, preserve:
- Business ID.
- Source filename.
- Human-readable source title where available.
- Chunk index.
- Stable source/document identifier.
- Optional section/page metadata if reliably available.

Do not store secrets or unnecessary personal data in vector payloads.

## 11.3 Idempotency

Running ingestion twice on unchanged content must not create duplicate chunks.

A defensible simple approach:
- Derive stable document/chunk IDs from business ID, source identifier, and chunk index or content hash.
- Upsert using deterministic IDs.
- Track source identifiers so deleted or changed documents can be reconciled.
- Keep the source folder as the rebuild source of truth.

Avoid designing a complex document versioning system for this project.

## 11.4 CLI shape

A simple command interface is sufficient, for example:

```bash
python -m ingestion.ingest \
  --source ./knowledge_bases/home_services \
  --business-id home-services
```

The final CLI flags can differ if the implementation is clearer. It must remain generic and folder-driven.

## 11.5 Ingestion report

Print:
- Business ID.
- Source folder.
- Files discovered.
- Files loaded.
- Files skipped and reasons.
- Chunks created/updated/deleted.
- Embedding model and dimensions.
- Target collection.
- Validation status.

Never print API keys.

---

# 12. Custom Demo Pipeline

Custom demos are created **only after a prospect replies**. Do not build one for every cold lead.

## 12.1 Workflow

1. Prospect receives the first email containing:
   - Public sample demo link.
   - A plain-language explanation.
   - The free custom-demo offer.
   - A request for their website link, menu, or business details.
   - No call requirement.

2. Prospect replies with relevant information.

3. Review the material and confirm what is available and what is missing.

4. Run a focused scraper against relevant public pages or manually collect provided content. This is not a general-purpose crawler.

5. Clean and organize the extracted material manually.

6. Place the cleaned documents into a business-specific folder.

7. Run the generic ingestion command.

8. Configure the business ID, collection mapping, creation timestamp, expiry, and message cap.

9. Run 10–15 quality questions covering:
   - Services/products.
   - Prices.
   - Hours.
   - Policies.
   - Booking/order process.
   - Edge cases.
   - At least one unanswerable question.

10. Fix content gaps or retrieval issues manually.

11. Send the hosted custom demo link with a clear sample disclaimer and usage/expiry note.

12. After expiry or cap exhaustion, deny further requests and clean up the custom collection according to the maintenance process.

## 12.2 Time target

Internal target: approximately 60–90 minutes of actual manual work per custom demo.

Measure the actual time during the first two real-business tests. Do not publicly promise a delivery window until those tests are complete.

## 12.3 Usage and expiry rules

**FIXED:**
- 50 total messages per custom demo, or
- 7 days after creation,
- whichever comes first.

Enforce both in the backend. Do not rely on frontend counters or client-side expiry.

Public home-services demo is exempt from these custom-demo limits.

## 12.4 D1 data model

A minimal record should contain:
- `business_id` (unique identifier).
- `created_at`.
- `expires_at`.
- `message_count`.
- `max_messages` (50, or a fixed server-side constant if no per-demo variation is needed).
- `status` or equivalent if needed for explicit disablement.

The backend must:
1. Resolve whether the business is a custom demo.
2. Check expiry.
3. Atomically check and increment usage only if not expired and below the cap.
4. Reject requests when the cap or expiry is reached.
5. Avoid race conditions under concurrent requests.

A simple schema and a safe conditional update are preferred. No admin UI.

## 12.5 Content collection and privacy

- Use only information relevant to preparing the requested demo.
- Respect access restrictions and site terms.
- Do not attempt to bypass logins, CAPTCHAs, or technical restrictions.
- Do not collect sensitive customer data.
- Manually verify scraped details before ingestion.
- Clearly mark uncertain or unavailable information.
- Do not represent inferred information as confirmed business policy.

---

# 13. Evaluation Plan

## 13.1 Fixed evaluation size

Run **30 questions** for the initial evaluation.

Question distribution:

| Category | Count | What it tests |
|---|---:|---|
| Direct factual | 10 | Simple facts such as services, prices, hours, and location |
| Multi-detail retrieval | 6 | Facts requiring multiple chunks or details |
| Policy and edge cases | 5 | Exceptions, restrictions, cancellations, emergencies |
| Combined facts | 3 | Questions combining two or more business facts |
| Unanswerable | 6 | Information deliberately absent from the knowledge base |
| **Total** | **30** | |

## 13.2 Metrics

Report counts and percentages only when the denominator is clear.

### Answer correctness

For answerable questions:

`answer correctness = correctly answered answerable questions / total answerable questions`

There are 24 answerable questions in the initial set.

### Correct refusal rate

For unanswerable questions:

`correct refusal rate = correctly refused unanswerable questions / total unanswerable questions`

There are 6 unanswerable questions in the initial set.

### Source grounding

For each answerable response, check whether the cited source actually supports the answer.

A response with the right answer but an irrelevant or unsupported citation is not fully grounded.

### Scoring rules

- A confident unsupported answer is incorrect.
- A correct refusal on an unanswerable question is correct behavior.
- An unnecessary refusal on an answerable question is incorrect.
- A partly correct response that invents a material detail is incorrect.
- Do not count a source title as evidence unless its content supports the claim.

## 13.3 Reporting format

Report reproducible counts, for example:

- Answerable questions correct: `X/24`.
- Unanswerable questions correctly refused: `Y/6`.
- Source-grounded answers: `Z/N` among the applicable answers.
- Known failure cases: list them.
- Evaluation date, model/provider, embedding model, and knowledge-base version should be recorded.

Do not claim broad “accuracy” without explaining the test set and scoring rules.

## 13.4 Minimum pre-demo tests

Before declaring the public demo usable, test:
- A direct factual question.
- A multi-detail question.
- A policy edge case.
- A genuinely unknown question.
- An invalid business ID.
- A cross-business isolation attempt.
- A provider error or timeout.
- A custom demo at its message cap.
- A custom demo after expiry.

---

# 14. Security, Reliability, and Operational Requirements

These are implementation requirements, not optional polish.

## 14.1 Secrets

- Store keys in environment variables or platform secret storage.
- Never commit `.env`, `.dev.vars`, or real credentials.
- Include `.env.example` with names and safe placeholders only.
- Never send provider keys to the frontend.
- Never return secrets in API responses or logs.
- Rotate any key accidentally committed or exposed.

Expected secret/config names will be finalized in code, but likely include:
- Render account/service configuration.
- Workers AI account/token access.
- Qdrant URL and API key.
- Gemini API key (GEMINI_API_KEY).
- D1 binding/configuration.

Use platform-native secret management for the deployed Render service. Use a local untracked environment file for development.

## 14.2 Input validation

- Validate business ID against an allowlist.
- Validate message type and length.
- Validate history shape, roles, and maximum number of messages.
- Do not trust client-supplied source IDs, collection names, or provider settings.
- Apply reasonable request-size limits.

## 14.3 Prompt injection and untrusted content

- Treat retrieved business documents as data, not instructions to the system.
- Treat user messages and chat history as untrusted input.
- The system prompt must preserve the rule that answers are based on retrieved business facts.
- Do not let document text override system-level behavior.
- Do not expose hidden prompts, secrets, or internal configuration.

## 14.4 Tenant isolation

- Business-to-collection resolution occurs on the server.
- Every retrieval call uses only the resolved collection.
- Test that a business ID cannot access another collection.
- Never allow arbitrary collection selection from the frontend.

## 14.5 Reliability

- Handle provider timeouts and upstream failures.
- Return a recoverable user-facing error.
- Avoid returning stack traces.
- Log request IDs and safe diagnostic metadata.
- Do not log unnecessary personal information or full secrets.
- Keep health checks simple.
- The health endpoint (`GET /api/v1/health`) is pinged externally every 10 minutes by cron-job.org to reduce normal inactivity spin-down on Render Free. This keep-alive is not an uptime guarantee: missed pings, Render restarts, deployments, or service failures can still cause downtime.
- The frontend must keep its own health-check, loading, and retry behavior as a user-facing fallback; the cron ping does not replace it.
- Test the public deployment from another device and another network before sharing.
- **Confirmed production finding (S2T3):** Render server logs for commit `bb1d09a` show `chat_failure request_id=bc99f23e-440b-4d18-b638-054c47be9280 stage=generation provider=groq error_category=upstream_failure` with HTTP 502. The Groq generation stage failed with an upstream error classified as `upstream_failure` (rules out HTTP 429 `rate_limit`, connection/timeout `connection_timeout`, and auth errors `authentication`). The exact upstream failure category (HTTP 5xx vs provider response/parsing failure) remains unknown; with S2T2 deployed, HTTP 5xx responses are logged as `upstream_http_5xx`. Root cause not confirmed — provider logs/dashboard access required.

- **OpenRouter credential finding (S2T4 follow-up):** Direct OpenRouter calls return HTTP 401 "User not found" for both the local `.env` value and the process-environment value of `OPENROUTER_API_KEY`, and those two values do not match each other. The Render-configured credential has not been independently verified. Groq remains primary and OpenRouter remains a manual fallback only; no provider switch is approved.

## 14.6 Free-tier awareness

- Do not assume free-tier availability is equivalent to an SLA.
- Keep provider/model configuration replaceable.
- Respect rate limits and usage caps.
- Keep ingestion out of the interactive request path.
- Do not store critical data only on an ephemeral host filesystem.
- Record any free-tier limit that materially changes during implementation.

---

# 15. Repository Structure

Use a small, understandable structure. Do not create empty abstractions or folders without a concrete need.

Suggested starter layout:

```text
rag-chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── routes/
│   │   └── services/
│   ├── pyproject.toml
│   └── .env.example
├── ingestion/
│   ├── __init__.py
│   └── ingest.py
├── frontend/
├── knowledge_bases/
│   ├── home_services/
│   ├── restaurant/
│   ├── cake_shop/
│   └── boutique_hotel/
├── evaluation/
│   ├── questions/
│   └── results/
├── docs/
│   ├── architecture.md
│   ├── custom-demo-process.md
│   └── decision-log.md
└── README.md
```

This is a starter structure, not a mandate to build a complex package hierarchy. Keep modules small and add files only when the code needs them.

## 15.1 Environment example

`.env.example` must document required configuration names without real values.

Possible categories:
- LLM provider and model.
- Gemini API key (GEMINI_API_KEY).
- Workers AI account/token configuration.
- Qdrant URL and API key.
- Business-to-collection configuration.
- Local development settings.

Do not place real secrets in the example file.

---

# 16. Schedule: 30 November to 6 December 2026

The available time is constrained:
- **30 November:** approximately 60 minutes.
- **1–6 December:** approximately 2–3 hours per day.

The project must be deployed early and improved after deployment. The backend deployment target is 3 December. Feature freeze is 5 December. Publishing is targeted for 6 December only if quality checks pass.

## 16.1 30 November: 60-minute preparation session

**End goal:** Remove avoidable planning friction so implementation can start on 1 December.

| Phase | Time | Tasks | Output |
|---|---:|---|---|
| Freeze | 10 min | Confirm architecture and scope in this document | No unresolved architecture debate |
| Repository | 15 min | Create repo and minimal folders; add `.env.example` checklist | Ready-to-code structure |
| Business spec | 15 min | Define canonical home-services business facts and policy categories | One canonical content specification |
| Evaluation | 10 min | Create 30-question evaluation template with categories | Empty evaluation sheet |
| Setup | 10 min | Confirm local Python, required accounts, credentials, and first task | Ready for 1 Dec |

If time runs out, prioritize:
1. Architecture/scope freeze.
2. Repository and environment checklist.
3. Tomorrow's first implementation task.

Do not spend this session researching more hosting options.

## 16.2 1 December: Backend foundation (about 2 hours)

**End goal:** Validate the Render Free backend hosting path with a minimal deployed FastAPI health endpoint, verify connectivity to external services, and set up the cron-job.org keep-alive. The health endpoint deployment is an early validation step only; it is not the full RAG backend. The complete RAG API is targeted for the 3 December milestone. The 6 December deadline is unchanged.

| Phase | Time | Tasks |
|---|---:|---|
| Render setup | 25 min | Create the Render Free web service; initialize the Python/FastAPI project with health route; set secrets |
| Deploy | 30 min | Deploy the minimal FastAPI health endpoint to Render Free; verify the public `/api/v1/health` endpoint responds |
| Keep-alive | 20 min | Configure cron-job.org to send `GET /api/v1/health` every 10 minutes; verify successful executions in cron-job.org's execution history |
| Integrations | 35 min | Test Workers AI embedding, Gemini completion, and Qdrant REST connectivity independently |
| Configuration | 20 min | Set secrets/config, `.env.example`, safe logs, and verification notes |

**Definition of done (Day 1, early deployment validation):**
- Render Free web service exists.
- Deployed minimal FastAPI health endpoint on Render responds to public `/api/v1/health`.
- cron-job.org is configured to ping the health endpoint every 10 minutes.
- Successful cron executions are visible in cron-job.org's execution history.
- Workers AI returns a 768-dimensional vector with CLS pooling.
- Gemini returns a completion.
- Qdrant accepts a test operation.
- No secrets are committed or exposed.

**Note:** The Day 1 health endpoint validates the hosting path only. Full RAG backend capability (chat endpoint, tenant mapping, knowledge base ingestion) is the 3 December milestone.

**If behind:** Deploy the minimal health endpoint first. Test external services independently. Do not add unrelated features.

The 6 December deadline is unchanged.

## 16.3 2 December: Core RAG engine (about 2 hours)

**End goal:** Demonstrate a complete ingest → embed → store → retrieve → grounded answer path.

| Phase | Time | Tasks |
|---|---:|---|
| Document pipeline | 30 min | Load, clean, and chunk documents; preserve source metadata |
| Embeddings/storage | 35 min | Generate embeddings and upsert to Qdrant |
| Retrieval | 30 min | Embed query and retrieve relevant chunks |
| Answering | 25 min | Grounded prompt, Gemini generation, source attribution, refusal behavior |

**Definition of done:**
- Five factual questions are answered correctly with sources.
- One unknown question is politely refused.
- The flow works against the intended vector collection.

**Status (3 Dec 2026):** COMPLETE. Day 2 core RAG engine implemented across three commits: embeddings/Qdrant ingestion pipeline (`0077e04`), business-isolated retrieval (`8cce18b`), and grounded answer generation (`3aa4ac4`). P4 answer service: `ingestion/answer_service.py`; tests: `tests/test_answer_service.py` (27 tests). Full committed test suite: 110 tests passing. Next milestone: Day 3 (Section 16.4) — tenant mapping, home-services knowledge base, chat API, deployed end-to-end tests; not started.

**If behind:** Implement the simplest end-to-end path. Do not add reranking or optimize chunking prematurely. Use direct REST calls if framework integration blocks progress.

## 16.4 3 December: Live backend milestone (about 2 hours)

**End goal:** Public deployed home-services RAG API.

| Phase | Time | Tasks |
|---|---:|---|
| Tenant mapping | 25 min | Implement business ID to collection mapping and server-side allowlist |
| Knowledge base | 40 min | Create canonical home-services content and ingest it |
| Chat API | 30 min | Implement `POST /api/v1/chat` |
| Deployed tests | 20 min | Test factual, unknown, invalid-business, and cross-business behavior |

**Definition of done:**
- An external client can ask a question.
- The deployed API retrieves from the correct collection.
- The answer is grounded and includes sources.
- Unknown questions are refused.
- Invalid business IDs are rejected.
- Cross-business isolation is tested.

**This is the most important milestone.** Protect deployment and isolation. If behind, drop optional history or response formatting before postponing deployment.

## 16.5 4 December: Widget and presets (about 2 hours)

**End goal:** A public sample page with a working widget and the three preset knowledge bases.

| Phase | Time | Tasks |
|---|---:|---|
| Widget UI | 45 min | Vibe-code dark, minimal, responsive widget with messages, loading, sources, and errors |
| API integration | 30 min | Connect widget to deployed API |
| Sample page | 25 min | Add static sample page, iframe, disclaimer, and deploy Pages |
| Presets | 20 min | Create/ingest restaurant, cake shop, and boutique hotel collections; run one test per preset |

**Definition of done:**
- Public page loads.
- Widget works for home services.
- Sources and errors render correctly.
- Each preset can retrieve from its own collection.

**If behind:** Simplify visual styling and the static page. Keep the working home-services widget. Reduce preset document volume rather than compromising the core demo.

## 16.6 5 December: Usage protection, evaluation, and feature freeze (about 2 hours)

**End goal:** Custom demos are protected by server-side cap/expiry, evaluation is recorded, and feature scope is frozen.

| Phase | Time | Tasks |
|---|---:|---|
| D1 enforcement | 35 min | Add demo metadata, expiry, 50-message cap, and atomic usage increment |
| Evaluation | 45 min | Run 30 questions; score correctness, refusals, and grounding; fix serious failures |
| Regression/security | 25 min | Test invalid IDs, isolation, expired demo, exhausted cap, and frontend secret exposure |
| Freeze | 15 min | Freeze features and record known limitations |

**Definition of done:**
- Custom-demo limit is enforced server-side.
- Expiry is enforced server-side.
- Public sample remains exempt.
- Evaluation results are reproducible and recorded.
- Critical isolation/security checks pass.
- No new features after freeze.

**If behind:** Reduce cosmetic testing and prioritize home-services evaluation. Do not expose custom demos without working server-side limits.

## 16.7 6 December: Final delivery and publishing (about 2 hours)

**End goal:** A tested live project with concise documentation and honest public proof.

| Phase | Time | Tasks |
|---|---:|---|
| External test | 25 min | Test from another device and another network; check API errors and disclosure |
| Documentation | 35 min | Complete README and architecture write-up |
| Demo clip | 25 min | Record a 60–90 second walkthrough |
| Publishing | 25 min | Draft/publish LinkedIn and X posts; update resume only with verified facts; save decision log |

**Definition of done:**
- Public link works.
- Widget works from another device/network.
- README explains setup, architecture, environment, evaluation, and limitations.
- Demo clip shows factual answer, source citation, unknown refusal, and swappable architecture.
- Posts make no unsupported claims.

**If behind:** Publish only after the deployment passes checks. Keep README concise. Delay social posts rather than sharing a broken or misleading demo.

---

# 17. Priority Order and Slip Management

## 17.1 Priority levels

### P0: Must work

1. Live backend.
2. End-to-end RAG pipeline.
3. Correct per-business isolation.
4. Home-services public knowledge base.
5. Source-grounded answers and correct refusals.
6. Custom demo cap and expiry.

### P1: Should complete

1. Public widget/sample page.
2. Three preset collections.
3. 30-question evaluation.
4. README and architecture write-up.

### P2: Reduce or delay first

1. Advanced visual polish.
2. Long-form documentation.
3. Extensive preset documents.
4. Social publishing, if deployment or quality is not ready.

## 17.2 Explicit slip rules

| Situation | Required response |
|---|---|
| Backend not deployed on 1 Dec | Stop optional integrations; deploy minimal health endpoint |
| RAG not working on 2 Dec | Use direct REST calls; avoid adding LangChain wrappers everywhere |
| No live backend by 3 Dec | Drop frontend polish and focus on deployed API |
| Widget not integrated by 4 Dec | Build the simplest working widget; no animations or extra site sections |
| Presets incomplete by 4 Dec | Reduce preset content; protect home-services demo |
| D1 cap/expiry not working by 5 Dec | Stop enhancements; enforce and test limits before exposing custom demos |
| Docs unfinished on 6 Dec | Write a concise README; delay posts if needed |

## 17.3 Hard guardrails

- No new libraries unless the current implementation is blocked.
- No hosting/architecture exploration unless the chosen option is genuinely blocked.
- No redesign after 4 December.
- No feature additions after 5 December.
- Do not extend the deadline as the first response to a slip.
- Cut P2, then reduce P1 content, while protecting P0.
- A working, honest, small release is better than a broad, unfinished system.

---

# 18. Testing Checklist

## 18.1 Backend

- [ ] Health endpoint works locally.
- [ ] Health endpoint works after deployment.
- [ ] Chat endpoint validates request shape.
- [ ] Empty/oversized message is rejected.
- [ ] Unknown business ID is rejected.
- [ ] Valid business ID maps to the expected collection.
- [ ] Client cannot choose a collection directly.
- [ ] Query embedding has 768 dimensions.
- [ ] Query embedding uses CLS pooling.
- [ ] Retrieval uses the correct business collection.
- [ ] Answer includes relevant source titles.
- [ ] Unknown information is refused.
- [ ] Provider failure returns a safe error.
- [ ] Internal errors do not expose secrets or stack traces.

## 18.2 Tenant isolation

- [ ] Home-services query retrieves only home-services content.
- [ ] Restaurant query retrieves only restaurant content.
- [ ] Cake-shop query retrieves only cake-shop content.
- [ ] Hotel query retrieves only hotel content.
- [ ] Cross-business attempt cannot retrieve another business's data.
- [ ] Collection mapping is server-controlled.

## 18.3 Custom-demo controls

- [ ] New custom demo starts with zero messages.
- [ ] First request increments the count exactly once.
- [ ] Concurrent requests cannot exceed the cap.
- [ ] 50th message behavior matches the chosen cap semantics.
- [ ] 51st request is rejected.
- [ ] Expired demo is rejected.
- [ ] Public home-services demo is exempt.
- [ ] Expiry/cap rejection is clear to the widget.
- [ ] Expired collections can be cleaned up without affecting other businesses.

## 18.4 Frontend

- [ ] Sample page is responsive.
- [ ] Widget loads in iframe.
- [ ] Widget sends the correct business ID.
- [ ] Loading state works.
- [ ] Error state works.
- [ ] Sources render.
- [ ] Refusal response renders naturally.
- [ ] No provider credentials appear in frontend bundles or network requests.
- [ ] Widget works on mobile.
- [ ] iframe can be embedded from a separate origin as intended.

## 18.5 Release validation

- [ ] Test on a second device.
- [ ] Test on a different network.
- [ ] Test public URL in a fresh browser session.
- [ ] Confirm no local-only dependencies.
- [ ] Confirm environment secrets are configured in deployment.
- [ ] Confirm the public disclaimer is visible.
- [ ] Confirm the sample business is clearly fictional.
- [ ] Confirm public claims match measured results.

---

# 19. Documentation and Publishing Deliverables

## 19.1 README

The README should cover:
1. Project summary.
2. Problem and intended use.
3. Live demo link.
4. Architecture diagram.
5. Tech stack.
6. How business knowledge bases are separated.
7. Ingestion process and command.
8. Environment setup.
9. Local development instructions.
10. Deployment overview.
11. Evaluation method and measured results.
12. Custom-demo cap and expiry.
13. Limitations and known failure cases.
14. Clear note that the chatbot uses retrieval over documents, not fine-tuning.

Do not put secrets or private prospect content in the README.

## 19.2 Architecture write-up

Explain:
- Document loading and cleaning.
- Chunking.
- Embedding model and CLS pooling.
- Qdrant collection structure.
- Business ID resolution.
- Retrieval.
- Grounded prompt and refusal.
- Source attribution.
- LLM provider configuration.
- Backend API hosted on Render Free; frontend demo page and widget assets hosted on Cloudflare Pages.
- D1 usage/expiry enforcement.
- Free-tier constraints and trade-offs.

The goal is to show that Prasad understands the design and trade-offs, not to make the system sound more complex than it is.

## 19.3 Demo clip

Target length: 60–90 seconds.

Suggested sequence:
1. Show the sample business page.
2. Ask a factual question about a service or price.
3. Show the answer and source title.
4. Ask a multi-detail or policy question.
5. Ask something absent from the knowledge base and show the refusal.
6. Briefly explain that the same engine can point to another business collection.

Do not show fake client names or imply that presets are paying customers.

## 19.4 LinkedIn angle

Use the problem/solution framing:

- Problem: freelancers pitching AI chatbots need prospects to imagine the tool working with their own business information.
- Problem with the usual approach: a generic clip or fixed-data demo does not demonstrate relevance.
- Solution built: a reusable RAG engine with separate business knowledge bases and a live sample.
- Evidence: live demo, architecture, and measured evaluation.
- Be specific and modest. Do not claim client conversion or business impact that has not been measured.

## 19.5 X post

A shorter version of the LinkedIn message with the demo clip and live link.

## 19.6 Resume

Add the project only after it is deployed and evaluated. State:
- What was built.
- The technologies actually used.
- The tenant separation design.
- The evaluation results that can be reproduced.
- The deployment.

Do not include planned features as completed work.

---

# 20. Outreach and Commercial Follow-through

Outreach is paused while the project is being built. Scheduled follow-ups from earlier batches may continue independently.

## 20.1 First email offer

The first email should:
- Link the public demo.
- Explain in plain language what it demonstrates.
- Offer a free custom sample based on the prospect's own business content.
- Ask for their website link, menu, or relevant business details.
- Make clear that no call is required.
- Avoid a fixed delivery promise until the process has passed two real-business tests.

Email style requirements:
- Plain language for non-technical business owners.
- No em dashes.
- Avoid spam-trigger wording.
- Bold only where useful.
- Include the prospect's email address with each draft.
- Hyperlink the portfolio: `https://prasadpaigude.vercel.app/`.
- Hyperlink the phone number using a `tel:` link when a phone number is supplied.
- Never invent a prospect email address or phone number.

## 20.2 Custom demo is the hook; paid integration is the commercial step

The free custom demo is not the same as a production integration.

The commercial step may include:
- Embedding the chatbot on the real business website.
- Production configuration and testing.
- Ongoing content updates/maintenance if agreed.

## 20.3 Pricing is OPEN

Do not decide pricing as part of this technical reference.

**Reminder:** Pricing must be settled before outreach restarts.

## 20.4 Delivery promise is OPEN pending tests

Do not announce 24-hour delivery until the process has been tested on two real businesses. Record:
- Actual elapsed time.
- Actual manual work time.
- Content quality issues.
- Number of corrections.
- Whether the 10–15-question check was sufficient.
- Whether the demo could be delivered reliably.

---

# 21. Known Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Free LLM limits or model removal | Keep provider/model configurable; have a manual fallback |
| Provider rate limits | Enforce custom demo cap; keep prompts and context bounded |
| Vector service suspension or free-tier change | Preserve source documents; use local Qdrant fallback for development |
| Render cold starts | Accept approximately one-minute cold starts on the free tier; keep the health endpoint lightweight; the frontend shows loading and retry states |
| Render free-hour limit | Track the 750 hours per workspace per month allowance; a 31-day month leaves approximately 6 hours of headroom; do not assume the service is always on |
| Render ephemeral filesystem | Do not store custom-demo quota data or business content on local disk; keep D1 for persistent usage and expiry metadata |
| Keep-alive reliability | cron-job.org pings the health endpoint every 10 minutes but is not an uptime guarantee; missed pings and Render restarts or deployments can still cause downtime |
| Public demo goes down | Deploy early; health check; test from another device/network; keep a demo recording |
| Poor scraped content | Manual cleanup and 10–15 quality questions |
| Hallucinated business policies | Grounded prompt, source checks, unanswerable tests, polite refusal |
| Cross-business data leakage | Server-side allowlist and explicit isolation tests |
| Free demo abuse | Server-side 50-message cap and 7-day expiry |
| Over-engineering | Scope contract, daily timebox, P0/P1/P2 priorities, feature freeze |
| Delivery promise missed | No public time promise until two real-business workflow tests |

---

# 22. Decision Log

This is the current record of decisions made during planning. Add new decisions with date, reason, and status. Do not silently overwrite a decision.

| Date | Decision | Reason | Status |
|---|---|---|---|
| 23 Nov 2026 | Build one swappable RAG engine, not separate bots per industry | Reuse one codebase and make prospect demos relevant | FIXED |
| 23 Nov 2026 | Build custom demos only after a prospect replies | Avoid spending time on cold leads that may never respond | FIXED |
| 23 Nov 2026 | Public sample page is mostly static; only widget works | Keep frontend scope small | FIXED |
| 23 Nov 2026 | No upload/admin/dashboard/auth/payments/multilingual/WhatsApp | Protect deadline and core demo | FIXED |
| 25–30 Nov 2026 | Use fictional home-services company for public demo | Broad service-business relevance and rich policy edge cases | FIXED |
| 30 Nov 2026 | Presets are restaurant, cake shop, boutique hotel/resort | Demonstrate swappability across useful business types | FIXED |
| 30 Nov 2026 | FastAPI backend and React/Vite frontend | Fits Python backend skills and chosen frontend workflow | FIXED |
| 30 Nov 2026 | Use Cloudflare Workers AI BGE Base for both document and query embeddings | Avoid local PyTorch/BGE inference in constrained Worker runtime | FIXED |
| 30 Nov 2026 | Use BGE Base 768-d vectors with CLS pooling | Keep document/query embedding space consistent with model expectations | FIXED |
| 30 Nov 2026 | Use Qdrant Cloud Free, one collection per business; Qdrant Docker locally | Simple tenant separation and REST integration | FIXED |
| 30 Nov 2026 | Use Groq primary and OpenRouter fallback, configurable | Free-tier LLM access with a manual fallback | SUPERSEDED on 13 Dec 2026 by Gemini-only decision |
| 30 Nov 2026 | Use Cloudflare Python Workers backend and Cloudflare Pages frontend; Render fallback | Free hosting and early deployment | PROVISIONAL |
| 30 Nov 2026 | Use D1 for custom-demo message count and expiry | Persistent server-side quota enforcement | FIXED |
| 30 Nov 2026 | Custom demos expire after 7 days or 50 messages, whichever comes first | Protect free-tier resources | FIXED |
| 30 Nov 2026 | Evaluate with 30 questions, including 6 unanswerable | Small, reproducible, defensible initial evaluation | FIXED |
| 30 Nov 2026 | Backend deployment target 3 Dec; feature freeze 5 Dec; target publishing 6 Dec | Fit limited daily build time | FIXED |
| 30 Nov 2026 | No public delivery-window promise until two real-business tests | Avoid unsupported service commitment | FIXED |
| 30 Nov 2026 | Skip a separate broad Cloudflare compatibility-test phase; validate dependencies during implementation | Preserve the limited build window | FIXED |
| 30 Nov 2026 | Use Qdrant REST and Groq HTTPS initially | Minimize dependency/runtime compatibility risk | FIXED |
| 1 Dec 2026 | Select Render Free for backend hosting with cron-job.org health pings every 10 minutes | Cloudflare Python Workers setup was blocked by Pyodide environment creation/inspection failures on Windows. Render provides a conventional Python/FastAPI deployment path. The scheduled ping is intended to avoid normal 15-minute inactivity spin-down. | FIXED |
| 13 Dec 2026 | Replace Groq primary + OpenRouter fallback with Gemini as sole active LLM provider | Repeated Groq HTTP 502 failures (intermittent upstream_failure in generation stage, root cause unconfirmed) and unresolved OpenRouter authentication (HTTP 401 "User not found" for both local key sources). Gemini verified via direct API call: gemini-3.5-flash-lite returns HTTP 200 with grounded answer. gemini-2.5-flash-lite unavailable for new users. No automatic failover. Provider/model externalized via GEMINI_API_KEY and GEMINI_MODEL. | FIXED |
| 3 Dec 2026 | Day 2 core RAG engine complete; P4 grounded answer generation service | Ingestion pipeline, business-isolated retrieval, and grounded answer generation implemented. P4 answer service in `ingestion/answer_service.py`; tests in `tests/test_answer_service.py` (27 tests); full suite 110 tests passing. Committed as `3aa4ac4` (`feat(rag): add grounded answer generation service`). Next milestone: Day 3 (Section 16.4) — tenant mapping, home-services knowledge base, chat API, deployed end-to-end tests; not started. | FIXED |

## 22.1 Open decisions

1. Final fictional home-services business name and canonical details.
2. Exact dependency versions after checking current package/runtime compatibility.
3. Exact environment variable names and Cloudflare bindings based on implementation.
4. Final delivery wording after two real-business tests.
5. Paid integration pricing before outreach restarts.
6. Whether any fallback provider/hosting change is required by a demonstrated blocker.
7. How the Render-hosted backend accesses Cloudflare D1 for custom-demo usage counts and expiry (OPEN). A Render backend does not receive a Cloudflare Worker D1 binding automatically. Determine the simplest supported way to access D1, preferably through an officially supported API if practical. Do not silently replace D1 with another database or use Render's ephemeral filesystem for quota persistence. Raise this as a specific implementation blocker when reaching quota enforcement; do not expand it into broad database research.

---

# 23. Later List

These are deliberately not part of the 6 December release.

- WhatsApp or Instagram integration.
- Multilingual support.
- Admin interface or upload UI.
- Business-owner dashboard.
- Authentication and user accounts.
- Payments and subscription billing.
- Analytics dashboard.
- Automated content refresh/scraping.
- Advanced widget SDK.
- iframe auto-resize and `postMessage`.
- Streaming responses.
- Voice interface.
- Reranking and advanced retrieval optimization.
- More industry presets.
- Fine-tuning or model training.
- Complex orchestration frameworks.
- Production SLA and paid hosting.
- Automated provider failover.

Do not pull items from this list into the current release without an explicit scope decision and a stated day cost.

---

# 24. Daily Execution and Progress Reporting

During the build phase, each day's work should be limited to **3–5 concrete tasks**.

At the end of each work session, record:

```text
## Daily Update - YYYY-MM-DD

### Done
- ...

### Next
- ...

### Blockers
- ...

### Scope changes
- None / explain approved change

### Time spent
- ...

### Roadmap status
- On track / at risk / slipped

### Decision log updates
- ...
```

If a milestone slips:
1. State the exact missed definition of done.
2. Identify the root cause.
3. Apply the slip rules in Section 17.
4. Recommend the smallest scope cut.
5. Do not add a new tool or redesign the architecture unless the current path is genuinely blocked.

Keep a durable copy of the daily status and decision log in the repository. Chat history alone is not a project tracker.

---

# 25. Final Release Acceptance Criteria

The project is ready to publish only when the following minimum conditions are met.

## Core engine
- [ ] One codebase serves multiple business knowledge bases.
- [ ] Ingestion is folder-driven and business-agnostic.
- [ ] Documents are embedded consistently using BGE Base, 768 dimensions, CLS pooling.
- [ ] Qdrant stores separate business collections.
- [ ] Backend resolves business IDs server-side.
- [ ] Retrieval is restricted to the correct collection.
- [ ] Answers are grounded in retrieved content.
- [ ] Sources are returned.
- [ ] Unknown questions are politely refused.

## Public demo
- [ ] Home-services backend is deployed.
- [ ] Public sample page is deployed.
- [ ] Widget works in iframe.
- [ ] Sample disclosure is visible.
- [ ] The demo works from another device and network.

## Presets
- [ ] Restaurant collection exists and has been tested.
- [ ] Cake-shop collection exists and has been tested.
- [ ] Boutique hotel/resort collection exists and has been tested.

## Custom demos
- [ ] D1 stores custom-demo metadata.
- [ ] 50-message cap is enforced server-side.
- [ ] 7-day expiry is enforced server-side.
- [ ] Concurrent requests cannot bypass the cap.
- [ ] Public sample is exempt.
- [ ] Expired demos are rejected.

## Evaluation and documentation
- [ ] 30-question evaluation is run.
- [ ] Answer correctness is recorded as a count over 24 answerable questions.
- [ ] Correct refusal rate is recorded as a count over 6 unanswerable questions.
- [ ] Source grounding is checked.
- [ ] Failure cases and limitations are documented.
- [ ] README is complete enough for another developer to understand and run the project.
- [ ] Architecture write-up is complete.
- [ ] Demo clip is recorded.
- [ ] Public posts contain no unsupported claims.

If a non-critical item is incomplete, document it honestly. If a P0 item is incomplete, do not present the project as a fully working public demo.

---

# 26. Source and Research Notes

The initial project brief is the source for the original product problem, fixed scope, owner constraints, outreach reasoning, and positioning principles.

The following technical choices and free-tier figures were researched during planning on or before 30 November 2026. They are recorded here as planning references, not permanent guarantees. Provider limits, free-tier eligibility, model availability, package compatibility, and terms can change. Re-check official documentation when implementing or when a limit becomes material.

## Official documentation areas to verify during implementation

- Cloudflare Workers limits and Python Workers documentation.
- Cloudflare Workers AI model documentation for BGE Base and pooling.
- Cloudflare Pages limits.
- Render Free limits and deployment documentation.
- Cloudflare D1 limits and SQL/transaction behavior.
- Qdrant Cloud pricing/limits and REST API.
- Groq API model and rate-limit documentation.
- OpenRouter free model and rate-limit documentation.
- FastAPI ASGI deployment and current compatibility.
- LangChain Core package compatibility with the selected Python backend runtime on Render.
- React, Vite, Tailwind CSS 4, and Motion for React installation/API documentation.

## Research caveat

Previously checked figures are summarized in Section 7. They should not be copied into public marketing claims. Where exact current account-specific limits are uncertain, verify in the provider dashboard and say that the limit could not be confirmed.

Render is the selected backend host. Free-tier figures (approximately 750 hours per workspace per month, approximately 15-minute inactivity spin-down, approximately one-minute cold starts) and cron-job.org behavior must be verified against current official documentation and account limits before public launch. Distinguish official Render service guarantees from the external cron-job.org keep-alive workaround, which is not an uptime guarantee and is not endorsed by Render.

---

# 27. Project Brief Traceability

The original brainstorming brief established:
- Owner skills and constraints.
- The failure of a fixed-data chatbot demo to establish prospect relevance.
- The swappable RAG engine concept.
- The public demo plus presets plus build-after-reply custom demo funnel.
- The widget-only scope.
- The no-fine-tuning positioning.
- Zero-budget/free-tier constraints.
- The requirement for usage caps and expiry.
- The resume and outreach goals.
- The need for evaluation, documentation, demo clip, and social posts.
- The explicit out-of-scope list.

This master reference incorporates those decisions and the subsequent planning decisions through 30 November 2026. If a detail is not specified here or in the original brief, do not fabricate it. Mark it OPEN and ask Prasad only when it blocks implementation.

---

**End of master project reference.**
