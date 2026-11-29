"use client";

import React, { useEffect, useState, useCallback } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  CheckCircle2,
  ExternalLink,
  FileCode2,
  FileUp,
  Search,
  Sparkles,
  Tag,
  Trash2,
  X,
} from "lucide-react";
import { api, ClassificationField, DocumentItem } from "../lib/api";
import { useI18n } from "../lib/i18n";

export default function LibraryPage() {
  const { lang, t } = useI18n();
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [fields, setFields] = useState<ClassificationField[]>([]);
  const [search, setSearch] = useState("");
  const [filterDocType, setFilterDocType] = useState("");
  const [filterOrgUnit, setFilterOrgUnit] = useState("");
  const [loading, setLoading] = useState(true);

  // Upload modal
  const [showUpload, setShowUpload] = useState(false);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadExtUrl, setUploadExtUrl] = useState("");
  const [uploading, setUploading] = useState(false);

  // Detail / Edit drawer
  const [selectedDoc, setSelectedDoc] = useState<DocumentItem | null>(null);
  const [editCls, setEditCls] = useState<Record<string, any>>({});
  const [editTitle, setEditTitle] = useState("");
  const [savingCls, setSavingCls] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (filterDocType) params.doc_type = filterDocType;
      if (filterOrgUnit) params.org_unit = filterOrgUnit;
      if (search.trim()) params.q = search.trim();
      const [d, f] = await Promise.all([
        api.getDocuments(params),
        api.getClassifications(),
      ]);
      setDocs(d);
      setFields(f);
    } finally {
      setLoading(false);
    }
  }, [filterDocType, filterOrgUnit, search]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", uploadFile);
      if (uploadTitle.trim()) fd.append("title", uploadTitle.trim());
      if (uploadExtUrl.trim()) fd.append("external_url", uploadExtUrl.trim());
      const created = await api.uploadDocument(fd);
      setShowUpload(false);
      setUploadFile(null);
      setUploadTitle("");
      setUploadExtUrl("");
      await loadData();
      openInspector(created.id);
    } finally {
      setUploading(false);
    }
  };

  const openInspector = async (docId: string) => {
    const detail = await api.getDocument(docId);
    setSelectedDoc(detail);
    setEditCls(detail.classification || {});
    setEditTitle(detail.title);
  };

  const handleSaveClassification = async () => {
    if (!selectedDoc) return;
    setSavingCls(true);
    try {
      const updated = await api.updateDocumentClassification(selectedDoc.id, {
        title: editTitle,
        classification: editCls,
        classification_status: "verified",
      });
      setSelectedDoc({ ...selectedDoc, ...updated });
      await loadData();
    } finally {
      setSavingCls(false);
    }
  };

  const handleDelete = async (id: string) => {
    await api.deleteDocument(id);
    if (selectedDoc?.id === id) setSelectedDoc(null);
    await loadData();
  };

  const docTypeField = fields.find((f) => f.key === "doc_type");
  const orgUnitField = fields.find((f) => f.key === "org_unit");

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{t("navLibrary")}</h1>
          <p className="text-sm text-slate-500">
            {lang === "he"
              ? "העלאת מסמכים, סיווג אוטומטי לפי הוראות מוגדרות, המרה ל-Markdown ואינדוקס ל-RAG"
              : "Upload documents, auto-classify against preset instructions, extract to Markdown, and index to RAG."}
          </p>
        </div>
        <button
          onClick={() => setShowUpload(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold shadow-sm cursor-pointer"
        >
          <FileUp className="h-4 w-4" />
          <span>{t("uploadDoc")}</span>
        </button>
      </div>

      {/* Filter Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-wrap gap-3 items-center">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="h-4 w-4 text-slate-400 absolute top-3 start-3" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t("searchPlaceholder")}
            className="w-full ps-9 pe-3 py-2 rounded-lg border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <select
          value={filterDocType}
          onChange={(e) => setFilterDocType(e.target.value)}
          className="px-3 py-2 rounded-lg border border-slate-200 text-sm bg-white"
        >
          <option value="">{t("allTypes")}</option>
          {docTypeField?.options.map((opt) => (
            <option key={opt} value={opt}>
              {opt}
            </option>
          ))}
        </select>
        <select
          value={filterOrgUnit}
          onChange={(e) => setFilterOrgUnit(e.target.value)}
          className="px-3 py-2 rounded-lg border border-slate-200 text-sm bg-white"
        >
          <option value="">{t("allUnits")}</option>
          {orgUnitField?.options.map((opt) => (
            <option key={opt} value={opt}>
              {opt}
            </option>
          ))}
        </select>
      </div>

      {/* Document Grid */}
      {loading ? (
        <div className="text-sm text-slate-500 py-10 text-center">Loading...</div>
      ) : docs.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-10 text-center text-slate-500 text-sm">
          {t("noDocs")}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {docs.map((doc) => (
            <div
              key={doc.id}
              className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm hover:shadow-md transition-shadow flex flex-col justify-between gap-3"
            >
              <div className="space-y-2.5">
                <div className="flex items-start justify-between gap-2">
                  <h3
                    dir={doc.language === "he" ? "rtl" : "ltr"}
                    className="font-semibold text-slate-900 line-clamp-2 text-base"
                  >
                    {doc.title}
                  </h3>
                  <span
                    className={`shrink-0 inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium ${
                      doc.classification_status === "verified"
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : "bg-amber-50 text-amber-700 border border-amber-200"
                    }`}
                  >
                    {doc.classification_status === "verified" ? (
                      <CheckCircle2 className="h-3 w-3" />
                    ) : (
                      <Sparkles className="h-3 w-3" />
                    )}
                    {doc.classification_status === "verified"
                      ? t("verified")
                      : t("autoClassified")}
                  </span>
                </div>

                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(doc.classification || {}).map(([k, v]) =>
                    v ? (
                      <span
                        key={k}
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-xs"
                      >
                        <Tag className="h-3 w-3 text-slate-400" />
                        <span className="font-medium">{String(v)}</span>
                      </span>
                    ) : null
                  )}
                </div>

                <div className="text-xs text-slate-400">
                  {doc.original_filename} · {doc.chunk_count} {t("chunksIndexed")}
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2 text-xs">
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => openInspector(doc.id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-medium cursor-pointer"
                  >
                    <FileCode2 className="h-3.5 w-3.5" />
                    <span>{t("viewMarkdown")}</span>
                  </button>
                  {doc.original_url && (
                    <a
                      href={doc.original_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-100 text-slate-700 hover:bg-slate-200 font-medium"
                    >
                      <ExternalLink className="h-3.5 w-3.5" />
                      <span>{t("openOriginal")}</span>
                    </a>
                  )}
                </div>
                <button
                  onClick={() => handleDelete(doc.id)}
                  title={t("delete")}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 cursor-pointer"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Upload Modal */}
      {showUpload && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleUpload}
            className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-4 shadow-xl"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">{t("uploadDoc")}</h2>
              <button
                type="button"
                onClick={() => setShowUpload(false)}
                className="p-1 rounded-lg hover:bg-slate-100 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <label className="block border-2 border-dashed border-slate-300 hover:border-indigo-400 rounded-xl p-6 text-center cursor-pointer bg-slate-50">
              <FileUp className="h-8 w-8 text-indigo-500 mx-auto mb-2" />
              <div className="text-sm font-medium text-slate-700">
                {uploadFile ? uploadFile.name : t("dropFile")}
              </div>
              <input
                type="file"
                accept=".pdf,.docx,.txt,.md,.srt,.vtt"
                className="hidden"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
              />
            </label>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                {t("titleLabel")}
              </label>
              <input
                value={uploadTitle}
                onChange={(e) => setUploadTitle(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                {t("externalUrlLabel")}
              </label>
              <input
                value={uploadExtUrl}
                onChange={(e) => setUploadExtUrl(e.target.value)}
                placeholder="https://drive.google.com/..."
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowUpload(false)}
                className="px-4 py-2 rounded-lg border border-slate-200 text-sm cursor-pointer"
              >
                {t("cancel")}
              </button>
              <button
                type="submit"
                disabled={!uploadFile || uploading}
                className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold cursor-pointer"
              >
                {uploading ? t("uploading") : t("uploadDoc")}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Document Inspector & Classification Editor Modal */}
      {selectedDoc && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-5xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <h2 className="font-bold text-lg text-slate-900">
                  {selectedDoc.title}
                </h2>
                {selectedDoc.original_url && (
                  <a
                    href={selectedDoc.original_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 text-xs font-medium"
                  >
                    <ExternalLink className="h-3.5 w-3.5" />
                    {t("openOriginal")}
                  </a>
                )}
              </div>
              <button
                onClick={() => setSelectedDoc(null)}
                className="p-1.5 rounded-lg hover:bg-slate-100 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto grid grid-cols-1 lg:grid-cols-3 divide-y lg:divide-y-0 lg:divide-x divide-slate-200">
              {/* Left: Classification Form */}
              <div className="p-5 space-y-4 bg-slate-50">
                <h3 className="font-semibold text-sm text-slate-800">
                  {t("editClassification")}
                </h3>
                {selectedDoc.classification_rationale && (
                  <p className="text-xs text-slate-500 bg-white p-2.5 rounded-lg border border-slate-200">
                    {selectedDoc.classification_rationale}
                  </p>
                )}

                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Title
                  </label>
                  <input
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    className="w-full px-3 py-1.5 rounded-lg border border-slate-200 text-sm bg-white"
                  />
                </div>

                {fields.map((f) => (
                  <div key={f.id}>
                    <label className="block text-xs font-medium text-slate-600 mb-1">
                      {lang === "he" ? f.label_he : f.label_en}
                    </label>
                    {f.field_type === "enum" && f.options.length > 0 ? (
                      <select
                        value={editCls[f.key] || ""}
                        onChange={(e) =>
                          setEditCls({ ...editCls, [f.key]: e.target.value })
                        }
                        className="w-full px-3 py-1.5 rounded-lg border border-slate-200 text-sm bg-white"
                      >
                        <option value="">--</option>
                        {f.options.map((opt) => (
                          <option key={opt} value={opt}>
                            {opt}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type={f.field_type === "date" ? "date" : "text"}
                        value={editCls[f.key] || ""}
                        onChange={(e) =>
                          setEditCls({ ...editCls, [f.key]: e.target.value })
                        }
                        className="w-full px-3 py-1.5 rounded-lg border border-slate-200 text-sm bg-white"
                      />
                    )}
                  </div>
                ))}

                <button
                  onClick={handleSaveClassification}
                  disabled={savingCls}
                  className="w-full py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold cursor-pointer"
                >
                  {savingCls ? "..." : t("saveChanges")}
                </button>
              </div>

              {/* Right: Extracted Markdown */}
              <div
                dir={selectedDoc.language === "he" ? "rtl" : "ltr"}
                className="lg:col-span-2 p-6 overflow-y-auto prose-protocool text-sm text-slate-800"
              >
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {selectedDoc.markdown_content || ""}
                </ReactMarkdown>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
