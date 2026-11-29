import json
from datetime import datetime, timezone
from .config import MARKDOWN_DIR, ORIGINALS_DIR
from .db import get_conn
from .services.rag import index_document


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


PRESET_CLASSIFICATIONS = [
    {
        "id": "cls_doc_type",
        "key": "doc_type",
        "label_en": "Document Type",
        "label_he": "סוג מסמך",
        "field_type": "enum",
        "options": [
            "Formal Protocol",
            "Report",
            "Meeting Transcription",
            "Correspondence",
            "Policy / Procedure",
            "Budget / Financial",
        ],
        "instruction_prompt": "Identify the formal document category (e.g., Formal Protocol, Report, Meeting Transcription, Correspondence, Policy, Budget).",
        "required": True,
        "sort_order": 1,
    },
    {
        "id": "cls_org_unit",
        "key": "org_unit",
        "label_en": "Org Unit",
        "label_he": "יחידה / ועדה",
        "field_type": "enum",
        "options": [
            "Management / Executive Committee",
            "Infrastructure & Engineering",
            "Finance",
            "Community & Culture",
            "Education",
            "General Assembly",
        ],
        "instruction_prompt": "Determine which organizational unit, committee, or department authored or owns this document.",
        "required": True,
        "sort_order": 2,
    },
    {
        "id": "cls_project_name",
        "key": "project_name",
        "label_en": "Project Name",
        "label_he": "שם פרויקט",
        "field_type": "text",
        "options": [],
        "instruction_prompt": "Extract the specific project, initiative, or program name discussed in the document.",
        "required": False,
        "sort_order": 3,
    },
    {
        "id": "cls_subject",
        "key": "subject",
        "label_en": "Subject",
        "label_he": "נושא",
        "field_type": "text",
        "options": [],
        "instruction_prompt": "Summarize the main subject of the document in 3-7 words.",
        "required": True,
        "sort_order": 4,
    },
    {
        "id": "cls_document_date",
        "key": "document_date",
        "label_en": "Document Date",
        "label_he": "תאריך מסמך",
        "field_type": "date",
        "options": [],
        "instruction_prompt": "Extract the primary effective date or meeting date in YYYY-MM-DD format.",
        "required": False,
        "sort_order": 5,
    },
]

PRESET_TEMPLATES = [
    {
        "id": "tpl_mgmt_protocol",
        "name": "Management Meeting Protocol",
        "name_he": "פרוטוקול ישיבת הנהלה",
        "description": "Generates a formal management meeting protocol (attendance, agenda, decisions table, action items) from a meeting transcription.",
        "description_he": "מפיק פרוטוקול ישיבת הנהלה רשמי (נוכחים, סדר יום, טבלת החלטות ומשימות) מתוך תמלול ישיבה.",
        "variables": [
            {
                "key": "transcript_doc_id",
                "label_en": "Meeting Transcription Document",
                "label_he": "מסמך תמלול הישיבה",
                "var_type": "document_picker",
                "filter_doc_type": "Meeting Transcription",
                "required": True,
                "default_value": "",
            },
            {
                "key": "meeting_date",
                "label_en": "Meeting Date",
                "label_he": "תאריך הישיבה",
                "var_type": "date",
                "required": True,
                "default_value": "2026-10-15",
            },
            {
                "key": "chairperson",
                "label_en": "Chairperson",
                "label_he": "יו\"ר הישיבה",
                "var_type": "text",
                "required": True,
                "default_value": "David Levi",
            },
            {
                "key": "attendees",
                "label_en": "Attendees",
                "label_he": "רשימת נוכחים",
                "var_type": "textarea",
                "required": True,
                "default_value": "David Levi, Michal Cohen, Yossi Mizrahi, Dana Shapira",
            },
            {
                "key": "output_language",
                "label_en": "Output Language",
                "label_he": "שפת הפלט",
                "var_type": "select",
                "options": ["en", "he"],
                "required": True,
                "default_value": "en",
            },
        ],
        "prompt_template": (
            "Draft a formal **Management Meeting Protocol** in language `{{output_language}}`.\n"
            "Include:\n"
            "1. Formal Header (Date: {{meeting_date}}, Chairperson: {{chairperson}}, Attendees: {{attendees}})\n"
            "2. Agenda & Key Discussion Points grounded strictly in the transcription\n"
            "3. Decisions & Action Items Markdown Table (Decision | Owner | Target Date)\n"
            "4. Closing & Next Meeting note."
        ),
        "default_source_filters": {},
        "output_classification": {
            "doc_type": "Formal Protocol",
            "org_unit": "Management / Executive Committee",
        },
    },
    {
        "id": "tpl_resident_letter",
        "name": "Letter to Village Inhabitants — Period Achievements",
        "name_he": "מכתב לתושבים — סיכום פעילות והישגים",
        "description": "Synthesizes reports and protocols from a selected period into a clear, community-friendly letter highlighting council achievements.",
        "description_he": "מאחד דוחות ופרוטוקולים מתקופה מוגדרת למכתב קהילתי לתושבים המציג את הישגי הוועד והארגון.",
        "variables": [
            {
                "key": "period_label",
                "label_en": "Period Label",
                "label_he": "תיאור התקופה",
                "var_type": "text",
                "required": True,
                "default_value": "Q3 2026",
            },
            {
                "key": "date_from",
                "label_en": "From Date",
                "label_he": "מתאריך",
                "var_type": "date",
                "required": False,
                "default_value": "2026-07-01",
            },
            {
                "key": "date_to",
                "label_en": "To Date",
                "label_he": "עד תאריך",
                "var_type": "date",
                "required": False,
                "default_value": "2026-10-30",
            },
            {
                "key": "tone",
                "label_en": "Tone",
                "label_he": "סגנון כתיבה",
                "var_type": "select",
                "options": ["Warm & Community-focused", "Formal & Concise"],
                "required": True,
                "default_value": "Warm & Community-focused",
            },
            {
                "key": "output_language",
                "label_en": "Output Language",
                "label_he": "שפת הפלט",
                "var_type": "select",
                "options": ["en", "he"],
                "required": True,
                "default_value": "en",
            },
        ],
        "prompt_template": (
            "Write a **Letter to Village Inhabitants** summarizing organizational/council achievements for **{{period_label}}** "
            "(between {{date_from}} and {{date_to}}) in language `{{output_language}}` with a `{{tone}}` tone.\n"
            "Group achievements clearly by area (Infrastructure, Community & Culture, Management), cite source documents [1], [2], "
            "and conclude with upcoming priorities."
        ),
        "default_source_filters": {"doc_type": ["Report", "Formal Protocol"]},
        "output_classification": {
            "doc_type": "Correspondence",
            "org_unit": "Management / Executive Committee",
        },
    },
]

