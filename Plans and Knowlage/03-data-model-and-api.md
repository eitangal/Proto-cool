# 03 — Data Model & REST API Specification

> **Doc Status:** `Implemented (Phase 0)` | **Related:** [02-architecture-custody-and-compliance.md](./02-architecture-custody-and-compliance.md) · [05-roadmap-and-status.md](./05-roadmap-and-status.md)

---

## 1. System Database Schema (Admin GCP — PostgreSQL / Local SQLite Parity)

> **Custody Rule:** None of the tables below may ever store document bodies, OCR text, email bodies, embeddings, or report contents.

### 1.1 Tenant & Entity Management

```sql
CREATE TABLE tenants (
    id TEXT PRIMARY KEY,                          -- UUID
    slug TEXT UNIQUE NOT NULL,                    -- e.g. 'kfar-maas-vaad'
    name_he TEXT NOT NULL,                        -- e.g. 'ועד מקומי כפר מעש'
    name_en TEXT NOT NULL DEFAULT '',
    entity_type TEXT NOT NULL,                    -- local_committee | cooperative_association | amuta | house_committee | small_council
    regional_council TEXT NOT NULL DEFAULT '',    -- e.g. 'דרום השרון'
    status TEXT NOT NULL DEFAULT 'onboarding',    -- onboarding | active | suspended | offboarded
    plan_tier TEXT NOT NULL DEFAULT 'standard',   -- pilot | standard | enterprise
    allow_system_gemini_fallback INTEGER NOT NULL DEFAULT 0, -- 0=BYOK only, 1=metered fallback allowed
    default_language TEXT NOT NULL DEFAULT 'he',  -- he | en
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE tenant_google_connections (
    tenant_id TEXT PRIMARY KEY REFERENCES tenants(id),
    account_type TEXT NOT NULL DEFAULT 'retail',  -- retail | workspace
    connected_email TEXT NOT NULL,                -- e.g. vaad.kfarmaas@gmail.com
    oauth_refresh_token_enc TEXT NOT NULL,        -- KMS-encrypted or Secret Manager ref
    granted_scopes_json TEXT NOT NULL DEFAULT '[]',
    drive_root_folder_id TEXT NOT NULL DEFAULT '',
    drive_folder_map_json TEXT NOT NULL DEFAULT '{}', -- {documents, markdown, reports, playbooks, skills, compliance, index}
    gemini_api_key_enc TEXT NOT NULL DEFAULT '',  -- KMS-encrypted BYOK key (optional)
    gemini_model TEXT NOT NULL DEFAULT 'gemini-4-hydrogen',
    embedding_model TEXT NOT NULL DEFAULT 'gemini-embedding-2',
    last_sync_at TEXT,
    sync_status TEXT NOT NULL DEFAULT 'pending',  -- pending | healthy | error
    last_error_code TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE tenant_compliance_profiles (
    tenant_id TEXT PRIMARY KEY REFERENCES tenants(id),
    security_level TEXT NOT NULL DEFAULT 'medium', -- basic | medium | high (public bodies locked >= medium)
    basic_exemption_rationale TEXT NOT NULL DEFAULT '', -- written rationale for <=10 users (private entities only)
    dpo_name TEXT NOT NULL DEFAULT '',
    dpo_email TEXT NOT NULL DEFAULT '',
    dpo_phone TEXT NOT NULL DEFAULT '',
    accessibility_coordinator_name TEXT NOT NULL DEFAULT '',
    accessibility_coordinator_contact TEXT NOT NULL DEFAULT '',
    accessibility_statement_he TEXT NOT NULL DEFAULT '',
    section11_privacy_notice_he TEXT NOT NULL DEFAULT '',
    reg15_dpa_accepted_at TEXT,
    reg15_dpa_accepted_by TEXT NOT NULL DEFAULT '',
    allow_closed_door_ai INTEGER NOT NULL DEFAULT 0, -- requires BYOK/DPA + DPO approval
    dmarc_status TEXT NOT NULL DEFAULT 'unchecked',  -- unchecked | pass | warn | fail
    updated_at TEXT NOT NULL
);
```

### 1.2 Users, Roles, OTP & Sessions

