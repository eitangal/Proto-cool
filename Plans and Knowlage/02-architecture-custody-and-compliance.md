# 02 — System Architecture, Zero-Custody Boundary & Regulatory Compliance

> **Doc Status:** `Implemented (Phase 0)` | **Related:** [00-PLAN-INDEX.md](./00-PLAN-INDEX.md) · [03-data-model-and-api.md](./03-data-model-and-api.md)

---

## 1. Core Architectural Principle: Strict Control Plane vs. Data Plane Separation

Every engineering decision in Proto-cool / CommitteeOS is governed by one non-negotiable invariant:

> **Zero-Custody Invariant:** *No tenant document bytes, extracted text, OCR output, email bodies, vector embeddings, or generated report contents may ever be persisted to any database, bucket, or disk volume inside the Admin GCP Account.*

### Architectural Topology

```mermaid
flowchart TD
    subgraph CLIENTS["Clients (Responsive Web + Mobile — IS 5568 AA)"]
        direction LR
        SA["System Admin Console"]
        TA["Tenant Admin Console"]
        TU["Tenant User App"]
    end

    subgraph GCP["Admin GCP Account (Stateless Control Plane)"]
        direction TB
        GW["FastAPI API Gateway (OTP / MFA / Entity RBAC)"]
        ENGINE["Stateless Ingestion, RAG, Skills & Guardrail Engine"]
        SCHED["Cloud Scheduler (Gmail Poll & Compliance Watchdogs)"]
        PG["Cloud SQL PostgreSQL (Tenants, Users, Skills, Audit, Telemetry)"]
        SECRET["Secret Manager + KMS (Encrypted OAuth & BYOK Keys)"]
    end

    subgraph TENANT["Tenant Google Account (BYO Retail Gmail or Workspace)"]
        direction LR
        DRIVE["Google Drive (Docs, MD, Index Bundle, Reports, Skills)"]
        GMAIL["Gmail API (OTP Sender, Inbound Rules, Outbound Alerts)"]
        GEMINI["Gemini API (Tenant BYOK: gemini-4-hydrogen)"]
    end

    CLIENTS --> GW
    GW --> ENGINE
    GW --> PG
    SCHED --> ENGINE
    ENGINE --> SECRET
    ENGINE -->|"Ephemeral RAM Only"| DRIVE
    ENGINE -->|"Tenant OAuth Token"| GMAIL
    ENGINE -->|"Tenant API Key"| GEMINI
```

---

## 2. Resource Allocation Matrix (Admin GCP vs. Tenant Google Account)

| Layer / Function | Admin GCP Account (System) | Tenant Google Account (BYO) |
| :--- | :--- | :--- |
| **Frontend & Backend Compute** | Cloud Run (Next.js 16 SSR/Static + FastAPI Uvicorn workers) | Zero compute required |
| **Tenant & User Directory** | PostgreSQL (`tenants`, `tenant_users`, `roles`, `otp_challenges`, `sessions`) | None |
| **Secret Storage** | GCP Secret Manager / KMS envelope encryption for OAuth refresh tokens & Gemini API keys | Tenant owns & can revoke OAuth grant or API key at any time |
| **Raw Document Storage** | None (transient RAM streaming during upload/sync only) | Google Drive `/01_Documents/<Year>/<Domain>/` |
| **Processed Markdown & Metadata** | None | Google Drive `/02_Processed_Markdown/` + `document_manifest.json` |
| **Search & Vector Index** | Ephemeral RAM cache (LRU, TTL = 15 min idle eviction, zero disk persistence) | Google Drive `/_system_index/index_bundle.db` (SQLite FTS5 + compressed float16 embeddings) and/or **Tenant Gemini File Search Store** |
| **Generated Reports & Playbooks** | None (only run metadata: `skill_id`, `duration_ms`, `token_count`) | Google Drive `/03_Reports/` (native Google Docs + Accessible PDF + MD) & `/04_Playbooks/` |
| **Skills & Templates** | PostgreSQL (`skill_packs`, `system_skills`, `tenant_skill_pack_assignments`) | Google Drive `/05_Tenant_Skills/*.json` (tenant-authored overrides & custom skills) |
| **Email Infrastructure** | Orchestration & rule definitions (`gmail_archive_rules`, `notification_channels`) | Tenant Gmail: OTP sender mailbox, Inbound source inbox/labels, Outbound notification/report mailbox |
| **AI Inference** | Prompt assembly, citation grounding, Closed-Door & Anti-Defamation guardrails | Tenant Gemini API key (`gemini-4-hydrogen` + `gemini-embedding-2`); optional metered System fallback if enabled by System Admin |
| **Observability & Compliance** | Non-PII `usage_events` + Amendment 13 `audit_logs` (who/what-file-ID/when, never content) | Optional exported monthly compliance & usage summary in Drive `/06_Compliance_Exports/` |

