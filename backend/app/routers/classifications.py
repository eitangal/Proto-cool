import json
import uuid
from typing import List
from fastapi import APIRouter, HTTPException

from ..db import get_conn
from ..models import ClassificationFieldIn, ClassificationFieldOut
from ..services.classifier import get_classification_fields

router = APIRouter(prefix="/api/classifications", tags=["classifications"])


@router.get("", response_model=List[ClassificationFieldOut])
def list_fields():
    return get_classification_fields()


@router.post("", response_model=ClassificationFieldOut)
def create_field(payload: ClassificationFieldIn):
    fid = f"cls_{uuid.uuid4().hex[:8]}"
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM classification_fields WHERE key = ?", (payload.key,)
        ).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail=f"Key '{payload.key}' already exists")
        conn.execute(
            """
            INSERT INTO classification_fields
            (id, key, label_en, label_he, field_type, options_json, instruction_prompt, required, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                fid,
                payload.key,
                payload.label_en,
                payload.label_he,
                payload.field_type,
                json.dumps(payload.options, ensure_ascii=False),
                payload.instruction_prompt,
                1 if payload.required else 0,
                payload.sort_order,
            ),
        )
    return ClassificationFieldOut(id=fid, **payload.model_dump())


@router.put("/{field_id}", response_model=ClassificationFieldOut)
def update_field(field_id: str, payload: ClassificationFieldIn):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id FROM classification_fields WHERE id = ?", (field_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Classification field not found")
        conn.execute(
            """
            UPDATE classification_fields
            SET key = ?, label_en = ?, label_he = ?, field_type = ?, options_json = ?,
                instruction_prompt = ?, required = ?, sort_order = ?
            WHERE id = ?
            """,
            (
                payload.key,
                payload.label_en,
                payload.label_he,
                payload.field_type,
                json.dumps(payload.options, ensure_ascii=False),
                payload.instruction_prompt,
                1 if payload.required else 0,
                payload.sort_order,
                field_id,
            ),
        )
    return ClassificationFieldOut(id=field_id, **payload.model_dump())


@router.delete("/{field_id}")
def delete_field(field_id: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM classification_fields WHERE id = ?", (field_id,))
    return {"ok": True}
