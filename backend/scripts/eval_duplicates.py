"""Evaluate duplicate candidate precision across thresholds 0.20, 0.25, 0.30, 0.40 on vercel/next.js."""
import asyncio
from app.github_client import GitHubClient
from app.tools.duplicates import find_duplicates


async def main():
    client = GitHubClient()
    try:
        issues, prs, _ = await client.list_issues("vercel", "next.js", "open", 50)
        print(f"Fetched {len(issues)} open issues from vercel/next.js (PRs excluded: {prs})")
        issue_map = {i.number: i for i in issues}

        thresholds = [0.20, 0.25, 0.30, 0.40]
        results = {}
        for th in thresholds:
            candidates = find_duplicates(issues, threshold=th)
            results[th] = candidates
            print(f"\n==========================================")
            print(f"--- vercel/next.js Threshold {th:.2f} ({len(candidates)} pairs found) ---")
            print(f"==========================================")
            for c in candidates[:10]:
                a = issue_map.get(c.issue_number_a)
                b = issue_map.get(c.issue_number_b)
                title_a = a.title if a else f"Issue #{c.issue_number_a}"
                title_b = b.title if b else f"Issue #{c.issue_number_b}"
                print(f"  #{c.issue_number_a} vs #{c.issue_number_b} (sim: {c.similarity:.3f}, terms: {c.reason})")
                print(f"    A: {title_a[:75]}")
                print(f"    B: {title_b[:75]}")

        print("\n==========================================")
        print("SUMMARY TABLE OF DUPLICATE CANDIDATES (vercel/next.js):")
        print("==========================================")
        for th in thresholds:
            print(f"Threshold {th:.2f}: {len(results[th])} candidates")
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
