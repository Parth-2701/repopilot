"""Phase 5 Live Supervisor Verification Script.
Runs a live end-to-end supervisor analysis on pallets/flask with real Gemini and GitHub."""
import asyncio

from app.agents.supervisor import Run, supervise
from app.config import settings
from app.github_client import GitHubClient
from app.llm import GeminiClient
from app.schemas import RepositoryInput


async def main():
    github = GitHubClient()
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model, 14)
    req = RepositoryInput(
        repository_url="https://github.com/pallets/flask",
        objective="Triage open issues, find duplicate candidates and score attention priorities.",
        state="open",
        max_issues=10,
    )
    run = Run(req, "pallets", "flask", github, llm)
    try:
        print("Starting live supervisor analysis on pallets/flask...")
        completed_run = await supervise(run)
        print(f"\nAnalysis Status: {completed_run.status}")
        print(f"Issues Fetched: {len(completed_run.issues)}")
        print(f"Pull Requests Excluded: {completed_run.prs_excluded}")
        print(f"Triaged: {len(completed_run.triage)}")
        print(f"Duplicate Candidates: {len(completed_run.duplicates)}")
        print(f"Scored Issues: {len(completed_run.scores)}")
        print(f"Trace Steps Recorded: {len(completed_run.trace)}")
        print("\n--- Execution Trace ---")
        for step in completed_run.trace:
            print(f"{step.step_number}. [{step.agent_name}] {step.tool_name}: {step.output_summary} ({step.status}, {step.duration_ms}ms)")
        print("\n--- Model Overview ---")
        print(completed_run.overview or "(Overview removed or empty)")
        if completed_run.warnings:
            print("\nWarnings:", completed_run.warnings)
    finally:
        await github.close()


asyncio.run(main())
