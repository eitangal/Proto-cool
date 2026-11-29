import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from ..config import MARKDOWN_DIR, ORIGINALS_DIR
from ..db import get_conn
from ..models import DocumentClassificationUpdate, DocumentDetailOut, DocumentOut
from ..services.classifier import classify_document
from ..services.extractor import extract_to_markdown
from ..services.rag import delete_document_index, index_document

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_doc(row: Any) -> DocumentOut:
    cls = json.loads(row["classification_json"] or "{}")
    return DocumentOut(
        id=row["id"],
        title=row["title"],
        original_filename=row["original_filename"],
        original_url=f"/api/documents/{row['id']}/original" if row["original_path"] else None,
        external_url=row["external_url"],
        mime_type=row["mime_type"],
        file_size=row["file_size"],
        classification=cls,
        classification_rationale=row["classification_rationale"],
        classification_status=row["classification_status"],
        language=row["language"],
        chunk_count=row["chunk_count"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.get("", response_model=List[DocumentOut])
def list_documents(
    doc_type: Optional[str] = Query(None),
    org_unit: Optional[str] = Query(None),
    project_name: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
):
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM documents ORDER BY created_at DESC").fetchall()

    docs: List[DocumentOut] = []
    for r in rows:
        d = _row_to_doc(r)
        if doc_type and str(d.classification.get("doc_type", "")).lower() != doc_type.lower():
            continue
        if org_unit and str(d.classification.get("org_unit", "")).lower() != org_unit.lower():
            continue
        if project_name and project_name.lower() not in str(d.classification.get("project_name", "")).lower():
            continue
        if q:
            hay = f"{d.title} {d.original_filename} {json.dumps(d.classification, ensure_ascii=False)}".lower()
            if q.lower() not in hay:
                continue
        docs.append(d)
    return docs


@router.post("/upload", response_model=DocumentDetailOut)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    external_url: Optional[str] = Form(None),
    classification_json: Optional[str] = Form(None),
):
    doc_id = uuid.uuid4().hex[:12]
    orig_filename = file.filename or f"document_{doc_id}.txt"
    safe_name = orig_filename.replace("/", "_").replace("\\", "_")
    orig_path = ORIGINALS_DIR / f"{doc_id}_{safe_name}"

    raw_bytes = await file.read()
    orig_path.write_bytes(raw_bytes)

    md_text, lang = extract_to_markdown(orig_path, orig_filename)
    md_path = MARKDOWN_DIR / f"{doc_id}.md"
    md_path.write_text(md_text, encoding="utf-8")

    doc_title = title.strip() if title and title.strip() else Path(orig_filename).stem.replace("_", " ").replace("-", " ")

    if classification_json:
        try:
            cls = json.loads(classification_json)
            rationale = "User-provided classification."
            status = "verified"
        except Exception:
            cls, rationale = classify_document(doc_title, md_text)
            status = "auto"
    else:
        cls, rationale = classify_document(doc_title, md_text)
        status = "auto"

    now = _now_iso()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO documents
            (id, title, original_filename, original_path, external_url, mime_type, file_size, markdown_path, classification_json, classification_rationale, classification_status, language, chunk_count, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (
                doc_id,
                doc_title,
                orig_filename,
                str(orig_path),
                external_url or None,
                file.content_type or "application/octet-stream",
                len(raw_bytes),
                str(md_path),
                json.dumps(cls, ensure_ascii=False),
                rationale,
                status,
                lang,
                now,
                now,
            ),
        )

    chunk_count = index_document(doc_id, doc_title, md_text, cls)
    return DocumentDetailOut(
        id=doc_id,
        title=doc_title,
        original_filename=orig_filename,
        original_url=f"/api/documents/{doc_id}/original",
        external_url=external_url or None,
        mime_type=file.content_type or "application/octet-stream",
        file_size=len(raw_bytes),
        classification=cls,
        classification_rationale=rationale,
        classification_status=status,
        language=lang,
        chunk_count=chunk_count,
        created_at=now,
        updated_at=now,
        markdown_content=md_text,
    )


@router.get("/{doc_id}", response_model=DocumentDetailOut)
def get_document(doc_id: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")
    base = _row_to_doc(row)
    md_path = Path(row["markdown_path"])
    md_content = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
    return DocumentDetailOut(**base.model_dump(), markdown_content=md_content)


@router.get("/{doc_id}/original")
def download_original(doc_id: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if not row or not row["original_path"]:
            raise HTTPException(status_code=404, detail="Original file not found")
    path = Path(row["original_path"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="Original file missing on disk")
    return FileResponse(path=str(path), filename=row["original_filename"])


@router.put("/{doc_id}/classification", response_model=DocumentOut)
def update_classification(doc_id: str, payload: DocumentClassificationUpdate):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")

        new_title = payload.title or row["title"]
        new_ext = payload.external_url if payload.external_url is not None else row["external_url"]
        new_lang = payload.language or row["language"]
        now = _now_iso()

        conn.execute(
            """
            UPDATE documents
            SET title = ?, classification_json = ?, classification_status = ?, external_url = ?, language = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                new_title,
                json.dumps(payload.classification, ensure_ascii=False),
                payload.classification_status,
                new_ext,
                new_lang,
                now,
                doc_id,
            ),
        )
        md_path = Path(row["markdown_path"])
        md_text = md_path.read_text(encoding="utf-8") if md_path.exists() else ""

    index_document(doc_id, new_title, md_text, payload.classification)

    with get_conn() as conn:
        updated = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    return _row_to_doc(updated)


@router.delete("/{doc_id}")
def delete_document(doc_id: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")
        for p_str in (row["original_path"], row["markdown_path"]):
            if p_str:
                p = Path(p_str)
                if p.exists():
                    p.unlink(missing_ok=True)
        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    delete_document_index(doc_id)
    return {"ok": True}
