"""Phase 8 Acceptance Test Harness - Batch 2.
Executes scenarios 1, 2, 3, 6, 7, 11, 12 and appends to acceptance_results.json."""
import json
import time
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def run_scenario(scenario_id: str, name: str, payload: dict) -> dict:
    print(f"\n{'='*75}")
    print(f"RUNNING SCENARIO {scenario_id}: {name}")
    print(f"Request: {json.dumps(payload)}")
    print(f"{'='*75}")
    start = time.time()
    res = client.post("/api/analyze", json=payload)
    elapsed = round(time.time() - start, 2)
    print(f"HTTP Status: {res.status_code} (took {elapsed}s)")
    if res.status_code != 200:
        print(f"ERROR {res.status_code}: {res.text}")
        return {"scenario_id": scenario_id, "name": name, "status_code": res.status_code, "error": res.text}
    data = res.json()
    print(f"Run ID: {data.get('run_id')}")
    print(f"Status: {data.get('status')}")
    print(f"Counts: {data.get('counts')}")
    print(f"LLM Requests Used: {data.get('llm_requests_used')}")
    print(f"Triage Count: {len(data.get('triage_results', []))}")
    print(f"Duplicates Count: {len(data.get('duplicate_candidates', []))}")
    print(f"Attention Scores Count: {len(data.get('attention_ranked_issues', []))}")
    print(f"Overview: {data.get('overview', '')[:200]}...")
    print("Trace steps:")
    for s in data.get("agent_trace", []):
        print(f"  Step {s.get('step_number')}: [{s.get('agent_name')}] {s.get('tool_name')} ({s.get('status')}, {s.get('duration_ms')}ms) -> {s.get('output_summary')[:80]}")
    return {"scenario_id": scenario_id, "name": name, "status_code": res.status_code, "data": data, "elapsed_s": elapsed}


def main():
    results = []

    # Scenario 12: Zero open issues
    r12 = run_scenario("12", "Repository with no open issues", {
        "repository_url": "https://github.com/pallets/flask-website",
        "objective": "Triage open issues",
        "state": "open",
        "max_issues": 10
    })
    results.append(r12)

    # Scenario 6: "Categorise the issues"
    r6 = run_scenario("6", "Categorise the issues", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Categorise the issues",
        "state": "all",
        "max_issues": 10
    })
    results.append(r6)

    # Scenario 7: "Summarise the feature requests"
    r7 = run_scenario("7", "Summarise the feature requests", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Summarise the feature requests",
        "state": "all",
        "max_issues": 10
    })
    results.append(r7)

    # Scenario 11: Vague "help"
    r11 = run_scenario("11", "Vague objective: help", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "help",
        "state": "open",
        "max_issues": 5
    })
    results.append(r11)

    # Scenario 1: Full triage pallets/flask
    r1 = run_scenario("1", "Full triage pallets/flask", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Analyse the issues: categorise, detect duplicates, and rank priority.",
        "state": "all",
        "max_issues": 10
    })
    results.append(r1)

    # Scenario 2: Full triage fastapi/fastapi
    r2 = run_scenario("2", "Full triage fastapi/fastapi", {
        "repository_url": "https://github.com/fastapi/fastapi",
        "objective": "Analyse open issues, find duplicate candidates and calculate attention scores.",
        "state": "open",
        "max_issues": 10
    })
    results.append(r2)

    # Scenario 3: Large repository vercel/next.js, 100 issues
    r3 = run_scenario("3", "Large repository vercel/next.js (100 issues)", {
        "repository_url": "https://github.com/vercel/next.js",
        "objective": "Fetch issues and check PR exclusion and pagination",
        "state": "open",
        "max_issues": 100
    })
    results.append(r3)

    # Append to acceptance_results.json
    try:
        with open("acceptance_results.json", "r", encoding="utf-8") as f:
            existing = json.load(f)
    except Exception:
        existing = []
    existing.extend(results)
    with open("acceptance_results.json", "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2)
    print("\n>>> All batch 2 acceptance scenarios complete and recorded.")


if __name__ == "__main__":
    main()
