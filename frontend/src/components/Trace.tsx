"use client";

import React, { useState } from "react";
import type { Report } from "@/types/report";
import { Terminal, ChevronDown, ChevronRight, CheckCircle, XCircle, Clock } from "lucide-react";

interface TraceProps {
  report: Report;
}

export function Trace({ report }: TraceProps) {
  const [isOpen, setIsOpen] = useState(false);
  const { agent_trace } = report;

  if (!agent_trace || agent_trace.length === 0) {
    return (
      <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-6 shadow-sm">
        <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-2 mb-3">
          <Terminal className="w-4 h-4 text-zinc-500" />
          Agent Execution Trace
        </h3>
        <p className="text-sm text-zinc-500 italic">Not requested or no results</p>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl shadow-sm overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full p-6 text-left flex items-center justify-between hover:bg-zinc-50 dark:hover:bg-zinc-800/40 transition-colors cursor-pointer"
      >
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-zinc-500" />
          <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100">
            Agent Execution Trace ({agent_trace.length} steps)
          </h3>
          <span className="text-xs text-zinc-500">Observable operational timeline</span>
        </div>
        {isOpen ? (
          <ChevronDown className="w-4 h-4 text-zinc-400" />
        ) : (
          <ChevronRight className="w-4 h-4 text-zinc-400" />
        )}
      </button>

      {isOpen && (
        <div className="px-6 pb-6 border-t border-zinc-100 dark:border-zinc-800 pt-4 space-y-3">
          {agent_trace.map((step) => (
            <div
              key={step.step_number}
              className="p-3 rounded-lg border border-zinc-200 dark:border-zinc-800 bg-zinc-50 dark:bg-zinc-850 text-xs font-mono space-y-1.5"
            >
              <div className="flex items-center justify-between">
                <span className="font-semibold text-zinc-900 dark:text-zinc-100 flex items-center gap-1.5">
                  <span className="text-zinc-400 font-normal">#{step.step_number}</span>
                  <span className="text-purple-600 dark:text-purple-400">{step.agent_name}</span>
                  <span className="text-zinc-400">/</span>
                  <span className="text-blue-600 dark:text-blue-400">{step.tool_name}</span>
                </span>
                <div className="flex items-center gap-2 text-[11px]">
                  <span className="text-zinc-500 flex items-center gap-0.5">
                    <Clock className="w-3 h-3" />
                    {step.duration_ms}ms
                  </span>
                  <span
                    className={`inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded text-[10px] uppercase font-bold ${
                      step.status === "success"
                        ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300"
                        : step.status === "error"
                        ? "bg-red-50 text-red-700 dark:bg-red-950/40 dark:text-red-300"
                        : "bg-zinc-100 text-zinc-600 dark:bg-zinc-800 dark:text-zinc-400"
                    }`}
                  >
                    {step.status === "success" ? (
                      <CheckCircle className="w-2.5 h-2.5" />
                    ) : (
                      <XCircle className="w-2.5 h-2.5" />
                    )}
                    {step.status}
                  </span>
                </div>
              </div>

              {step.input_summary && (
                <div className="text-zinc-500 dark:text-zinc-400 truncate">
                  Input: {step.input_summary}
                </div>
              )}
              <div className="text-zinc-700 dark:text-zinc-300">
                Result: {step.output_summary}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
