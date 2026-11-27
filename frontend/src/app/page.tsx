"use client";

import React, { useState } from "react";
import type { Report } from "@/types/report";
import { analyze } from "@/lib/api";
import { AnalyzeForm } from "@/components/AnalyzeForm";
import { Loading } from "@/components/Loading";
import { RepoOverview } from "@/components/RepoOverview";
import { Summary } from "@/components/Summary";
import { AttentionTable } from "@/components/AttentionTable";
import { Duplicates } from "@/components/Duplicates";
import { TriageList } from "@/components/TriageList";
import { Trace } from "@/components/Trace";
import { Export } from "@/components/Export";
import { Compass, AlertCircle } from "lucide-react";

export default function Home() {
  const [report, setReport] = useState<Report | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (input: {
    repository_url: string;
    objective: string;
    state: "open" | "closed" | "all";
    max_issues: number;
  }) => {
    setIsLoading(true);
    setError(null);
    setReport(null);
    try {
      const data = await analyze(input);
      setReport(data);
    } catch (err: unknown) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("An unexpected error occurred while analyzing the repository.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-50 dark:bg-zinc-950 text-zinc-900 dark:text-zinc-100 antialiased py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Header */}
        <header className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-zinc-200 dark:border-zinc-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center shadow-md shadow-blue-500/20">
              <Compass className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-black tracking-tight text-zinc-900 dark:text-zinc-100">
                RepoPilot
              </h1>
              <p className="text-xs text-zinc-500 dark:text-zinc-400">
                AI-Powered GitHub Issue Intelligence &amp; Triage Agent
              </p>
            </div>
          </div>
          <div className="text-xs text-zinc-500 dark:text-zinc-400 bg-white dark:bg-zinc-900 px-3 py-1.5 rounded-lg border border-zinc-200 dark:border-zinc-800 self-start sm:self-auto shadow-sm">
            Powered by Gemini Interactions &amp; GitHub REST API
          </div>
        </header>

        {/* Input Form */}
        <AnalyzeForm onAnalyze={handleAnalyze} isLoading={isLoading} />

        {/* Error Notification */}
        {error && (
          <div className="p-4 rounded-xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 text-red-900 dark:text-red-200 text-sm flex items-start gap-3 shadow-sm">
            <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400 shrink-0 mt-0.5" />
            <div>
              <div className="font-semibold text-red-800 dark:text-red-300">
                Analysis Failed
              </div>
              <p className="text-xs mt-0.5 text-red-700 dark:text-red-300 leading-relaxed">
                {error}
              </p>
            </div>
          </div>
        )}

        {/* Loading State */}
        {isLoading && <Loading />}

        {/* Results Container */}
        {report && !isLoading && (
          <div className="space-y-6 animate-in fade-in duration-300">
            <RepoOverview report={report} />
            <Summary report={report} />
            <AttentionTable report={report} />
            <Duplicates report={report} />
            <TriageList report={report} />
            <Trace report={report} />
            <Export report={report} />
          </div>
        )}

        {/* Footer */}
        <footer className="text-center text-xs text-zinc-400 dark:text-zinc-500 pt-8 pb-4 border-t border-zinc-200/60 dark:border-zinc-800/60">
          RepoPilot &bull; Read-only open source issue intelligence &bull; Zero write permissions required
        </footer>
      </div>
    </div>
  );
}
