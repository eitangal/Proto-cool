"use client";

import React, { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  CheckSquare,
  ExternalLink,
  FileText,
  Filter,
  Send,
  Sparkles,
  Square,
  Trash2,
} from "lucide-react";
import {
  api,
  ChatMessage,
  Citation,
  ClassificationField,
  DocumentItem,
} from "../../lib/api";
import { useI18n } from "../../lib/i18n";

export default function NotebookPage() {
  const { lang, t } = useI18n();
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [fields, setFields] = useState<ClassificationField[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [filterDocType, setFilterDocType] = useState("");
  const [filterOrgUnit, setFilterOrgUnit] = useState("");

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [sending, setSending] = useState(false);

  const [activeCitation, setActiveCitation] = useState<Citation | null>(null);
  const [activeDocMd, setActiveDocMd] = useState<string>("");

  useEffect(() => {
    Promise.all([
      api.getDocuments(),
      api.getClassifications(),
      api.getChatHistory("default"),
    ]).then(([d, f, h]) => {
      setDocs(d);
      setFields(f);
      setSelectedIds(d.map((x) => x.id));
      setMessages(h);
    });
  }, []);

  const filteredDocs = docs.filter((d) => {
    if (filterDocType && d.classification?.doc_type !== filterDocType) return false;
    if (filterOrgUnit && d.classification?.org_unit !== filterOrgUnit) return false;
    return true;
  });

  const toggleDoc = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleSelectCitation = async (c: Citation) => {
    setActiveCitation(c);
    try {
      const detail = await api.getDocument(c.doc_id);
      setActiveDocMd(detail.markdown_content || "");
    } catch {
      setActiveDocMd(c.excerpt);
    }
  };

  const handleSend = async (e?: React.FormEvent, presetQ?: string) => {
    e?.preventDefault();
    const qText = (presetQ ?? question).trim();
    if (!qText || sending) return;

    const tempUser: ChatMessage = {
      id: "tmp_" + Date.now(),
      session_id: "default",
      role: "user",
      content: qText,
      citations: [],
      applied_filters: {},
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUser]);
    if (!presetQ) setQuestion("");
    setSending(true);

    try {
      const filters: Record<string, string> = {};
      if (filterDocType) filters.doc_type = filterDocType;
      if (filterOrgUnit) filters.org_unit = filterOrgUnit;

      const resp = await api.sendChat({
        session_id: "default",
        question: qText,
        doc_ids: selectedIds.length > 0 ? selectedIds : null,
        filters: Object.keys(filters).length > 0 ? filters : null,
        language: lang,
      });

      const asstMsg: ChatMessage = {
        id: resp.id,
        session_id: resp.session_id,
        role: "assistant",
        content: resp.answer,
        citations: resp.citations || [],
        applied_filters: resp.applied_filters || {},
        created_at: resp.created_at,
      };
      setMessages((prev) => [...prev, asstMsg]);
      if (resp.citations?.length > 0) {
        handleSelectCitation(resp.citations[0]);
      }
    } finally {
      setSending(false);
    }
  };

  const handleClear = async () => {
    await api.clearChat("default");
    setMessages([]);
    setActiveCitation(null);
  };

  const docTypeField = fields.find((f) => f.key === "doc_type");
  const orgUnitField = fields.find((f) => f.key === "org_unit");

  const starterPrompts =
    lang === "he"
      ? [
          "מהן ההחלטות שהתקבלו בישיבת ההנהלה האחרונה?",
          "סכם את הישגי התשתיות והקהילה ברבעון 3",
          "אילו פרויקטים אושרו ומה התקציב שלהם?",
        ]
      : [
          "What decisions were approved in the latest management meeting?",
          "Summarize Q3 achievements in Infrastructure and Community",
          "Which projects have pending tenders or deadlines?",
        ];

  return (
    <div className="h-[calc(100vh-0px)] flex flex-col lg:flex-row overflow-hidden">
      {/* Left Panel: Sources & Classification Filters */}
      <div className="w-full lg:w-72 bg-white border-e border-slate-200 flex flex-col shrink-0 max-h-[35vh] lg:max-h-full">
        <div className="p-4 border-b border-slate-200 space-y-2.5">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-sm text-slate-800 flex items-center gap-1.5">
              <Filter className="h-4 w-4 text-indigo-600" />
              {t("activeSources")} ({selectedIds.length}/{docs.length})
            </h2>
            <div className="flex gap-2 text-xs">
              <button
                onClick={() => setSelectedIds(filteredDocs.map((d) => d.id))}
                className="text-indigo-600 hover:underline cursor-pointer"
              >
                {t("selectAll")}
              </button>
              <button
                onClick={() => setSelectedIds([])}
                className="text-slate-400 hover:underline cursor-pointer"
              >
                {t("clearAll")}
              </button>
            </div>
          </div>

          <select
            value={filterDocType}
            onChange={(e) => setFilterDocType(e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 text-xs bg-slate-50"
          >
            <option value="">{t("allTypes")}</option>
            {docTypeField?.options.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>

          <select
            value={filterOrgUnit}
            onChange={(e) => setFilterOrgUnit(e.target.value)}
            className="w-full px-2.5 py-1.5 rounded-lg border border-slate-200 text-xs bg-slate-50"
          >
            <option value="">{t("allUnits")}</option>
            {orgUnitField?.options.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-1">
          {filteredDocs.map((d) => {
            const checked = selectedIds.includes(d.id);
            return (
              <button
                key={d.id}
                onClick={() => toggleDoc(d.id)}
                className={`w-full text-start p-2.5 rounded-lg border text-xs transition-colors flex items-start gap-2 cursor-pointer ${
                  checked
                    ? "bg-indigo-50/70 border-indigo-200 text-slate-900"
                    : "bg-white border-transparent hover:bg-slate-50 text-slate-500"
                }`}
              >
                {checked ? (
                  <CheckSquare className="h-4 w-4 text-indigo-600 shrink-0 mt-0.5" />
                ) : (
                  <Square className="h-4 w-4 text-slate-300 shrink-0 mt-0.5" />
                )}
                <div className="min-w-0">
                  <div className="font-medium truncate">{d.title}</div>
                  <div className="text-[11px] text-slate-400 truncate">
                    {d.classification?.doc_type} · {d.classification?.org_unit}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Center Panel: Grounded Chat */}
      <div className="flex-1 flex flex-col bg-slate-50 min-w-0">
        <div className="px-5 py-3 bg-white border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-indigo-600" />
            <h1 className="font-bold text-sm text-slate-900">{t("navNotebook")}</h1>
          </div>
          {messages.length > 0 && (
            <button
              onClick={handleClear}
              className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-rose-600 cursor-pointer"
            >
              <Trash2 className="h-3.5 w-3.5" />
              {t("clearChat")}
            </button>
          )}
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 ? (
            <div className="max-w-xl mx-auto py-12 text-center space-y-4">
              <div className="h-12 w-12 rounded-2xl bg-indigo-100 text-indigo-600 flex items-center justify-center mx-auto">
                <Sparkles className="h-6 w-6" />
              </div>
              <h2 className="text-lg font-bold text-slate-800">
                {lang === "he"
                  ? "שאל שאלות מבוססות מקורות"
                  : "Ask Grounded Questions Across Your Knowledge Base"}
              </h2>
              <div className="flex flex-col gap-2">
                {starterPrompts.map((p) => (
                  <button
                    key={p}
                    onClick={() => handleSend(undefined, p)}
                    className="px-4 py-2.5 rounded-xl bg-white border border-slate-200 hover:border-indigo-300 text-sm text-slate-700 text-start shadow-sm cursor-pointer"
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${
                  m.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-2xl rounded-2xl px-4 py-3 text-sm shadow-sm ${
                    m.role === "user"
                      ? "bg-indigo-600 text-white"
                      : "bg-white border border-slate-200 text-slate-800"
                  }`}
                >
                  {m.role === "assistant" &&
                    m.applied_filters &&
                    Object.keys(m.applied_filters).length > 0 && (
                      <div className="mb-2 inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-indigo-50 text-indigo-700 text-[11px] font-medium">
                        <Filter className="h-3 w-3" />
                        <span>
                          {t("smartFilterNote")}:{" "}
                          {Object.entries(m.applied_filters)
                            .map(([k, v]) => `${k}=${v}`)
                            .join(", ")}
                        </span>
                      </div>
                    )}

                  <div className="prose-protocool">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {m.content}
                    </ReactMarkdown>
                  </div>

                  {m.citations && m.citations.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-slate-100 flex flex-wrap gap-1.5">
                      {m.citations.map((c) => (
                        <button
                          key={c.index}
                          onClick={() => handleSelectCitation(c)}
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-medium cursor-pointer transition-colors ${
                            activeCitation?.doc_id === c.doc_id &&
                            activeCitation?.index === c.index
                              ? "bg-indigo-600 text-white"
                              : "bg-slate-100 hover:bg-indigo-100 text-slate-700"
                          }`}
                        >
                          <span>[{c.index}]</span>
                          <span className="truncate max-w-[160px]">
                            {c.doc_title}
                          </span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>

        <form
          onSubmit={(e) => handleSend(e)}
          className="p-4 bg-white border-t border-slate-200 flex gap-2"
        >
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={t("askPlaceholder")}
            className="flex-1 px-4 py-2.5 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button
            type="submit"
            disabled={sending || !question.trim()}
            className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Send className="h-4 w-4" />
            <span>{t("send")}</span>
          </button>
        </form>
      </div>

      {/* Right Panel: Source Inspector */}
      <div className="w-full lg:w-96 bg-white border-s border-slate-200 flex flex-col shrink-0 max-h-[40vh] lg:max-h-full">
        <div className="p-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="font-bold text-sm text-slate-800 flex items-center gap-1.5">
            <FileText className="h-4 w-4 text-indigo-600" />
            {t("sourceInspector")}
          </h2>
          {activeCitation?.original_url && (
            <a
              href={activeCitation.original_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-xs text-indigo-600 hover:underline font-medium"
            >
              <ExternalLink className="h-3.5 w-3.5" />
              {t("openOriginal")}
            </a>
          )}
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          {!activeCitation ? (
            <p className="text-xs text-slate-400 text-center py-10">
              {t("clickCitation")}
            </p>
          ) : (
            <div className="space-y-4">
              <div>
                <div className="text-xs font-bold text-indigo-600 mb-0.5">
                  [{activeCitation.index}] {activeCitation.heading_path}
                </div>
                <div className="text-sm font-semibold text-slate-900">
                  {activeCitation.doc_title}
                </div>
                <div className="flex flex-wrap gap-1 mt-2">
                  {Object.entries(activeCitation.classification || {}).map(
                    ([k, v]) =>
                      v ? (
                        <span
                          key={k}
                          className="px-2 py-0.5 rounded bg-slate-100 text-slate-600 text-[11px]"
                        >
                          {k}: {String(v)}
                        </span>
                      ) : null
                  )}
                </div>
              </div>

              <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-xs text-slate-800">
                <div className="font-semibold text-amber-800 mb-1">
                  Matched Excerpt
                </div>
                <div className="whitespace-pre-wrap">{activeCitation.excerpt}</div>
              </div>

              <div className="border-t border-slate-100 pt-3 prose-protocool text-xs text-slate-700">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {activeDocMd}
                </ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
