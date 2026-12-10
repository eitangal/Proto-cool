# 06 — Creative Feature Ideas & Living Backlog

> **Doc Status:** `Active Living Backlog` | **Related:** [05-roadmap-and-status.md](./05-roadmap-and-status.md)  
> *Rule: Continuously append new ideas discovered during pilot feedback, legal reviews, and development. Promote items into `05-roadmap-and-status.md` when scheduled.*

---

## Priority Legend
- **P0 (High-Impact Differentiator):** Directly drives sales, legal compliance, or election-cycle adoption.
- **P1 (Strong Multiplier):** Saves volunteer hours or deepens institutional memory.
- **P2 (Future Expansion):** Ecosystem integrations & adjacent markets.

---

## 1. Governance, Compliance & Legal Differentiators

| ID | Idea | Description & Value | Target Phase | Priority | Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **BL-01** | **Election Handover Pack (`חבילת חפיפה לוועד נכנס`)** | One-click Skill that compiles open legal/TABA cases, active vendor contracts & renewal dates, 12-month seasonal calendar, pending council commitments, and key contacts into a polished Google Doc in Tenant Drive. Directly aligned with the upcoming regional elections GTM window. | MVP-4 | **P0** | `Backlog` |
| **BL-02** | **Closed-Door Auto-Redactor (`הפרדת דלתיים סגורות`)** | When uploading a protocol or transcript, AI detects personal salaries, welfare cases, ID numbers, and individual debts, proposing a split into (a) full internal protocol in `_Closed_Door_Restricted/` and (b) redacted public/FOI-ready copy. | MVP-3 | **P0** | `Backlog` |
| **BL-03** | **Anti-Defamation & Debtor-Shaming Pre-Send Shield** | Scans every outgoing email digest, resident update, or exported report for named debtor lists, personal IDs, or accusatory claims without factual protocol citations — protecting volunteer committees from 25k–140k NIS defamation/privacy suits. | MVP-3 | **P0** | `Scheduled (MVP-3)` |
| **BL-04** | **Entity-Aware Statutory Watchdogs** | Automated email reminders tuned to `entity_type`: Local Committee (1 meeting/6 wks, 42h notice incl. council rep, 7d protocol dispatch, Oct 1 budget); Aguda (Aug 31 audited report, Sep 30 AGM); Amuta (Jun 30 Registrar); Vaad Bayit (6-month financial report). | MVP-3 | **P0** | `Scheduled (MVP-3)` |
| **BL-05** | **FOI & Member Inspection SLA Desk** | Tracks incoming Freedom of Information requests (30-day + extension timer, auto-calculates statutory fees: 20 NIS + 30 NIS/hr from hr 4 + 0.20 NIS/page) and Aguda 7-day protocol inspection requests, assembling redacted Drive bundles. | MVP-4 | **P1** | `Backlog` |
| **BL-06** | **Regulation 15 One-Click Annual Compliance Report** | System Admin generates an annual PDF/MD compliance report for each tenant's DPO summarizing zero-custody verification, access audit stats, and security controls as required by Privacy Security Reg. 15. | MVP-4 | **P0** | `Scheduled (MVP-4)` |

---

## 2. Volunteer Productivity & Institutional Memory

| ID | Idea | Description & Value | Target Phase | Priority | Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **BL-07** | **Voice-to-Protocol Assistant (`gemini-3.5-transcribe`)** | Secretary uploads an open-meeting audio recording (or mobile voice memo) → Hebrew speaker-diarized transcript + structured protocol draft (attendees, motions, votes, budget items, action owners) saved straight to Tenant Drive (gated by DPA/DPO check for sensitive items). | MVP-3/4 | **P0** | `Backlog` |
| **BL-08** | **Vendor Price-Spike & Contract Renewal Radar** | Automatically parses quotes/invoices arriving via Gmail or UI, compares unit prices across years ("How much did chairs or gardening cost in 2023 vs. 2026?"), flags above-CPI hikes, and sends alerts 60 days before contract auto-renewal. | MVP-4 | **P0** | `Scheduled (MVP-4)` |
| **BL-09** | **Email-Forward "Magic Drop" (`vaad+archive@`)** | Volunteers forward any PDF, council email, or contractor quote to a designated alias/label → system auto-classifies domain, saves to Tenant Drive, indexes it, and replies with a confirmation link. | MVP-3 | **P1** | `Backlog` |
| **BL-10** | **Mobile Field-to-Archive Loop (Photo + Geo + Alert)** | Committee member walking the village snaps a photo of a drainage issue or damaged sign → saves to Tenant Drive `Field_Reports/` with Section 11 privacy footer → emails Domain Lead or formats a ready-to-send Regional Council 106 ticket. | MVP-3 | **P0** | `Scheduled (MVP-3)` |
| **BL-11** | **Decision-to-Action-Item Tracker (`מעקב החלטות`)** | Automatically extracts commitments from every uploaded protocol (`Decision`, `Owner`, `Budget Line`, `Due Date`), preventing agenda items from slipping between meetings (directly solving a weakness found in Kfar Maas's 28.04.2026 protocol). | MVP-2/3 | **P1** | `Backlog` |
| **BL-12** | **Tenant Google Apps Script Zero-Scope Bridge** | Optional lightweight Google Apps Script installed by Tenant Admin in their own Google account to push labeled Gmail attachments to a webhook — offering an alternative for tenants who want minimal OAuth scopes on retail Gmail. | MVP-4 | **P1** | `Backlog` |

---

## 3. Ecosystem & Market Expansion

| ID | Idea | Description & Value | Target Phase | Priority | Status |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **BL-13** | **Accounting ERP Read-Only Bridges (`Topic` / `Kamplus` / `Hashavshevet`)** | Standard CSV/Excel budget-vs-actual importer so committees using `Topic` or `Kamplus` for bookkeeping can drop quarterly exports into Drive and immediately unlock CommitteeOS AI BI & variance alerts. | MVP-4+ | **P1** | `Backlog` |
| **BL-14** | **Resident Transparency Micro-Portal (Read-Only, IS 5568 AA)** | Optional public-facing page generated purely from `sensitivity=public` approved digests & protocols (never touching `internal` or `closed_door` docs), helping Local Committees meet proactive publication duties effortlessly. | Post-MVP | **P2** | `Backlog` |
| **BL-15** | **Cooperative Association Reg. 11 Digital Voting Module** | Compliant digital voting helper for Cooperative Associations (identity verification, double-vote prevention, secret ballot separation, spouse-only proxy check per Aug 2025 rule). | Post-MVP | **P2** | `Backlog` |
| **BL-16** | **WhatsApp One-Way Official Announcement Formatter** | Generates legally vetted, factual, emoji-structured Hebrew WhatsApp announcements from approved committee decisions (encouraging one-way broadcast channels rather than unmoderated group debates). | MVP-3/4 | **P2** | `Backlog` |
