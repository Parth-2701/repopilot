"use client";

import React, { useState } from "react";
import type { Report } from "@/types/report";
import { safeGitHubUrl } from "@/lib/api";
import { CheckCircle2, AlertCircle, ExternalLink, Filter } from "lucide-react";

interface TriageListProps {
  report: Report;
}

export function TriageList({ report }: TriageListProps) {
  const { triage_results } = report;
  const [selectedCategory, setSelectedCategory] = useState<string>("all");

  if (!triage_results || triage_results.length === 0) {
    return (
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2 mb-3">
          <Filter className="w-4 h-4 text-indigo-500" />
          Issue Triage Findings
        </h3>
        <p className="text-sm text-zinc-500 italic">Not requested or no results</p>
      </div>
    );
  }

  const categories = Array.from(
    new Set(triage_results.map((t) => t.category))
  );

  const filtered =
    selectedCategory === "all"
      ? triage_results
      : triage_results.filter((t) => t.category === selectedCategory);

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2">
          <Filter className="w-4 h-4 text-indigo-500" />
          Issue Triage Findings ({triage_results.length})
        </h3>
        <div className="flex flex-wrap gap-1 text-xs">
          <button
            onClick={() => setSelectedCategory("all")}
            className={`px-2.5 py-1 rounded-md transition-colors ${
              selectedCategory === "all"
                ? "bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 font-medium"
                : "bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700"
            }`}
          >
            All ({triage_results.length})
          </button>
          {categories.map((cat) => {
            const count = triage_results.filter((t) => t.category === cat).length;
            return (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-2.5 py-1 rounded-md transition-colors capitalize ${
                  selectedCategory === cat
                    ? "bg-zinc-900 dark:bg-zinc-100 text-white dark:text-zinc-900 font-medium"
                    : "bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700"
                }`}
              >
                {cat} ({count})
              </button>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3">
        {filtered.map((item) => (
          <div
            key={item.number}
            className="p-4 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50/50 dark:bg-zinc-850 space-y-2 text-sm"
          >
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <a
                href={safeGitHubUrl(item.html_url)}
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-zinc-900 dark:text-zinc-100 hover:text-blue-600 dark:hover:text-blue-400 inline-flex items-center gap-1.5"
              >
                <span>#{item.number}: {item.title}</span>
                <ExternalLink className="w-3.5 h-3.5 text-zinc-400" />
              </a>
              <div className="flex items-center gap-2 text-xs">
                <span className="px-2 py-0.5 rounded font-medium bg-zinc-200 dark:bg-zinc-800 text-zinc-800 dark:text-zinc-200">
                  {item.category}
                </span>
                <span
                  className={`px-2 py-0.5 rounded font-medium ${
                    item.severity_signal === "critical"
                      ? "bg-red-100 text-red-800 dark:bg-red-950/50 dark:text-red-300"
                      : item.severity_signal === "high"
                      ? "bg-orange-100 text-orange-800 dark:bg-orange-950/50 dark:text-orange-300"
                      : "bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                  }`}
                >
                  {item.severity_signal}
                </span>
                <span className="text-zinc-500 text-[11px]">
                  Conf: {Math.round(item.confidence * 100)}%
                </span>
              </div>
            </div>

            <p className="text-zinc-700 dark:text-zinc-300 text-xs leading-relaxed">
              {item.short_summary}
            </p>

            {item.evidence_verified && item.evidence_excerpt && (
              <div className="p-2 rounded bg-emerald-50/80 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200 text-xs flex items-start gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                <div>
                  <span className="font-semibold text-emerald-800 dark:text-emerald-300">
                    Verified quote:{" "}
                  </span>
                  &ldquo;{item.evidence_excerpt}&rdquo;
                </div>
              </div>
            )}

            {item.needs_human_review && (
              <div className="text-[11px] text-amber-700 dark:text-amber-300 flex items-center gap-1">
                <AlertCircle className="w-3 h-3 text-amber-600" />
                Human review recommended
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
