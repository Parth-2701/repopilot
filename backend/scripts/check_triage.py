import asyncio

from app.agents.triage import triage_batch
from app.config import settings
from app.github_client import GitHubClient
from app.llm import GeminiClient


async def main():
    client = GitHubClient()
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model, 5)
    try:
        issues, _, _ = await client.list_issues("pallets", "flask", "all", 5)
        print(f"Fetched {len(issues)} issues from pallets/flask")
        results = await triage_batch(llm, issues)
        print(f"Triaged {len(results)} issues successfully:\n")
        for num, res in results.items():
            issue = next((i for i in issues if i.number == num), None)
            title = issue.title if issue else ""
            print(f"#{num}: {title[:60]}")
            print(f"  Category: {res.category} | Severity: {res.severity_signal} | Conf: {res.confidence}")
            print(f"  Summary: {res.short_summary}")
            print(f"  Evidence: '{res.evidence_excerpt}' (verified: {res.evidence_verified})")
            print(f"  Needs human review: {res.needs_human_review}\n")
    finally:
        await client.close()


asyncio.run(main())
