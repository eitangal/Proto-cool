"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  FileText,
  FolderArchive,
  Languages,
  LayoutTemplate,
  Settings,
  Sparkles,
} from "lucide-react";
import { useI18n } from "../lib/i18n";
import { api, AppSettings } from "../lib/api";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { lang, setLang, t } = useI18n();
  const [settings, setSettings] = useState<AppSettings | null>(null);

  useEffect(() => {
    api.getSettings().then(setSettings).catch(() => {});
  }, [pathname]);

  const navItems = [
    { href: "/", label: t("navLibrary"), icon: BookOpen },
    { href: "/notebook", label: t("navNotebook"), icon: Sparkles },
    { href: "/templates", label: t("navTemplates"), icon: LayoutTemplate },
    { href: "/results", label: t("navResults"), icon: FolderArchive },
    { href: "/settings", label: t("navSettings"), icon: Settings },
  ];

  const providerBadge =
    settings?.provider === "gemini" && settings.gemini_api_key_set
      ? `Gemini (${settings.gemini_model})`
      : settings?.provider === "openai" && settings.openai_api_key_set
      ? `OpenAI (${settings.openai_model})`
      : t("demoMode");

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-slate-900 text-slate-100 flex flex-col shrink-0 border-e border-slate-800">
        <div className="p-5 border-b border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-xl bg-indigo-500 flex items-center justify-center shadow-sm">
              <FileText className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="font-bold text-lg tracking-tight leading-tight">
                {t("brand")}
              </div>
              <div className="text-[11px] text-slate-400">{t("brandSub")}</div>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? "bg-indigo-600 text-white shadow-sm"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800 space-y-3">
          <Link
            href="/settings"
            className="flex items-center justify-between px-3 py-2 rounded-lg bg-slate-800/80 hover:bg-slate-800 text-xs"
          >
            <span className="text-slate-400">{t("providerStatus")}</span>
            <span className="font-semibold text-emerald-400 truncate max-w-[120px]">
              {providerBadge}
            </span>
          </Link>

          <button
            onClick={() => setLang(lang === "en" ? "he" : "en")}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition-colors cursor-pointer"
          >
            <Languages className="h-4 w-4" />
            <span>{lang === "en" ? "עברית (RTL)" : "English (LTR)"}</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 overflow-x-hidden">{children}</main>
    </div>
  );
}
