import json
import re
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..config import CHROMA_DIR
from ..db import get_conn
from .llm import embed_texts, generate_text


def _ensure_chunks_table() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS document_chunks (
                id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                heading_path TEXT NOT NULL,
                content TEXT NOT NULL,
                enriched_text TEXT NOT NULL,
                classification_json TEXT NOT NULL
            )
            """
        )


def chunk_markdown(
    markdown_text: str, doc_title: str, classification: Dict[str, Any], max_chars: int = 1200
) -> List[Dict[str, Any]]:
    lines = markdown_text.splitlines()
    sections: List[Tuple[str, str]] = []
    heading_stack: List[str] = [doc_title]
    buf: List[str] = []

    for line in lines:
        m = re.match(r"^(#{1,3})\s+(.+)$", line.strip())
        if m:
            if buf:
                sections.append((" > ".join(heading_stack), "\n".join(buf).strip()))
                buf = []
            level = len(m.group(1))
            title = m.group(2).strip()
            heading_stack = heading_stack[:level] + [title]
        else:
            buf.append(line)
    if buf:
        sections.append((" > ".join(heading_stack), "\n".join(buf).strip()))

    if not sections:
        sections = [(doc_title, markdown_text.strip())]

    cls_header = " | ".join(
        f"{k}: {v}" for k, v in classification.items() if v not in (None, "", [])
    )
    chunks: List[Dict[str, Any]] = []
    idx = 0
    for heading_path, body in sections:
        if not body:
            continue
        # Split oversized sections cleanly by paragraph
        if len(body) <= max_chars:
            parts = [body]
        else:
            parts = []
            cur = ""
            for para in body.split("\n\n"):
                if len(cur) + len(para) + 2 <= max_chars:
                    cur = (cur + "\n\n" + para).strip()
                else:
                    if cur:
                        parts.append(cur)
                    cur = para[:max_chars]
            if cur:
                parts.append(cur)

        for part in parts:
            enriched = f"[{cls_header}]\nSection: {heading_path}\n{part}" if cls_header else f"Section: {heading_path}\n{part}"
            chunks.append(
                {
                    "chunk_index": idx,
                    "heading_path": heading_path,
                    "content": part,
                    "enriched_text": enriched,
                }
            )
            idx += 1

    return chunks


def index_document(doc_id: str, doc_title: str, markdown_text: str, classification: Dict[str, Any]) -> int:
    _ensure_chunks_table()
    chunks = chunk_markdown(markdown_text, doc_title, classification)
    cls_json = json.dumps(classification, ensure_ascii=False)

    with get_conn() as conn:
        conn.execute("DELETE FROM document_chunks WHERE doc_id = ?", (doc_id,))
        for c in chunks:
            cid = f"{doc_id}__chunk_{c['chunk_index']}"
            conn.execute(
                """
                INSERT INTO document_chunks
                (id, doc_id, chunk_index, heading_path, content, enriched_text, classification_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (cid, doc_id, c["chunk_index"], c["heading_path"], c["content"], c["enriched_text"], cls_json),
            )
        conn.execute("UPDATE documents SET chunk_count = ? WHERE id = ?", (len(chunks), doc_id))

    # Optional vector indexing in ChromaDB when an embedding API key is configured
    embeddings = embed_texts([c["enriched_text"] for c in chunks])
    if embeddings:
        try:
            import chromadb

            client = chromadb.PersistentClient(path=str(CHROMA_DIR))
            col = client.get_or_create_collection(name="protocool_docs")
            # Remove old chunks for doc_id
            try:
                col.delete(where={"doc_id": doc_id})
            except Exception:
                pass
            flat_meta_base = {
                "doc_id": doc_id,
                "doc_title": doc_title,
                **{f"cls_{k}": str(v) for k, v in classification.items() if v is not None},
            }
            col.upsert(
                ids=[f"{doc_id}__chunk_{c['chunk_index']}" for c in chunks],
                embeddings=embeddings,
                documents=[c["content"] for c in chunks],
                metadatas=[
                    {**flat_meta_base, "chunk_index": c["chunk_index"], "heading_path": c["heading_path"]}
                    for c in chunks
                ],
            )
        except Exception:
            pass

    return len(chunks)


