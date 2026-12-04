# CANONICAL_BUSINESS_SPEC.md

> **Document Purpose:** Single Source of Truth (SSOT) for the **HomeEase Services** RAG Chatbot Demo. All downstream knowledge-base articles, FAQs, policy cards, and evaluation test cases must conform strictly to the facts, figures, boundaries, and exclusions defined in this specification.

## 1. Business Name & Fictional Status

* **Brand Name:** **HomeEase Services**

* **Fictional Status Declaration:** HomeEase Services is a **100% fictional demonstration brand** created exclusively for building and testing a Retrieval-Augmented Generation (RAG) customer-support chatbot. It is not an operating company, is not a registered legal entity, is not registered with any government or tax authority, and does not provide real-world services. All addresses, phone numbers, WhatsApp numbers, email addresses, website URLs, prices, and policies in this document are synthetic.

* **Chatbot Scope & Safety Limitation:** The HomeEase Services demonstration chatbot explains published demo policies, pricing, and service boundaries only.
  * It **cannot** access live appointment inventory, check real-time technician availability, book or modify appointments, dispatch technicians, or generate Reference IDs.
  * It must **never** present the fictional HomeEase phone numbers, WhatsApp number, email address, or website URL as real, operational contact channels or encourage real customers to dial or message them. Whenever referenced, they must be clearly identified as **illustrative sample details only**.
  * For **real emergencies**, the chatbot must direct people to **actual public emergency services** (`101` / `112`) or their relevant local utility provider—never to the fictional HomeEase emergency hotline.

* **Trades Covered:** Residential and small-commercial **Plumbing**, **Electrical**, and **HVAC** (Heating, Ventilation, and Air Conditioning) services.

* **Standard Currency, Synthetic Pricing & Timezone:** All monetary figures are **synthetic demo prices** in **Indian Rupees (`INR` / `₹`)**, modeled on an illustrative **18% GST-inclusive** pricing assumption unless explicitly noted otherwise. Because HomeEase Services is a fictional, unregistered demonstration brand, it does not issue real tax or GST invoices (see Section 11 for sample invoice details). All dates and times are in **Indian Standard Time (`IST`, `UTC+05:30`)**.

## 2. City, Address & Precise Service-Area Boundaries

* **City:** Pune, Maharashtra, India

* **Dispatch & Administrative Office (Fictional Sample Address):** Unit 14, Ground Floor, Silver Oak Commercial Arcade, 420 Copperfield Road, Baner, Pune, Maharashtra 411045.

  * *Walk-in Policy:* This fictional location is modeled as an administrative and technician dispatch hub only, with **no walk-in customer counter** or over-the-counter parts store.

### Service-Area Zones

Distance is measured by shortest standard road route from the Baner dispatch office. **Conflict Rule:** If a specific property's road distance conflicts with a general locality name in the table below, **shortest standard road distance is authoritative** and determines both eligibility and travel surcharge.

| Zone | Distance from Baner Hub | Covered Localities | Travel Surcharge |
| ----- | ----- | ----- | ----- |
| **Zone A (Core)** | `0 – 12.0 km` (inclusive) | Baner, Balewadi, Aundh, Pashan, Sus, Bavdhan, Kothrud, Karve Nagar, Erandwane, Shivajinagar, Deccan Gymkhana, Model Colony, Wakad, Hinjewadi (Phases 1 & 2) | `₹0` (None) |
| **Zone B (Extended)** | `> 12.0 – 22.0 km` (greater than `12.0 km` up to `22.0 km` inclusive) | Pimple Saudagar, Pimple Nilakh, Sangvi, Pimpri, Chinchwad, Tathawade, Hinjewadi Phase 3, Koregaon Park, Kalyani Nagar, Viman Nagar, Kharadi, Hadapsar, Wanowrie, Kondhwa, Bibwewadi | `₹250` flat per visit (waived for Annual Home Care Plan members) |
| **Outside Service Area** | `> 22.0 km` | Chakan, Talegaon Dabhade, Lonavala, Lavasa, Saswad, Ranjangaon, Wagholi (east of Kharadi bypass), and any address beyond `22.0 km` | **No service** (standard or emergency) |

## 3. Illustrative Sample Contact Details & Communication Channels

> **Demo Notice:** All HomeEase Services contact details below are **fictional, illustrative sample details only**. They are non-operational and must never be presented as real contact channels or used for real emergencies.

* **Sample Standard Booking & Support Phone:** `+91 20 5550 0140` (Demo hours: Mon–Sat `08:00 – 20:00 IST`; Sun `09:00 – 17:00 IST`)

* **Sample 24/7 Emergency Hotline (Illustrative Policy Only):** `+91 20 5550 0199` (Modeled as 24/7/365 for eligible emergencies in Zones A & B; **real emergencies must be directed to `101` / `112` or the relevant utility provider**)