SAMPLE_DOCS = [
    {
        "id": "sample_transcript_oct2026",
        "title": "Management Committee Meeting Transcript — Oct 2026",
        "filename": "mgmt_transcript_oct2026.md",
        "language": "en",
        "classification": {
            "doc_type": "Meeting Transcription",
            "org_unit": "Management / Executive Committee",
            "project_name": "Infrastructure Upgrade 2026",
            "subject": "Water Main & Community Center Approval",
            "document_date": "2026-10-15",
        },
        "content": """# Management Committee Meeting Transcript — Oct 15, 2026

**Chair:** David Levi  
**Participants:** David Levi, Michal Cohen (Finance), Yossi Mizrahi (Infrastructure), Dana Shapira (Community)

## 1. Water Network Upgrade — Phase 2
- **Yossi Mizrahi:** Phase 2 of the main water pipe replacement on HaZayit Street is ready for tender. Estimated cost is 420,000 ILS, within the approved 2026 infrastructure reserve.
- **Michal Cohen:** Budget reserve confirmed. Recommends approving the tender release by November 1, 2026.
- **Decision:** Unanimously approved releasing the HaZayit Street water pipe tender (Owner: Yossi Mizrahi, Target: 2026-11-01).

## 2. Community Center Renovation & Shade Structures
- **Dana Shapira:** The acoustic panels in the main hall are installed. Residents requested an additional shade pergola for the youth courtyard.
- **David Levi:** Let's allocate 65,000 ILS from the Community Capital Fund and complete installation before winter rains.
- **Decision:** Approved 65,000 ILS for the youth courtyard shade pergola (Owner: Dana Shapira, Target: 2026-11-20).

## 3. Quarterly Resident Newsletter
- **David Levi:** Please compile all Q3 achievements from Infrastructure and Community for the upcoming Letter to Village Inhabitants.
""",
    },
    {
        "id": "sample_infra_q3",
        "title": "Q3 2026 Infrastructure & Engineering Progress Report",
        "filename": "infra_q3_report_2026.md",
        "language": "en",
        "classification": {
            "doc_type": "Report",
            "org_unit": "Infrastructure & Engineering",
            "project_name": "Infrastructure Upgrade 2026",
            "subject": "Q3 LED Lighting and Road Safety Works",
            "document_date": "2026-09-28",
        },
        "content": """# Q3 2026 Infrastructure & Engineering Progress Report

## Completed Works
- **LED Streetlight Conversion:** Replaced 84 legacy streetlamps with energy-efficient LED fixtures across the northern neighborhood, reducing night electricity consumption by 38%.
- **School Crosswalk Safety:** Installed solar-powered flashing beacons and repainted pedestrian crossings near the elementary school.
- **Drainage Maintenance:** Cleared 14 stormwater catch basins ahead of the winter season.

## Upcoming in Q4
- Release tender for Phase 2 water main replacement on HaZayit Street.
""",
    },
    {
        "id": "sample_community_q3_he",
        "title": "דוח פעילות קהילה ותרבות — רבעון 3 (2026)",
        "filename": "community_q3_report_2026_he.md",
        "language": "he",
        "classification": {
            "doc_type": "Report",
            "org_unit": "Community & Culture",
            "project_name": "Community Center Renovation",
            "subject": "אירועי קיץ ושיפוץ המרכז הקהילתי",
            "document_date": "2026-09-30",
        },
        "content": """# דוח פעילות קהילה ותרבות — רבעון 3 (2026)

## הישגים עיקריים
- **חגיגות סוף הקיץ:** מעל 450 תושבים השתתפו בערב הקהילה השנתי במדשאה המרכזית.
- **שיפוץ המרכז הקהילתי:** הושלמה התקנת לוחות אקוסטיים באולם המרכזי וציוד חדש לחדר הנוער.
- **סדנאות גיל הזהב:** נפתחו 3 חוגים חדשים לגמלאים בשיתוף המתנדבים המקומיים.
""",
    },
]


