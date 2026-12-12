# 04 — Responsive UI/UX Specification (3 Consoles + IS 5568 AA)

> **Doc Status:** `Implemented (Phase 0)` | **Related:** [01-vision-personas-and-scenarios.md](./01-vision-personas-and-scenarios.md) · [`../תוצרים/kfar_maas_committee_os.html`](../תוצרים/kfar_maas_committee_os.html) · [Persona Prototypes Hub](../תוצרים/prototypes/index.html)

---

## 1. Design Principles & Accessibility Baseline (IS 5568 / WCAG 2.0 AA)

Inspired by the warm, legible, zero-friction aesthetic of `kfar_maas_committee_os.html`:
- **RTL-First Hebrew (`dir="rtl"`):** Default for Tenant Admin and Tenant User apps with instant LTR English toggle; bilingual System Admin console.
- **Desktop-Primary, Mobile-Usable:** Rich multi-column layouts and data tables on desktop (`>=1024px`); automatic transformation to **stacked readable cards**, **Updates-first ordering**, and **one-tap field reporting/messaging** on mobile (`<768px`).
- **IS 5568 AA Compliance:**
  - Color contrast `>=4.5:1` in both Light and Dark themes.
  - Minimum `44px × 44px` interactive touch targets (`btn`, `nav-tab`, `chip-btn`, checkboxes).
  - Full keyboard focus visibility (`outline: 3px solid var(--primary)`), skip-to-content link, semantic `<header>`, `<nav>`, `<main>`, `<footer>`, and `aria-modal` dialogs.
  - Dedicated **Accessibility Statement & Coordinator link** in the footer of every Tenant App.
- **Persistent Trust & Custody Footer:** Every Tenant screen displays a clear banner confirming data resides exclusively in the tenant's Google Drive, alongside their legal entity badge (`ועד מקומי` / `אגודה שיתופית` / etc.) and statutory compliance status.

---

## 2. Navigation & Surface Map

```mermaid
flowchart TD
    LOGIN["Login Portal (/login — Email OTP / System Admin OAuth)"]

    subgraph SA["System Admin Console (/sys)"]
        direction TB
        SA1["Tenants Directory & Onboarding"]
        SA2["Skill Pack Studio & Assignments"]
        SA3["Usage Telemetry & Sync Health"]
        SA4["Reg. 15 Compliance Reports"]
    end

    subgraph TA["Tenant Admin Console (/admin)"]
        direction TB
        TA1["Google Drive, Gmail & Gemini BYOK"]
        TA2["Users, Roles & Closed-Door RBAC"]
        TA3["Email Studio (OTP, Inbound Rules, Outbound)"]
        TA4["Tenant Custom Skills & Calendar"]
        TA5["Compliance Profile & Audit Logs"]
    end

    subgraph TU["Tenant User App (/app)"]
        direction TB
        TU1["Dashboard, KPIs & Seasonal Compass"]
        TU2["Ask the Archive (RAG + Citations)"]
        TU3["Reports by Request (Skill Runner)"]
        TU4["7 Domains & Budget/Vendors BI"]
        TU5["Protocols, Playbooks & Drive Upload"]
        TU6["Mobile Updates & Field Reporting"]
    end

    LOGIN --> SA
    LOGIN --> TA
    LOGIN --> TU
```

### Interactive HTML Prototypes (Zero-Dependency Offline Review)
All 5 self-contained prototypes in `../תוצרים/prototypes/` implement Hebrew RTL / English LTR switching, Light / Dark themes, and IS 5568 (WCAG 2.0 AA) accessibility guidelines with zero external dependencies:

| Prototype File | Target Route | Key Demonstrated Flows |
| :--- | :--- | :--- |
| [`index.html`](../תוצרים/prototypes/index.html) | `/` | Persona entry hub linking Login, System Admin, Tenant Admin, and Tenant User (Desktop & Mobile) prototypes + legacy Phase 0 reference |
| [`login_portal.html`](../תוצרים/prototypes/login_portal.html) | `/login` | Passwordless Email OTP login, System Admin OAuth/MFA entry, and Dual-Hat legal entity selection |
| [`system_admin_console.html`](../תוצרים/prototypes/system_admin_console.html) | `/sys` | Multi-tenant directory, 3-step tenant onboarding wizard, Skill Pack Studio, non-PII telemetry under Zero-Content Lock, and Reg. 15 compliance |
| [`tenant_admin_console.html`](../תוצרים/prototypes/tenant_admin_console.html) | `/admin` | Google Drive/Gmail & Gemini BYOK connections, Closed-Door RBAC, Gmail routing rules, Tenant Custom Skills, and Amendment 13 compliance profile |
| [`tenant_user_app.html`](../תוצרים/prototypes/tenant_user_app.html) | `/app` (Desktop & Mobile) | Dual-Hat entity switcher, role-based access previews, RAG archive Q&A, Reports by Request with Anti-Defamation guardrails, direct Drive upload, and mobile field reporting |

