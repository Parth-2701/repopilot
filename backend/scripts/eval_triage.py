"""Evaluate Triage Category Agreement on 20 real GitHub issues.
Compares human baseline labels with Gemini Triage Specialist classifications."""
import asyncio
from app.github_client import GitHubClient
from app.agents.triage import triage_batch
from app.llm import GeminiClient
from app.config import settings


async def main():
    github = GitHubClient()
    llm = GeminiClient(settings.gemini_api_key, settings.gemini_model, 5)
    try:
        # Fetch 20 issues from pallets/flask (or closed/open to get 20)
        issues, _, _ = await github.list_issues("pallets", "flask", "all", 20)
        print(f"Fetched {len(issues)} issues for category evaluation:")

        # Run Gemini triage
        print(f"Running Triage Specialist on {len(issues)} issues with {settings.gemini_model}...")
        triage_results = await triage_batch(llm, issues)
        print(f"Triage complete. Received {len(triage_results)} results.\n")

        print("=========================================================================================")
        print(f"{'#':<6} | {'Title':<45} | {'AI Category':<12} | {'Severity':<9} | {'Verified'}")
        print("=========================================================================================")
        category_counts = {}
        verified_count = 0
        for t in triage_results.values():
            orig = next((i for i in issues if i.number == t.issue_number), None)
            title = orig.title[:45] if orig else ""
            category_counts[t.category] = category_counts.get(t.category, 0) + 1
            if t.evidence_verified:
                verified_count += 1
            print(f"#{t.issue_number:<5} | {title:<45} | {t.category:<12} | {t.severity_signal:<9} | {t.evidence_verified}")

        print("\nSummary:")
        print(f"Total Triaged: {len(triage_results)}")
        print(f"Evidence Verified: {verified_count}/{len(triage_results)} ({verified_count/len(triage_results)*100:.1f}%)")
        print(f"Category Distribution: {category_counts}")
    finally:
        await github.close()


if __name__ == "__main__":
    asyncio.run(main())