* **Sample WhatsApp Business (Text & Photo Intake Only):** `+91 98000 55501` (Modeled as text/photo only; no voice/video calls)

* **Sample Support & Claims Email:** `support@homeease-demo.example` (General inquiries, written quotes, warranty claims; modeled response SLA within **4 business hours**)

* **Sample Web Booking Portal:** `https://homeease-demo.example/book` (Modeled 24/7 online slot requests)

* **Social Media Policy:** HomeEase Services does **not** accept bookings, quotes, or support requests via social media DMs.

## 4. Services Offered & Services Explicitly Not Offered

### 4.1 Plumbing

* **Offered:**

  * Tap, mixer, and faucet repair or replacement.

  * Toilet cistern/flush tank internal mechanism repair and western/Indian WC installation.

  * Sink, washbasin, and floor-trap mechanical unblocking.

  * Exposed and concealed pipe leak detection and repair (CPVC, uPVC, PPR, GI).

  * Overhead and underground water tank cleaning (up to `5,000 L` capacity) and float-valve replacement.

  * Electric storage and instant water heater (geyser) mounting, plumbing connection, and thermostat/element replacement.

  * Domestic booster pump installation and pressure-switch repair.

  * Bathroom and kitchen branch-line hydro-jetting.

* **Explicitly NOT Offered:**

  * Borewell drilling or municipal water-main tapping.

  * Septic tank pumping or vacuum sewage-tanker dispatch.

  * Swimming pool plumbing or filtration systems.

  * Solar water heater structural roof mounting.

  * Underground main sewer excavation deeper than `1.5 m`.

  * PNG or LPG gas-line piping (must be performed by the authorized gas utility).

### 4.2 Electrical

* **Offered:**

  * MCB, RCCB, and ELCB tripping diagnostics and replacement.

  * Residential distribution board (DB) replacement, rewiring, and circuit labeling.

  * Ceiling fan, exhaust fan, chandelier, and LED light fixture installation.

  * Modular switch, 6A/16A socket, and fan regulator replacement.

  * Home inverter and UPS wiring/battery connection (up to `5 kVA`).

  * Dedicated appliance circuit installation (for AC, geyser, or induction cooktop).

  * Earthing resistance testing and chemical earthing pit maintenance.

  * Surge Protection Device (SPD) installation at the main DB.

* **Explicitly NOT Offered:**

  * Three-phase utility pole, feeder, or transformer work (MSEDCL jurisdiction).

  * Solar PV panel installation or net-metering setup.

  * Electric Vehicle (EV) charger installation above `7.4 kW`.

  * Elevator/lift electrical systems.

  * Smart-home KNX/DALI automation programming.

  * CCTV, intercom, or structured Ethernet cabling.

  * Board-level PCB repair for home appliances (televisions, washing machines, microwaves, refrigerators).

### 4.3 HVAC (Heating, Ventilation & Air Conditioning)

* **Offered:**

  * Split, window, and cassette AC wet and dry preventive servicing.

  * Split and window AC installation and uninstallation (up to `3.0 Ton`).

  * Refrigerant leak testing and gas recharge/top-up (`R32`, `R410A`, `R22`) for residential units.

  * AC capacitor, fan motor, sensor, and OEM-module replacement.

  * Thermostat calibration and drain-line flushing.

  * Residential kitchen/bathroom exhaust duct cleaning.

* **Explicitly NOT Offered:**

  * Central chillers, VRF/VRV commercial plants (`> 5.0 Ton`).

  * Geothermal, boiler, or hydronic radiant heating systems.

  * Industrial cold-storage or commercial walk-in freezers.

  * Manufacturer-warranty compressor replacements (handled by the appliance OEM).

  * New-construction sheet-metal ductwork fabrication.

## 5. Standard Prices & Exact Inclusions

All listed prices are **synthetic demo prices** for **standard residential jobs** in `INR` (`₹`), modeled as **inclusive of 18% GST** and technician labor. Parts/hardware are excluded unless explicitly stated.

### 5.1 Plumbing Standard Price Menu

