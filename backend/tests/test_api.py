import os
import tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

# Isolate storage to a temp directory for tests
_TMP = tempfile.mkdtemp(prefix="protocool_test_")
os.environ["PROTOCOOL_STORAGE_DIR"] = _TMP
os.environ["PROTOCOOL_PROVIDER"] = "demo"

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_and_seeded_data(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["service"] == "proto-cool"

    cls_fields = client.get("/api/classifications").json()
    assert len(cls_fields) >= 5
    keys = {f["key"] for f in cls_fields}
    assert {"doc_type", "org_unit", "project_name", "subject", "document_date"}.issubset(keys)

    docs = client.get("/api/documents").json()
    assert len(docs) >= 3

    templates = client.get("/api/templates").json()
    assert len(templates) >= 2


def test_upload_extract_classify_and_original_download(client):
    sample_txt = (
        "# Budget Planning Meeting\n\n"
        "Date: 2026-10-20\n"
        "Finance Committee reviewed the 2026 budget allocation for solar panels.\n"
        "Decision: Approved 120,000 ILS for Community Center solar roof."
    ).encode("utf-8")

    r = client.post(
        "/api/documents/upload",
        files={"file": ("finance_solar_meeting.txt", sample_txt, "text/plain")},
        data={"title": "Finance Solar Budget Meeting"},
    )
    assert r.status_code == 200
    doc = r.json()
    doc_id = doc["id"]
    assert doc["title"] == "Finance Solar Budget Meeting"
    assert "solar panels" in doc["markdown_content"]
    assert doc["chunk_count"] >= 1
    assert doc["original_url"] == f"/api/documents/{doc_id}/original"

    # Original file download works
    orig = client.get(doc["original_url"])
    assert orig.status_code == 200
    assert b"solar panels" in orig.content

    # Update classification and re-index
    upd = client.put(
        f"/api/documents/{doc_id}/classification",
        json={
            "classification": {
                "doc_type": "Formal Protocol",
                "org_unit": "Finance",
                "project_name": "Solar Roof 2026",
                "subject": "Solar Roof Budget Approval",
                "document_date": "2026-10-20",
            },
            "classification_status": "verified",
        },
    )
    assert upd.status_code == 200
    assert upd.json()["classification"]["org_unit"] == "Finance"
    assert upd.json()["classification_status"] == "verified"


def test_classification_filtered_rag_chat(client):
    # Query scoped to Infrastructure & Engineering
    r = client.post(
        "/api/chat",
        json={
            "session_id": "test_session",
            "question": "What LED lighting work was completed?",
            "filters": {"org_unit": "Infrastructure & Engineering"},
            "language": "en",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert len(data["citations"]) >= 1
    assert all(
        c["classification"].get("org_unit") == "Infrastructure & Engineering"
        for c in data["citations"]
    )


def test_template_generation_export_and_promote(client):
    # Generate Management Meeting Protocol from seeded transcript
    r = client.post(
        "/api/results/generate",
        json={
            "template_id": "tpl_mgmt_protocol",
            "title": "Test Protocol Oct 2026",
            "variables_values": {
                "transcript_doc_id": "sample_transcript_oct2026",
                "meeting_date": "2026-10-15",
                "chairperson": "David Levi",
                "attendees": "David Levi, Michal Cohen",
                "output_language": "en",
            },
        },
    )
    assert r.status_code == 200
    res = r.json()
    res_id = res["id"]
    assert "Management Meeting Protocol" in res["content_md"]
    assert len(res["citations"]) >= 1

    # Export DOCX
    docx_r = client.get(f"/api/results/{res_id}/export?format=docx")
    assert docx_r.status_code == 200
    assert len(docx_r.content) > 500

    # Promote to KB
    prom = client.post(f"/api/results/{res_id}/promote")
    assert prom.status_code == 200
    new_doc_id = prom.json()["doc_id"]

    doc_r = client.get(f"/api/documents/{new_doc_id}")
    assert doc_r.status_code == 200
    assert doc_r.json()["classification"]["doc_type"] == "Formal Protocol"
