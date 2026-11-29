from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ClassificationFieldIn(BaseModel):
    key: str
    label_en: str
    label_he: str
    field_type: str = "text"  # enum | text | date | multi_select
    options: List[str] = Field(default_factory=list)
    instruction_prompt: str = ""
    required: bool = False
    sort_order: int = 0


class ClassificationFieldOut(ClassificationFieldIn):
    id: str


class DocumentClassificationUpdate(BaseModel):
    title: Optional[str] = None
    classification: Dict[str, Any]
    classification_status: str = "verified"
    external_url: Optional[str] = None
    language: Optional[str] = None


class DocumentOut(BaseModel):
    id: str
    title: str
    original_filename: str
    original_url: Optional[str] = None
    external_url: Optional[str] = None
    mime_type: str
    file_size: int
    classification: Dict[str, Any]
    classification_rationale: str = ""
    classification_status: str
    language: str
    chunk_count: int
    created_at: str
    updated_at: str


class DocumentDetailOut(DocumentOut):
    markdown_content: str


class ChatRequest(BaseModel):
    session_id: str = "default"
    question: str
    doc_ids: Optional[List[str]] = None
    filters: Optional[Dict[str, Any]] = None
    language: str = "en"


class Citation(BaseModel):
    index: int
    doc_id: str
    doc_title: str
    heading_path: str
    excerpt: str
    classification: Dict[str, Any]
    original_url: Optional[str] = None
    score: float = 0.0


class ChatResponse(BaseModel):
    id: str
    session_id: str
    answer: str
    citations: List[Citation]
    applied_filters: Dict[str, Any] = Field(default_factory=dict)
    created_at: str


class TemplateVariable(BaseModel):
    key: str
    label_en: str
    label_he: str = ""
    var_type: str = "text"  # text | textarea | date | select | multi_select | document_picker
    options: List[str] = Field(default_factory=list)
    filter_doc_type: Optional[str] = None
    required: bool = False
    default_value: Any = ""


class ReportTemplateIn(BaseModel):
    name: str
    name_he: str = ""
    description: str = ""
    description_he: str = ""
    variables: List[TemplateVariable] = Field(default_factory=list)
    prompt_template: str
    default_source_filters: Dict[str, Any] = Field(default_factory=dict)
    output_classification: Dict[str, Any] = Field(default_factory=dict)


class ReportTemplateOut(ReportTemplateIn):
    id: str
    created_at: str


class GenerateReportRequest(BaseModel):
    template_id: str
    title: Optional[str] = None
    variables_values: Dict[str, Any] = Field(default_factory=dict)
    extra_doc_ids: Optional[List[str]] = None


class GeneratedResultOut(BaseModel):
    id: str
    template_id: str
    template_name: str
    title: str
    variables_values: Dict[str, Any]
    source_doc_ids: List[str]
    content_md: str
    citations: List[Citation]
    promoted_doc_id: Optional[str] = None
    created_at: str


class SettingsPayload(BaseModel):
    provider: str = "demo"  # demo | gemini | openai
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    org_name_en: str = "Proto-cool Organization"
    org_name_he: str = "פרוטוקול - ניהול ידע ארגוני"