| Service | Price (`₹`) | Exactly What Is Included | Explicitly Excluded |
| ----- | ----- | ----- | ----- |
| **Tap / Faucet Replacement** | `₹499` | Removal of 1 existing tap, installation of 1 customer-supplied or billed tap, Teflon tape/sealant, and 5-minute leak test. | Cost of new tap; concealed wall-mixer body replacement; tile cutting. |
| **Toilet Flush Tank Repair** | `₹649` | Diagnosis, descaling, replacement of internal inlet/outlet valve kit in 1 cistern, and 10-minute fill/leak test. | Cost of flush-valve kit; replacement of cracked ceramic cistern. |
| **Drain / Sink Unblocking** | `₹599` | Up to 45 minutes of mechanical snake/auger clearing for 1 clogged trap or branch line up to `6 m`. | High-pressure hydro-jetting; pipe cutting; civil floor breaking. |
| **Electric Geyser Installation** | `₹899` | Wall mounting (up to `25 L`), inlet/outlet flexible hose connection, and existing power-socket/MCB check. | Geyser unit; flexible hoses; heavy masonry anchors (`> 10 cm`); new MCB wiring. |
| **Water Tank Cleaning (≤ 2,000 L)** | `₹1,199` | Draining, manual scrubbing, high-pressure rinsing, food-grade disinfectant misting, and refill check for 1 tank. | Tanks `2,001 – 5,000 L` (`₹1,799`); float-valve parts; motorized sludge pumping. |

### 5.2 Electrical Standard Price Menu

| Service | Price (`₹`) | Exactly What Is Included | Explicitly Excluded |
| ----- | ----- | ----- | ----- |
| **Switch / Socket / Regulator Replacement** | `₹349` | Replacement of up to 2 modular switches, sockets, or regulators on the same switchboard plus load test. | Cost of switches/sockets; internal concealed wire pulling. |
| **Ceiling / Exhaust Fan Installation** | `₹499` | Assembly, mounting on existing ceiling hook or exhaust cutout, wiring hookup, and 5-minute balance/run test for 1 fan. | Fan unit; downrod extension; new ceiling hook/box fabrication. |
| **MCB / RCCB Replacement** | `₹549` | Circuit isolation, replacement of 1 faulty single-pole or double-pole MCB/RCCB in an existing DB, terminal torque check, and trip test. | Cost of new MCB/RCCB; full DB box replacement. |
| **Inverter & Battery Hookup (≤ 2 kVA)** | `₹1,299` | Connecting 1 inverter and up to 2 batteries to an existing inverter-ready DB circuit, polarity check, and backup load test. | Inverter/battery units; laying new inverter phase wires across rooms. |

### 5.3 HVAC Standard Price Menu

| Service | Price (`₹`) | Exactly What Is Included | Explicitly Excluded |
| ----- | ----- | ----- | ----- |
| **Split AC Wet Servicing (Jet-Wash)** | `₹799` | Indoor coil/blower jet-wash with waterproof jacket, outdoor condenser wash, drain-line flush, filter wash, and temperature/ampere check (1 unit, `≤ 2.0 Ton`). | Refrigerant gas; spare capacitors/PCBs; scaffolding above 1st floor. |
| **Window AC Wet Servicing** | `₹699` | Unit slide-out (if accessible), coil jet-wash, drain-tray cleaning, and cooling check (1 unit, `≤ 2.0 Ton`). | Uninstallation from sealed wooden frames; spare parts. |
| **Split AC Installation (≤ 2.0 Ton)** | `₹1,799` | Indoor/outdoor mounting, flare-nut connection using up to `3 m` existing/billed copper kit, 15-minute vacuuming, and cooling/leak test. | Copper pipe kit; outdoor mounting brackets; core-drill wall cutting; electrical MCB. |
| **Split AC Uninstallation (≤ 2.0 Ton)** | `₹899` | Refrigerant pump-down, safe disconnection of indoor/outdoor units, and sealing of copper pipe ends. | Transport of units; re-installation at new site. |
| **Refrigerant Recharge (R32 / R410A)** | `₹2,699` | Nitrogen pressure leak test, 20-minute vacuuming, and full refrigerant charge up to `1.0 kg` for 1 unit (`≤ 2.0 Ton`). | Brazing/repair of major coil leaks (quoted separately after leak test). |

## 6. Diagnostic / Visit Fees & Quote Rules

* **Standard Residential Diagnostic Fee:** `₹399` per trade per visit (Zone A). In Zone B, the `₹250` travel surcharge also applies unless waived by an Annual Home Care Plan. *(For multi-service residential diagnostic fees, see Section 18; for commercial diagnostic fees, see Section 17.)*

* **Residential Diagnostic Fee Waiver Rule:** The `₹399` diagnostic fee is **100% waived (credited against the final invoice)** if the customer approves the repair or installation quote during the same visit or within **7 calendar days** of the inspection. If the customer declines the quote, only the `₹399` diagnostic fee (plus Zone B surcharge if applicable) is payable.

* **Quote Rules:**

  * Written digital quotes (PDF via sample WhatsApp or email channels) are issued before any non-standard repair begins.

  * Quotes remain valid for **14 calendar days** from the date of issue.

  * Any job estimated above `₹3,000` requires explicit customer approval (digital sign-off or confirmation) before work starts.

  * **Parts Sourcing:** Parts supplied by HomeEase Services are billed at MRP or the pre-quoted rate. Customers may supply their own parts; in that case, labor-only rates apply and **no HomeEase Services parts warranty** is provided on those items.

