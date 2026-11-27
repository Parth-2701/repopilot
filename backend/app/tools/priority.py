import re
from datetime import datetime, timedelta

from ..schemas import AttentionScore, IssueRecord, TriageResult

CRITICAL = r"\b(critical|blocker|p0)\b"
HIGH = r"\b(high|p1)\b"
RISK_TYPE = r"\b(bug|crash|regression|security)\b"
# "high effort" or "confidence: high" say nothing about priority
NOT_PRIORITY = r"\b(effort|confidence|complexity)\b"


def _label(labels: list[str], pattern: str, skip: str | None = None) -> str | None:
    for name in labels:
        text = re.sub(r"[_:/\-]+", " ", name.lower())
        if skip and re.search(skip, text):
            continue
        if re.search(pattern, text):
            return name
    return None


def score_issue(issue: IssueRecord, triage: TriageResult | None,
                now: datetime) -> AttentionScore:
    parts: list[tuple[int, str]] = []
    if name := _label(issue.labels, CRITICAL, NOT_PRIORITY):
        parts.append((35, f"label '{name}' marks it critical"))
    elif name := _label(issue.labels, HIGH, NOT_PRIORITY):
        parts.append((25, f"label '{name}' marks it high priority"))
    if name := _label(issue.labels, RISK_TYPE):
        parts.append((15, f"label '{name}'"))
    elif triage and triage.category in ("bug", "security"):
        parts.append((15, f"AI category '{triage.category}'"))
    if triage and triage.severity_signal in ("high", "critical") and triage.evidence_verified:
        parts.append((15, f"AI severity '{triage.severity_signal}' with a verified quote"))
    if issue.comments >= 10:
        parts.append((5, f"{issue.comments} comments (weak signal)"))
    if now - issue.updated_at <= timedelta(days=7):
        parts.append((5, "updated in the last 7 days"))
    return AttentionScore(issue_number=issue.number,
                          score=min(100, sum(p for p, _ in parts)),
                          contributions=[f"+{p} {why}" for p, why in parts])


def calculate_scores(issues, triage: dict[int, TriageResult], now: datetime):
    scores = [score_issue(i, triage.get(i.number), now) for i in issues]
    newest = {i.number: i.updated_at.timestamp() for i in issues}
    return sorted(scores, key=lambda s: (-s.score, -newest[s.issue_number], s.issue_number))
