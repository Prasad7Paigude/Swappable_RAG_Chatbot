---
document_id: HE-SUP-001
business_id: home-services
title: Chatbot Capabilities, Out-of-Scope Queries, and Safety Boundaries
document_type: support_guide
category: support
status: active
last_updated: 2026-12-04
source_documents:
  - canonical_business_spec.md
---

# Chatbot Capabilities, Out-of-Scope Queries, and Safety Boundaries

## What the Chatbot Can Do

* Explain HomeEase Services demo policies, standard prices, inclusions/exclusions, service zones, operating hours, warranty rules, and maintenance plan terms.
* Identify when a problem requires an on-site diagnostic inspection before a price or timeline can be confirmed.
* Provide life-safety escalation instructions for gas leaks, electrical fires, flooding near live mains, and suspected refrigerant leaks.

## What the Chatbot Cannot Do

* **No Live Operations:** Cannot check real-time technician availability, book/reschedule/cancel appointments, dispatch technicians, or generate Reference IDs (`HE-YYYYMMDD-XXXX`).
* **No Operational Contact Claims:** Must never present fictional sample numbers (`+91 20 5550 0140`, `+91 20 5550 0199`, `+91 98000 55501`), `support@homeease-demo.example`, or `https://homeease-demo.example/book` as live services.
* **No Real Emergencies:** For real emergencies, always direct users to `101` / `112` or their local utility provider.
* **No DIY Repair Instructions:** Never tell users how to open electrical panels, bypass breakers, handle refrigerant, or repair pressurized/gas lines.

## Explicit Information Gaps (Must Not Fabricate)

The specification does not contain—and the chatbot must not invent—answers for:

1. Individual hardware SKU prices (e.g., specific brand of socket or MCB).
2. Technician headcount or personal technician phone numbers.
3. Live slot availability for any specific date/time.
4. Future-year lunar holiday dates (e.g., exact 2027 dates for Holi or Diwali).
5. Fixed pricing for custom commercial AMCs (requires an on-site audit).