## 7. Emergency Availability, Eligible Services, Hours & Surcharges

* **Demo Policy Availability:** Modeled as `24/7/365` via the **fictional sample** Emergency Hotline (`+91 20 5550 0199`) for **Zone A and Zone B only**. For any **real-world emergency**, users must contact actual public emergency services (`101` / `112`) or their relevant utility provider.

* **Emergency Hours Definition:** Any dispatch requested or arriving outside standard operating hours (Mon–Sat `20:01 – 07:59 IST`, Sun `17:01 – 08:59 IST`, and all Closed Public Holidays).

* **Eligible Emergency Services (Strictly Limited to Acute Safety or Active Property-Damage Risks):**

  * **Plumbing:** Active burst pipe, uncontrollable main shutoff/valve leak, or active sewage backflow inside a living area.

  * **Electrical:** Burning odor or visible sparking from a distribution board/main switch, total internal home power loss when neighboring units have power, or water-logged live electrical panel.

  * **HVAC:** Suspected indoor refrigerant leak (audible hissing sound, chemical odor, or abnormal frosting on indoor lines/unit), or an indoor AC unit pouring water directly onto live electrical outlets.

* **Not Eligible for Emergency Dispatch:** Routine AC servicing, tap/fan installations, slow drips containable by closing an angle valve, AC gas top-ups, or cosmetic repairs.

* **Emergency Surcharge & Arrival Target:**

  * **Surcharge:** Flat `₹750` emergency call-out surcharge (`₹600` for Annual Home Care Plan members), charged **in addition to** standard diagnostic/service rates and any applicable Zone B travel surcharge.

  * **Target Arrival Window:** Within `90 minutes` in Zone A and `120 minutes` in Zone B (subject to traffic and severe weather; this is an operational target, not a guaranteed SLA).

## 8. Standard Operating Hours & Holiday Arrangements

* **Standard Operating Hours (`IST`):**

  * **Monday – Saturday:** `08:00 – 20:00 IST` (Last standard arrival window: `18:00 – 20:00 IST`).

  * **Sunday:** `09:00 – 17:00 IST` (Last standard arrival window: `15:00 – 17:00 IST`).

* **Public Holiday Schedule:**

  * **Closed for Standard Service (Emergency Policy Only):** Republic Day (26 Jan), Holi / Dhulivandan, Independence Day (15 Aug), Ganesh Chaturthi (Day 1), Diwali (Laxmi Pujan), and Christmas Day (25 Dec).

  * **Reduced Standard Hours (`09:00 – 14:00 IST`):** New Year's Day (1 Jan), Maharashtra Day (1 May), and Gandhi Jayanti (2 Oct).

## 9. Booking, Scheduling & Appointment Confirmation Process

* **Sample Booking Channels (Illustrative Only):** Phone (`+91 20 5550 0140`), WhatsApp (`+91 98000 55501`), or Web Portal (`https://homeease-demo.example/book`).
  * *Chatbot Booking Limitation:* The HomeEase Services demonstration chatbot cannot check live slot inventory, reserve appointments, or issue Reference IDs, and must present the channels above strictly as **illustrative sample details** rather than live operational lines.

* **Arrival Windows:** Standard bookings use **2-hour arrival windows**:

  * Mon–Sat: `08:00–10:00`, `10:00–12:00`, `12:00–14:00`, `14:00–16:00`, `16:00–18:00`, `18:00–20:00 IST`.

  * Sunday: `09:00–11:00`, `11:00–13:00`, `13:00–15:00`, `15:00–17:00 IST`.

* **Lead Time:**

  * Same-day standard slots are subject to technician availability for requests received before `14:00 IST`.

  * Next-day standard slots are prioritized for Zone A requests submitted before `18:00 IST`, **subject to actual dispatch confirmation**; no slot is guaranteed until confirmed by dispatch.

* **Confirmation Process:**

  * A requested slot is **not confirmed** until the customer receives a unique Reference ID (`HE-YYYYMMDD-XXXX`) via SMS/WhatsApp from the dispatch system.

  * The assigned technician's name, photo ID badge number, and live tracking link are sent **30 minutes prior** to arrival.

## 10. Cancellation & Rescheduling Rules

* **Free Cancellation / Rescheduling:** Allowed up to **3 hours before** the start of the booked arrival window at zero charge.

* **Late Cancellation / Rescheduling (`< 3 hours` before window start, or after technician dispatch):** Flat `₹250` late-cancellation fee. Annual Home Care Plan members receive **1 free standard late-cancellation waiver per plan year** (applies to **standard late cancellations only**).