```sql
CREATE TABLE tenant_users (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    email TEXT NOT NULL,
    display_name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL DEFAULT 'member',          -- tenant_admin | secretary | treasurer | domain_lead | member | auditor
    allowed_domains_json TEXT NOT NULL DEFAULT '["*"]', -- ["*"] or ["security","infra"]
    can_upload INTEGER NOT NULL DEFAULT 1,
    can_run_reports INTEGER NOT NULL DEFAULT 1,
    can_view_closed_door INTEGER NOT NULL DEFAULT 0,
    can_send_outbound INTEGER NOT NULL DEFAULT 0,
    mfa_totp_secret_enc TEXT NOT NULL DEFAULT '', -- Optional/enforced 2FA for admins/public bodies
    security_policy_signed_at TEXT,               -- Cyber awareness "Read & Sign"
    status TEXT NOT NULL DEFAULT 'active',        -- invited | active | disabled
    last_login_at TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(tenant_id, email)
);

CREATE TABLE otp_challenges (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    email TEXT NOT NULL,
    code_hash TEXT NOT NULL,                      -- Argon2/SHA-256 salted hash
    attempts INTEGER NOT NULL DEFAULT 0,
    expires_at TEXT NOT NULL,                     -- 10-minute TTL
    consumed_at TEXT,
    sent_from_mailbox TEXT NOT NULL,
    delivery_status TEXT NOT NULL DEFAULT 'pending', -- pending | sent | failed
    created_at TEXT NOT NULL
);
```

### 1.3 Email Configuration (OTP, Inbound Rules, Outbound Mailboxes)

```sql
CREATE TABLE tenant_email_config (
    tenant_id TEXT PRIMARY KEY REFERENCES tenants(id),
    otp_sender_email TEXT NOT NULL DEFAULT '',           -- Designated OTP mailbox / Send-As alias
    notification_sender_email TEXT NOT NULL DEFAULT '',  -- Outbound reports, digests & alerts
    inbound_drop_email TEXT NOT NULL DEFAULT '',         -- e.g. vaad+archive@gmail.com
    digest_schedule_cron TEXT NOT NULL DEFAULT '0 8 1 * *', -- Monthly 1st at 08:00
    anti_defamation_guardrail_enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL
);

CREATE TABLE gmail_archive_rules (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    priority INTEGER NOT NULL DEFAULT 100,
    match_sender TEXT NOT NULL DEFAULT '',        -- e.g. '*@dsharon.org.il'
    match_subject TEXT NOT NULL DEFAULT '',       -- e.g. 'הצעת מחיר|חשבונית'
    match_label TEXT NOT NULL DEFAULT '',         -- e.g. 'CommitteeOS/Archive'
    has_attachment_only INTEGER NOT NULL DEFAULT 0,
    target_domain TEXT NOT NULL DEFAULT 'general',
    default_sensitivity TEXT NOT NULL DEFAULT 'internal', -- public | internal | closed_door
    default_retention TEXT NOT NULL DEFAULT '7_years',
    archive_mode TEXT NOT NULL DEFAULT 'attachments_and_body', -- attachments_only | body_only | attachments_and_body
    notify_role_or_emails_json TEXT NOT NULL DEFAULT '[]',
    last_matched_at TEXT,
    created_at TEXT NOT NULL
);
```

### 1.4 System Skill Packs & Assignments

```sql
CREATE TABLE skill_packs (
    id TEXT PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,                    -- e.g. 'vanilla-local-committee-v1'
    name_he TEXT NOT NULL,
    name_en TEXT NOT NULL,
    target_entity_type TEXT NOT NULL DEFAULT 'any',
    version TEXT NOT NULL DEFAULT '1.0.0',
    description_he TEXT NOT NULL DEFAULT '',
    description_en TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE system_skills (
    id TEXT PRIMARY KEY,
    pack_id TEXT NOT NULL REFERENCES skill_packs(id),
    key TEXT NOT NULL,                            -- e.g. 'resident_achievements_report'
    category TEXT NOT NULL,                       -- report | extraction | playbook | compliance | digest | qa_preset
    name_he TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description_he TEXT NOT NULL DEFAULT '',
    prompt_template TEXT NOT NULL,
    variables_schema_json TEXT NOT NULL DEFAULT '[]',
    default_domain_filters_json TEXT NOT NULL DEFAULT '[]',
    output_format TEXT NOT NULL DEFAULT 'gdoc',   -- gdoc | markdown | pdf_accessible | json
    requires_public_guardrail INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0,
    UNIQUE(pack_id, key)
);

CREATE TABLE tenant_skill_pack_assignments (
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    pack_id TEXT NOT NULL REFERENCES skill_packs(id),
    assigned_by TEXT NOT NULL,
    assigned_at TEXT NOT NULL,
    PRIMARY KEY (tenant_id, pack_id)
);
```

### 1.5 Non-PII Usage Telemetry & Amendment 13 Access Audit Logs