---

## 3. Console 1: System Admin Console (`/sys`)

| Screen | Key Components & Actions | Primary Persona |
| :--- | :--- | :--- |
| **Tenants Overview** | Searchable table of all tenants: Name, `entity_type` badge, Regional Council, Status (`onboarding` / `active` / `suspended`), Google Sync Health pill, Gemini Key Mode (`BYOK` / `System Fallback`), Active Users, Docs Count (metadata only). Quick actions: **+ New Tenant**, **Suspend / Activate**, **Assign Skill Packs**. | System Admin |
| **Tenant Onboarding Wizard** | Step 1: Entity details (`name_he`, `slug`, `entity_type`, `regional_council`). Step 2: Assign initial System Skill Packs (auto-suggested by `entity_type`). Step 3: Set Gemini Fallback policy & initial Tenant Admin email → generates invite link. | System Admin |
| **Skill Pack Studio** | Create/edit versioned Skill Packs (e.g., *Vanilla Moshav v1.0*, *Cooperative Association v1.0*, *Vaad Bayit v1.0*). Author prompt templates, variable schemas, default domain filters, output format (`Google Doc` / `Accessible PDF`), and public-guardrail toggle. Matrix view to assign packs to tenants. | System Admin |
| **Usage Telemetry & Health** | Non-PII charts: Daily active tenants, top-used skills, total queries/reports generated, BYOK vs. Fallback token volume, OTP delivery success rate, Gmail rule sync errors. **Explicit Zero-Content Lock:** no UI path exists to browse tenant files. | System Admin |
| **Compliance & Reg. 15 Desk** | One-click **Annual Regulation 15 Vendor Compliance Report** generator per tenant; system-wide breach incident log. | System Admin |

---

## 4. Console 2: Tenant Admin Console (`/admin`)

| Screen | Key Components & Actions | Primary Persona |
| :--- | :--- | :--- |
| **Connections Hub (Google & Gemini)** | One-click **"Connect Google Account"** OAuth status card showing connected email (`Retail` or `Workspace`), Drive root folder link (`Open in Google Drive ↗`), last sync timestamp, and **"Re-sync Index"** button. **Gemini API Key** panel with masked input, **"Test Connection (`gemini-4-hydrogen`)"** button, and current model selector. | Tenant Admin |
| **Users & RBAC Matrix** | Invite user by email, assign Role (`Tenant Admin`, `Secretary`, `Treasurer`, `Domain Lead`, `Member`, `Auditor`), pick allowed Domains (`All` or subset), toggle `Can Upload`, `Can Run Reports`, `Can View Closed-Door`, `Can Send Outbound`. Shows last login, MFA status, and Security Awareness "Read & Sign" badge. | Tenant Admin |
| **Email Routing Studio** | 3 clean tabs: **(1) OTP Mailbox** (select connected email or Send-As alias + "Send Test OTP" button + DMARC/SPF health badge); **(2) Inbound Gmail Archiving Rules** (rule builder: Sender / Subject / Gmail Label / Attachments-only → Target Domain, Sensitivity, Retention Class, Notify recipient + "Test Rule" & "Sync Now"); **(3) Outbound Notifications & Reports** (sender mailbox, monthly seasonal digest schedule, Anti-Defamation pre-send guardrail toggle). | Tenant Admin |
| **Skills & Calendar Studio** | View all **Assigned System Skills** (read-only badge, toggle visible/hidden, or click **"Customize Copy"**). Create **Tenant Custom Skills** saved directly to Tenant Drive `/05_Tenant_Skills/`. Customize the 12-month **Seasonal Compass** & recurring event playbooks. | Tenant Admin |
| **Compliance & Audit Logs** | Security Level indicator (locked `Medium` for Public Bodies; Basic-Level `<=10` users documentation form for private entities), DPO contact fields, Accessibility Coordinator & Statement editor, Section 11 Privacy Notice template, Reg. 15 DPA status, Closed-Door AI Gate toggle, and searchable non-PII **Access Audit Log** table. | Tenant Admin |