* **No-Show Policy:** If no adult (`18+`) is present at the property and the customer is unreachable within `20 minutes` of technician arrival, the visit is marked a No-Show and billed `₹399` (plus `₹250` Zone B surcharge if applicable). The Annual Home Care Plan standard late-cancellation waiver does **not** cover No-Show fees.

* **Emergency Cancellation:** Once an emergency technician is dispatched, cancelling the visit incurs the `₹750` emergency call-out surcharge (`₹600` for Annual Home Care Plan members). Emergency cancellation charges are **separate** and are **not eligible** for the Annual Home Care Plan's 1 free standard late-cancellation waiver.

## 11. Payment Methods & Payment Timing

* **Accepted Payment Methods:**

  * UPI (GPay, PhonePe, Paytm, BHIM).

  * Credit and Debit Cards (Visa, Mastercard, RuPay via portable POS terminal).

  * NetBanking / NEFT (for pre-approved commercial accounts or invoices above `₹10,000`).

  * Cash (accepted up to `₹10,000` per invoice).

  * **Not Accepted:** Personal or corporate cheques/checks.

* **Payment Timing:**

  * **Standard Residential Jobs:** Due **upon job completion** and customer sign-off on the digital job sheet.

  * **Special-Order Parts (`> ₹5,000` parts value):** `50%` advance on parts cost upon quote approval; remaining balance upon job completion.

  * **Commercial / Housing Society Accounts:** Net 15 days available only with prior written credit approval; otherwise due upon completion.

* **Sample Invoicing (Fictional Demo):** A **fictional sample digital invoice** (for demonstration purposes only; not a valid statutory tax or GST invoice) is modeled as being sent via email and WhatsApp after payment confirmation.

## 12. Warranty / Guarantee Terms, Exclusions & Claim Process

* **Workmanship Warranty:** **90 calendar days** from the date of job completion on all labor performed by HomeEase Services technicians.

* **Parts Warranty:**

  * HomeEase Services-supplied generic fittings/consumables: **90 calendar days**.

  * Branded components (MCBs, motors, geyser elements, compressors): **Manufacturer's OEM warranty** (passed through with the original sample invoice).

* **Explicit Warranty Exclusions:**

  * **Customer-supplied parts:** `0 days` parts warranty from HomeEase Services (the 90-day workmanship warranty still covers installation labor).

  * **Drain / Sink Unblocking:** Covered by a **30-calendar-day** warranty on the specific cleared trap/branch only; void if grease, hair, wipes, or foreign objects are reintroduced.

  * **Refrigerant Top-Up without Leak Repair:** Void if the customer declines recommended brazing/coil repair after a leak is detected.

  * **External & Pre-Existing Factors:** Damage from power surges, municipal water contamination/scaling, unauthorized third-party tampering, or pre-existing concealed pipe corrosion documented during inspection.

* **Warranty Claim Process (Illustrative Demo Workflow):**

  1. Submit a claim through the sample support channels (`support@homeease-demo.example`, `+91 20 5550 0140`, or WhatsApp `+91 98000 55501` — illustrative only) with the original Reference ID/Sample Invoice Number and a photo or short video of the issue.

  2. A warranty inspection is scheduled within `24 – 48 hours` at **zero diagnostic fee**.

  3. If the issue falls within warranty terms, remediation is performed at zero cost. If excluded, standard diagnostic and repair rates apply after customer quote approval.

## 13. Maintenance Plans

* **Plan Name:** **HomeEase Annual Home Care Plan**

* **Price:** `₹3,999 / year` (synthetic demo price, modeled as inclusive of 18% GST) per residential unit (up to `3 BHK` or `2,000 sq ft`).

* **Included Benefits:**

  * **AC Preventive Servicing:** Covers up to **2 Split or Window AC units** at the enrolled residence, with **2 wet services per covered unit per year** (1 pre-summer and 1 post-monsoon service per unit; maximum **4 included AC service visits per plan year**).

  * **Additional AC Units (3rd unit and above):** Not included in the base plan; each additional unit is serviced at **`₹599` per service visit** (the 10% general labor discount does not stack on this rate).

  * **1 Annual Plumbing & Electrical Safety Audit** (inspection of all angle valves, flush tanks, DB terminal tightness, RCCB trip test, and earthing check).

  * **Zero Diagnostic Fees:** `₹399` diagnostic fee waived on all breakdown visits during the 12-month plan term.

  * **Zero Zone B Travel Surcharge:** `₹250` Zone B fee waived on all visits.

  * **10% Labor Discount** on standard repair rates outside plan inclusions.

  * **Discounted Emergency Surcharge:** `₹600` instead of `₹750`.

  * **1 Free Standard Late-Cancellation Waiver:** `₹250` standard late-cancellation fee waived once per plan year (**applies to standard late cancellations only**; does not waive emergency cancellation surcharges or No-Show fees).