```sql
CREATE TABLE usage_events (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    user_id TEXT,                                 -- NULL for background sync jobs
    event_type TEXT NOT NULL,                     -- ask_archive | run_skill | upload_doc | gmail_archive | field_report | otp_sent | export_report
    skill_key TEXT NOT NULL DEFAULT '',
    ai_key_source TEXT NOT NULL DEFAULT 'tenant_byok', -- tenant_byok | system_fallback | none
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    latency_ms INTEGER NOT NULL DEFAULT 0,
    doc_bytes INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ok',            -- ok | error | blocked_guardrail
    error_code TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE audit_logs (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL REFERENCES tenants(id),
    actor_user_id TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    action TEXT NOT NULL,                         -- view_doc | download_doc | upload_doc | export_report | change_role | toggle_closed_door | breach_log
    target_drive_file_id TEXT NOT NULL DEFAULT '',-- Drive file ID only (never filename/content if sensitive)
    sensitivity TEXT NOT NULL DEFAULT 'internal',
    ip_hash TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
```

---

## 2. Tenant Google Drive Data Schemas (100% Tenant-Owned)

Stored inside `CommitteeOS_Archive/_system_index/` and `05_Tenant_Skills/` on the **Tenant's Google Drive**:

### 2.1 `document_manifest.json`
```json
{
  "schema_version": "1.0",
  "tenant_slug": "kfar-maas-vaad",
  "updated_at": "2026-12-10T18:00:00Z",
  "documents": [
    {
      "doc_id": "doc_2026_01_21_protocol",
      "title": "פרוטוקול ועד מקומי 21.01.2026",
      "source": "ui_upload",
      "original_drive_file_id": "1abc...",
      "markdown_drive_file_id": "1def...",
      "domain": "protocols",
      "secondary_domains": ["budget", "security", "community"],
      "doc_date": "2026-01-21",
      "sensitivity": "public",
      "retention_class": "permanent",
      "classification_status": "verified",
      "chunk_count": 18,
      "created_by_email": "secretary@kfar-maas.org",
      "created_at": "2026-12-10T17:50:00Z"
    }
  ]
}
```

### 2.2 Tenant Custom Skill (`05_Tenant_Skills/<skill_key>.json`)
```json
{
  "key": "kfar_maas_aguda_5_anchors_brief",
  "extends_system_skill": null,
  "category": "report",
  "name_he": "סטטוס 5 עוגני הידברות מול האגודה",
  "description_he": "מסכם החלטות ומכתבים פתוחים ב-5 עוגני ההידברות מול ועד האגודה",
  "prompt_template": "בהתבסס על הפרוטוקולים...",
  "variables": [{"key": "date_from", "type": "date", "label_he": "מתאריך"}],
  "default_domain_filters": ["taba", "protocols"],
  "output_format": "gdoc",
  "requires_public_guardrail": false
}
```

---

## 3. REST API Contract

All endpoints enforce JSON schemas via Pydantic v2 and tenant-scoped JWT middleware.

### 3.1 System Admin API (`/api/sys/*` — System Admin OAuth Only)

| Method & Path | Purpose | Phase | Status |
| :--- | :--- | :--- | :--- |
| `GET /api/sys/tenants` | List all tenants with status, entity_type, sync health, active user counts | MVP-1 | `Not Started` |
| `POST /api/sys/tenants` | Create & onboard new tenant (generates Tenant Admin onboarding link) | MVP-1 | `Not Started` |
| `PATCH /api/sys/tenants/{tenant_id}` | Update status (`active`/`suspended`/`offboarded`), plan, fallback Gemini policy | MVP-1 | `Not Started` |
| `GET /api/sys/skill-packs` | List all System Skill Packs & their skills | MVP-1 | `Not Started` |
| `POST /api/sys/skill-packs` | Create or version a System Skill Pack | MVP-2 | `Not Started` |
| `PUT /api/sys/tenants/{tenant_id}/skill-packs` | Assign / unassign System Skill Packs visible to a tenant | MVP-2 | `Not Started` |
| `GET /api/sys/telemetry/summary` | Cross-tenant non-PII usage dashboard (requests, skills, tokens, errors, OTP delivery) | MVP-2 | `Not Started` |
| `POST /api/sys/tenants/{tenant_id}/reg15-report` | Generate annual Regulation 15 Vendor Compliance Report for tenant DPO | MVP-4 | `Not Started` |

### 3.2 Authentication API (`/api/auth/*`)