---

## 5. Console 3: Tenant User App (`/app` — Desktop Primary + Mobile Field/Consumption)

### 5.1 Desktop Layout (`>=1024px`)
Preserves and extends the intuitive 6-tab structure from `kfar_maas_committee_os.html`:
- **Top Bar:** Entity Name + Legal Regime Badge (e.g., `🏡 ועד מקומי כפר מעש`), Dual-Hat Entity Switcher (if user belongs to both Local Committee & Aguda), **+ Upload to Drive** quick button, Print/PDF button, Dark/Light theme toggle, Language toggle (`עב/EN`).
- **Tab 1 — Dashboard & Seasonal Compass (`תמונת מצב והחודש`):**
  - 4 KPI Cards (Approved Annual Budget, Statutory Meetings Tracker e.g. `6/8` with 6-week cadence indicator, Key TABA/Project Status, Tax/Arnona status).
  - Left column: Interactive **12-Month Seasonal Compass** ("מה חשוב החודש?") with statutory deadlines & action checklists.
  - Right column: **Active Open Updates & Notifications Feed** with priority pills (`דחוף`, `בתהליך`, `מעקב מועצה`).
- **Tab 2 — Ask the Archive (`שאל את הארכיון`):**
  - Search/question bar + one-click **Preset Q&A Chips** (from System/Tenant Skills).
  - Grounded answer card with clickable **Source Citation Badges** opening the **Source Reader Modal** (streaming Markdown preview from Tenant Drive + direct `Open Original in Google Drive ↗` link).
- **Tab 3 — Reports by Request (`דוחות לפי בקשה`):**
  - Selector grid of assigned **System Skills** + **Tenant Custom Skills** (e.g., Resident Achievements, Challenges Analysis, Topic Summary, Activists Map, TABA Overview, Election Handover Pack).
  - Variable input form → generates report → displays **Anti-Defamation & Privacy Pre-Send Check** banner (green/amber) → actions: **Save to Google Docs (Tenant Drive)**, **Export Accessible PDF**, **Email to Committee**.
- **Tab 4 — Activity Domains (`חתכי פעילות`):**
  - Filterable domain pills (Security, Infrastructure, TABA, Budget, Community, Education/Youth, Gardening) + rich decision/status cards.
- **Tab 5 — Budget & Vendors BI (`תקציב וספקים`):**
  - Income/utilization progress bars, Arnona/tax request tracker, and filterable **Vendors & Cost History Table** (cross-year comparisons in MVP-4).
- **Tab 6 — Protocols, Playbooks & Upload (`פרוטוקולים ותבניות`):**
  - Searchable document archive (showing `public` / `internal` / `closed_door` badges and `🔒 Permanent Archive` lock icons), drag-and-drop **Direct Upload to Tenant Drive** modal (with sensitivity & domain tagging), and interactive **Event Playbook Checklists** (Hanukkah, Memorial Day, Fire Season).

### 5.2 Mobile Experience (`<768px` — Consumption, Notifications & Field Messaging)
Designed specifically for volunteer committee members on the go:
- **Reordered Home Screen:** **Open Updates & Notifications Feed** renders **first** above the Seasonal Compass; KPIs collapse cleanly into a swipeable/single-column stack.
- **No Horizontal Tables:** Every table (Vendors, Protocols, Audit Logs) transforms into clean, high-contrast **stacked mobile cards**.
- **Bottom Action Bar (Mobile Only):** 4 thumb-friendly (`>=48px`) buttons: `עדכונים` (Updates), `שאל` (Quick Ask), `דוחות` (Read Reports), and **`+ דיווח שטח` (Quick Field Report / Message)**.
- **Quick Field Report / Message Composer (Mobile & Desktop):**
  - Snap/attach photo + short Hebrew/English note + pick Domain + optional "Notify Domain Lead / Council 106".
  - Displays the tenant's **Section 11 Privacy Notice** footer.
  - Saves photo + structured note directly into Tenant Drive `/01_Documents/<Year>/Field_Reports/` and sends an instant notification email via the Tenant's outbound mailbox.
- **Notification & Report Messages Inbox:** Lightweight feed showing incoming seasonal reminders, compliance alerts (e.g., "42h meeting notice due"), and newly shared reports with one-tap read/acknowledge.
