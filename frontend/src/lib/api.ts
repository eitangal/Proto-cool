export interface ClassificationField {
  id: string;
  key: string;
  label_en: string;
  label_he: string;
  field_type: "enum" | "text" | "date" | "multi_select";
  options: string[];
  instruction_prompt: string;
  required: boolean;
  sort_order: number;
}

export interface DocumentItem {
  id: string;
  title: string;
  original_filename: string;
  original_url?: string | null;
  external_url?: string | null;
  mime_type: string;
  file_size: number;
  classification: Record<string, any>;
  classification_rationale: string;
  classification_status: "pending" | "auto" | "verified";
  language: string;
  chunk_count: number;
  created_at: string;
  updated_at: string;
  markdown_content?: string;
}

export interface Citation {
  index: number;
  doc_id: string;
  doc_title: string;
  heading_path: string;
  excerpt: string;
  classification: Record<string, any>;
  original_url?: string | null;
  score: number;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: "user" | "assistant";
  content: string;
  citations: Citation[];
  applied_filters: Record<string, any>;
  created_at: string;
}

export interface TemplateVariable {
  key: string;
  label_en: string;
  label_he: string;
  var_type: "text" | "textarea" | "date" | "select" | "multi_select" | "document_picker";
  options: string[];
  filter_doc_type?: string | null;
  required: boolean;
  default_value: any;
}

export interface ReportTemplate {
  id: string;
  name: string;
  name_he: string;
  description: string;
  description_he: string;
  variables: TemplateVariable[];
  prompt_template: string;
  default_source_filters: Record<string, any>;
  output_classification: Record<string, any>;
  created_at: string;
}

export interface GeneratedResult {
  id: string;
  template_id: string;
  template_name: string;
  title: string;
  variables_values: Record<string, any>;
  source_doc_ids: string[];
  content_md: string;
  citations: Citation[];
  promoted_doc_id?: string | null;
  created_at: string;
}

export interface AppSettings {
  provider: "demo" | "gemini" | "openai";
  gemini_api_key_set: boolean;
  gemini_model: string;
  openai_api_key_set: boolean;
  openai_model: string;
  org_name_en: string;
  org_name_he: string;
}

async function apiFetch<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  getClassifications: () => apiFetch<ClassificationField[]>("/api/classifications"),
  createClassification: (data: Omit<ClassificationField, "id">) =>
    apiFetch<ClassificationField>("/api/classifications", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }),
  deleteClassification: (id: string) =>
    apiFetch<{ ok: boolean }>(`/api/classifications/${id}`, { method: "DELETE" }),

  getDocuments: (params?: Record<string, string>) => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : "";
    return apiFetch<DocumentItem[]>(`/api/documents${qs}`);
  },
  getDocument: (id: string) => apiFetch<DocumentItem>(`/api/documents/${id}`),
  uploadDocument: (formData: FormData) =>
    apiFetch<DocumentItem>("/api/documents/upload", {
      method: "POST",
      body: formData,
    }),
  updateDocumentClassification: (
    id: string,
    payload: {
      title?: string;
      classification: Record<string, any>;
      classification_status: string;
      external_url?: string | null;
    }
  ) =>
    apiFetch<DocumentItem>(`/api/documents/${id}/classification`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  deleteDocument: (id: string) =>
    apiFetch<{ ok: boolean }>(`/api/documents/${id}`, { method: "DELETE" }),

  getChatHistory: (sessionId = "default") =>
    apiFetch<ChatMessage[]>(`/api/chat?session_id=${encodeURIComponent(sessionId)}`),
  sendChat: (payload: {
    session_id?: string;
    question: string;
    doc_ids?: string[] | null;
    filters?: Record<string, any> | null;
    language: string;
  }) =>
    apiFetch<any>("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  clearChat: (sessionId = "default") =>
    apiFetch<{ ok: boolean }>(`/api/chat?session_id=${encodeURIComponent(sessionId)}`, {
      method: "DELETE",
    }),

  getTemplates: () => apiFetch<ReportTemplate[]>("/api/templates"),
  createTemplate: (payload: Omit<ReportTemplate, "id" | "created_at">) =>
    apiFetch<ReportTemplate>("/api/templates", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  deleteTemplate: (id: string) =>
    apiFetch<{ ok: boolean }>(`/api/templates/${id}`, { method: "DELETE" }),

  generateResult: (payload: {
    template_id: string;
    title?: string;
    variables_values: Record<string, any>;
  }) =>
    apiFetch<GeneratedResult>("/api/results/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getResults: () => apiFetch<GeneratedResult[]>("/api/results"),
  promoteResult: (id: string) =>
    apiFetch<{ ok: boolean; doc_id: string }>(`/api/results/${id}/promote`, {
      method: "POST",
    }),

  getSettings: () => apiFetch<AppSettings>("/api/settings"),
  saveSettings: (payload: any) =>
    apiFetch<AppSettings>("/api/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
};
