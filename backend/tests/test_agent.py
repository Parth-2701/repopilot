import json

import httpx
from fastapi.testclient import TestClient

from app import main
from app.config import settings
from app.github_client import GitHubClient
from app.llm import GeminiClient
from tests.conftest import calls, raw_issue, text


def github_handler(request):
    if request.url.path.endswith("/issues"):
        return httpx.Response(200, json=[raw_issue(1), raw_issue(2, pull_request={}), raw_issue(3)])
    return httpx.Response(200, json={"full_name": "o/r", "html_url": "https://github.com/o/r"})


def wire(monkeypatch, gemini, handler=github_handler):
    monkeypatch.setattr(main, "GitHubClient", lambda: GitHubClient(httpx.MockTransport(handler)))

    def make(key, model, budget):
        client = GeminiClient("test-key", model, budget, base_url=gemini.url)
        client.retry_base = 0
        return client

    monkeypatch.setattr(main, "GeminiClient", make)
    return TestClient(main.app)


def triage_reply(*numbers):
    return text(json.dumps({"items": [{
        "issue_number": n, "category": "bug", "short_summary": "Crash", "severity_signal": "high",
        "confidence": 0.8, "evidence_excerpt": "It crashes when I run it.",
        "needs_human_review": True} for n in numbers]}))


REQUEST = {"repository_url": "https://github.com/o/r", "objective": "Full triage"}


def test_full_run_then_reload_and_export(monkeypatch, gemini):
    api = wire(monkeypatch, gemini)
    gemini.replies = [
        calls("fetch_repository_issues"),
        calls("run_issue_triage"), triage_reply(1, 3),
        calls("find_duplicate_candidates", "calculate_attention_scores"),
        text("Start with #1 and #3.")]
    report = api.post("/api/analyze", json=REQUEST).json()
    assert report["status"] == "completed", report
    assert report["counts"] == {"fetched": 2, "pull_requests_excluded": 1, "analysed": 2}
    assert report["duplicate_candidates"][0]["similarity"] > 0.9
    assert report["attention_ranked_issues"][0]["score"] == 30
    assert report["llm_requests_used"] == 5
    # protocol: every later supervisor turn links to the earlier one and resends tools
    second = gemini.requests[1]
    assert second["previous_interaction_id"] == "int_x" and second["tools"]
    assert second["input"][0]["type"] == "function_result"
    assert second["input"][0]["call_id"] == "call0"
    assert len(gemini.requests[3 + 1]["input"]) == 2  # parallel calls: two results
    run_id = report["run_id"]
    assert api.get(f"/api/runs/{run_id}").json()["run_id"] == run_id
    assert api.get("/api/runs").json()[0]["run_id"] == run_id
    md = api.get(f"/api/runs/{run_id}/export.md").text
    assert "https://github.com/o/r/issues/1" in md


def test_bad_tool_calls_are_rejected_and_model_can_recover(monkeypatch, gemini):
    api = wire(monkeypatch, gemini)
    gemini.replies = [
        calls("delete_repository"),
        calls(("fetch_repository_issues", {"url": "http://localhost"})),
        calls("find_duplicate_candidates"),
        calls("fetch_repository_issues"),
        text("Done. See #999.")]
    report = api.post("/api/analyze", json=REQUEST).json()
    errors = [s for s in report["agent_trace"] if s["status"] == "error"]
    assert len(errors) == 3 and report["counts"]["fetched"] == 2
    assert report["overview"] == "" and any("#999" in w for w in report["warnings"])


def test_step_limit_gives_partial_report(monkeypatch, gemini):
    monkeypatch.setattr(settings, "max_agent_iterations", 2)
    api = wire(monkeypatch, gemini)
    gemini.replies = [calls("fetch_repository_issues"), calls("calculate_attention_scores")]
    report = api.post("/api/analyze", json=REQUEST).json()
    assert report["status"] == "partial" and report["attention_ranked_issues"]


def test_quota_before_any_data_is_an_error_not_a_report(monkeypatch, gemini):
    api = wire(monkeypatch, gemini)
    body = {"error": {"code": 429, "message": "limit PerDay", "status": "RESOURCE_EXHAUSTED"}}
    gemini.replies = [(429, body)]
    response = api.post("/api/analyze", json=REQUEST)
    assert response.status_code == 429 and response.json()["error"]["code"] == "llm_quota"
    assert len(gemini.requests) == 1  # daily quota: no retries


def test_temporary_error_is_retried(monkeypatch, gemini):
    api = wire(monkeypatch, gemini)
    gemini.replies = [(503, {}), calls("fetch_repository_issues"), text("Fetched.")]
    assert api.post("/api/analyze", json=REQUEST).json()["status"] == "completed"
    assert len(gemini.requests) == 3


def test_quota_midway_keeps_real_data(monkeypatch, gemini):
    api = wire(monkeypatch, gemini)
    gemini.replies = [calls("fetch_repository_issues")] + [(503, {})] * 3
    report = api.post("/api/analyze", json=REQUEST).json()
    assert report["status"] == "partial" and report["counts"]["fetched"] == 2


def test_missing_repository_costs_no_model_calls(monkeypatch, gemini):
    api = wire(monkeypatch, gemini, lambda r: httpx.Response(404, json={}))
    assert api.post("/api/analyze", json=REQUEST).status_code == 404
    assert gemini.requests == []