---

## 3. Canonical Tenant Google Drive Folder Taxonomy

When a Tenant Admin connects their Google Account, the backend idempotently provisions the following Drive tree (storing only the root `drive_root_folder_id` in System DB):

```text
CommitteeOS_Archive (<Entity Name>)/
├── 01_Documents/
│   ├── 2026/
│   │   ├── Security/
│   │   ├── Infrastructure/
│   │   ├── TABA_Planning/
│   │   ├── Budget_Vendors/
│   │   ├── Community_Culture/
│   │   ├── Education_Youth/
│   │   ├── Gardening_Sanitation/
│   │   ├── Protocols/              # Marked retention_class=permanent
│   │   └── Field_Reports/          # Mobile quick reports + photos
│   └── _Closed_Door_Restricted/    # Restricted sensitivity=closed_door
├── 02_Processed_Markdown/          # Clean extracted Markdown mirrors
├── 03_Reports/                     # Generated Google Docs, Accessible PDFs, MD
├── 04_Playbooks/                   # Seasonal checklists & event playbooks JSON
├── 05_Tenant_Skills/               # Tenant-authored custom skills JSON
├── 06_Compliance_Exports/          # FOI bundles, Reg. 15 annual reports, Handover packs
└── _system_index/
    ├── document_manifest.json      # Document metadata, sensitivity, retention_class, Drive IDs
    ├── index_bundle.db             # Compact SQLite FTS5 + compressed embeddings
    └── structured_bi.json          # Extracted vendors, budget lines, decisions, TABA milestones
```

### Ephemeral Index Execution Flow (Zero Persistence on GCP)

```mermaid
sequenceDiagram
    participant U as Tenant User
    participant API as Admin GCP (FastAPI)
    participant GD as Tenant Google Drive
    participant GEM as Tenant Gemini API

    U->>API: Ask Archive / Run Skill
    API->>API: Check RBAC & Sensitivity Scope
    alt Index not in Ephemeral RAM Cache
        API->>GD: Download _system_index/index_bundle.db (RAM BytesIO)
        GD-->>API: Stream index bytes
    end
    API->>API: Hybrid FTS5 + Cosine Search (Filter out unauthorized closed_door)
    API->>GEM: Synthesize Answer / Report (Tenant BYOK Key)
    GEM-->>API: Grounded Response + Citations
    API->>API: Run Anti-Defamation & Privacy Guardrail (if outbound/public)
    API->>GD: Save Report to 03_Reports/ (if Report Skill)
    API->>API: Write Non-PII Usage + Audit Log to System DB
    API-->>U: Return Response + Drive Citation Links
```

---

## 4. Retail Gmail vs. Google Workspace Compatibility

The architecture supports **both** Retail `@gmail.com` accounts (common among small volunteer committees) and Google Workspace domains:

| Capability | Retail `@gmail.com` | Google Workspace | System Design Approach |
| :--- | :--- | :--- | :--- |
| **Drive Storage** | 15 GB free / Google One (100GB–2TB) | 30 GB – 5 TB+ / Shared Drives | Use standard OAuth2 Drive API (`drive.file` for app-created folders, or `drive` when indexing existing folders). Support both My Drive and Shared Drives (`supportsAllDrives=True`). |
| **OTP & Outbound Mail** | Gmail API `users.messages.send` (500 msgs/day limit) | Gmail API (2,000 msgs/day) + Send-As aliases | Rate-limit OTPs per user/tenant; support choosing connected mailbox or configured Gmail Send-As alias. |
| **Inbound Archiving** | Scheduled polling via Gmail API (every 5–15 min) + manual "Sync Now" | Polling or Gmail Watch + Workspace routing | **MVP-3:** Scheduled polling via Cloud Scheduler (`q=` query compiled from Tenant Admin's rules) works identically for both Retail and Workspace with zero tenant GCP setup. Optional **Tenant Google Apps Script bridge** for zero-scope-creep forwarding. |
| **OAuth App Verification** | Required beyond 100 test users for restricted Gmail scopes | Internal apps bypass verification | Pilot (<100 test users) runs immediately in OAuth Testing mode; production roadmap includes narrowest-possible scopes & Google CASA verification. |

---

## 5. Regulatory Compliance-by-Design Architecture

Directly mapped to [`ממשל, רגולציה ומידע ביישובים וועדים.md`](./ממשל,%20רגולציה%20ומידע%20ביישובים%20וועדים.md):

### 5.1 "Two Hats, Two Books" (`זהות ועדים`) Isolation
- Every API request resolves a single `tenant_id` from the signed session JWT.
- Cross-tenant database queries are impossible at the repository layer (every query requires `tenant_id`).
- Dual-hatted volunteers (e.g., sitting on both Kfar Maas Local Committee and Kfar Maas Cooperative Association) have separate memberships in two tenants and switch explicitly via an **Entity Switcher** displaying a prominent color-coded legal-regime banner (`גוף ציבורי — ועד מקומי` vs. `תאגיד פרטי — אגודה שיתופית`).

### 5.2 Privacy Protection Law Amendment 13 (Aug 2025) & Security Regulations (2017)
- **Public Body Defaults (`local_committee`, `small_council`):**
  - Automatically classified as **Medium Security Level (`medium`)** — cannot downgrade to `basic` even with `<=10` users.
  - Mandatory **DPO Contact** fields in Tenant Compliance Profile (supports external / regional-cluster shared DPO, CISO, and CIO advisory/risk-survey templates, alongside free PPA `gov.il` database definition & security policy templates).
  - **Access & Export Audit Log (`audit_logs`):** Every document view, download, search, report export, and role change is logged in System DB with `{tenant_id, user_id, action, drive_file_id, ip_hash, timestamp}` — strictly zero document content.
  - **Immediate Breach Escalation Workflow:** System Admin & Tenant Admin console includes a one-click **"Security Incident / PPA Immediate Report Checklist"** aligned with Israeli law (immediate reporting, *not* GDPR 72h).
- **Private Entities (`cooperative_association`, `amuta`, `house_committee`):**
  - System tracks active authorized user count; if `<=10`, Tenant Admin can document a written **Basic-Level Exemption Record** right in the Compliance Profile.
- **Section 11 Privacy Notice (`חובת יידוע`):**
  - Automatically rendered on every data-collection form (Mobile Field Report, Resident Inquiry, User Onboarding) using the tenant's configured purpose, DPO contact, and retention statement.
- **Regulation 15 Data Processing Agreement (DPA) & Annual Report:**
  - Built-in **Reg. 15 DPA acceptance** during Tenant Admin onboarding.
  - System Admin can generate an automated **Annual Vendor Compliance Report** (PDF/MD) per tenant summarizing security controls, access audit stats, and zero-custody verification for the tenant's DPO.

### 5.3 Closed-Door (`דלתיים סגורות`) & AI Privacy Gate
- Every document in `document_manifest.json` has a `sensitivity` level:
  - `public` — Safe for resident transparency digests & FOI release.
  - `internal` — Committee members & authorized roles only.
  - `closed_door` — Personal salaries, welfare, individual debtor details, sensitive legal strategy. Stored in `_Closed_Door_Restricted/`, accessible **only** to users with `can_view_closed_door=true`.
- **AI Processing Gate:** Documents or audio marked `closed_door` are **blocked** from external LLM/transcription calls unless Tenant Admin has explicitly verified (a) Tenant BYOK Gemini key or signed Reg. 15 DPA and (b) DPO approval flag.

### 5.4 Archives Law (1955) & Retention Locks
- Every document carries a `retention_class` (`permanent` | `15_years` | `7_years` | `5_years` | `3_years` | `operational`).
- For `local_committee` and `small_council`, protocols and quarterly financial reports default to **`permanent` (`לצמיתות`)**: the UI disables hard-delete and only allows `supersede` / `archive` with full audit trail.

### 5.5 Anti-Defamation (`לשון הרע`) & Debtor-Shaming Pre-Send Guardrail
- Before any outbound notification, resident digest, or public report is sent or exported, a lightweight deterministic + LLM guardrail checks for:
  - Named debtor lists (names paired with debt/arrears figures).
  - Israeli ID numbers (`ת.ז.`), personal phone numbers, or bank account details.
  - Unredacted `closed_door` document citations.
  - Accusatory/defamatory framing without factual protocol citation.
- Any finding triggers a clear **Compliance Warning Banner** requiring explicit redaction or override (with audit log). Routine financial digests default to **aggregate-only figures**.

### 5.6 Digital Accessibility (IS 5568 AA / WCAG 2.0) & Cyber Readiness
- **IS 5568 AA:** Semantic landmarks, keyboard-only navigation, `>=4.5:1` contrast, `>=44px` touch targets, RTL-safe ARIA attributes, Tenant Accessibility Statement + Coordinator contact in footer, and accessible tagged PDF / Google Docs exports (for public resident websites, committees can also link/host under the Regional Council's free **MuniSites** sub-site infrastructure).
- **Cyber Readiness:** Passwordless Email OTP (6-digit, hashed, 10-min TTL, IP/email rate-limited) + optional **TOTP MFA** (recommended/enforced for Tenant Admins & Medium-level public bodies); built-in **SPF/DKIM/DMARC DNS health checker** for the tenant's outgoing email domain; "Read & Sign" security awareness acknowledgment log; optional integration of committee domain/mail assets into the Regional Council's **Municipal SOC** (National Cyber Directorate / Ministry of Interior).
