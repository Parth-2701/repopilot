from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse

from . import database
from .agents.supervisor import Run, supervise
from .config import settings
from .github_client import GitHubClient, GitHubError, parse_repo_url
from .llm import GeminiClient, LLMError
from .report import build_report, to_markdown
from .schemas import RepositoryInput

app = FastAPI(title="RepoPilot API")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin],
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.exception_handler(GitHubError)
async def github_error(_: Request, e: GitHubError):
    return JSONResponse({"error": {"code": e.code, "message": e.message}}, e.status)


@app.exception_handler(LLMError)
async def llm_error(_: Request, e: LLMError):
    status = 429 if e.code == "llm_quota" else 502
    return JSONResponse({"error": {"code": e.code, "message": e.message}}, status)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "repopilot-api"}


@app.post("/api/analyze")
async def analyze(body: RepositoryInput):
    owner, repo = parse_repo_url(body.repository_url)
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model,
                       settings.max_llm_requests_per_run)
    github = GitHubClient()
    try:
        run = Run(body, owner, repo, github, llm)
        # Always verify the repository first so a bad URL costs no model quota
        await run.execute("inspect_repository", {})
        report = build_report(await supervise(run))
    finally:
        await github.close()
    database.save_run(report)
    return report


@app.get("/api/runs")
def runs():
    return database.list_runs()


def _load(run_id: str) -> dict:
    if not (r := database.get_run(run_id)):
        raise HTTPException(404, "Run not found")
    return r


@app.get("/api/runs/{run_id}")
def run_detail(run_id: str):
    return _load(run_id)


@app.get("/api/runs/{run_id}/export.md")
def export(run_id: str):
    return PlainTextResponse(
        to_markdown(_load(run_id)), media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="repopilot-{run_id[:8]}.md"'})