def delete_document_index(doc_id: str) -> None:
    _ensure_chunks_table()
    with get_conn() as conn:
        conn.execute("DELETE FROM document_chunks WHERE doc_id = ?", (doc_id,))
    try:
        import chromadb

        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        col = client.get_or_create_collection(name="protocool_docs")
        col.delete(where={"doc_id": doc_id})
    except Exception:
        pass


def extract_implicit_filters(question: str) -> Dict[str, str]:
    q = question.lower()
    inferred: Dict[str, str] = {}
    if any(w in q for w in ["פרוטוקול", "protocol", "החלטות ישיבה", "meeting decision"]):
        inferred["doc_type"] = "Formal Protocol"
    elif any(w in q for w in ["תמלול", "transcript"]):
        inferred["doc_type"] = "Meeting Transcription"
    elif any(w in q for w in ["תקציב", "budget"]):
        inferred["doc_type"] = "Budget / Financial"

    if any(w in q for w in ["הנהלה", "management", "executive"]):
        inferred["org_unit"] = "Management / Executive Committee"
    elif any(w in q for w in ["תשתיות", "infrastructure", "מים", "כביש", "water"]):
        inferred["org_unit"] = "Infrastructure & Engineering"
    elif any(w in q for w in ["כספים", "finance"]):
        inferred["org_unit"] = "Finance"
    return inferred


def _matches_filters(cls: Dict[str, Any], filters: Dict[str, Any]) -> bool:
    for k, v in filters.items():
        if v in (None, "", []):
            continue
        if k == "date_from":
            doc_date = str(cls.get("document_date", ""))
            if doc_date and doc_date < str(v):
                return False
            continue
        if k == "date_to":
            doc_date = str(cls.get("document_date", ""))
            if doc_date and doc_date > str(v):
                return False
            continue
        doc_val = cls.get(k)
        if isinstance(v, list):
            if str(doc_val) not in [str(x) for x in v]:
                return False
        else:
            if str(v).lower() not in str(doc_val or "").lower():
                return False
    return True


