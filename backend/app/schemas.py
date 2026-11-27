from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["bug", "feature_request", "documentation", "question",
                   "performance", "security", "other"]
Severity = Literal["critical", "high", "medium", "low", "unknown"]


class RepositoryInput(BaseModel):
    repository_url: str = Field(max_length=300)
    objective: str = Field(min_length=3, max_length=1000)
    state: Literal["open", "closed", "all"] = "open"
    max_issues: int = Field(50, ge=1, le=100)


class IssueRecord(BaseModel):
    number: int
    title: str
    body: str = ""
    body_truncated: bool = False
    state: str
    html_url: str
    created_at: datetime
    updated_at: datetime
    comments: int = 0
    labels: list[str] = []
    author: str | None = None
    reactions_total: int = 0
    assignees: list[str] = []


class TriageItem(BaseModel):
    issue_number: int
    category: Category
    short_summary: str
    severity_signal: Severity
    confidence: float = Field(ge=0, le=1)
    evidence_excerpt: str
    needs_human_review: bool


class TriageResult(TriageItem):
    evidence_verified: bool = False  # set by our code, never by the model


class TriageBatch(BaseModel):
    items: list[TriageItem]


class DuplicateCandidate(BaseModel):
    issue_number_a: int
    issue_number_b: int
    similarity: float = Field(ge=0, le=1)
    reason: str


class AttentionScore(BaseModel):
    issue_number: int
    score: int = Field(ge=0, le=100)
    contributions: list[str]


class AgentTraceStep(BaseModel):
    step_number: int
    agent_name: str
    tool_name: str
    input_summary: str
    output_summary: str
    status: Literal["success", "error", "skipped"]
    duration_ms: int


# Tool arguments. extra="forbid" rejects anything the model invents.
class NoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FetchArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sort: Literal["created", "updated", "comments"] = "updated"
    direction: Literal["asc", "desc"] = "desc"


class DetailArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    issue_number: int = Field(ge=1)
    include_comments: bool = False
