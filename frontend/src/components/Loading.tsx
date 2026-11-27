"use client";

import React, { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";

export function Loading() {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsed((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-xl p-8 text-center shadow-sm space-y-3">
      <div className="flex justify-center">
        <Loader2 className="w-8 h-8 text-blue-600 animate-spin" />
      </div>
      <h3 className="text-base font-semibold text-zinc-900 dark:text-zinc-100">
        Agent analysis in progress ({elapsed}s)
      </h3>
      <p className="text-sm text-zinc-500 dark:text-zinc-400 max-w-md mx-auto">
        This can take 1 to 2 minutes on the free tier. The supervisor agent is
        inspecting the repository, retrieving public issues, and delegating
        analysis to specialist workers.
      </p>
    </div>
  );
}