* **Plan Exclusions:** Spare parts, refrigerant gas, overhead water tank cleaning, commercial properties, and non-emergency after-hours calls.

## 14. Safety Boundaries & Escalation Instructions

* **No Dangerous DIY Instructions:** Support agents and the chatbot must **never** instruct customers to open live electrical panels, bypass MCBs/RCCBs, handle pressurized refrigerant, climb onto unguarded exterior ledges/roofs, or repair gas/pressurized lines.

* **Immediate Life-Safety Escalation (Evacuate & Call Real Public Emergency Services First):**

  * **Gas Leak / Odor (LPG or PNG):** Instruct the customer to open windows, avoid operating any electrical switches or appliances, evacuate immediately, and call their gas utility emergency helpline or Fire Brigade (`101` / `112`). HomeEase Services does not service gas lines.

  * **Active Electrical Fire, Heavy Smoke, or Utility Meter Sparking:** Instruct the customer to evacuate, keep water/metal away from the panel, and call Fire Brigade (`101` / `112`) and MSEDCL (`1912` / `1800-233-3435`).

  * **Suspected Indoor Refrigerant Leak (Audible Hissing Sound, Chemical Odor, or Abnormal Frosting):** Instruct the customer **not** to operate any electrical switches or equipment in the affected area (do not touch the AC unit, remote, wall switch, or refrigerant lines/valves). Advise leaving the affected area immediately, keeping other people and pets away, and avoiding open flames or ignition sources. If anyone experiences breathing difficulty, dizziness, nausea, or other serious symptoms, direct them to **actual public emergency services (`101` / `112`)** immediately. *(Do not direct real emergencies to the fictional HomeEase hotline.)*

  * **Structural Collapse or Severe Flooding Near Live Mains:** Evacuate and call `112` before scheduling any repair.

* **Technician Stop-Work Authority:** Technicians are required to pause or refuse work if safe access is absent (e.g., unguarded exterior AC ledges above ground floor without safety-harness anchors, standing water over live wiring, or unrestrained aggressive pets).

## 15. Situations Requiring Inspection Before Confirming Price or Answer

A final price, repair scope, or completion timeline **cannot** be confirmed remotely and requires an on-site diagnostic inspection in the following cases:

1. **Concealed Pipe Leaks:** Leaks behind bathroom/kitchen tiles or inside walls (requires moisture/pressure testing to determine whether tile breaking or civil work is needed).

2. **Intermittent Electrical Tripping:** Unexplained MCB/RCCB trips (requires megger insulation and clamp-meter load testing).

3. **AC "Not Cooling" Without Recent Service History:** May be caused by blocked coils, a failed capacitor, a faulty PCB, or a refrigerant leak.

4. **Full-Home Rewiring or DB Upgrades in Buildings > 15 Years Old:** Existing conduit integrity and earthing condition must be verified on-site.

5. **Commercial or Housing-Society Maintenance Contracts:** Requires an asset count and site walkthrough.

## 16. Technician Arrival Delays & Customer Preparation

* **Arrival Delay Policy:**

  * If a technician is delayed by **more than 15 minutes** past the booked 2-hour arrival window, dispatch notifies the customer via SMS/WhatsApp/call with a revised ETA.

  * If delayed by **more than 45 minutes** (excluding Force Majeure such as severe monsoon waterlogging or civic road closures), the customer may reschedule free of charge or receive a **`₹150` courtesy credit** on that visit's invoice.

* **Customer Preparation Checklist:**

  * Ensure an adult (`18+`) is present for the entire visit to approve quotes and sign the digital job sheet.

  * Clear physical access to the work area (under sinks, around the DB/inverter, below the indoor AC unit).

  * Arrange housing-society gate entry, service-lift permission, and building main water-valve access (for plumbing/tank jobs) before the window starts.

  * Secure pets in a separate room during the visit.

## 17. Commercial vs. Residential Service Rules

* **Residential Rules:** Standard listed rates, 2-hour arrival windows, eligible for Annual Home Care Plan, payment due upon completion.

* **Commercial Rules (Offices, Clinics, Retail Shops, Restaurants up to `3,000 sq ft`):**

  * **Commercial Labor Surcharge:** `+25%` on all standard residential labor rates (projects above `₹15,000` receive a custom written quote).

  * **Commercial Diagnostic Fee & Waiver Rule:** `₹599` per trade per visit (plus Zone B travel surcharge, if applicable). Consistent with the residential policy, the `₹599` commercial diagnostic fee is **100% waived (credited against the final invoice)** if the customer approves the repair or installation quote during the same visit or within **7 calendar days** of the inspection; if the quote is declined, the `₹599` diagnostic fee remains payable.

  * **Maintenance Plans:** Annual Home Care Plan (`₹3,999/yr`) does **not** apply to commercial premises; commercial AMCs require an on-site audit.

  * **Commercial Exclusions:** Premises larger than `3,000 sq ft`, 3-phase industrial machinery, VRF/VRV HVAC plants (`> 5.0 Ton`), and commercial kitchen exhaust-hood fabrication are **not** serviced.

