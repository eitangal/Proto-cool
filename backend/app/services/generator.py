import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..config import MARKDOWN_DIR, OUTPUTS_DIR
from ..db import get_conn
from .classifier import classify_document
from .llm import generate_text
from .rag import index_document, retrieve_chunks


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def run_template_generation(
    template_id: str,
    variables_values: Dict[str, Any],
    title: Optional[str] = None,
    extra_doc_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    with get_conn() as conn:
        tpl_row = conn.execute(
            "SELECT * FROM report_templates WHERE id = ?", (template_id,)
        ).fetchone()
        if not tpl_row:
            raise ValueError(f"Template not found: {template_id}")

    tpl = dict(tpl_row)
    variables_defs = json.loads(tpl["variables_json"] or "[]")
    default_filters = json.loads(tpl["default_source_filters_json"] or "{}")

    # Collect explicit document_picker docs + extra_doc_ids
    picked_doc_ids: List[str] = list(extra_doc_ids or [])
    for vdef in variables_defs:
        if vdef.get("var_type") == "document_picker":
            val = variables_values.get(vdef["key"])
            if val:
                if isinstance(val, list):
                    picked_doc_ids.extend(val)
                else:
                    picked_doc_ids.append(str(val))

    source_blocks: List[str] = []
    citations: List[Dict[str, Any]] = []
    used_doc_ids: List[str] = []

    with get_conn() as conn:
        for idx, did in enumerate(dict.fromkeys(picked_doc_ids), start=1):
            drow = conn.execute("SELECT * FROM documents WHERE id = ?", (did,)).fetchone()
            if drow:
                md_path = Path(drow["markdown_path"])
                md_text = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
                cls = json.loads(drow["classification_json"] or "{}")
                used_doc_ids.append(did)
                source_blocks.append(
                    f"[{idx}] Full Source Document: {drow['title']}\nClassification: {cls}\n\n{md_text[:6000]}"
                )
                citations.append(
                    {
                        "index": idx,
                        "doc_id": did,
                        "doc_title": drow["title"],
                        "heading_path": drow["title"],
                        "excerpt": md_text[:300],
                        "classification": cls,
                        "original_url": f"/api/documents/{did}/original" if drow["original_path"] else None,
                        "score": 1.0,
                    }
                )

    # Also run classification-filtered RAG retrieval when default_filters or date/org_unit vars exist
    rag_filters = dict(default_filters)
    for k in ("date_from", "date_to", "org_unit", "doc_type", "project_name"):
        if variables_values.get(k):
            rag_filters[k] = variables_values[k]
    if variables_values.get("focus_org_units"):
        rag_filters["org_unit"] = variables_values["focus_org_units"]

    if rag_filters or not source_blocks:
        query_hint = f"{tpl['name']} " + " ".join(
            f"{k}: {v}" for k, v in variables_values.items() if v
        )
        chunks, _ = retrieve_chunks(query_hint, filters=rag_filters or None, top_k=8)
        start_idx = len(citations) + 1
        for offset, c in enumerate(chunks):
            if c["doc_id"] in used_doc_ids and len(picked_doc_ids) > 0:
                continue
            c_copy = dict(c)
            c_copy["index"] = start_idx + offset
            citations.append(c_copy)
            if c["doc_id"] not in used_doc_ids:
                used_doc_ids.append(c["doc_id"])
            source_blocks.append(
                f"[{c_copy['index']}] {c['doc_title']} ({c['heading_path']}):\n{c['excerpt']}"
            )

    # Render prompt template with {{variable}} substitution
    rendered_prompt = tpl["prompt_template"]
    for k, v in variables_values.items():
        val_str = ", ".join(v) if isinstance(v, list) else str(v)
        rendered_prompt = rendered_prompt.replace(f"{{{{{k}}}}}", val_str)
    rendered_prompt = re.sub(r"\{\{[^}]+\}\}", "", rendered_prompt)

    full_prompt = (
        f"{rendered_prompt}\n\n"
        "Parameters Provided:\n"
        + "\n".join(f"- {k}: {v}" for k, v in variables_values.items())
        + "\n\nGrounded Source Material (cite inline using [1], [2], ...):\n"
        + ("\n\n---\n\n".join(source_blocks) if source_blocks else "(No matching source documents found.)")
    )

    content_md = generate_text(
        full_prompt,
        system_prompt="You are Proto-cool, an organizational document & protocol generator. Produce clean, well-structured Markdown grounded strictly in the provided sources.",
    )
    if content_md.startswith("_[Demo Mode"):
        content_md = _demo_template_synthesis(tpl, variables_values, citations, source_blocks)

    result_id = str(uuid.uuid4())[:12]
    out_title = title or f"{tpl['name']} — {variables_values.get('period_label') or variables_values.get('meeting_date') or _now_iso()[:10]}"
    out_path = OUTPUTS_DIR / f"{result_id}.md"
    out_path.write_text(content_md, encoding="utf-8")
    now = _now_iso()

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO generated_results
            (id, template_id, template_name, title, variables_values_json, source_doc_ids_json, content_md, output_path, citations_json, promoted_doc_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)
            """,
            (
                result_id,
                template_id,
                tpl["name"],
                out_title,
                json.dumps(variables_values, ensure_ascii=False),
                json.dumps(used_doc_ids, ensure_ascii=False),
                content_md,
                str(out_path),
                json.dumps(citations, ensure_ascii=False),
                now,
            ),
        )

    return {
        "id": result_id,
        "template_id": template_id,
        "template_name": tpl["name"],
        "title": out_title,
        "variables_values": variables_values,
        "source_doc_ids": used_doc_ids,
        "content_md": content_md,
        "citations": citations,
        "promoted_doc_id": None,
        "created_at": now,
    }


def _demo_template_synthesis(
    tpl: Dict[str, Any],
    vals: Dict[str, Any],
    citations: List[Dict[str, Any]],
    source_blocks: List[str],
) -> str:
    lang = vals.get("output_language", "en")
    is_protocol = "protocol" in tpl["name"].lower() or "פרוטוקול" in tpl.get("name_he", "")
    extracted_bullets: List[str] = []
    for c in citations[:6]:
        for line in c["excerpt"].splitlines():
            clean = line.strip().lstrip("-*• ").strip()
            if len(clean) > 20 and not clean.startswith("#"):
                extracted_bullets.append(f"- {clean} [{c['index']}]")
                if len(extracted_bullets) >= 8:
                    break
        if len(extracted_bullets) >= 8:
            break

    if is_protocol:
        if lang == "he":
            return (
                f"# פרוטוקול ישיבת הנהלה\n\n"
                f"**תאריך:** {vals.get('meeting_date', '2026-10-15')}  \n"
                f"**יו\"ר הישיבה:** {vals.get('chairperson', 'יו\"ר הוועד')}  \n"
                f"**נוכחים:** {vals.get('attendees', 'חברי ההנהלה')}\n\n"
                f"## עיקרי הדיון והממצאים מהתמלול\n\n"
                + ("\n".join(extracted_bullets) if extracted_bullets else "- נסקרו נושאי הפעילות השוטפת.")
                + "\n\n## טבלת החלטות ומשימות\n\n"
                "| החלטה | אחראי/ת | יעד לביצוע |\n| --- | --- | --- |\n"
                "| קידום ואישור תוכנית העבודה בהתאם לדיון | ההנהלה | 30 יום |\n\n"
                "_נוצר במצב הדגמה (Demo Mode) מתוך מסמכי המקור המצוטטים._"
            )
        return (
            f"# Management Meeting Protocol\n\n"
            f"**Date:** {vals.get('meeting_date', '2026-10-15')}  \n"
            f"**Chairperson:** {vals.get('chairperson', 'Committee Chair')}  \n"
            f"**Attendees:** {vals.get('attendees', 'Management Team')}\n\n"
            f"## Discussion Summary (Grounded in Source)\n\n"
            + ("\n".join(extracted_bullets) if extracted_bullets else "- Reviewed ongoing organizational initiatives.")
            + "\n\n## Decisions & Action Items\n\n"
            "| Decision | Owner | Target Date |\n| --- | --- | --- |\n"
            "| Proceed with approved action plan from meeting | Management | +30 days |\n\n"
            "_Generated in Demo Mode from the cited source documents._"
        )

    # Letter / Report synthesis
    period = vals.get("period_label", f"{vals.get('date_from', '')} – {vals.get('date_to', '')}")
    if lang == "he":
        return (
            f"# מכתב לתושבים — סיכום פעילות והישגים ({period})\n\n"
            f"תושבים יקרים,\n\n"
            f"שמחים לשתף אתכם בעיקרי העשייה וההישגים בתקופה **{period}**, בהתבסס על הדוחות והפרוטוקולים הרשמיים:\n\n"
            f"## עיקרי ההישגים והפעילות\n\n"
            + ("\n".join(extracted_bullets) if extracted_bullets else "- קידום פרויקטים קהילתיים ותשתיתיים.")
            + "\n\nבברכה,\n**הנהלת הארגון / הוועד המקומי**\n\n"
            "_נוצר במצב הדגמה (Demo Mode) מתוך מסמכי המקור המצוטטים._"
        )
    return (
        f"# Letter to Village Inhabitants — Council Achievements ({period})\n\n"
        f"Dear Residents,\n\n"
        f"We are pleased to share a summary of our key achievements during **{period}**, grounded in our official reports and protocols:\n\n"
        f"## Key Highlights & Achievements\n\n"
        + ("\n".join(extracted_bullets) if extracted_bullets else "- Advanced community and infrastructure projects.")
        + "\n\nWarm regards,\n**Management Committee**\n\n"
        "_Generated in Demo Mode from the cited source documents._"
    )


def export_result_docx(result_id: str) -> Path:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    with get_conn() as conn:
        row = conn.execute("SELECT * FROM generated_results WHERE id = ?", (result_id,)).fetchone()
        if not row:
            raise ValueError("Result not found")

    md = row["content_md"]
    is_rtl = len(re.findall(r"[\u0590-\u05FF]", md)) > 15
    doc = Document()
    for line in md.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("# "):
            p = doc.add_heading(s[2:], level=1)
        elif s.startswith("## "):
            p = doc.add_heading(s[3:], level=2)
        elif s.startswith("### "):
            p = doc.add_heading(s[4:], level=3)
        elif s.startswith("- ") or s.startswith("* "):
            p = doc.add_paragraph(s[2:], style="List Bullet")
        else:
            p = doc.add_paragraph(s)
        if is_rtl:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    out_docx = OUTPUTS_DIR / f"{result_id}.docx"
    doc.save(str(out_docx))
    return out_docx


def promote_result_to_kb(result_id: str) -> str:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM generated_results WHERE id = ?", (result_id,)).fetchone()
        if not row:
            raise ValueError("Result not found")
        if row["promoted_doc_id"]:
            return row["promoted_doc_id"]

        tpl_row = conn.execute(
            "SELECT output_classification_json FROM report_templates WHERE id = ?",
            (row["template_id"],),
        ).fetchone()
        base_cls = json.loads(tpl_row["output_classification_json"] or "{}") if tpl_row else {}

    doc_id = str(uuid.uuid4())[:12]
    md_content = row["content_md"]
    md_path = MARKDOWN_DIR / f"{doc_id}.md"
    md_path.write_text(md_content, encoding="utf-8")

    auto_cls, rationale = classify_document(row["title"], md_content)
    merged_cls = {**auto_cls, **base_cls}
    lang = "he" if len(re.findall(r"[\u0590-\u05FF]", md_content)) > 15 else "en"
    now = _now_iso()

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO documents
            (id, title, original_filename, original_path, external_url, mime_type, file_size, markdown_path, classification_json, classification_rationale, classification_status, language, chunk_count, created_at, updated_at)
            VALUES (?, ?, ?, ?, NULL, 'text/markdown', ?, ?, ?, ?, 'verified', ?, 0, ?, ?)
            """,
            (
                doc_id,
                row["title"],
                f"{row['title']}.md",
                str(md_path),
                len(md_content.encode("utf-8")),
                str(md_path),
                json.dumps(merged_cls, ensure_ascii=False),
                f"Promoted from generated result ({row['template_name']}). {rationale}",
                lang,
                now,
                now,
            ),
        )
        conn.execute(
            "UPDATE generated_results SET promoted_doc_id = ? WHERE id = ?",
            (doc_id, result_id),
        )

    index_document(doc_id, row["title"], md_content, merged_cls)
    return doc_id
