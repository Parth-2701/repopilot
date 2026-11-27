import React from "react";
import type { Report } from "@/types/report";
import { safeGitHubUrl } from "@/lib/api";
import { Award, ExternalLink } from "lucide-react";

interface AttentionTableProps {
  report: Report;
}

export function AttentionTable({ report }: AttentionTableProps) {
  const { attention_ranked_issues, triage_results } = report;

  if (!attention_ranked_issues || attention_ranked_issues.length === 0) {
    return (
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2 mb-3">
          <Award className="w-4 h-4 text-amber-500" />
          Attention Priority Rankings (Deterministic)
        </h3>
        <p className="text-sm text-zinc-500 italic">Not requested or no results</p>
      </div>
    );
  }

  const triageMap = new Map(triage_results.map((t) => [t.number, t]));

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2">
          <Award className="w-4 h-4 text-amber-500" />
          Attention Priority Rankings (Deterministic)
        </h3>
        <span className="text-xs text-zinc-500 dark:text-zinc-400">
          Ranked by explainable heuristic scoring (0–100)
        </span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-zinc-50 dark:bg-zinc-800/50 text-xs font-semibold text-zinc-600 dark:text-zinc-400 border-b border-zinc-200 dark:border-zinc-800">
            <tr>
              <th className="py-2.5 px-3">Issue</th>
              <th className="py-2.5 px-3">Category</th>
              <th className="py-2.5 px-3">Severity</th>
              <th className="py-2.5 px-3 text-center">Score</th>
              <th className="py-2.5 px-3">Scoring Contributions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-zinc-100 dark:divide-zinc-800">
            {attention_ranked_issues.map((issue) => {
              const triage = triageMap.get(issue.number);
              return (
                <tr
                  key={issue.number}
                  className="hover:bg-zinc-50/60 dark:hover:bg-zinc-800/30 transition-colors"
                >
                  <td className="py-3 px-3 font-medium text-zinc-900 dark:text-zinc-100 max-w-xs">
                    <a
                      href={safeGitHubUrl(issue.html_url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 dark:text-blue-400 hover:underline inline-flex items-center gap-1 font-semibold"
                    >
                      <span>#{issue.number}</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                    <div className="text-xs text-zinc-600 dark:text-zinc-400 truncate mt-0.5" title={issue.title}>
                      {issue.title}
                    </div>
                  </td>
                  <td className="py-3 px-3 text-xs">
                    {triage?.category ? (
                      <span className="px-2 py-0.5 rounded bg-zinc-100 dark:bg-zinc-800 text-zinc-700 dark:text-zinc-300">
                        {triage.category}
                      </span>
                    ) : (
                      <span className="text-zinc-400">-</span>
                    )}
                  </td>
                  <td className="py-3 px-3 text-xs">
                    {triage?.severity_signal ? (
                      <span
                        className={`px-2 py-0.5 rounded font-medium ${
                          triage.severity_signal === "critical"
                            ? "bg-red-50 text-red-700 dark:bg-red-950/40 dark:text-red-300"
                            : triage.severity_signal === "high"
                            ? "bg-orange-50 text-orange-700 dark:bg-orange-950/40 dark:text-orange-300"
                            : "bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300"
                        }`}
                      >
                        {triage.severity_signal}
                      </span>
                    ) : (
                      <span className="text-zinc-400">-</span>
                    )}
                  </td>
                  <td className="py-3 px-3 text-center">
                    <span className="inline-block px-2.5 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300 border border-amber-200 dark:border-amber-800/80">
                      {issue.score}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-xs text-zinc-600 dark:text-zinc-400">
                    {issue.contributions && issue.contributions.length > 0 ? (
                      <div className="flex flex-wrap gap-1">
                        {issue.contributions.map((c, i) => (
                          <span
                            key={i}
                            className="bg-zinc-100 dark:bg-zinc-800 px-2 py-0.5 rounded text-[11px]"
                          >
                            {c}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-zinc-400 italic">No score signals</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
