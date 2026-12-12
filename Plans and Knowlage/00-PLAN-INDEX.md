# Proto-cool / CommitteeOS — Living Architecture & Plan Index

> **Status:** `Phase 0 — Blueprint Complete` | **Next Milestone:** `MVP-1: Connect & Ask`  
> **Last Updated:** 2026-12-12  
> **Primary Knowledge Root:** `Plans and Knowlage/`

---

## 1. Purpose of This Documentation Suite

This directory is the **single source of truth** for the architecture, regulatory compliance, data model, APIs, user interfaces, roadmap, and creative backlog of **Proto-cool / CommitteeOS** — a multi-tenant, Zero-Custody **Bring-Your-Own-Google (BYO-Google)** SaaS platform for Israeli local committees (*ועדים מקומיים*), cooperative associations (*אגודות שיתופיות*), residents' associations (*עמותות תושבים*), and house committees (*ועדי בתים*).

### Living-Document Synchronization Rule
Every implementation PR or milestone **must** update:
1. The feature status badge in [`05-roadmap-and-status.md`](./05-roadmap-and-status.md) (`Not Started` → `In Progress` → `Implemented` → `Verified`).
2. Any changed API routes, schema tables, or Drive folder conventions in [`03-data-model-and-api.md`](./03-data-model-and-api.md) and [`02-architecture-custody-and-compliance.md`](./02-architecture-custody-and-compliance.md).
3. New ideas, user feedback, and deferred enhancements in [`06-creative-backlog.md`](./06-creative-backlog.md).

---

## 2. Document Map

| File | Scope | Maintenance Cadence |
| :--- | :--- | :--- |
| **[00-PLAN-INDEX.md](./00-PLAN-INDEX.md)** | Master index, confirmed architectural decisions, status summary | Every milestone |
| **[01-vision-personas-and-scenarios.md](./01-vision-personas-and-scenarios.md)** | Product vision, market wedge, 3 personas, entity types, end-to-end usage scenarios | When personas or workflows evolve |
| **[02-architecture-custody-and-compliance.md](./02-architecture-custody-and-compliance.md)** | Admin GCP vs. Tenant Google Account boundary, Drive taxonomy, ephemeral index, Amendment 13 privacy, Two-Hats isolation, IS 5568 AA, Cyber readiness | Every architectural/security change |
| **[03-data-model-and-api.md](./03-data-model-and-api.md)** | System DB schema (PostgreSQL / SQLite dev), Tenant Drive schemas, full REST API contract (`/api/sys`, `/api/tenant-admin`, `/api/auth`, `/api/app`) | Every schema or API change |
| **[04-ui-ux-specification.md](./04-ui-ux-specification.md)** | Screen-by-screen responsive & IS 5568 AA specs for System Admin, Tenant Admin, and Tenant User (Desktop + Mobile field/consumption) | Every UI feature |
| **[05-roadmap-and-status.md](./05-roadmap-and-status.md)** | Synchronized MVP-1 → MVP-4 roadmap + live Implementation Status Ledger mapped to code & tests | Every feature PR |
| **[06-creative-backlog.md](./06-creative-backlog.md)** | Creative feature ideas, differentiators, and backlog prioritization | Continuously |
| **[07-google-consumer-terms-vs-israeli-law.md](./07-google-consumer-terms-vs-israeli-law.md)** | Google consumer Terms of Service vs. Israeli legal requirements (local committees, house committees, small nonprofits) & BYO-Google compliance gaps | Reference knowledge base |
| **[08-licensing-cost-profiles-and-alternatives.md](./08-licensing-cost-profiles-and-alternatives.md)** | External licensing costs (Workspace, Gemini BYOK, domain/extras), 4 committee usage profiles, cost-saving levers, alternative providers, & regional/public support channels (`MuniSites`, `SOC`, `Mashkal`, Regional Clusters, `Meshek` service bureaus) | Reference knowledge base |
| **[ממשל, רגולציה ומידע ביישובים וועדים.md](./ממשל,%20רגולציה%20ומידע%20ביישובים%20וועדים.md)** | Foundational legal, regulatory, market, privacy (Amendment 13), and governance research report (Dec 2026) | Reference knowledge base |