## 18. Multi-Service Booking Rules

* Customers may combine up to **2 trades** (e.g., Plumbing + Electrical) or multiple tasks in a single visit.

* **Combined Diagnostic Fee & Waiver Rule (Residential):** Full **`₹399`** for the first trade + **50% discounted (`₹200`)** for the second trade (**`₹599`** total combined diagnostic fee). Consistent with Section 6, the combined `₹599` diagnostic fee is **100% waived (credited against the final invoice)** if the customer approves the repair quote during the same visit or within **7 calendar days** of the inspection; if the quote is declined, the `₹599` combined diagnostic fee (plus the single `₹250` Zone B travel surcharge, if applicable) remains payable.

* **Zone B Travel Surcharge:** Charged **once** per visit (`₹250`), not per trade.

* **Scheduling & Execution Block Rule:** Multi-trade bookings use one of the standard **2-hour arrival windows** (Section 9) followed by a minimum **3-hour on-site execution block** (so the customer/adult `18+` must be available for up to 5 hours from the start of the arrival window). Because of this 3-hour execution requirement, multi-trade bookings **cannot** be scheduled in the final standard arrival window of the day (`18:00–20:00 IST` Mon–Sat; `15:00–17:00 IST` Sun).

## Compact Master Fact Table

| Category | Canonical Fact |
| ----- | ----- |
| **Brand & Status** | HomeEase Services (100% fictional, unregistered demonstration brand; chatbot is policy/info-only; all contact details are illustrative sample details only) |
| **Location & Hub** | Baner, Pune, Maharashtra 411045 (Fictional dispatch hub only; no walk-ins) |
| **Currency & Timezone** | `INR` (`₹`, synthetic demo pricing modeled as 18% GST-inclusive) / `IST` (`UTC+05:30`) |
| **Service Zones** | Zone A (`0–12.0 km` incl., `₹0` travel); Zone B (`>12.0–22.0 km` incl., `₹250` travel); `> 22.0 km` (No service). Road distance overrides locality name on conflict. |
| **Standard Hours** | Mon–Sat `08:00–20:00 IST`; Sun `09:00–17:00 IST` |
| **Holidays** | Closed (Emergency policy only): 26 Jan, Holi, 15 Aug, Ganesh Chaturthi Day 1, Diwali (Laxmi Pujan), 25 Dec. Reduced (`09:00–14:00`): 1 Jan, 1 May, 2 Oct |
| **Diagnostic Fee** | Residential `₹399` (`+₹200` 2nd trade = `₹599` combined); Commercial `₹599`; all waived if quote approved same visit or within 7 calendar days |
| **Standard Sample Prices** | Tap replace `₹499`; Drain unblock `₹599`; Switch/socket `₹349`; Fan install `₹499`; Split AC wet service `₹799`; Split AC install `₹1,799`; Gas recharge `₹2,699` |
| **Emergency Rules** | Demo policy: 24/7 via sample hotline `+91 20 5550 0199`; acute safety/damage only; `₹750` surcharge (`₹600` Plan); target `90 min` Zone A / `120 min` Zone B. Real emergencies: direct to `101`/`112` or utility. |
| **Cancellation** | Free `≥ 3 hrs` before window; `₹250` if `< 3 hrs`; `₹399` No-Show (`+₹250` Zone B); Emergency cancel after dispatch = `₹750` (`₹600` Plan, no waiver) |
| **Warranties** | `90 days` workmanship; `90 days` generic parts / OEM for branded parts; `30 days` drain unblocking; `0 days` customer-supplied parts |
| **Maintenance Plan** | HomeEase Annual Home Care Plan: `₹3,999/yr` (2 AC units × 2 services/unit = 4 visits/yr; extra unit `₹599`/visit; 1 audit; `₹0` diagnostic; `₹0` Zone B fee; 10% labor off; `₹600` emergency; 1 standard late-cancel waiver) |

