export type IssueLink = { number: number; title: string; html_url: string };

export type Report = {
  run_id: string;
  created_at: string;
  status: "completed" | "partial";
  objective: string;
  repository: {
    full_name: string;
    html_url: string;
    description?: string | null;
    stargazers_count?: number;
    forks_count?: number;
    open_issues_count?: number;
    language?: string | null;
    archived?: boolean;
    license?: string | null;
  };
  counts: { fetched: number; pull_requests_excluded: number; analysed: number };
  overview: string;
  category_counts: Record<string, number>;
  issues: IssueLink[];
  triage_results: (IssueLink & {
    issue_number: number;
    category: string;
    short_summary: string;
    severity_signal: string;
    confidence: number;
    evidence_excerpt: string;
    evidence_verified: boolean;
    needs_human_review: boolean;
  })[];
  duplicate_candidates: {
    similarity: number;
    reason: string;
    issue_a: IssueLink;
    issue_b: IssueLink;
  }[];
  attention_ranked_issues: (IssueLink & { score: number; contributions: string[] })[];
  agent_trace: {
    step_number: number;
    agent_name: string;
    tool_name: string;
    input_summary: string;
    output_summary: string;
    status: "success" | "error" | "skipped";
    duration_ms: number;
  }[];
  llm_requests_used: number;
  warnings: string[];
};
