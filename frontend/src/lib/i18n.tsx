"use client";

import React, { createContext, useContext, useState, useEffect } from "react";

export type Lang = "en" | "he";

const TRANSLATIONS: Record<Lang, Record<string, string>> = {
  en: {
    brand: "Proto-cool",
    brandSub: "פרוטוקול · Org Knowledge & Reports",
    navLibrary: "Knowledge Library",
    navNotebook: "NotebookLM Workspace",
    navTemplates: "Report Templates",
    navResults: "Saved Results",
    navSettings: "Classifications & Settings",
    uploadDoc: "Upload Document",
    searchPlaceholder: "Search documents, subjects, projects...",
    allTypes: "All Doc Types",
    allUnits: "All Org Units",
    openOriginal: "Open Original",
    viewMarkdown: "View Markdown",
    editClassification: "Edit Classification",
    verified: "Verified",
    autoClassified: "Auto-Classified",
    chunksIndexed: "chunks indexed",
    askPlaceholder: "Ask anything across the selected documents...",
    send: "Send",
    activeSources: "Active Sources",
    selectAll: "Select All",
    clearAll: "Clear",
    sourceInspector: "Source Inspector",
    clickCitation: "Click any citation [1], [2] in the answer to inspect the exact Markdown passage and original file.",
    generateReport: "Generate Report",
    newTemplate: "New Template",
    saveResult: "Saved",
    exportMd: "Export .MD",
    exportDocx: "Export .DOCX",
    promoteKb: "Promote to Knowledge Base",
    promoted: "Promoted to KB",
    providerStatus: "AI Provider",
    demoMode: "Demo Mode",
    saveSettings: "Save Settings",
    addField: "Add Classification Field",
    dropFile: "Drop PDF, DOCX, TXT, or MD file here (or click to browse)",
    externalUrlLabel: "Optional External / Drive URL",
    titleLabel: "Document Title (optional)",
    uploading: "Extracting, Classifying & Indexing...",
    saveChanges: "Save & Re-Index",
    cancel: "Cancel",
    delete: "Delete",
    noDocs: "No documents match the current filters.",
    clearChat: "Clear Chat",
    smartFilterNote: "Smart RAG Filter Applied",
  },
  he: {
    brand: "פרוטוקול · Proto-cool",
    brandSub: "ניהול ידע ארגוני והפקת דוחות",
    navLibrary: "ספריית הידע",
    navNotebook: "מרחב NotebookLM",
    navTemplates: "תבניות דוחות",
    navResults: "תוצרים שמורים",
    navSettings: "סיווגים והגדרות",
    uploadDoc: "העלאת מסמך",
    searchPlaceholder: "חיפוש מסמכים, נושאים, פרויקטים...",
    allTypes: "כל סוגי המסמכים",
    allUnits: "כל היחידות",
    openOriginal: "פתח מקור",
    viewMarkdown: "צפה ב-Markdown",
    editClassification: "ערוך סיווג",
    verified: "מאומת",
    autoClassified: "סיווג אוטומטי",
    chunksIndexed: "קטעים מאונדקסים",
    askPlaceholder: "שאל כל שאלה על בסיס המסמכים שנבחרו...",
    send: "שלח",
    activeSources: "מקורות פעילים",
    selectAll: "בחר הכל",
    clearAll: "נקה",
    sourceInspector: "מציג מקור",
    clickCitation: "לחץ על ציטוט [1], [2] בתשובה כדי לצפות בקטע המדויק ובקובץ המקורי.",
    generateReport: "הפק דוח / מסמך",
    newTemplate: "תבנית חדשה",
    saveResult: "נשמר",
    exportMd: "ייצוא .MD",
    exportDocx: "ייצוא .DOCX",
    promoteKb: "שמור גם בבסיס הידע",
    promoted: "נשמר בבסיס הידע",
    providerStatus: "מנוע AI",
    demoMode: "מצב הדגמה",
    saveSettings: "שמור הגדרות",
    addField: "הוסף שדה סיווג",
    dropFile: "גרור לכאן קובץ PDF, DOCX, TXT או MD (או לחץ לבחירה)",
    externalUrlLabel: "קישור חיצוני / Google Drive (אופציונלי)",
    titleLabel: "כותרת מסמך (אופציונלי)",
    uploading: "מחלץ טקסט, מסווג ומאנדקס...",
    saveChanges: "שמור ואנדקס מחדש",
    cancel: "ביטול",
    delete: "מחק",
    noDocs: "לא נמצאו מסמכים התואמים לסינון.",
    clearChat: "נקה שיחה",
    smartFilterNote: "סינון RAG חכם הופעל",
  },
};

interface I18nCtx {
  lang: Lang;
  dir: "ltr" | "rtl";
  setLang: (l: Lang) => void;
  t: (key: string) => string;
}

const Ctx = createContext<I18nCtx>({
  lang: "en",
  dir: "ltr",
  setLang: () => {},
  t: (k) => k,
});

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Lang>("en");

  useEffect(() => {
    const saved = typeof window !== "undefined" ? localStorage.getItem("protocool_lang") : null;
    if (saved === "he" || saved === "en") setLangState(saved);
  }, []);

  const setLang = (l: Lang) => {
    setLangState(l);
    if (typeof window !== "undefined") localStorage.setItem("protocool_lang", l);
  };

  const dir = lang === "he" ? "rtl" : "ltr";
  const t = (key: string) => TRANSLATIONS[lang][key] || TRANSLATIONS.en[key] || key;

  return (
    <Ctx.Provider value={{ lang, dir, setLang, t }}>
      <div dir={dir} className="min-h-screen bg-slate-50 text-slate-900">
        {children}
      </div>
    </Ctx.Provider>
  );
}

export const useI18n = () => useContext(Ctx);