### External Reference Prototypes in This Repository
- **CommitteeOS Interactive Prototype:** [`../תוצרים/kfar_maas_committee_os.html`](../תוצרים/kfar_maas_committee_os.html)
- **Interactive Persona Prototype Suite (Hub):** [`../תוצרים/prototypes/index.html`](../תוצרים/prototypes/index.html)
  - **Login Portal (`/login`):** [`../תוצרים/prototypes/login_portal.html`](../תוצרים/prototypes/login_portal.html)
  - **System Admin Console (`/sys`):** [`../תוצרים/prototypes/system_admin_console.html`](../תוצרים/prototypes/system_admin_console.html)
  - **Tenant Admin Console (`/admin`):** [`../תוצרים/prototypes/tenant_admin_console.html`](../תוצרים/prototypes/tenant_admin_console.html)
  - **Tenant User App — Desktop & Mobile (`/app`):** [`../תוצרים/prototypes/tenant_user_app.html`](../תוצרים/prototypes/tenant_user_app.html)
- **Pilot Source Protocols (Kfar Maas 2026):** [`../מקורות לניתוח/`](../מקורות%20לניתוח/)
- **Existing Single-Tenant Prototype Codebase:** [`../backend/`](../backend/) (FastAPI) & [`../frontend/`](../frontend/) (Next.js 16)

---

## 3. Confirmed Architectural Decisions (Baseline)

| Decision Area | Confirmed Choice | Notes |
| :--- | :--- | :--- |
| **Data Custody Model** | **Strict Zero-Custody (BYO-Google)** | All tenant docs, markdown, vector/FTS indexes, reports, and custom skills live **only** in the tenant's Google Drive (Retail Gmail or Workspace). Admin GCP stores zero document content. |
| **Gemini API Key Policy** | **BYOK Primary + Optional Metered System Fallback** | Tenants bring their own Gemini API key (default model: `gemini-4-hydrogen`, embeddings: `gemini-embedding-2`). System Admin can toggle an optional metered System Fallback Key per tenant (with Reg. 15 DPA opt-in). |
| **System Control Plane Stack** | **Cloud Run (FastAPI + Next.js) + PostgreSQL + Secret Manager/KMS** | Local development maintains SQLite/PostgreSQL parity for fast iteration without cloud dependencies. |
| **UI Language & Accessibility** | **Hebrew (RTL) default + English (LTR) toggle; IS 5568 AA** | Tenant User & Tenant Admin default to Hebrew RTL; System Admin is bilingual. All UIs target Israeli Standard 5568 / WCAG 2.0 AA. |
| **Reference Pilot Tenant** | **Kfar Maas (`כפר מעש` — `local_committee`)** | Seeded from the 2026 protocols and budget annexes in `מקורות לניתוח/` for MVP-1/MVP-2 verification. |
| **Entity Separation** | **Two Hats, Two Books (`זהות ועדים`)** | Each legal entity (`local_committee`, `cooperative_association`, `amuta`, `house_committee`, `small_council`) is a strictly isolated tenant with its own Drive root and protocol book. |

---

## 4. High-Level Milestone Status

| Phase | Name | Status | Summary |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Living Blueprint & Architecture | `Verified` | All 7 living specification documents created and link-verified in `Plans and Knowlage/` + 5 interactive persona HTML prototypes in `תוצרים/prototypes/` |
| **MVP-1** | Connect & Ask | `Not Started` | Multi-tenant core, Google OAuth (Drive + Gmail), BYOK Gemini, Email OTP login, direct upload to Tenant Drive, RAG Q&A |
| **MVP-2** | Committee OS & Skills Engine | `Not Started` | Versioned System Skill Packs + Tenant Custom Skills, Domain/Closed-Door RBAC, full CommitteeOS dashboard & Reports by Request |
| **MVP-3** | Gmail Automation & Mobile Loop | `Not Started` | Inbound Gmail archive rules, Outbound notification/report mailbox, Anti-Defamation pre-send guardrail, Mobile field reporting |
| **MVP-4** | Institutional BI & Scale | `Not Started` | Cross-year Vendor/Budget BI, TABA/legal timeline tracker, FOI/Inspection SLA desk, Election Handover Pack, Reg. 15 Annual Report |
