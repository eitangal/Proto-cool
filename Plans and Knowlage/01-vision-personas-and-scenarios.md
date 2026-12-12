# 01 — Vision, Personas, Entity Types & Usage Scenarios

> **Doc Status:** `Implemented (Phase 0)` | **Related:** [00-PLAN-INDEX.md](./00-PLAN-INDEX.md) · [02-architecture-custody-and-compliance.md](./02-architecture-custody-and-compliance.md)

---

## 1. Product Vision & Strategic Wedge

Israeli local committees (*ועדים מקומיים* across **54 regional councils** encompassing **1,200+ rural settlements**), cooperative associations (*אגודות שיתופיות*), residents' associations (*עמותות תושבים*), and house committees (*ועדי בתים*) face a structural governance crisis:

1. **Institutional Amnesia:** Volunteer committee members rotate every election cycle (~5 years), while regional council staff (mayors, engineers, treasurers) turn over even faster. Crucial knowledge — 10-year TABA/planning battles, vendor pricing history, event safety playbooks, and legal commitments — lives only in personal email inboxes, WhatsApp threads, and volunteers' heads.
2. **Severe Regulatory-Operational Gap:** Under Israeli public law and **Privacy Protection Law Amendment 13 (Aug 2025)**, a volunteer Local Committee is legally a **Public Body** (*רשות מקומית / גוף ציבורי*) subject to Freedom of Information, Public Tenders, Archives Law permanent retention, IS 5568 AA digital accessibility, mandatory DPO appointment, and Medium-level information security — yet in practice receives little or no dedicated IT support from the regional council, and **no direct government IT subsidies exist** for local committees (all public digital/cyber funding flows to regional councils and regional clusters via *MuniSites*, Municipal *SOC*, *Mashkal* framework tenders, and shared Cluster CIO/CISO/DPO services, while cooperative associations rely on regional economic organizations/*Meshek* "service bureaus" — see [`07`](./07-google-consumer-terms-vs-israeli-law.md) and [`08`](./08-licensing-cost-profiles-and-alternatives.md)).
3. **Data Sovereignty Fear:** Committees refuse to hand over sensitive protocols, legal opinions, and resident records to opaque third-party SaaS clouds where vendor lock-in threatens permanent archival access.

### The CommitteeOS Solution ("Vanilla" Multi-Tenant BYO-Google SaaS)
- **Zero-Custody Architecture:** The software runs as a centrally managed SaaS on the Admin GCP account, while **100% of every tenant's documents, indexes, reports, and email flows live exclusively inside the tenant's own Google Account** (Retail `@gmail.com` or Google Workspace) and run on their **own Gemini API key** (when provided).
- **Non-Compete Market Wedge:** Rather than competing head-on with heavy municipal ERP/accounting suites (`ONE City`, `EPR`, `Topic`, `Kamplus`, `Priority`), CommitteeOS sits cleanly as the **AI Institutional Memory, Governance, Compliance & BI Layer** on top of the committee's own Google Drive & Gmail — complementing existing accounting tools with clean export/import bridges.
- **Commercial Model (from Dec 2026 Strategy Notes):** ~12,000 NIS one-time onboarding (including 3 months guided setup & protocol ingestion) + ~1,000–1,500 NIS/month ongoing SaaS subscription (~20+ committees for sustainable unit economics), timed to be production-ready ahead of the upcoming regional council elections (~1.5 years).

---

## 2. Supported Legal Entity Types ("Two Hats, Two Books")

Per [`ממשל, רגולציה ומידע ביישובים וועדים.md`](./ממשל,%20רגולציה%20ומידע%20ביישובים%20וועדים.md), each tenant is provisioned with an explicit `entity_type` that drives its default **System Skill Pack**, **Compliance Calendar**, **Security Level**, and **Retention Rules**:

| `entity_type` | Hebrew Name | Legal Regime | Default Security Level (Amend. 13) | Key Statutory Rules |
| :--- | :--- | :--- | :--- | :--- |
| `local_committee` | ועד מקומי | Public-Administrative (Regional Councils Order, Sec. 90) | **Medium** (mandatory DPO, no `<=10` exemption) | Min 1 meeting / 6 wks (8/yr excl. Nissan/Tishrei); 42h notice; 7d protocol dispatch; Budget due **Oct 1**; FOI 30d SLA; Permanent protocol retention |
| `cooperative_association` | אגודה שיתופית | Private-Corporate (Coop Societies Ordinance) | **Basic** (if `<=10` authorized users & documented) or **Medium** | Audited report by **Aug 31**; AGM by **Sep 30**; Member inspection **7d SLA**; Reg. 11 digital voting; Proxy limited to spouse |
| `amuta` | עמותת תושבים | Private Non-Profit (Amutot Law 1980) | **Basic** (`<=10` users) or **Medium** | Annual Registrar filing by **Jun 30**; CPA mandatory > 1.38M NIS; Dual signatories; Strict liability for unsigned protocols |
| `house_committee` | ועד בית | Property Law (Sec. 58–71, Standard Bylaws) | **Basic** (`<=10` users) or **Medium** | Annual AGM (<=15 months); 4d notice; **Decision Book** (`ספר החלטות`); Financial report every **6 months**; Dedicated building bank account |
| `small_council` | מועצה מקומית / אזורית קטנה | Public-Administrative (Local Councils Ordinance) | **Medium / High** (mandatory DPO) | Publish plenum protocols within **2 business days** + audio/transcripts; Quarterly execution reports; Full IS 5568 AA |

> **Architectural Rule ("זהות ועדים"):** Even when the same volunteers serve on both a village's Local Committee and its Cooperative Association, the two entities **must** be created as **two separate Tenants** (two isolated Google Drive roots and protocol books). Authorized dual-hatted users get a clean **Entity Switcher** in the UI with a clear visual badge showing which legal hat they are currently wearing.

---

## 3. Personas & Access Surfaces

### Persona A: System Admin (SaaS Operator)
- **Who:** Eitan / SaaS operations & support desk team.
- **Goals:** Onboard new settlements in minutes, curate and version domain-expert **System Skill Packs** (the core competitive know-how moat), assign packs to tenants, monitor tenant sync/OTP health and non-PII usage metrics, enforce subscription suspension cleanly, and issue annual Regulation 15 compliance reports.
- **Strict Boundary:** Can **never** view, read, search, or download any tenant document, email content, or generated report.

### Persona B: Tenant Admin (Committee Chair / Secretary / Treasurer)
- **Who:** Volunteer Chair (e.g., Avi), Committee Secretary (e.g., Michal), or Treasurer (e.g., Amir).
- **Goals:** Connect the committee's Google Account (Retail Gmail or Workspace) and Gemini API key; invite committee members and domain leads with granular roles; designate the OTP sender mailbox, inbound Gmail archiving rules, and outgoing notification/report mailbox; add custom Tenant Skills on top of assigned System Skills; maintain the Compliance Profile (DPO, Accessibility Coordinator, Sec. 11 notice).

### Persona C: Tenant Users (Committee Members, Domain Leads, Volunteers, Auditors)
- **Who:** Elected committee members, portfolio leads (Security, Infrastructure, Education/Youth, Community, Gardening, TABA), council representative, or external auditor (read-only).
- **Primary Device:** **Desktop** for deep reading, protocol review, report generation, budget/vendor comparison, and document uploads.
- **Secondary Device:** **Mobile** for quick consumption (Open Updates feed, Seasonal Compass, asking quick questions during a meeting or field walk), receiving notifications/reports, and submitting **quick field reports/messages** (text + photo) back to the archive and domain lead.

---

## 4. End-to-End Usage Scenarios

### Scenario 1: Zero-Custody Tenant Onboarding (System Admin → Tenant Admin)
1. **System Admin** creates tenant `כפר מעש — ועד מקומי` (`entity_type: local_committee`), assigns the **"Vanilla Moshav Local Committee v1.0"** Skill Pack, and designates `chair@kfar-maas-vaad.org` (or a dedicated `@gmail.com`) as initial Tenant Admin.
2. **Tenant Admin** receives an onboarding link, completes **Google OAuth2** connecting the committee's Google Drive + Gmail, and enters their **Gemini API Key** (testing connectivity with `gemini-4-hydrogen`).
3. System automatically initializes the canonical `CommitteeOS_Archive/` folder hierarchy in the **Tenant's Google Drive**.
4. **Tenant Admin** sets the designated OTP mailbox, invites 6 committee members + 1 secretary + 1 auditor with domain/sensitivity roles, and triggers the initial sync of existing 2026 protocols.

### Scenario 2: Passwordless Tenant Login via Tenant OTP Mailbox
1. A committee member opens `app.committeeos.il/kfar-maas` on desktop or mobile and enters their email address.
2. System verifies the email belongs to an active user of `kfar-maas`, generates a 6-digit single-use OTP (hashed with salt in System DB, 10-minute TTL), and calls Gmail API using the **Tenant's OAuth token** to send the code **from the Tenant's designated OTP mailbox**.
3. User enters the 6-digit code → receives a secure HTTP-only session cookie (Tenant Admins & Public-Body sensitive roles can also require 2FA/TOTP).

### Scenario 3: Automatic Gmail Archiving of a Vendor Quote
1. A gardening contractor ("ירוק לעד") emails a revised monthly quote PDF to the committee's inbox.
2. **Tenant Admin's Inbound Rule** (`subject contains "הצעת מחיר"` OR `label = "ספקים"`) matches the message during sync.
3. System streams the email & attachment in RAM, uploads the raw PDF to Tenant Drive `/01_Documents/2026/Gardening/`, extracts Markdown to `/02_Processed_Markdown/`, updates the Tenant Drive index bundle (`/_system_index/`), and logs a non-PII telemetry event (`doc_ingested`, `source=gmail_rule`, `bytes=245KB`) in System DB.
4. Optional confirmation notification is sent to the Gardening Domain Lead.

### Scenario 4: Preparing for a Committee Meeting ("Ask the Archive" + "Reports by Request")
1. Before a monthly meeting, the Treasurer asks on desktop: *"מה הוחלט מול ירוק לעד בשנה האחרונה ומה הייתה עלות ט״ו בשבט?"*
2. System loads the tenant's ephemeral index from Tenant Drive into RAM, runs RAG via the **Tenant's Gemini API key**, and returns a grounded Hebrew answer with clickable citations opening the exact protocol preview from Tenant Drive.
3. The Chair runs the **"Pre-Meeting Executive Brief"** System Skill (customized with a Tenant Skill for Kfar Maas's 5 Association anchors). The report is saved directly as a native **Google Doc** in Tenant Drive `/03_Reports/` and emailed to all committee members via the Tenant's outbound mailbox.

### Scenario 5: Closed-Door Redaction & Resident Transparency Digest
1. The Secretary uploads a protocol containing both public infrastructure decisions and a closed-door salary discussion.
2. The salary section is tagged `closed_door`. Only users with `can_view_closed_door` see the full internal version.
3. When the Chair generates a **"Quarterly Resident Achievements Digest"** (`הישגי הוועד לתושבים`), the **Anti-Defamation & Privacy Pre-Send Guardrail** automatically strips closed-door content, verifies no named debtor lists or ID numbers appear, and exports an **IS 5568 AA accessible** document ready to share.

### Scenario 6: Mobile Field Report & Notification Loop
1. Walking near Eilat St., a committee member spots a clogged drainage grate.
2. On their phone, they open CommitteeOS (mobile view shows **Open Updates** first), tap **"+ דיווח שטח מהיר"**, snap a photo, write 2 lines, and pick domain `תשתיות` (Infrastructure).
3. The photo and note are uploaded directly to Tenant Drive `/01_Documents/2026/Infrastructure/Field_Reports/`, indexed immediately, and an alert email is sent via the Tenant's outbound mailbox to the Infrastructure Lead (and optionally formatted for the Regional Council 106/CRM).

### Scenario 7: Subscription Suspension / Clean Offboarding
1. If a tenant stops paying or cancels, **System Admin** switches tenant status to `suspended`.
2. SaaS UI access and automated Gmail sync immediately stop, and OAuth tokens are revoked/purged on offboarding.
3. **100% of the committee's raw files, Markdown archives, Google Docs reports, and playbooks remain untouched and readable in their own Google Drive.**
