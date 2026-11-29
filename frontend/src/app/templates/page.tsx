"use client";

import React, { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  CheckCircle2,
  Download,
  LayoutTemplate,
  Play,
  Plus,
  Sparkles,
  UploadCloud,
  X,
} from "lucide-react";
import {
  api,
  DocumentItem,
  GeneratedResult,
  ReportTemplate,
  TemplateVariable,
} from "../../lib/api";
import { useI18n } from "../../lib/i18n";

export default function TemplatesPage() {
  const { lang, t } = useI18n();
  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [selectedTpl, setSelectedTpl] = useState<ReportTemplate | null>(null);
  const [varValues, setVarValues] = useState<Record<string, any>>({});
  const [customTitle, setCustomTitle] = useState("");
  const [generating, setGenerating] = useState(false);
  const [result, setResult] = useState<GeneratedResult | null>(null);
  const [promoting, setPromoting] = useState(false);

  // New Template modal
  const [showNew, setShowNew] = useState(false);
  const [newName, setNewName] = useState("");
  const [newNameHe, setNewNameHe] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [newPrompt, setNewPrompt] = useState(
    "Generate a structured report for {{topic}} in language {{output_language}}."
  );
  const [newVars, setNewVars] = useState<TemplateVariable[]>([
    {
      key: "topic",
      label_en: "Topic",
      label_he: "נושא",
      var_type: "text",
      options: [],
      required: true,
      default_value: "",
    },
    {
      key: "output_language",
      label_en: "Language",
      label_he: "שפה",
      var_type: "select",
      options: ["en", "he"],
      required: true,
      default_value: "en",
    },
  ]);

  const loadAll = async () => {
    const [tpls, d] = await Promise.all([api.getTemplates(), api.getDocuments()]);
    setTemplates(tpls);
    setDocs(d);
    if (tpls.length > 0 && !selectedTpl) {
      selectTemplate(tpls[0], d);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const selectTemplate = (tpl: ReportTemplate, allDocs: DocumentItem[] = docs) => {
    setSelectedTpl(tpl);
    setResult(null);
    setCustomTitle("");
    const initVals: Record<string, any> = {};
    for (const v of tpl.variables) {
      if (v.var_type === "document_picker" && !v.default_value) {
        const match = allDocs.find(
          (d) =>
            !v.filter_doc_type ||
            d.classification?.doc_type === v.filter_doc_type
        );
        initVals[v.key] = match?.id || "";
      } else {
        initVals[v.key] = v.default_value ?? "";
      }
    }
    setVarValues(initVals);
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedTpl) return;
    setGenerating(true);
    try {
      const res = await api.generateResult({
        template_id: selectedTpl.id,
        title: customTitle.trim() || undefined,
        variables_values: varValues,
      });
      setResult(res);
    } finally {
      setGenerating(false);
    }
  };

  const handlePromote = async () => {
    if (!result) return;
    setPromoting(true);
    try {
      const resp = await api.promoteResult(result.id);
      setResult({ ...result, promoted_doc_id: resp.doc_id });
    } finally {
      setPromoting(false);
    }
  };

  const handleCreateTemplate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim()) return;
    const created = await api.createTemplate({
      name: newName.trim(),
      name_he: newNameHe.trim() || newName.trim(),
      description: newDesc.trim(),
      description_he: newDesc.trim(),
      variables: newVars,
      prompt_template: newPrompt,
      default_source_filters: {},
      output_classification: { doc_type: "Report" },
    });
    setShowNew(false);
    setNewName("");
    setNewNameHe("");
    setNewDesc("");
    await loadAll();
    selectTemplate(created);
  };

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{t("navTemplates")}</h1>
          <p className="text-sm text-slate-500">
            {lang === "he"
              ? "הגדרת תבניות דוחות עם משתנים, הפקת תוצרים מבוססי ידע ושמירתם"
              : "Define variable-driven report templates, generate grounded outputs, and save results."}
          </p>
        </div>
        <button
          onClick={() => setShowNew(true)}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-sm font-semibold cursor-pointer"
        >
          <Plus className="h-4 w-4" />
          <span>{t("newTemplate")}</span>
        </button>
      </div>

      {/* Template Selector Tabs */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {templates.map((tpl) => {
          const active = selectedTpl?.id === tpl.id;
          return (
            <button
              key={tpl.id}
              onClick={() => selectTemplate(tpl)}
              className={`text-start p-4 rounded-xl border transition-all cursor-pointer ${
                active
                  ? "bg-indigo-50 border-indigo-400 shadow-sm"
                  : "bg-white border-slate-200 hover:border-slate-300"
              }`}
            >
              <div className="flex items-center gap-2 font-bold text-sm text-slate-900">
                <LayoutTemplate className="h-4 w-4 text-indigo-600 shrink-0" />
                <span>{lang === "he" && tpl.name_he ? tpl.name_he : tpl.name}</span>
              </div>
              <p className="text-xs text-slate-500 mt-1.5 line-clamp-2">
                {lang === "he" && tpl.description_he
                  ? tpl.description_he
                  : tpl.description}
              </p>
            </button>
          );
        })}
      </div>

      {/* Generator Workspace */}
      {selectedTpl && (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Form */}
          <form
            onSubmit={handleGenerate}
            className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-sm h-fit"
          >
            <h2 className="font-bold text-base text-slate-900">
              {lang === "he" && selectedTpl.name_he
                ? selectedTpl.name_he
                : selectedTpl.name}
            </h2>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                {lang === "he" ? "כותרת התוצר (אופציונלי)" : "Output Title (optional)"}
              </label>
              <input
                value={customTitle}
                onChange={(e) => setCustomTitle(e.target.value)}
                placeholder={`${selectedTpl.name} — ...`}
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
              />
            </div>

            {selectedTpl.variables.map((v) => (
              <div key={v.key}>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  {lang === "he" && v.label_he ? v.label_he : v.label_en}
                  {v.required && <span className="text-rose-500"> *</span>}
                </label>

                {v.var_type === "document_picker" ? (
                  <select
                    value={varValues[v.key] || ""}
                    onChange={(e) =>
                      setVarValues({ ...varValues, [v.key]: e.target.value })
                    }
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm bg-white"
                  >
                    <option value="">-- Select Document --</option>
                    {docs.map((d) => (
                      <option key={d.id} value={d.id}>
                        [{d.classification?.doc_type || "Doc"}] {d.title}
                      </option>
                    ))}
                  </select>
                ) : v.var_type === "select" ? (
                  <select
                    value={varValues[v.key] || ""}
                    onChange={(e) =>
                      setVarValues({ ...varValues, [v.key]: e.target.value })
                    }
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm bg-white"
                  >
                    {v.options.map((opt) => (
                      <option key={opt} value={opt}>
                        {opt}
                      </option>
                    ))}
                  </select>
                ) : v.var_type === "textarea" ? (
                  <textarea
                    rows={3}
                    value={varValues[v.key] || ""}
                    onChange={(e) =>
                      setVarValues({ ...varValues, [v.key]: e.target.value })
                    }
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
                  />
                ) : (
                  <input
                    type={v.var_type === "date" ? "date" : "text"}
                    value={varValues[v.key] || ""}
                    onChange={(e) =>
                      setVarValues({ ...varValues, [v.key]: e.target.value })
                    }
                    className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
                  />
                )}
              </div>
            ))}

            <button
              type="submit"
              disabled={generating}
              className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
            >
              <Play className="h-4 w-4" />
              <span>{generating ? "..." : t("generateReport")}</span>
            </button>
          </form>

          {/* Output Preview */}
          <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm min-h-[420px] flex flex-col">
            {!result ? (
              <div className="flex-1 flex flex-col items-center justify-center text-center text-slate-400 space-y-2">
                <Sparkles className="h-8 w-8 text-indigo-300" />
                <p className="text-sm">
                  {lang === "he"
                    ? "מלא את המשתנים ולחץ על 'הפק דוח / מסמך' כדי ליצור תוצר מבוסס מקורות."
                    : "Fill in the variables and click 'Generate Report' to produce a grounded document."}
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100">
                  <div>
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
                      <CheckCircle2 className="h-3 w-3" /> {t("saveResult")}
                    </span>
                    <h3 className="font-bold text-base text-slate-900 mt-1">
                      {result.title}
                    </h3>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    <a
                      href={`/api/results/${result.id}/export?format=md`}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-xs font-medium"
                    >
                      <Download className="h-3.5 w-3.5" />
                      {t("exportMd")}
                    </a>
                    <a
                      href={`/api/results/${result.id}/export?format=docx`}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-xs font-medium"
                    >
                      <Download className="h-3.5 w-3.5" />
                      {t("exportDocx")}
                    </a>
                    <button
                      onClick={handlePromote}
                      disabled={promoting || !!result.promoted_doc_id}
                      className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 disabled:opacity-60 text-xs font-semibold cursor-pointer"
                    >
                      <UploadCloud className="h-3.5 w-3.5" />
                      {result.promoted_doc_id ? t("promoted") : t("promoteKb")}
                    </button>
                  </div>
                </div>

                <div
                  dir={
                    result.variables_values?.output_language === "he"
                      ? "rtl"
                      : "ltr"
                  }
                  className="prose-protocool text-sm text-slate-800"
                >
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {result.content_md}
                  </ReactMarkdown>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* New Template Modal */}
      {showNew && (
        <div className="fixed inset-0 z-50 bg-slate-900/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleCreateTemplate}
            className="bg-white rounded-2xl max-w-2xl w-full p-6 space-y-4 shadow-xl max-h-[90vh] overflow-y-auto"
          >
            <div className="flex items-center justify-between">
              <h2 className="font-bold text-lg">{t("newTemplate")}</h2>
              <button
                type="button"
                onClick={() => setShowNew(false)}
                className="p-1 rounded-lg hover:bg-slate-100 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Template Name (EN)
                </label>
                <input
                  required
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  שם תבנית (עברית)
                </label>
                <input
                  value={newNameHe}
                  onChange={(e) => setNewNameHe(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Description
              </label>
              <input
                value={newDesc}
                onChange={(e) => setNewDesc(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm"
              />
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-medium text-slate-600">
                  Variables (use {"{{key}}"} in prompt)
                </label>
                <button
                  type="button"
                  onClick={() =>
                    setNewVars([
                      ...newVars,
                      {
                        key: `var_${newVars.length + 1}`,
                        label_en: "New Variable",
                        label_he: "משתנה חדש",
                        var_type: "text",
                        options: [],
                        required: false,
                        default_value: "",
                      },
                    ])
                  }
                  className="text-xs text-indigo-600 font-semibold cursor-pointer"
                >
                  + Add Variable
                </button>
              </div>
              <div className="space-y-2">
                {newVars.map((nv, idx) => (
                  <div key={idx} className="flex gap-2 items-center">
                    <input
                      value={nv.key}
                      onChange={(e) => {
                        const copy = [...newVars];
                        copy[idx].key = e.target.value;
                        setNewVars(copy);
                      }}
                      placeholder="key"
                      className="w-32 px-2.5 py-1.5 rounded border border-slate-200 text-xs font-mono"
                    />
                    <input
                      value={nv.label_en}
                      onChange={(e) => {
                        const copy = [...newVars];
                        copy[idx].label_en = e.target.value;
                        setNewVars(copy);
                      }}
                      placeholder="Label"
                      className="flex-1 px-2.5 py-1.5 rounded border border-slate-200 text-xs"
                    />
                    <select
                      value={nv.var_type}
                      onChange={(e) => {
                        const copy = [...newVars];
                        copy[idx].var_type = e.target.value as any;
                        setNewVars(copy);
                      }}
                      className="px-2 py-1.5 rounded border border-slate-200 text-xs bg-white"
                    >
                      <option value="text">text</option>
                      <option value="textarea">textarea</option>
                      <option value="date">date</option>
                      <option value="document_picker">document_picker</option>
                    </select>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">
                Prompt & Structure Instructions
              </label>
              <textarea
                rows={4}
                value={newPrompt}
                onChange={(e) => setNewPrompt(e.target.value)}
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-sm font-mono"
              />
            </div>

            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowNew(false)}
                className="px-4 py-2 rounded-lg border border-slate-200 text-sm cursor-pointer"
              >
                {t("cancel")}
              </button>
              <button
                type="submit"
                className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold cursor-pointer"
              >
                Save Template
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
