"""Test partial analysis and step limit exhaustion."""
import asyncio

from app.agents.supervisor import Run, supervise
from app.config import settings
from app.github_client import GitHubClient
from app.llm import GeminiClient
from app.schemas import RepositoryInput


async def main():
    settings.max_agent_iterations = 1  # Force step limit exhaustion
    github = GitHubClient()
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model, 5)
    req = RepositoryInput(
        repository_url="https://github.com/pallets/flask",
        objective="Full triage",
        state="open",
        max_issues=5,
    )
    run = Run(req, "pallets", "flask", github, llm)
    try:
        completed = await supervise(run)
        print("Status:", completed.status)
        print("Warnings:", completed.warnings)
        print("Issues preserved:", len(completed.issues))
    finally:
        settings.max_agent_iterations = 8  # Restore default
        await github.close()


asyncio.run(main())
