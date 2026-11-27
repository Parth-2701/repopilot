"""Verify links from acceptance results."""
import json

with open("acceptance_results.json", encoding="utf-8") as f:
    data = json.load(f)

for item in data:
    sid = item.get("scenario_id") or item.get("scenario")
    d = item.get("data")
    if not d:
        continue
    issues = d.get("issues", [])
    print(f"\nScenario {sid} ({item.get('name')}): {len(issues)} issues fetched")
    for i in issues[:10]:
        print(f"  #{i['number']}: {i['title'][:55]} -> {i['html_url']}")
