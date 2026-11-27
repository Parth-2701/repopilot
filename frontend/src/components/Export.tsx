"use client";

import React from "react";
import type { Report } from "@/types/report";
import { exportUrl } from "@/lib/api";
import { Download, FileText, Code2 } from "lucide-react";

interface ExportProps {
  report: Report;
}

export function Export({ report }: ExportProps) {
  const handleDownloadJson = () => {
    const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `repopilot-${report.run_id.slice(0, 8)}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4">
      <div>
        <h4 className="text-sm font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2">
          <Download className="w-4 h-4 text-blue-500" />
          Export Analysis Report
        </h4>
        <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">
          Download the grounded analysis results with source links and trace data.
        </p>
      </div>

      <div className="flex items-center gap-3 w-full sm:w-auto">
        <a
          href={exportUrl(report.run_id)}
          target="_blank"
          rel="noopener noreferrer"
          className="flex-1 sm:flex-none inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-800 text-zinc-700 dark:text-zinc-200 text-xs font-medium transition-colors"
        >
          <FileText className="w-3.5 h-3.5" />
          Markdown Report (.md)
        </a>
        <button
          onClick={handleDownloadJson}
          className="flex-1 sm:flex-none inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-zinc-900 hover:bg-zinc-800 dark:bg-zinc-100 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 text-xs font-medium transition-colors cursor-pointer"
        >
          <Code2 className="w-3.5 h-3.5" />
          Raw JSON (.json)
        </button>
      </div>
    </div>
  );
}
