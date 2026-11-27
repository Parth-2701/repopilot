import re
import uuid
from collections import Counter
from datetime import datetime, timezone


def build_report(run) -> dict:
    """All numbers and links come from stored API data, never from model text."""
    def link(n):
        i = run.issues[n]
        return {"number": n, "title": i.title, "html_url": i.html_url}

    return {
        "run_id": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": run.status,
        "objective": run.req.objective,
        "repository": run.repository or {
            "full_name": f"{run.owner}/{run.repo}",
            "html_url": f"https://github.com/{run.owner}/{run.repo}"},
        "counts": {"fetched": len(run.issues), "pull_requests_excluded": run.prs_excluded,
                   "analysed": len(run.triage)},
        "overview": run.overview,
        "category_counts": dict(Counter(t.category for t in run.triage.values())),
        "issues": [link(n) for n in run.issues],
        "triage_results": [t.model_dump() | link(n) for n, t in run.triage.items()],
        "duplicate_candidates": [
            d.model_dump() | {"issue_a": link(d.issue_number_a), "issue_b": link(d.issue_number_b)}
            for d in run.duplicates],
        "attention_ranked_issues": [s.model_dump() | link(s.issue_number) for s in run.scores],
        "agent_trace": [s.model_dump() for s in run.trace],
        "llm_requests_used": run.llm.requests,
        "warnings": run.warnings,
    }


def _safe(text) -> str:
    """Neutralise Markdown/HTML in untrusted text."""
    return re.sub(r"([\\`*_\[\]<>|#@!])", r"\\\1", " ".join(str(text or "").split()))


def to_markdown(r: dict) -> str:
    repo, c = r["repository"], r["counts"]
    out = [f"# RepoPilot report: {_safe(repo['full_name'])}", "",
           f"Repository: {repo['html_url']}", f"Created: {r['created_at']}",
           f"Status: {r['status']}", f"Objective: {_safe(r['objective'])}",
           f"Issues fetched: {c['fetched']}, classified: {c['analysed']}, "
           f"pull requests excluded: {c['pull_requests_excluded']}", ""]
    if r["overview"]:
        out += ["## Overview (AI written)", _safe(r["overview"]), ""]
    if r["category_counts"]:
        out += ["## Categories"] + [f"- {k}: {v}" for k, v in r["category_counts"].items()] + [""]
    if r["attention_ranked_issues"]:
        out.append("## Top issues by attention score (heuristic)")
        for s in r["attention_ranked_issues"][:10]:
            out.append(f"- [#{s['number']}]({s['html_url']}) {_safe(s['title'])}: {s['score']}/100 "
                       f"({_safe('; '.join(s['contributions']) or 'no signals')})")
        out.append("")
    if r["duplicate_candidates"]:
        out.append("## Potential duplicates (human review needed)")
        for d in r["duplicate_candidates"]:
            a, b = d["issue_a"], d["issue_b"]
            out.append(f"- [#{a['number']}]({a['html_url']}) and [#{b['number']}]({b['html_url']}): "
                       f"{d['similarity']:.0%} text similarity")
        out.append("")
    if r["triage_results"]:
        out.append("## Triage results (AI)")
        for t in r["triage_results"]:
            out.append(f"- [#{t['number']}]({t['html_url']}) {t['category']}, "
                       f"{t['severity_signal']}: {_safe(t['short_summary'])}")
        out.append("")
    out += ["## Limitations"] + [f"- {_safe(w)}" for w in r["warnings"]] + [
        "- Only the fetched issues were examined; source code was not read.",
        "- AI categories can be wrong. Similarity is not proof of duplication.", "",
        "## Agent trace"] + [
        f"{s['step_number']}. {s['agent_name']} / {s['tool_name']}: "
        f"{_safe(s['output_summary'])} ({s['status']}, {s['duration_ms']} ms)"
        for s in r["agent_trace"]]
    return "\n".join(out) + "\n"
