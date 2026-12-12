# 05 — Synchronized Multi-Step Roadmap & Implementation Status Ledger

> **Doc Status:** `Implemented (Phase 0)` | **Last Synced With Code:** `2026-12-12`  
> **Status Legend:** `Not Started` · `In Progress` · `Implemented` · `Verified`

---

## 1. Baseline Inventory: What Already Exists in This Repo (Legacy Single-Tenant Prototype)

Before starting MVP-1, here is the exact state of existing code in `/Users/eitangal/code/Proto-cool`:

| Component | Current File(s) | Current State | Reuse / Refactor Plan |
| :--- | :--- | :--- | :--- |
| **Backend Core** | `backend/app/main.py`, `db.py`, `config.py`, `models.py` | Single-tenant FastAPI + local SQLite (`storage/app.db`) + local disk (`storage/originals`, `markdown`, `outputs`) | Refactor `db.py` into **System Control Plane DB** (PostgreSQL / SQLite parity); remove all local disk persistence for tenant docs in favor of `GoogleDriveAdapter`. |
| **Extraction & RAG** | `backend/app/services/extractor.py`, `classifier.py`, `rag.py`, `generator.py`, `llm.py` | PDF/DOCX/MD extraction, ChromaDB local vector store, `google-genai` (`gemini-2.5-flash` default) | Upgrade `llm.py` to `gemini-4-hydrogen` + `gemini-embedding-2` with per-tenant BYOK key injection; replace local ChromaDB with ephemeral RAM index backed by Tenant Drive `_system_index/index_bundle.db`. |
| **Frontend Shell** | `frontend/src/components/AppShell.tsx`, `lib/api.ts`, `lib/i18n.tsx` | Next.js 16 + Tailwind v4 + React 19 + Hebrew/English `i18n` | Extend into 3 role-gated route groups (`/sys`, `/admin`, `/app`), adopting the `kfar_maas_committee_os.html` visual language & IS 5568 AA semantics. |
| **Visual Prototype** | `תוצרים/kfar_maas_committee_os.html` | Static interactive HTML prototype with real Kfar Maas 2026 data | Use as visual & UX blueprint for `/app` (MVP-2) and seed pilot data for Kfar Maas tenant. |
| **Persona HTML Prototypes** | `תוצרים/prototypes/{index,login_portal,system_admin_console,tenant_admin_console,tenant_user_app}.html` | Self-contained interactive HTML prototypes covering `/login`, `/sys`, `/admin`, and `/app` (Desktop & Mobile) with RTL/LTR, Light/Dark, Dual-Hat, and IS 5568 AA | Use as visual & interaction reference across MVP-1 through MVP-4 Next.js implementation. |

---

## 2. Synchronized Delivery Roadmap (MVP-1 → MVP-4)

Every milestone delivers synchronized, end-to-end value across **System Admin**, **Tenant Admin**, and **Tenant User** so the system is testable as a cohesive SaaS from Day 1.

```mermaid
flowchart LR
    P0["Phase 0: Living Blueprint (Done)"] --> M1["MVP-1: Connect & Ask"]
    M1 --> M2["MVP-2: Committee OS & Skills"]
    M2 --> M3["MVP-3: Gmail Rules & Mobile Loop"]
    M3 --> M4["MVP-4: Institutional BI & Scale"]
```

---

### MVP-1: Connect & Ask (Minimal Viable Multi-Tenant Core)
**Goal:** Prove Zero-Custody end-to-end: System Admin creates a tenant → Tenant Admin connects Google Drive + Gmail + Gemini BYOK + adds users → Tenant User logs in via Email OTP from Tenant's mailbox, uploads a document straight to Tenant Drive, and asks questions via RAG with citations.

| Track | Feature / Deliverable | Target Files | Status |
| :--- | :--- | :--- | :--- |
| **Core / Auth** | System Control Plane DB schema (`tenants`, `tenant_google_connections`, `tenant_users`, `otp_challenges`, `usage_events`, `audit_logs`) + KMS/Fernet secret wrapper | `backend/app/db.py`, `backend/app/security/secrets.py` | `Not Started` |
| **Core / Auth** | Passwordless Email OTP flow (6-digit hashed, 10m TTL, rate-limited, sent via Tenant Gmail API) + tenant-scoped JWT HTTP-only session cookie | `backend/app/routers/auth.py`, `backend/app/services/gmail_adapter.py` | `Not Started` |
| **Core / Custody** | `GoogleDriveAdapter` (OAuth2, idempotent `CommitteeOS_Archive/` provisioning, stream upload/download, `document_manifest.json`) + **Zero-Custody Unit Test Suite** | `backend/app/services/drive_adapter.py`, `backend/tests/test_zero_custody.py` | `Not Started` |
| **Core / AI** | Ephemeral RAM Index (`SQLite FTS5` + compressed embeddings saved to Tenant Drive `_system_index/index_bundle.db`) + `gemini-4-hydrogen` / `gemini-embedding-2` BYOK router | `backend/app/services/ephemeral_index.py`, `backend/app/services/llm.py` | `Not Started` |
| **System Admin** | `/sys` Console: Tenant list, Create/Suspend Tenant (with `entity_type`), default "Vanilla Local Committee" Skill Pack seed, basic usage counters | `backend/app/routers/sys_admin.py`, `frontend/src/app/sys/` | `Not Started` |
| **Tenant Admin** | `/admin` Console: Google OAuth connect + Drive root check, Gemini BYOK key save & test, OTP sender mailbox config, User & basic Role CRUD (`tenant_admin`, `member`, `auditor`) | `backend/app/routers/tenant_admin.py`, `frontend/src/app/admin/` | `Not Started` |
| **Tenant User** | `/app` Minimal UI: OTP Login page, Direct Upload to Tenant Drive (domain + sensitivity + retention tag), Document list + Source Preview modal, **Ask the Archive** RAG Q&A with Drive citations | `backend/app/routers/app_user.py`, `frontend/src/app/app/` | `Not Started` |

