# DOCUMENT_STANDARD.md

## 1. Purpose

This standard defines a **reusable, industry-agnostic Markdown knowledge-base format** for Retrieval-Augmented Generation (RAG) chatbots. While **HomeEase Services** (`home-services`) is the first reference implementation, the same structure, metadata schema, naming rules, and normalization workflow apply directly to future client presets—including **Restaurant**, **Cake Shop**, **Boutique Hotel / Resort**, and other service businesses.

---

## 2. Standard YAML Frontmatter Schema

Every knowledge-base document must be an individual `.md` file starting with valid YAML frontmatter containing **exactly these 8 fields**:

```yaml
---
document_id: <PREFIX>-<CAT>-<NNN>
business_id: <kebab-case-business-slug>
title: <Descriptive Human-Readable Title>
document_type: <controlled-document-type>
category: <domain-category-slug>
status: active | draft | deprecated
last_updated: YYYY-MM-DD
source_documents:
  - <original_source_filename_1>
---
```

### Field Definitions

| Field | Rules & Examples |
| :--- | :--- |
| `document_id` | Stable, unique uppercase ID: `<BUSINESS_PREFIX>-<SUBTYPE>-<3-DIGIT_NUM>` (e.g., `HE-SVC-001`, `RST-MNU-004`, `HTL-POL-012`). Never reuse a retired ID. |
| `business_id` | Lowercase kebab-case vertical/client identifier (e.g., `home-services`, `restaurant`, `cake-shop`, `boutique-hotel`). |
| `title` | Clear, descriptive title that uniquely identifies the document's scope for RAG citation and human review. |
| `document_type` | Controlled vocabulary: `company_profile`, `facility_policy`, `service_area_guide`, `communication_policy`, `service_catalogue`, `service_exclusion`, `maintenance_plan`, `pricing_schedule`, `pricing_policy`, `payment_policy`, `operating_policy`, `booking_policy`, `cancellation_policy`, `warranty_policy`, `claims_procedure`, `emergency_policy`, `operational_guideline`, `operational_policy`, `customer_guide`, `sop`, `support_guide`, `faq`, `safety_protocol`, `safety_policy`. *(Presets such as Restaurant or Hotel may also use `menu_catalogue`, `room_catalogue`, `allergen_guide`, or `amenity_guide`.)* |
| `category` | Domain folder or topic slug (e.g., `company`, `plumbing`, `electrical`, `hvac`, `pricing`, `policies`, `operations`, `support`, `safety`, or `menu`, `custom_orders`, `rooms`, `dining`). |
| `status` | `active` for production RAG ingestion; `draft` or `deprecated` for excluded/archived files. |
| `last_updated` | ISO-8601 date (`YYYY-MM-DD`) of the last verified revision. |
| `source_documents` | YAML list of exact filenames of the canonical spec or client source files from which the document was derived. |

---

## 3. Folder Organization & File Naming Conventions

Organize documents by functional domain using lowercase `snake_case` filenames that describe the content (never arbitrary numbers alone):

```text
<business_id>/
  company/      # Brand overview, locations, service areas, contact policy
  services/     # Service catalogues, menus, room/package tiers, exclusions
  pricing/      # Price schedules, fees, deposits, quotes, payment rules
  policies/     # Hours, holidays, booking, cancellation, warranty, claims
  operations/   # SOPs, arrival/check-in, preparation, inspection rules
  support/      # Chatbot boundaries, FAQs, troubleshooting/inquiry guides
  safety/       # Emergency escalation, allergens/hazards, stop-work rules
```

* **Non-Ingestion Reference Files:** Governance files such as `DOCUMENT_STANDARD.md` and `DOCUMENT_MANIFEST.md` sit **outside** the `<business_id>/` ingestion folder so vector-database pipelines do not ingest meta-documentation as customer-facing answers.

---

## 4. Normalizing Client Source Materials (PDF, DOCX, XLSX, CSV, Web)

When onboarding a new client (e.g., a Restaurant, Cake Shop, or Boutique Hotel/Resort) from raw source files:

1. **Extract & Inventory:** Extract text, tables, and footnotes from PDFs, Word documents (`.docx`), spreadsheets (`.xlsx`/`.csv`), and web pages. Record every source filename in `source_documents`.
2. **Establish a Canonical Spec First:** Consolidate all extracted facts into a single `CANONICAL_BUSINESS_SPEC.md` and resolve contradictions with the client before generating chunk-ready documents.
3. **Split by Retrieval Unit, Not Arbitrary Word Count:** Create one Markdown file per coherent business topic (e.g., *Allergen & Dietary Policy*, *Custom Cake Lead Times & Deposits*, *Check-In / Check-Out & Late Fees*). Avoid splitting a single small policy into multiple files or duplicating the same price table across five files.
4. **Normalize Tables & Units:** Convert merged Excel cells or multi-column PDF layouts into clean Markdown pipe tables (`| col |`), preserving exact currency symbols, tax assumptions, timezones, and units.
5. **Make Chunks Self-Contained:** Repeat the entity name and key conditions in headings or lead sentences so an isolated vector chunk never relies on ambiguous pronouns ("it", "they", "the above fee").

---

## 5. Handling Missing, Conflicting, Outdated, or Ambiguous Information

* **Missing Information:** Never invent prices, hours, policies, or capabilities to fill gaps. Explicitly document what is unknown or requires an inspection/custom quote (e.g., *"Custom wedding cake pricing requires a consultation; no flat rate is published"*).
* **Conflicting Information:** Flag contradictions during canonical review rather than silently picking one version. Only publish the client-approved rule.
* **Outdated Information:** Mark superseded documents as `status: deprecated` or remove them from the `active` ingestion folder; never leave two active files with conflicting figures.
* **Fictional / Demo Safeguards:** If a knowledge base is a demonstration or uses synthetic contact details, label every sample phone, email, and URL as **illustrative sample details only** and route real emergencies to public emergency services.
