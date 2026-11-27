import React from "react";
import type { Report } from "@/types/report";
import { AlertTriangle, Sparkles, Tag } from "lucide-react";

interface SummaryProps {
  report: Report;
}

export function Summary({ report }: SummaryProps) {
  const { status, overview, warnings, category_counts } = report;

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-purple-500" />
          Executive Overview
          <span className="text-xs font-normal px-2 py-0.5 rounded-full bg-purple-50 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800">
            AI written
          </span>
        </h3>
        <span
          className={`text-xs px-2.5 py-1 rounded-full font-medium ${
            status === "completed"
              ? "bg-emerald-50 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800"
              : "bg-amber-50 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300 border border-amber-200 dark:border-amber-800"
          }`}
        >
          {status === "completed" ? "Completed" : "Partial Analysis"}
        </span>
      </div>

      {overview ? (
        <div className="text-sm leading-relaxed text-zinc-700 dark:text-zinc-300 whitespace-pre-line bg-zinc-50 dark:bg-zinc-800/40 p-4 rounded-lg border border-zinc-200/60 dark:border-zinc-800">
          {overview}
        </div>
      ) : (
        <p className="text-sm text-zinc-500 italic">
          No overview available (omitted or removed due to unverified issue citations).
        </p>
      )}

      {warnings && warnings.length > 0 && (
        <div className="p-3.5 rounded-lg bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800/80 text-amber-900 dark:text-amber-200 text-xs space-y-1">
          <div className="font-semibold flex items-center gap-1.5 text-amber-800 dark:text-amber-300">
            <AlertTriangle className="w-3.5 h-3.5" />
            Analysis Limitations & Warnings
          </div>
          <ul className="list-disc pl-5 space-y-0.5">
            {warnings.map((w, idx) => (
              <li key={idx}>{w}</li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <div className="text-xs font-semibold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
          <Tag className="w-3 h-3" />
          Category Distribution
        </div>
        {Object.keys(category_counts || {}).length > 0 ? (
          <div className="flex flex-wrap gap-2">
            {Object.entries(category_counts).map(([cat, count]) => (
              <span
                key={cat}
                className="text-xs px-3 py-1 rounded-full bg-zinc-100 dark:bg-zinc-800 text-zinc-800 dark:text-zinc-200 font-medium"
              >
                {cat}: <strong className="font-bold">{count}</strong>
              </span>
            ))}
          </div>
        ) : (
          <p className="text-xs text-zinc-500 italic">
            Not requested or no results
          </p>
        )}
      </div>
    </div>
  );
}
