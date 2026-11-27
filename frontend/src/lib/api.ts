import type { Report } from "@/types/report";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function safeGitHubUrl(url?: string | null): string {
  if (!url) return "#";
  try {
    const parsed = new URL(url);
    if (parsed.protocol === "https:" && (parsed.hostname === "github.com" || parsed.hostname === "www.github.com")) {
      return url;
    }
  } catch {
    return "#";
  }
  return "#";
}

export async function analyze(input: {
  repository_url: string;
  objective: string;
  state: "open" | "closed" | "all";
  max_issues: number;
}): Promise<Report> {
  let res: Response;
  try {
    res = await fetch(`${BASE}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(input),
    });
  } catch {
    throw new Error(
      "Unable to communicate with the backend. Check the API URL, backend availability, and CORS configuration."
    );
  }
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    // Our errors: {error:{message}}. FastAPI validation errors: {detail:[...]}
    throw new Error(
      body?.error?.message ??
        body?.detail?.[0]?.msg ??
        `Request failed (${res.status})`
    );
  }
  return body as Report;
}

export const exportUrl = (id: string) => `${BASE}/api/runs/${id}/export.md`;
