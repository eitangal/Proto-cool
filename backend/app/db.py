import sqlite3
from contextlib import contextmanager
from typing import Iterator
from .config import DB_PATH

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS classification_fields (
    id TEXT PRIMARY KEY,
    key TEXT UNIQUE NOT NULL,
    label_en TEXT NOT NULL,
    label_he TEXT NOT NULL,
    field_type TEXT NOT NULL DEFAULT 'text', -- enum | text | date | multi_select
    options_json TEXT NOT NULL DEFAULT '[]',
    instruction_prompt TEXT NOT NULL DEFAULT '',
    required INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    original_path TEXT,
    external_url TEXT,
    mime_type TEXT NOT NULL DEFAULT 'text/plain',
    file_size INTEGER NOT NULL DEFAULT 0,
    markdown_path TEXT NOT NULL,
    classification_json TEXT NOT NULL DEFAULT '{}',
    classification_rationale TEXT NOT NULL DEFAULT '',
    classification_status TEXT NOT NULL DEFAULT 'auto', -- pending | auto | verified
    language TEXT NOT NULL DEFAULT 'en',
    chunk_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL, -- user | assistant
    content TEXT NOT NULL,
    citations_json TEXT NOT NULL DEFAULT '[]',
    filter_scope_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS report_templates (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_he TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    description_he TEXT NOT NULL DEFAULT '',
    variables_json TEXT NOT NULL DEFAULT '[]',
    prompt_template TEXT NOT NULL,
    default_source_filters_json TEXT NOT NULL DEFAULT '{}',
    output_classification_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS generated_results (
    id TEXT PRIMARY KEY,
    template_id TEXT NOT NULL,
    template_name TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL,
    variables_values_json TEXT NOT NULL DEFAULT '{}',
    source_doc_ids_json TEXT NOT NULL DEFAULT '[]',
    content_md TEXT NOT NULL,
    output_path TEXT NOT NULL,
    citations_json TEXT NOT NULL DEFAULT '[]',
    promoted_doc_id TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
