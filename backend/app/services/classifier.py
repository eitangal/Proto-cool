import json
import re
from typing import Any, Dict, List, Tuple
from ..db import get_conn
from .llm import generate_json


def get_classification_fields() -> List[Dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM classification_fields ORDER BY sort_order ASC, key ASC"
        ).fetchall()
    return [
        {
            "id": r["id"],
            "key": r["key"],
            "label_en": r["label_en"],
            "label_he": r["label_he"],
            "field_type": r["field_type"],
            "options": json.loads(r["options_json"] or "[]"),
            "instruction_prompt": r["instruction_prompt"],
            "required": bool(r["required"]),
            "sort_order": r["sort_order"],
        }
        for r in rows
    ]


def classify_document(title: str, markdown_text: str) -> Tuple[Dict[str, Any], str]:
    """Classify document against preset classification instructions."""
    fields = get_classification_fields()
    if not fields:
        return {}, "No classification fields configured."

    field_specs = []
    for f in fields:
        opts = f" Allowed options: {f['options']}." if f["options"] else ""
        field_specs.append(
            f"- key: `{f['key']}` (type: {f['field_type']}): {f['instruction_prompt']}{opts}"
        )

    prompt = (
        "Classify the following organizational document according to these preset fields:\n"
        + "\n".join(field_specs)
        + f"\n\nDocument Title: {title}\n\nDocument Excerpt:\n{markdown_text[:5000]}\n\n"
        "Return JSON with keys: `values` (object mapping each field key to its value) "
        "and `rationale` (short 1-2 sentence explanation)."
    )

    llm_res = generate_json(
        prompt,
        system_prompt="You are an expert organizational document archivist. Be precise and grounded.",
    )
    if llm_res and isinstance(llm_res.get("values"), dict):
        return llm_res["values"], str(llm_res.get("rationale", "Classified by AI."))

    # Deterministic bilingual heuristic fallback (Demo Mode)
    return _heuristic_classify(title, markdown_text, fields)


def _heuristic_classify(
    title: str, text: str, fields: List[Dict[str, Any]]
) -> Tuple[Dict[str, Any], str]:
    combined = f"{title}\n{text[:3000]}".lower()
    values: Dict[str, Any] = {}
    reasons: List[str] = []

    for f in fields:
        key = f["key"]
        options = f.get("options", [])

        if key == "doc_type":
            if any(k in combined for k in ["תמלול", "transcript", "speaker", "דובר", "הקלטה"]):
                val = "Meeting Transcription"
            elif any(k in combined for k in ["פרוטוקול", "protocol", "החלטות", "agenda", "attendees", "נוכחים"]):
                val = "Formal Protocol"
            elif any(k in combined for k in ["דוח", "דו\"ח", "report", "summary", "סיכום", "רבעוני", "quarterly"]):
                val = "Report"
            elif any(k in combined for k in ["תקציב", "budget", "financial", "כספים", "ש\"ח", "ils"]):
                val = "Budget / Financial"
            elif any(k in combined for k in ["מכתב", "לתושבים", "letter", "announcement", "הודעה"]):
                val = "Correspondence"
            else:
                val = options[0] if options else "Report"
            values[key] = val
            reasons.append(f"doc_type={val}")

        elif key == "org_unit":
            if any(k in combined for k in ["הנהלה", "management", "executive", "ועד"]):
                val = "Management / Executive Committee"
            elif any(k in combined for k in ["תשתיות", "infrastructure", "בינוי", "מים", "כביש", "engineering", "water", "road"]):
                val = "Infrastructure & Engineering"
            elif any(k in combined for k in ["כספים", "תקציב", "finance", "budget"]):
                val = "Finance"
            elif any(k in combined for k in ["קהילה", "תרבות", "community", "culture", "אירועים"]):
                val = "Community & Culture"
            elif any(k in combined for k in ["חינוך", "education", "גן", "בית ספר"]):
                val = "Education"
            else:
                val = options[0] if options else "Management / Executive Committee"
            values[key] = val
            reasons.append(f"org_unit={val}")

        elif key == "document_date":
            m = re.search(r"(20\d{2}[-/.](?:0[1-9]|1[0-2])[-/.](?:0[1-9]|[12]\d|3[01]))", text)
            if m:
                values[key] = m.group(1).replace("/", "-").replace(".", "-")
            else:
                m2 = re.search(r"(\d{2})[./](\d{2})[./](20\d{2})", text)
                if m2:
                    values[key] = f"{m2.group(3)}-{m2.group(2)}-{m2.group(1)}"
                else:
                    values[key] = "2026-10-15"

        elif key == "project_name":
            if any(k in combined for k in ["מרכז קהילתי", "community center", "שיפוץ"]):
                values[key] = "Community Center Renovation"
            elif any(k in combined for k in ["מים", "water", "תאורה", "lighting", "כביש", "infrastructure"]):
                values[key] = "Infrastructure Upgrade 2026"
            elif any(k in combined for k in ["תקציב", "budget"]):
                values[key] = "Annual Budget 2026"
            else:
                values[key] = title[:40]

        elif key == "subject":
            first_heading = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
            values[key] = (first_heading.group(1).strip() if first_heading else title)[:60]

        else:
            values[key] = options[0] if options else ""

    return values, "Heuristic classification (Demo Mode): " + ", ".join(reasons)