def retrieve_chunks(
    question: str,
    doc_ids: Optional[List[str]] = None,
    filters: Optional[Dict[str, Any]] = None,
    top_k: int = 6,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    _ensure_chunks_table()
    applied_filters = dict(filters or {})
    if not applied_filters and not doc_ids:
        applied_filters = extract_implicit_filters(question)

    with get_conn() as conn:
        docs_rows = conn.execute("SELECT id, title, original_path FROM documents").fetchall()
        doc_map = {r["id"]: dict(r) for r in docs_rows}

        if doc_ids:
            placeholders = ",".join("?" for _ in doc_ids)
            rows = conn.execute(
                f"SELECT * FROM document_chunks WHERE doc_id IN ({placeholders})",
                doc_ids,
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM document_chunks").fetchall()

    candidates = []
    for r in rows:
        cls = json.loads(r["classification_json"] or "{}")
        if _matches_filters(cls, applied_filters):
            candidates.append((dict(r), cls))

    # Graceful fallback if implicit filter was too strict
    if not candidates and applied_filters and not filters:
        applied_filters = {}
        candidates = [(dict(r), json.loads(r["classification_json"] or "{}")) for r in rows]

    if not candidates:
        return [], applied_filters

    # Try vector similarity via embeddings if available, else bilingual TF-IDF (word + char_wb)
    q_emb = embed_texts([question])
    scored: List[Tuple[float, Dict[str, Any], Dict[str, Any]]] = []

    if q_emb:
        try:
            import chromadb

            client = chromadb.PersistentClient(path=str(CHROMA_DIR))
            col = client.get_or_create_collection(name="protocool_docs")
            allowed_ids = {c[0]["id"] for c in candidates}
            res = col.query(query_embeddings=q_emb, n_results=min(len(candidates), top_k * 3))
            dist_map = {}
            for cid, dist in zip(res["ids"][0], res["distances"][0]):
                if cid in allowed_ids:
                    dist_map[cid] = max(0.0, 1.0 - float(dist))
            for row_dict, cls in candidates:
                score = dist_map.get(row_dict["id"], 0.05)
                scored.append((score, row_dict, cls))
        except Exception:
            scored = []

    if not scored:
        corpus = [c[0]["enriched_text"] for c in candidates]
        try:
            vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1)
            mat = vec.fit_transform(corpus + [question])
            sims = cosine_similarity(mat[-1:], mat[:-1]).flatten()
        except Exception:
            sims = np.ones(len(candidates)) * 0.1

        for score, (row_dict, cls) in zip(sims, candidates):
            scored.append((float(score), row_dict, cls))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for i, (score, row_dict, cls) in enumerate(scored[:top_k], start=1):
        dinfo = doc_map.get(row_dict["doc_id"], {})
        results.append(
            {
                "index": i,
                "doc_id": row_dict["doc_id"],
                "doc_title": dinfo.get("title", row_dict["doc_id"]),
                "heading_path": row_dict["heading_path"],
                "excerpt": row_dict["content"],
                "classification": cls,
                "original_url": f"/api/documents/{row_dict['doc_id']}/original" if dinfo.get("original_path") else None,
                "score": round(score, 4),
            }
        )
    return results, applied_filters


def answer_question(
    question: str,
    doc_ids: Optional[List[str]] = None,
    filters: Optional[Dict[str, Any]] = None,
    language: str = "en",
) -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
    chunks, applied_filters = retrieve_chunks(question, doc_ids=doc_ids, filters=filters, top_k=6)
    if not chunks:
        msg = (
            "לא נמצאו מסמכים תואמים בבסיס הידע עבור השאלה או המסננים שנבחרו."
            if language == "he"
            else "No matching knowledge documents were found for the current scope and filters."
        )
        return msg, [], applied_filters

    context_blocks = []
    for c in chunks:
        cls_str = ", ".join(f"{k}={v}" for k, v in c["classification"].items() if v)
        context_blocks.append(
            f"[{c['index']}] Document: {c['doc_title']} ({cls_str})\nSection: {c['heading_path']}\n{c['excerpt']}"
        )

    lang_instr = "Answer in Hebrew (עברית)." if language == "he" else "Answer in English."
    prompt = (
        f"{lang_instr} Answer the user's question strictly based on the retrieved excerpts below. "
        "Cite sources inline using [1], [2], etc. Do not invent facts not present in the excerpts.\n\n"
        f"Question: {question}\n\n"
        "Retrieved Excerpts:\n" + "\n\n---\n\n".join(context_blocks)
    )
    ans = generate_text(
        prompt,
        system_prompt="You are Proto-cool, a grounded organizational knowledge assistant (like NotebookLM).",
    )
    if ans.startswith("_[Demo Mode"):
        ans = _demo_grounded_answer(question, chunks, language)
    return ans, chunks, applied_filters


def _demo_grounded_answer(question: str, chunks: List[Dict[str, Any]], language: str) -> str:
    if language == "he":
        lines = [
            f"להלן סיכום מבוסס מקורות מתוך **{len(chunks)}** קטעים רלוונטיים בבסיס הידע:",
            "",
        ]
        for c in chunks[:4]:
            snippet = c["excerpt"].replace("\n", " ")[:240].strip()
            lines.append(f"- **[{c['index']}] {c['doc_title']}** ({c['heading_path']}): {snippet}...")
        lines.append("")
        lines.append("_מצב הדגמה (Demo Mode): לחיבור Gemini או OpenAI לניסוח חופשי מלא, הגדר מפתח API בהגדרות._")
        return "\n".join(lines)

    lines = [
        f"Based on **{len(chunks)}** grounded excerpts from the selected organizational documents:",
        "",
    ]
    for c in chunks[:4]:
        snippet = c["excerpt"].replace("\n", " ")[:240].strip()
        lines.append(f"- **[{c['index']}] {c['doc_title']}** ({c['heading_path']}): {snippet}...")
    lines.append("")
    lines.append("_Demo Mode: Configure a Gemini or OpenAI API key in Settings for full generative synthesis._")
    return "\n".join(lines)
