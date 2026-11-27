"use client";

import React, { useState } from "react";
import { Search, Loader2 } from "lucide-react";

interface AnalyzeFormProps {
  onAnalyze: (input: {
    repository_url: string;
    objective: string;
    state: "open" | "closed" | "all";
    max_issues: number;
  }) => void;
  isLoading: boolean;
}

const EXAMPLES = [
  "Triage open issues, find potential duplicates and rank the top five.",
  "Categorise open issues and identify high-severity bugs.",
  "Find potential duplicate issues with textual similarity.",
  "Give me an overview of the main backlog themes.",
];

export function AnalyzeForm({ onAnalyze, isLoading }: AnalyzeFormProps) {
  const [url, setUrl] = useState("https://github.com/pallets/flask");
  const [objective, setObjective] = useState(EXAMPLES[0]);
  const [state, setState] = useState<"open" | "closed" | "all">("open");
  const [maxIssues, setMaxIssues] = useState<number>(50);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim() || !objective.trim()) return;
    onAnalyze({
      repository_url: url.trim(),
      objective: objective.trim(),
      state,
      max_issues: Number(maxIssues),
    });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm space-y-5"
    >
      <div>
        <label className="block text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-1.5">
          GitHub Repository URL
        </label>
        <div className="relative">
          <input
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://github.com/owner/repo"
            required
            disabled={isLoading}
            className="w-full px-4 py-2.5 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-800/50 text-zinc-900 dark:text-zinc-100 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-1.5">
            Issue State
          </label>
          <select
            value={state}
            onChange={(e) => setState(e.target.value as "open" | "closed" | "all")}
            disabled={isLoading}
            className="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-800/50 text-zinc-900 dark:text-zinc-100 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          >
            <option value="open">Open</option>
            <option value="closed">Closed</option>
            <option value="all">All</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-1.5">
            Max Issues to Analyze
          </label>
          <select
            value={maxIssues}
            onChange={(e) => setMaxIssues(Number(e.target.value))}
            disabled={isLoading}
            className="w-full px-3 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-800/50 text-zinc-900 dark:text-zinc-100 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          >
            <option value={25}>25 issues</option>
            <option value={50}>50 issues (default)</option>
            <option value={100}>100 issues (max)</option>
          </select>
        </div>
      </div>

      <div>
        <label className="block text-sm font-semibold text-zinc-900 dark:text-zinc-100 mb-1.5">
          Triage Objective
        </label>
        <textarea
          rows={2}
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          required
          disabled={isLoading}
          className="w-full px-4 py-2 rounded-lg border border-zinc-300 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-800/50 text-zinc-900 dark:text-zinc-100 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          placeholder="State your triage goal..."
        />
        <div className="mt-2 flex flex-wrap gap-1.5">
          <span className="text-xs text-zinc-500 dark:text-zinc-400 py-1">
            Example prompts:
          </span>
          {EXAMPLES.map((ex, idx) => (
            <button
              key={idx}
              type="button"
              disabled={isLoading}
              onClick={() => setObjective(ex)}
              className="text-xs px-2.5 py-1 rounded-full bg-zinc-100 dark:bg-zinc-800 hover:bg-zinc-200 dark:hover:bg-zinc-700 text-zinc-700 dark:text-zinc-300 transition-colors text-left"
            >
              {ex}
            </button>
          ))}
        </div>
      </div>

      <div className="pt-2 flex flex-col sm:flex-row items-center justify-between gap-4">
        <p className="text-xs text-zinc-500 dark:text-zinc-400">
          Public repository read-only analysis. No GitHub login required.
        </p>
        <button
          type="submit"
          disabled={isLoading || !url.trim() || !objective.trim()}
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-medium text-sm transition-colors shadow-sm cursor-pointer disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <Search className="w-4 h-4" />
              <span>Analyze Repository</span>
            </>
          )}
        </button>
      </div>
    </form>
  );
}
