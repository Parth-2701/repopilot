"""Live GitHub check, no model calls. Usage: python -m scripts.check_github <repo url>"""
import asyncio
import sys

from app.github_client import GitHubClient, parse_repo_url


async def main():
    owner, repo = parse_repo_url(sys.argv[1])
    client = GitHubClient()
    try:
        info = await client.get_repository(owner, repo)
        issues, prs, warnings = await client.list_issues(owner, repo, "open", 50)
        print(info["full_name"], "stars", info["stargazers_count"])
        print("issues", len(issues), "pull requests excluded", prs, warnings)
        for i in issues[:5]:
            print(i.number, i.title[:70], i.html_url)
        print("rate limit remaining:", client.rate_remaining)
    finally:
        await client.close()


asyncio.run(main())