## 15 Realistic Customer Questions Answerable by This Specification

 1. *"I live in Viman Nagar—do you service my area, and is there an extra travel charge?"*

 2. *"How much does a standard wet service for a 1.5-ton split AC cost, and does it include gas top-up?"*

 3. *"If I pay the ₹399 inspection fee and decide to go ahead with the repair next week, do I get the fee refunded or credited?"*

 4. *"Can you book a plumber and an electrician together for me for the 6:00 PM slot on Saturday?"* *(Answerable as: 2-trade bookings require a 3-hour execution block and cannot use the `18:00–20:00` slot, and the chatbot cannot book appointments—presents illustrative sample booking channels.)*

 5. *"My bathroom pipe burst at 11:30 PM on a Sunday—can you dispatch someone now, and what will the extra charge be?"* *(Answerable as: eligible emergency under demo policy with `₹750` surcharge / `₹600` for Plan members; chatbot cannot dispatch, notes that `+91 20 5550 0199` is a fictional sample hotline, and directs real emergencies to public emergency services `101`/`112` or building shutoff contacts.)*

 6. *"Are you open for regular fan installation on Independence Day (15 August)?"*

 7. *"I already bought a new Jaquar tap. Will you install it, and does your warranty cover the tap itself?"*

 8. *"What happens if I need to cancel my 10:00 AM appointment at 8:30 AM, and can you cancel it for me here?"* *(Answerable as: `₹250` standard late-cancellation fee applies—waived once/year for Plan members—and chatbot cannot cancel; references illustrative sample channels.)*

 9. *"Can I pay by cheque or cash for a ₹12,000 inverter and wiring job?"*

10. *"What is included in your ₹3,999 Annual Home Care Plan, and how much will it cost to service my 3rd AC unit?"*

11. *"My ceiling fan stopped working and I smell burning from the main MCB box—what should I do right now?"* *(Answerable as: evacuate, keep water/metal away, and call real public emergency services `101`/`112` and MSEDCL `1912`/`1800-233-3435`.)*

12. *"Do you repair LG washing machine circuit boards or install PNG gas piping?"*

13. *"What is the exact total price to fix a damp patch on my bedroom wall behind the bathroom tiles?"* *(Answerable as: requires on-site inspection first; cannot be confirmed remotely.)*

14. *"If your technician is over an hour late without heavy rain, do I get any compensation or free reschedule?"*

15. *"I run a 1,500 sq ft dental clinic in Aundh—can I buy the ₹3,999 Annual Care Plan for my clinic?"*

## 5 Questions This Specification Cannot Answer (Explicit Unknowns / Out of Scope)

1. *"What is the exact price of a 16A Legrand modular socket or a specific brand of MCB?"* (Parts are billed at MRP/pre-quoted rate; individual SKU hardware prices are not listed.)

2. *"How many technicians does HomeEase Services currently employ, or what is my assigned technician's personal mobile number?"* (Staffing counts and personal contact details are not part of the specification.)

3. *"Can you check live availability and confirm whether a technician is free tomorrow at 10:00 AM in Kothrud?"* (The chatbot has no access to live appointment inventory and cannot confirm slots or issue Reference IDs.)

4. *"What is the exact date of Holi / Dhulivandan or Diwali (Laxmi Pujan) in 2027?"* (The holiday names are specified, but variable lunar-calendar dates for future years are not tabulated.)

5. *"How much will a custom commercial AMC cost for my 2,500 sq ft office in Kharadi?"* (Commercial AMCs require an on-site audit and custom quote; no fixed commercial AMC pricing exists.)

## Consistency Checklist

* [x] **Fictional Brand, Legal Status & Sample Contacts:** Branded consistently as `HomeEase Services` with zero old-name or `Pvt. Ltd.` references; all contact details labeled as illustrative sample details only; real emergencies directed to `101`/`112` or utility providers.

* [x] **Chatbot Limitation Documented:** Clearly states the chatbot is policy/information-only and cannot check live inventory, book/cancel slots, dispatch technicians, or issue Reference IDs.

* [x] **Single Currency, Synthetic GST & Sample Invoicing:** All prices are synthetic demo prices in `INR` (`₹`) modeled as 18% GST-inclusive, with sample non-statutory digital invoices replacing real GST tax invoice claims.

* [x] **Single Timezone:** All hours, arrival windows, and SLAs use `IST` (`UTC+05:30`).

* [x] **Gap-Free, Non-Overlapping Service Zones:** Zone A (`0–12.0 km` incl.), Zone B (`> 12.0–22.0 km` incl.), and Outside (`> 22.0 km`) have zero gaps or overlaps, with shortest road distance defined as authoritative over locality names.

* [x] **Aligned Multi-Service, Diagnostic & Plan Rules:** Residential (`₹399`), combined multi-trade (`₹399 + ₹200 = ₹599`), and commercial (`₹599`) diagnostic fees all share the same-visit or `7`-calendar-day waiver rule; multi-trade `3`-hour execution block aligns with standard `2`-hour arrival windows; Annual Home Care Plan's `1` free late-cancellation waiver applies strictly to standard late cancellations.

* [x] **Aligned Refrigerant Leak Safety:** Section 7 warning signs match Section 14 (`audible hissing sound, chemical odor, or abnormal frosting`); Section 14 prohibits operating electrical switches/equipment and directs symptomatic individuals to `101`/`112`.