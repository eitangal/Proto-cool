import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from ..db import get_conn
from ..models import (
    GeneratedResultOut,
    GenerateReportRequest,
    ReportTemplateIn,
    ReportTemplateOut,
)
from ..services.generator import (
    export_result_docx,
    promote_result_to_kb,
    run_template_generation,
)

router = APIRouter(tags=["templates_and_results"])


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_tpl(r) -> ReportTemplateOut:
    return ReportTemplateOut(
        id=r["id"],
        name=r["name"],
        name_he=r["name_he"],
        description=r["description"],
        description_he=r["description_he"],
        variables=json.loads(r["variables_json"] or "[]"),
        prompt_template=r["prompt_template"],
        default_source_filters=json.loads(r["default_source_filters_json"] or "{}"),
        output_classification=json.loads(r["output_classification_json"] or "{}"),
        created_at=r["created_at"],
    )


def _row_to_res(r) -> GeneratedResultOut:
    return GeneratedResultOut(
        id=r["id"],
        template_id=r["template_id"],
        template_name=r["template_name"],
        title=r["title"],
        variables_values=json.loads(r["variables_values_json"] or "{}"),
        source_doc_ids=json.loads(r["source_doc_ids_json"] or "[]"),
        content_md=r["content_md"],
        citations=json.loads(r["citations_json"] or "[]"),
        promoted_doc_id=r["promoted_doc_id"],
        created_at=r["created_at"],
    )


@router.get("/api/templates", response_model=List[ReportTemplateOut])
def list_templates():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM report_templates ORDER BY created_at DESC").fetchall()
    return [_row_to_tpl(r) for r in rows]


@router.post("/api/templates", response_model=ReportTemplateOut)
def create_template(payload: ReportTemplateIn):
    tid = f"tpl_{uuid.uuid4().hex[:8]}"
    now = _now_iso()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO report_templates
            (id, name, name_he, description, description_he, variables_json, prompt_template, default_source_filters_json, output_classification_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tid,
                payload.name,
                payload.name_he,
                payload.description,
                payload.description_he,
                json.dumps([v.model_dump() for v in payload.variables], ensure_ascii=False),
                payload.prompt_template,
                json.dumps(payload.default_source_filters, ensure_ascii=False),
                json.dumps(payload.output_classification, ensure_ascii=False),
                now,
            ),
        )
        row = conn.execute("SELECT * FROM report_templates WHERE id = ?", (tid,)).fetchone()
    return _row_to_tpl(row)


@router.delete("/api/templates/{template_id}")
def delete_template(template_id: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM report_templates WHERE id = ?", (template_id,))
    return {"ok": True}


@router.post("/api/results/generate", response_model=GeneratedResultOut)
def generate_report(payload: GenerateReportRequest):
    try:
        res = run_template_generation(
            template_id=payload.template_id,
            variables_values=payload.variables_values,
            title=payload.title,
            extra_doc_ids=payload.extra_doc_ids,
        )
        return GeneratedResultOut(**res)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/api/results", response_model=List[GeneratedResultOut])
def list_results():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM generated_results ORDER BY created_at DESC").fetchall()
    return [_row_to_res(r) for r in rows]


@router.get("/api/results/{result_id}", response_model=GeneratedResultOut)
def get_result(result_id: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM generated_results WHERE id = ?", (result_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Result not found")
    return _row_to_res(row)


@router.get("/api/results/{result_id}/export")
def export_result(result_id: str, format: str = Query("md")):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM generated_results WHERE id = ?", (result_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Result not found")

    if format == "docx":
        docx_path = export_result_docx(result_id)
        return FileResponse(
            path=str(docx_path),
            filename=f"{row['title'][:40]}.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    md_path = Path(row["output_path"])
    return FileResponse(path=str(md_path), filename=f"{row['title'][:40]}.md", media_type="text/markdown")


@router.post("/api/results/{result_id}/promote")
def promote_result(result_id: str):
    try:
        doc_id = promote_result_to_kb(result_id)
        return {"ok": True, "doc_id": doc_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
