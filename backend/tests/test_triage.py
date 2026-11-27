import json

from app.agents.triage import validate_items
from app.github_client import normalise_issue
from tests.conftest import raw_issue


def issue(n, **kw):
    return normalise_issue(raw_issue(n, **kw), 1500)


def test_triage_validation():
    batch = {1: issue(1)}
    base = {"category": "bug", "short_summary": "s", "severity_signal": "high",
            "confidence": 0.9, "needs_human_review": False}
    out = validate_items(json.dumps({"items": [
        base | {"issue_number": 1, "evidence_excerpt": "It crashes when I run it."},
        base | {"issue_number": 999, "evidence_excerpt": "x"}]}), batch)
    assert list(out) == [1] and out[1].evidence_verified
    fake = validate_items(json.dumps({"items": [
        base | {"issue_number": 1, "evidence_excerpt": "All user data is lost"}]}), batch)
    assert not fake[1].evidence_verified and fake[1].needs_human_review
    assert validate_items("not json", batch) == {}
    assert validate_items(json.dumps({"items": [
        base | {"issue_number": 1, "category": "nope", "evidence_excerpt": ""}]}), batch) == {}
