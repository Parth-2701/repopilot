import React from "react";
import type { Report } from "@/types/report";
import { safeGitHubUrl } from "@/lib/api";
import { Star, GitFork, ExternalLink, Cpu } from "lucide-react";

interface RepoOverviewProps {
  report: Report;
}

export function RepoOverview({ report }: RepoOverviewProps) {
  const { repository, counts, llm_requests_used } = report;

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pb-4 border-b border-zinc-100 dark:border-zinc-800">
        <div>
          <a
            href={safeGitHubUrl(repository.html_url)}
            target="_blank"
            rel="noopener noreferrer"
            className="text-xl font-bold text-zinc-900 dark:text-zinc-100 hover:text-blue-600 dark:hover:text-blue-400 inline-flex items-center gap-1.5 transition-colors"
          >
            <span>{repository.full_name}</span>
            <ExternalLink className="w-4 h-4 text-zinc-400" />
          </a>
          {repository.description && (
            <p className="text-sm text-zinc-600 dark:text-zinc-400 mt-1">
              {repository.description}
            </p>
          )}
        </div>
        <div className="flex items-center gap-4 text-xs font-medium text-zinc-600 dark:text-zinc-400">
          {repository.language && (
            <span className="px-2.5 py-1 rounded-md bg-zinc-100 dark:bg-zinc-800 text-zinc-800 dark:text-zinc-200">
              {repository.language}
            </span>
          )}
          <span className="inline-flex items-center gap-1">
            <Star className="w-3.5 h-3.5 text-amber-500 fill-amber-500" />
            {repository.stargazers_count?.toLocaleString() ?? 0}
          </span>
          <span className="inline-flex items-center gap-1">
            <GitFork className="w-3.5 h-3.5 text-zinc-400" />
            {repository.forks_count?.toLocaleString() ?? 0}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 text-center">
        <div className="p-3 bg-zinc-50 dark:bg-zinc-800/40 rounded-lg">
          <div className="text-xs text-zinc-500 dark:text-zinc-400 font-medium">
            Open issues + PRs
          </div>
          <div className="text-lg font-bold text-zinc-900 dark:text-zinc-100 mt-0.5">
            {repository.open_issues_count?.toLocaleString() ?? 0}
          </div>
        </div>
        <div className="p-3 bg-zinc-50 dark:bg-zinc-800/40 rounded-lg">
          <div className="text-xs text-zinc-500 dark:text-zinc-400 font-medium">
            Issues Fetched
          </div>
          <div className="text-lg font-bold text-blue-600 dark:text-blue-400 mt-0.5">
            {counts.fetched}
          </div>
        </div>
        <div className="p-3 bg-zinc-50 dark:bg-zinc-800/40 rounded-lg">
          <div className="text-xs text-zinc-500 dark:text-zinc-400 font-medium">
            PRs Excluded
          </div>
          <div className="text-lg font-bold text-zinc-700 dark:text-zinc-300 mt-0.5">
            {counts.pull_requests_excluded}
          </div>
        </div>
        <div className="p-3 bg-zinc-50 dark:bg-zinc-800/40 rounded-lg">
          <div className="text-xs text-zinc-500 dark:text-zinc-400 font-medium flex items-center justify-center gap-1">
            <Cpu className="w-3 h-3 text-purple-500" />
            Model Requests
          </div>
          <div className="text-lg font-bold text-purple-600 dark:text-purple-400 mt-0.5">
            {llm_requests_used}
          </div>
        </div>
      </div>
    </div>
  );
}
