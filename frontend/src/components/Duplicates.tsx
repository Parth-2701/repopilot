import React from "react";
import type { Report } from "@/types/report";
import { safeGitHubUrl } from "@/lib/api";
import { Copy, ExternalLink, AlertCircle } from "lucide-react";

interface DuplicatesProps {
  report: Report;
}

export function Duplicates({ report }: DuplicatesProps) {
  const { duplicate_candidates } = report;

  if (!duplicate_candidates || duplicate_candidates.length === 0) {
    return (
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2 mb-3">
          <Copy className="w-4 h-4 text-blue-500" />
          Potential Duplicate Candidates (TF-IDF Similarity)
        </h3>
        <p className="text-sm text-zinc-500 italic">Not requested or no results</p>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2">
          <Copy className="w-4 h-4 text-blue-500" />
          Potential Duplicate Candidates (TF-IDF Similarity)
        </h3>
        <span className="text-xs px-2.5 py-1 rounded-full bg-amber-50 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300 border border-amber-200 dark:border-amber-800 font-medium inline-flex items-center gap-1">
          <AlertCircle className="w-3 h-3" />
          Candidate: human review needed
        </span>
      </div>

      <div className="grid grid-cols-1 gap-3">
        {duplicate_candidates.map((pair, idx) => (
          <div
            key={idx}
            className="p-4 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50/60 dark:bg-zinc-850 space-y-2.5"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-blue-700 dark:text-blue-300 px-2 py-0.5 rounded bg-blue-50 dark:bg-blue-900/40 border border-blue-200 dark:border-blue-800">
                {Math.round(pair.similarity * 100)}% text similarity
              </span>
              <span className="text-xs text-zinc-500 dark:text-zinc-400 italic">
                {pair.reason}
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="p-2.5 bg-white dark:bg-zinc-900 rounded border border-zinc-200/80 dark:border-zinc-800">
                <a
                  href={safeGitHubUrl(pair.issue_a.html_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="font-semibold text-blue-600 dark:text-blue-400 hover:underline inline-flex items-center gap-1"
                >
                  <span>#{pair.issue_a.number}</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
                <p className="text-zinc-800 dark:text-zinc-200 mt-1 line-clamp-2">
                  {pair.issue_a.title}
                </p>
              </div>

              <div className="p-2.5 bg-white dark:bg-zinc-900 rounded border border-zinc-200/80 dark:border-zinc-800">
                <a
                  href={safeGitHubUrl(pair.issue_b.html_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="font-semibold text-blue-600 dark:text-blue-400 hover:underline inline-flex items-center gap-1"
                >
                  <span>#{pair.issue_b.number}</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
                <p className="text-zinc-800 dark:text-zinc-200 mt-1 line-clamp-2">
                  {pair.issue_b.title}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
