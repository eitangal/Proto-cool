import json
import uuid
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Query

from ..db import get_conn
from ..models import ChatRequest, ChatResponse, Citation
from ..services.rag import answer_question

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@router.post("", response_model=ChatResponse)
def ask_notebook(payload: ChatRequest):
    now_u = _now_iso()
    user_msg_id = uuid.uuid4().hex[:12]

    answer, citations_raw, applied_filters = answer_question(
        question=payload.question,
        doc_ids=payload.doc_ids,
        filters=payload.filters,
        language=payload.language,
    )

    now_a = _now_iso()
    asst_msg_id = uuid.uuid4().hex[:12]

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO chat_messages (id, session_id, role, content, citations_json, filter_scope_json, created_at)
            VALUES (?, ?, 'user', ?, '[]', ?, ?)
            """,
            (user_msg_id, payload.session_id, payload.question, json.dumps(applied_filters, ensure_ascii=False), now_u),
        )
        conn.execute(
            """
            INSERT INTO chat_messages (id, session_id, role, content, citations_json, filter_scope_json, created_at)
            VALUES (?, ?, 'assistant', ?, ?, ?, ?)
            """,
            (
                asst_msg_id,
                payload.session_id,
                answer,
                json.dumps(citations_raw, ensure_ascii=False),
                json.dumps(applied_filters, ensure_ascii=False),
                now_a,
            ),
        )

    return ChatResponse(
        id=asst_msg_id,
        session_id=payload.session_id,
        answer=answer,
        citations=[Citation(**c) for c in citations_raw],
        applied_filters=applied_filters,
        created_at=now_a,
    )


@router.get("")
def get_history(session_id: str = Query("default")):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC",
            (session_id,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "session_id": r["session_id"],
            "role": r["role"],
            "content": r["content"],
            "citations": json.loads(r["citations_json"] or "[]"),
            "applied_filters": json.loads(r["filter_scope_json"] or "{}"),
            "created_at": r["created_at"],
        }
        for r in rows
    ]


@router.delete("")
def clear_history(session_id: str = Query("default")):
    with get_conn() as conn:
        conn.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
    return {"ok": True}
