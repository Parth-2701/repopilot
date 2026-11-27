import httpx
import pytest

from app.github_client import GitHubClient, GitHubError, normalise_issue, parse_repo_url
from tests.conftest import raw_issue


def issue(n, **kw):
    return normalise_issue(raw_issue(n, **kw), 1500)


@pytest.mark.parametrize("url", ["https://github.com/pallets/flask",
                                 "https://github.com/pallets/flask/",
                                 "https://github.com/pallets/flask.git"])
def test_valid_urls(url):
    assert parse_repo_url(url) == ("pallets", "flask")


@pytest.mark.parametrize("url", [
    "http://github.com/a/b", "https://gitlab.com/a/b", "https://localhost/a/b",
    "https://127.0.0.1/a/b", "https://github.com.evil.com/a/b", "https://evil@github.com/a/b",
    "https://github.com:8080/a/b", "https://github.com/a", "https://github.com/a/b/issues",
    "https://github.com/a/..", "https://github.com/a/b?x=1", "https://github.com/a/b#f", "nonsense"])
def test_invalid_urls(url):
    with pytest.raises(GitHubError):
        parse_repo_url(url)


async def test_follows_cursor_link_and_filters_pull_requests():
    seen = []

    def handler(request):
        seen.append(str(request.url))
        if "after=abc" in str(request.url):
            return httpx.Response(200, json=[raw_issue(3), raw_issue(4)])
        nxt = "https://api.github.com/repositories/1/issues?per_page=100&after=abc"
        return httpx.Response(200, headers={"link": f'<{nxt}>; rel="next"'},
                              json=[raw_issue(1), raw_issue(2, pull_request={"url": "x"})])

    client = GitHubClient(httpx.MockTransport(handler))
    issues, prs, _ = await client.list_issues("o", "r", "open", 2)
    assert [i.number for i in issues] == [1, 3] and prs == 1
    assert "after=abc" in seen[1] and "page=2" not in seen[1]


async def test_refuses_to_follow_foreign_link():
    def handler(request):
        return httpx.Response(200, json=[raw_issue(1)],
                              headers={"link": '<https://evil.example/x>; rel="next"'})

    issues, _, warnings = await GitHubClient(httpx.MockTransport(handler)).list_issues(
        "o", "r", "open", 5)
    assert len(issues) == 1 and warnings


@pytest.mark.parametrize("status,headers,code", [
    (403, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": "1800000000"}, "github_rate_limit"),
    (429, {"retry-after": "60"}, "github_rate_limit"),
    (404, {}, "not_found"), (422, {}, "github_rejected"), (410, {}, "issues_disabled")])
async def test_github_errors(status, headers, code):
    client = GitHubClient(httpx.MockTransport(
        lambda r: httpx.Response(status, headers=headers, json={})))
    with pytest.raises(GitHubError) as e:
        await client.get_repository("o", "r")
    assert e.value.code == code


def test_null_fields_are_safe():
    i = issue(1, body=None, user=None, labels=[])
    assert i.body == "" and i.author is None and i.labels == []