---

### MVP-2: Committee OS Experience, Skills Engine & Compliance Profile
**Goal:** Bring the full `kfar_maas_committee_os` experience live on real Tenant Drive data, launch the System + Tenant layered Skills Engine, and enforce Amendment 13 & IS 5568 AA compliance controls.

| Track | Feature / Deliverable | Target Files | Status |
| :--- | :--- | :--- | :--- |
| **System Admin** | Skill Pack Studio (create/version packs: Local Committee, Aguda, Amuta, Vaad Bayit) + Tenant Skill Pack Assignment Matrix + Non-PII Usage Telemetry Dashboard | `backend/app/routers/sys_skills.py`, `frontend/src/app/sys/skills/` | `Not Started` |
| **Tenant Admin** | Tenant Custom Skills Editor (stored in Tenant Drive `/05_Tenant_Skills/`), Domain & `can_view_closed_door` RBAC, Compliance Profile (DPO, Security Level, Sec. 11 notice, Accessibility Statement, Reg. 15 DPA), Access Audit Log viewer | `backend/app/routers/tenant_skills.py`, `frontend/src/app/admin/compliance/` | `Not Started` |
| **Tenant User** | Full CommitteeOS Dashboard (KPIs, 12-Month Seasonal & Statutory Compass, 7 Activity Domains, **Reports by Request** saving Google Docs to Tenant Drive `/03_Reports/`, Protocols with permanent archival lock, Interactive Event Playbooks, Dual-Hat Entity Switcher, IS 5568 AA audit) | `frontend/src/app/app/` (tabs 1–6), `backend/app/services/gdocs_exporter.py` | `Not Started` |
| **Pilot Data** | Seed Kfar Maas (`כפר מעש`) reference tenant using `מקורות לניתוח/` 2026 protocols & verify all 5 sample reports | `backend/app/seed_pilot.py` | `Not Started` |

---

### MVP-3: Gmail Automation, Outbound Notifications & Mobile Field Loop
**Goal:** Make the committee archive self-updating via Gmail rules and give volunteers a frictionless mobile consumption, notification, and field-reporting loop.

| Track | Feature / Deliverable | Target Files | Status |
| :--- | :--- | :--- | :--- |
| **System Admin** | Cross-tenant Gmail Sync Health, OTP Delivery Monitor, DMARC Status overview | `frontend/src/app/sys/health/` | `Not Started` |
| **Tenant Admin** | **Gmail Inbound Archiving Rules** engine (Sender / Subject / Label / Attachments → Drive folder + auto-index + "Sync Now" + scheduled poller); **Outbound Notification/Report Mailbox** + Monthly Digest schedule + DMARC check | `backend/app/services/gmail_poller.py`, `frontend/src/app/admin/email/` | `Not Started` |
| **Compliance** | **Anti-Defamation & Privacy Pre-Send Guardrail** (blocks/warns on named debtor lists, ID numbers, closed-door leaks before emailing or exporting public digests) | `backend/app/services/guardrails.py` | `Not Started` |
| **Tenant User (Mobile)** | Mobile-first Updates & Notifications Inbox, **Quick Field Report / Message Composer** (photo + note + Sec. 11 notice → Tenant Drive + email alert to Domain Lead), Email Report delivery, Statutory Watchdog reminders (6-week cadence, 42h notice, 7-day protocol dispatch, Oct 1 budget) | `frontend/src/components/MobileFieldReport.tsx`, `backend/app/services/watchdogs.py` | `Not Started` |

---

### MVP-4: Institutional Memory BI, Cross-Year Price Radar & Scale
**Goal:** Unlock deep BI over years of protocols/quotes, streamline statutory inspection/FOI workflows, and prepare for multi-council commercial scale ahead of regional elections.

| Track | Feature / Deliverable | Target Files | Status |
| :--- | :--- | :--- | :--- |
| **System Admin** | Regional Council starter templates, Plan/Quota guardrails & graceful suspension, **One-Click Regulation 15 Annual Vendor Compliance Report** generator, Immediate Breach Escalation log | `backend/app/services/reg15_report.py`, `frontend/src/app/sys/compliance/` | `Not Started` |
| **Tenant Admin** | Structured Vendor/Budget Ledger validation UI, FOI (30-day) & Aguda (7-day) Inspection SLA Desk, Bylaws & Delegation of Authority (`כתב האצלת סמכויות`) reference binder | `frontend/src/app/admin/compliance-desk/` | `Not Started` |
| **Tenant User** | **Cross-Year BI Queries** ("Chair rental cost over 5 years?"), Vendor Price History & Spike Radar, Multi-Year TABA / Legal Timeline Tracker, **Election Handover Pack** skill, Live Google Sheets export | `backend/app/services/bi_extractor.py`, `frontend/src/app/app/budget/` | `Not Started` |

---

## 3. Master Status Summary Counter

| Phase | Total Items | Not Started | In Progress | Implemented | Verified |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Phase 0 (Blueprint & Prototypes)** | 7 docs + 5 prototypes | 0 | 0 | 0 | 12 |
| **MVP-1 (Connect & Ask)** | 7 tracks | 7 | 0 | 0 | 0 |
| **MVP-2 (Committee OS & Skills)** | 4 tracks | 4 | 0 | 0 | 0 |
| **MVP-3 (Gmail & Mobile Loop)** | 4 tracks | 4 | 0 | 0 | 0 |
| **MVP-4 (BI & Scale)** | 3 tracks | 3 | 0 | 0 | 0 |
