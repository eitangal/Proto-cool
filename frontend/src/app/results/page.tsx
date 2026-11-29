"use client";

import React, { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Download, FolderArchive, UploadCloud } from "lucide-react";
import { api, GeneratedResult } from "../../lib/api";
import { useI18n } from "../../lib/i18n";

export default function ResultsPage() {
  const { lang, t } = useI18n();
  const [results, setResults] = useState<GeneratedResult[]>([]);
  const [selected, setSelected] = useState<GeneratedResult | null>(null);

  const load = async () => {
    const r = await api.getResults();
    setResults(r);
    if (r.length > 0 && !selected) setSelected(r[0]);
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handlePromote = async (id: string) => {
    const resp = await api.promoteResult(id);
    setResults((prev) =>
      prev.map((x) => (x.id === id ? { ...x, promoted_doc_id: resp.doc_id } : x))
    );
    if (selected?.id === id) {
      setSelected({ ...selected, promoted_doc_id: resp.doc_id });
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">{t("navResults")}</h1>
        <p className="text-sm text-slate-500">
          {lang === "he"
            ? "ארכיון כל הפרוטוקולים, המכתבים והדוחות שהופקו מהתבניות"
            : "Archive of all protocols, letters, and reports generated from templates."}
        </p>
      </div>

      {results.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-slate-400 space-y-2">
          <FolderArchive className="h-8 w-8 mx-auto text-slate-300" />
          <p className="text-sm">
            {lang === "he"
              ? "טרם הופקו תוצרים. עבור ללשונית תבניות דוחות כדי להפיק תוצר ראשון."
              : "No generated results yet. Go to Report Templates to generate your first document."}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="space-y-2.5">
            {results.map((r) => (
              <button
                key={r.id}
                onClick={() => setSelected(r)}
                className={`w-full text-start p-4 rounded-xl border transition-colors cursor-pointer ${
                  selected?.id === r.id
                    ? "bg-indigo-50 border-indigo-300"
                    : "bg-white border-slate-200 hover:border-slate-300"
                }`}
              >
                <div className="font-semibold text-sm text-slate-900">
                  {r.title}
                </div>
                <div className="text-xs text-slate-500 mt-1">
                  {r.template_name} · {r.created_at.slice(0, 10)}
                </div>
              </button>
            ))}
          </div>

          {selected && (
            <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100">
                <div>
                  <h2 className="font-bold text-lg text-slate-900">
                    {selected.title}
                  </h2>
                  <div className="flex flex-wrap gap-1.5 mt-1">
                    {Object.entries(selected.variables_values || {}).map(([k, v]) =>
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
                <div className="flex flex-wrap gap-2">
                  <a
                    href={`/api/results/${selected.id}/export?format=md`}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-medium"
                  >
                    <Download className="h-3.5 w-3.5" />
                    {t("exportMd")}
                  </a>
                  <a
                    href={`/api/results/${selected.id}/export?format=docx`}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-medium"
                  >
                    <Download className="h-3.5 w-3.5" />
                    {t("exportDocx")}
                  </a>
                  <button
                    onClick={() => handlePromote(selected.id)}
                    disabled={!!selected.promoted_doc_id}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 disabled:opacity-60 text-xs font-semibold cursor-pointer"
                  >
                    <UploadCloud className="h-3.5 w-3.5" />
                    {selected.promoted_doc_id ? t("promoted") : t("promoteKb")}
                  </button>
                </div>
              </div>

              <div
                dir={
                  selected.variables_values?.output_language === "he"
                    ? "rtl"
                    : "ltr"
                }
                className="prose-protocool text-sm text-slate-800"
              >
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {selected.content_md}
                </ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