| Method & Path | Purpose | Phase | Status |
| :--- | :--- | :--- | :--- |
| `POST /api/auth/otp/request` | Request 6-digit login OTP (sent from Tenant's designated Gmail mailbox) | MVP-1 | `Not Started` |
| `POST /api/auth/otp/verify` | Verify OTP (+ optional TOTP MFA) → sets HTTP-only tenant-scoped JWT cookie | MVP-1 | `Not Started` |
| `GET /api/auth/me` | Return current user, role, permissions, tenant entity metadata, and switchable dual-hat tenants | MVP-1 | `Not Started` |
| `POST /api/auth/switch-tenant` | Switch active tenant context for authorized dual-hat volunteers ("Two Hats, Two Books") | MVP-2 | `Not Started` |
| `POST /api/auth/logout` | Invalidate session | MVP-1 | `Not Started` |

### 3.3 Tenant Admin API (`/api/tenant-admin/*` — `tenant_admin` Role Only)

| Method & Path | Purpose | Phase | Status |
| :--- | :--- | :--- | :--- |
| `POST /api/tenant-admin/google/oauth/start` | Begin Google OAuth2 flow (Drive + Gmail) for the tenant account | MVP-1 | `Not Started` |
| `GET /api/tenant-admin/google/oauth/callback` | Exchange code, encrypt refresh token, provision `CommitteeOS_Archive/` in Tenant Drive | MVP-1 | `Not Started` |
| `PUT /api/tenant-admin/gemini-key` | Save & test Tenant BYOK Gemini API key (`gemini-4-hydrogen`) | MVP-1 | `Not Started` |
| `GET/POST/PATCH /api/tenant-admin/users` | Add/edit/disable tenant users, roles, domain scopes, `can_view_closed_door` | MVP-1 | `Not Started` |
| `GET/PUT /api/tenant-admin/email-config` | Set OTP sender mailbox, outbound notification mailbox, inbound drop address, digest schedule | MVP-1/3 | `Not Started` |
| `GET/POST/PATCH/DELETE /api/tenant-admin/gmail-rules` | Manage inbound Gmail archiving rules + `POST .../sync-now` manual trigger | MVP-3 | `Not Started` |
| `GET/POST/PUT/DELETE /api/tenant-admin/custom-skills` | Author/override Tenant Custom Skills stored in Tenant Drive `/05_Tenant_Skills/` | MVP-2 | `Not Started` |
| `GET/PUT /api/tenant-admin/compliance` | Manage DPO contact, Sec. 11 notice, Accessibility Statement, Reg. 15 DPA, DMARC check | MVP-2 | `Not Started` |
| `GET /api/tenant-admin/audit-logs` | View non-PII Amendment 13 access & export audit logs for this tenant | MVP-2 | `Not Started` |

### 3.4 Tenant User API (`/api/app/*` — Authenticated Tenant Users)

| Method & Path | Purpose | Phase | Status |
| :--- | :--- | :--- | :--- |
| `GET /api/app/dashboard` | KPIs, active open updates, current month Seasonal Compass & statutory reminders | MVP-2 | `Not Started` |
| `GET /api/app/documents` | List tenant documents from Tenant Drive manifest (filtered by RBAC & sensitivity) | MVP-1 | `Not Started` |
| `POST /api/app/documents/upload` | Upload document directly to Tenant Drive → extract MD → update Drive index | MVP-1 | `Not Started` |
| `GET /api/app/documents/{doc_id}/preview` | Stream Markdown/preview from Tenant Drive (writes `audit_logs` entry) | MVP-1 | `Not Started` |
| `POST /api/app/ask` | Ask the Archive (hybrid RAG over ephemeral RAM index via Tenant Gemini key + citations) | MVP-1 | `Not Started` |
| `GET /api/app/skills` | List merged skills (assigned System Skills + Tenant Custom Skills) | MVP-2 | `Not Started` |
| `POST /api/app/reports/generate` | Run a skill → Anti-Defamation/Privacy guardrail → save Google Doc/MD to Tenant Drive | MVP-2 | `Not Started` |
| `POST /api/app/reports/{report_id}/send` | Email generated report to selected committee recipients via Tenant outbound mailbox | MVP-3 | `Not Started` |
| `GET /api/app/domains` | 7 Activity Domains summary, status pills, key decisions | MVP-2 | `Not Started` |
| `GET/PUT /api/app/playbooks` | Interactive event & seasonal playbooks stored in Tenant Drive `/04_Playbooks/` | MVP-2 | `Not Started` |
| `POST /api/app/field-reports` | Mobile-optimized quick field report (text + photo + Sec. 11 notice → Drive + email alert) | MVP-3 | `Not Started` |
| `GET /api/app/bi/vendors` | Structured vendor & budget cost-history ledger (cross-year BI queries) | MVP-4 | `Not Started` |
