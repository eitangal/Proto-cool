"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Plus, Settings as SettingsIcon, Trash2 } from "lucide-react";
import { api, ClassificationField } from "../../lib/api";
import { useI18n } from "../../lib/i18n";

export default function SettingsPage() {
  const { lang, t } = useI18n();
  const [fields, setFields] = useState<ClassificationField[]>([]);
  const [provider, setProvider] = useState<"demo" | "gemini" | "openai">("demo");
  const [geminiKey, setGeminiKey] = useState("");
  const [geminiModel, setGeminiModel] = useState("gemini-2.5-flash");
  const [openaiKey, setOpenaiKey] = useState("");
  const [openaiModel, setOpenaiModel] = useState("gpt-4o-mini");
  const [savedMsg, setSavedMsg] = useState(false);

  // New classification field
  const [newKey, setNewKey] = useState("");
  const [newLabelEn, setNewLabelEn] = useState("");
  const [newLabelHe, setNewLabelHe] = useState("");
  const [newType, setNewType] = useState<"text" | "enum" | "date">("text");
  const [newOptions, setNewOptions] = useState("");
  const [newInstr, setNewInstr] = useState("");

  const load = async () => {
    const [f, s] = await Promise.all([api.getClassifications(), api.getSettings()]);
    setFields(f);
    setProvider(s.provider);
    setGeminiModel(s.gemini_model);
    setOpenaiModel(s.openai_model);
  };

  useEffect(() => {
    load();
  }, []);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.saveSettings({
      provider,
      gemini_api_key: geminiKey,
      gemini_model: geminiModel,
      openai_api_key: openaiKey,
      openai_model: openaiModel,
    });
    setSavedMsg(true);
    setTimeout(() => setSavedMsg(false), 2500);
  };

  const handleAddField = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newKey.trim() || !newLabelEn.trim()) return;
    await api.createClassification({
      key: newKey.trim().toLowerCase().replace(/\s+/g, "_"),
      label_en: newLabelEn.trim(),
      label_he: newLabelHe.trim() || newLabelEn.trim(),
      field_type: newType,
      options: newOptions
        .split(",")
        .map((x) => x.trim())
        .filter(Boolean),
      instruction_prompt: newInstr.trim(),
      required: false,
      sort_order: fields.length + 1,
    });
    setNewKey("");
    setNewLabelEn("");
    setNewLabelHe("");
    setNewOptions("");
    setNewInstr("");
    load();
  };

  return (
    <div className="p-6 max-w-5xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">{t("navSettings")}</h1>
        <p className="text-sm text-slate-500">
          {lang === "he"
            ? "ניהול שדות הסיווג והוראות ה-AI, ובחירת ספק המודל (Demo / Gemini / OpenAI)"
            : "Configure preset classification instructions and choose your AI provider (Demo / Gemini / OpenAI)."}
        </p>
      </div>

      {/* AI Provider Settings */}
      <form
        onSubmit={handleSaveSettings}
        className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4"
      >
        <div className="flex items-center justify-between">
          <h2 className="font-bold text-base text-slate-900 flex items-center gap-2">
            <SettingsIcon className="h-4 w-4 text-indigo-600" />
            {t("providerStatus")}
          </h2>
          {savedMsg && (
            <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-600">
              <CheckCircle2 className="h-4 w-4" /> Saved
            </span>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {(["demo", "gemini", "openai"] as const).map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => setProvider(p)}
              className={`p-3.5 rounded-xl border text-start cursor-pointer ${
                provider === p
                  ? "border-indigo-500 bg-indigo-50"
                  : "border-slate-200 hover:border-slate-300"
              }`}
            >
              <div className="font-bold text-sm uppercase">{p}</div>
              <div className="text-xs text-slate-500 mt-0.5">
                {p === "demo"
                  ? "Offline TF-IDF + Heuristic mode (no key needed)"
                  : p === "gemini"
                  ? "Google Gemini API + Embeddings"
                  : "OpenAI GPT + text-embedding-3"}
              </div>
            </button>
          ))}
        </div>

        {provider === "gemini" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
            <input
              type="password"
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
              placeholder="GEMINI_API_KEY (leave blank to keep existing)"
              className="px-3 py-2 rounded-lg border border-slate-200 text-sm"
            />
            <input
              value={geminiModel}
              onChange={(e) => setGeminiModel(e.target.value)}
              placeholder="gemini-2.5-flash"
              className="px-3 py-2 rounded-lg border border-slate-200 text-sm"
            />
          </div>
        )}

        {provider === "openai" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
            <input
              type="password"
              value={openaiKey}
              onChange={(e) => setOpenaiKey(e.target.value)}
              placeholder="OPENAI_API_KEY (leave blank to keep existing)"
              className="px-3 py-2 rounded-lg border border-slate-200 text-sm"
            />
            <input
              value={openaiModel}
              onChange={(e) => setOpenaiModel(e.target.value)}
              placeholder="gpt-4o-mini"
              className="px-3 py-2 rounded-lg border border-slate-200 text-sm"
            />
          </div>
        )}

        <button
          type="submit"
          className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold cursor-pointer"
        >
          {t("saveSettings")}
        </button>
      </form>

      {/* Preset Classification Fields */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-5">
        <h2 className="font-bold text-base text-slate-900">
          {lang === "he"
            ? "שדות והוראות סיווג מוגדרים מראש"
            : "Pre-set Classification Instructions"}
        </h2>

        <div className="space-y-2.5">
          {fields.map((f) => (
            <div
              key={f.id}
              className="p-3.5 rounded-xl border border-slate-200 flex items-start justify-between gap-4 bg-slate-50/50"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-sm text-slate-900">
                    {lang === "he" ? f.label_he : f.label_en}
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-200 text-slate-700 text-[11px] font-mono">
                    {f.key} ({f.field_type})
                  </span>
                </div>
                <p className="text-xs text-slate-600">{f.instruction_prompt}</p>
                {f.options.length > 0 && (
                  <div className="flex flex-wrap gap-1 pt-1">
                    {f.options.map((o) => (
                      <span
                        key={o}
                        className="px-2 py-0.5 rounded-md bg-white border border-slate-200 text-[11px] text-slate-600"
                      >
                        {o}
                      </span>
                    ))}
                  </div>
                )}
              </div>
              <button
                onClick={async () => {
                  await api.deleteClassification(f.id);
                  load();
                }}
                className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 cursor-pointer"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>

        {/* Add New Field */}
        <form
          onSubmit={handleAddField}
          className="pt-4 border-t border-slate-200 space-y-3"
        >
          <h3 className="font-semibold text-sm text-slate-800">{t("addField")}</h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-2.5">
            <input
              required
              value={newKey}
              onChange={(e) => setNewKey(e.target.value)}
              placeholder="field_key (e.g. quarter)"
              className="px-3 py-2 rounded-lg border border-slate-200 text-xs font-mono"
            />
            <input
              required
              value={newLabelEn}
              onChange={(e) => setNewLabelEn(e.target.value)}
              placeholder="Label (EN)"
              className="px-3 py-2 rounded-lg border border-slate-200 text-xs"
            />
            <input
              value={newLabelHe}
              onChange={(e) => setNewLabelHe(e.target.value)}
              placeholder="תווית (עברית)"
              className="px-3 py-2 rounded-lg border border-slate-200 text-xs"
            />
            <select
              value={newType}
              onChange={(e) => setNewType(e.target.value as any)}
              className="px-3 py-2 rounded-lg border border-slate-200 text-xs bg-white"
            >
              <option value="text">text</option>
              <option value="enum">enum</option>
              <option value="date">date</option>
            </select>
          </div>
          {newType === "enum" && (
            <input
              value={newOptions}
              onChange={(e) => setNewOptions(e.target.value)}
              placeholder="Comma-separated options (e.g. Q1, Q2, Q3, Q4)"
              className="w-full px-3 py-2 rounded-lg border border-slate-200 text-xs"
            />
          )}
          <input
            value={newInstr}
            onChange={(e) => setNewInstr(e.target.value)}
            placeholder="AI Classification Instruction Prompt..."
            className="w-full px-3 py-2 rounded-lg border border-slate-200 text-xs"
          />
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-slate-900 text-white text-xs font-semibold cursor-pointer"
          >
            <Plus className="h-3.5 w-3.5" />
            {t("addField")}
          </button>
        </form>
      </div>
    </div>
  );
}