def seed_initial_data() -> None:
    now = _now_iso()
    with get_conn() as conn:
        cls_count = conn.execute("SELECT COUNT(*) FROM classification_fields").fetchone()[0]
        if cls_count == 0:
            for f in PRESET_CLASSIFICATIONS:
                conn.execute(
                    """
                    INSERT INTO classification_fields
                    (id, key, label_en, label_he, field_type, options_json, instruction_prompt, required, sort_order)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f["id"],
                        f["key"],
                        f["label_en"],
                        f["label_he"],
                        f["field_type"],
                        json.dumps(f["options"], ensure_ascii=False),
                        f["instruction_prompt"],
                        1 if f["required"] else 0,
                        f["sort_order"],
                    ),
                )

        tpl_count = conn.execute("SELECT COUNT(*) FROM report_templates").fetchone()[0]
        if tpl_count == 0:
            for t in PRESET_TEMPLATES:
                conn.execute(
                    """
                    INSERT INTO report_templates
                    (id, name, name_he, description, description_he, variables_json, prompt_template, default_source_filters_json, output_classification_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        t["id"],
                        t["name"],
                        t["name_he"],
                        t["description"],
                        t["description_he"],
                        json.dumps(t["variables"], ensure_ascii=False),
                        t["prompt_template"],
                        json.dumps(t["default_source_filters"], ensure_ascii=False),
                        json.dumps(t["output_classification"], ensure_ascii=False),
                        now,
                    ),
                )

        doc_count = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        if doc_count == 0:
            for d in SAMPLE_DOCS:
                orig_path = ORIGINALS_DIR / f"{d['id']}_{d['filename']}"
                md_path = MARKDOWN_DIR / f"{d['id']}.md"
                orig_path.write_text(d["content"], encoding="utf-8")
                md_path.write_text(d["content"], encoding="utf-8")
                conn.execute(
                    """
                    INSERT INTO documents
                    (id, title, original_filename, original_path, external_url, mime_type, file_size, markdown_path, classification_json, classification_rationale, classification_status, language, chunk_count, created_at, updated_at)
                    VALUES (?, ?, ?, ?, NULL, 'text/markdown', ?, ?, ?, 'Seeded sample document', 'verified', ?, 0, ?, ?)
                    """,
                    (
                        d["id"],
                        d["title"],
                        d["filename"],
                        str(orig_path),
                        len(d["content"].encode("utf-8")),
                        str(md_path),
                        json.dumps(d["classification"], ensure_ascii=False),
                        d["language"],
                        now,
                        now,
                    ),
                )

    # Index sample docs into RAG outside the transaction
    for d in SAMPLE_DOCS:
        with get_conn() as conn:
            row = conn.execute("SELECT chunk_count FROM documents WHERE id = ?", (d["id"],)).fetchone()
            if row and row["chunk_count"] == 0:
                index_document(d["id"], d["title"], d["content"], d["classification"])
