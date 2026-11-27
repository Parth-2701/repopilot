from datetime import datetime, timezone

from app.github_client import normalise_issue
from app.tools.duplicates import find_duplicates
from app.tools.priority import score_issue
from tests.conftest import raw_issue


def issue(n, **kw):
    return normalise_issue(raw_issue(n, **kw), 1500)


def test_duplicates_found_once_and_template_text_ignored():
    template = "### Describe the bug\n- [x] I searched existing issues\n"
    items = [
        issue(1, title="Login fails after session expires",
              body=template + "After the session expires, login fails with a 401 error."),
        issue(2, title="Cannot login once session has expired",
              body=template + "Login returns 401 error when the session expires."),
        issue(3, title="Add dark mode to documentation", body=template + "Please add a dark theme.")]
    found = find_duplicates(items, 0.25)
    assert [(d.issue_number_a, d.issue_number_b) for d in found] == [(1, 2)]


def test_attention_score_is_deterministic_without_double_counting():
    now = datetime(2026, 1, 3, tzinfo=timezone.utc)
    i = issue(1, labels=[{"name": "priority: critical"}, {"name": "P0"}, {"name": "type:bug"}],
              comments=12)
    first, second = score_issue(i, None, now), score_issue(i, None, now)
    assert first == second and first.score == 35 + 15 + 5 + 5


def test_effort_label_is_not_priority():
    now = datetime(2027, 1, 1, tzinfo=timezone.utc)
    assert score_issue(issue(1, labels=[{"name": "effort: high"}]), None, now).score == 0
