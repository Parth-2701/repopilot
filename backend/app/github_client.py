import asyncio
import re
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit

import httpx

from .config import settings
from .schemas import IssueRecord

API = "https://api.github.com"
OWNER_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
REPO_RE = re.compile(r"[A-Za-z0-9._-]{1,100}")
MAX_PAGES = 5
CACHE_TTL = 300
_cache: dict[str, tuple[float, object, str | None]] = {}


class GitHubError(Exception):
    def __init__(self, code: str, message: str, status: int = 502):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


def parse_repo_url(url: str) -> tuple[str, str]:
    bad = GitHubError("invalid_url", "Use a URL like https://github.com/owner/repo", 422)
    try:
        p = urlsplit(url.strip())
    except ValueError:
        raise bad
    # netloc must be exactly github.com: rejects ports, user@host, IPs, look-alikes
    if p.scheme != "https" or p.netloc.lower() != "github.com" or p.query or p.fragment:
        raise bad
    parts = p.path.removesuffix("/").split("/")
    if len(parts) != 3:
        raise bad
    owner, repo = parts[1], parts[2].removesuffix(".git")
    if not OWNER_RE.fullmatch(owner) or not REPO_RE.fullmatch(repo) or repo in {".", ".."}:
        raise bad
    return owner, repo


def normalise_issue(raw: dict, max_body: int) -> IssueRecord:
    body = raw.get("body") or ""
    return IssueRecord(
        number=raw["number"], title=raw.get("title") or "(no title)",
        body=body[:max_body], body_truncated=len(body) > max_body,
        state=raw["state"], html_url=raw["html_url"],
        created_at=raw["created_at"], updated_at=raw["updated_at"],
        comments=raw.get("comments") or 0,
        labels=[x["name"] if isinstance(x, dict) else x for x in raw.get("labels") or []],
        author=(raw.get("user") or {}).get("login"),
        reactions_total=(raw.get("reactions") or {}).get("total_count", 0),
        assignees=[a["login"] for a in raw.get("assignees") or []],
    )


class GitHubClient:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None):
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": settings.github_api_version,
                   "User-Agent": "RepoPilot"}
        if settings.github_token:
            headers["Authorization"] = f"Bearer {settings.github_token}"
        self.http = httpx.AsyncClient(headers=headers, timeout=15, transport=transport)
        self.rate_remaining: str | None = None

    async def close(self):
        await self.http.aclose()

    async def _get(self, url: str) -> tuple[object, str | None]:
        """GET one api.github.com URL. Returns (json, next_page_url)."""
        hit = _cache.get(url)
        if hit and time.monotonic() - hit[0] < CACHE_TTL:
            return hit[1], hit[2]
        target, retried, redirects = url, False, 0
        while True:
            # Never send a request (or our token) anywhere except api.github.com
            if not target.startswith(API + "/"):
                raise GitHubError("unsafe_url", "GitHub returned an unexpected URL")
            try:
                r = await self.http.get(target)
            except httpx.HTTPError:
                if not retried:
                    retried = True
                    await asyncio.sleep(1)
                    continue
                raise GitHubError("network", "Could not reach GitHub. Please try again.")
            self.rate_remaining = r.headers.get("x-ratelimit-remaining", self.rate_remaining)
            if r.status_code in (301, 302, 307) and redirects < 3:  # renamed repository
                target, redirects = r.headers.get("location", ""), redirects + 1
                continue
            if r.status_code >= 500 and not retried:
                retried = True
                await asyncio.sleep(1)
                continue
            break
        if r.status_code != 200:
            raise self._error(r)
        nxt = r.links.get("next", {}).get("url")
        data = r.json()
        _cache[url] = (time.monotonic(), data, nxt)
        return data, nxt

    def _error(self, r: httpx.Response) -> GitHubError:
        s, h = r.status_code, r.headers
        limited = (h.get("x-ratelimit-remaining") == "0" or "retry-after" in h
                   or "rate limit" in r.text.lower())
        if s in (403, 429) and limited:
            when = ""
            if h.get("x-ratelimit-reset"):
                reset = datetime.fromtimestamp(int(h["x-ratelimit-reset"]), timezone.utc)
                when = f" Resets at {reset:%H:%M UTC}."
            if h.get("retry-after"):
                when = f" Retry after {h['retry-after']} seconds."
            return GitHubError("github_rate_limit", "GitHub rate limit reached." + when, 429)
        messages = {
            401: ("github_auth", "GITHUB_TOKEN is invalid. Fix it or remove it."),
            404: ("not_found", "Repository or issue not found, private, or inaccessible."),
            410: ("issues_disabled", "Issues are disabled or this issue was deleted."),
            422: ("github_rejected", "GitHub rejected the request parameters."),
        }
        code, msg = messages.get(s, ("github_error", f"GitHub returned HTTP {s}."))
        return GitHubError(code, msg, s if s in (404, 410, 422) else 502)

    async def get_repository(self, owner: str, repo: str) -> dict:
        d, _ = await self._get(f"{API}/repos/{owner}/{repo}")
        keys = ("full_name", "html_url", "description", "stargazers_count", "forks_count",
                "open_issues_count", "language", "default_branch", "archived")
        return {k: d.get(k) for k in keys} | {"license": (d.get("license") or {}).get("name")}

    async def list_issues(self, owner: str, repo: str, state: str, limit: int,
                          sort: str = "updated", direction: str = "desc"):
        """Returns (issues, pull_requests_excluded, warnings)."""
        url = (f"{API}/repos/{owner}/{repo}/issues?state={state}&per_page=100"
               f"&sort={sort}&direction={direction}")
        issues: dict[int, IssueRecord] = {}
        prs, pages, warnings = 0, 0, []
        while url and len(issues) < limit and pages < MAX_PAGES:
            try:
                data, url = await self._get(url)  # follow Link rel="next" as given
            except GitHubError as e:
                if not issues:
                    raise
                warnings.append(f"Stopped paging early: {e.message}")
                break
            pages += 1
            for raw in data:
                if "pull_request" in raw:
                    prs += 1
                    continue
                issues[raw["number"]] = normalise_issue(raw, settings.max_body_chars_per_issue)
                if len(issues) >= limit:
                    break
        if url and len(issues) < limit and pages >= MAX_PAGES:
            warnings.append(f"Stopped after {MAX_PAGES} pages with {len(issues)} issues.")
        return list(issues.values()), prs, warnings

    async def get_issue(self, owner: str, repo: str, number: int) -> IssueRecord:
        d, _ = await self._get(f"{API}/repos/{owner}/{repo}/issues/{number}")
        if "pull_request" in d:
            raise GitHubError("is_pull_request", f"#{number} is a pull request, not an issue.", 422)
        return normalise_issue(d, 4000)

    async def get_comments(self, owner: str, repo: str, number: int) -> list[dict]:
        d, _ = await self._get(f"{API}/repos/{owner}/{repo}/issues/{number}/comments?per_page=20")
        return [{"author": (c.get("user") or {}).get("login"),
                 "body": (c.get("body") or "")[:500]} for c in d]
