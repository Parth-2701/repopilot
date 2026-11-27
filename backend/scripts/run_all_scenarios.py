"""Phase 8 Comprehensive Acceptance Test Harness.
Executes the scenarios defined in BUILD_GUIDE.md Section 8.1 and records exact traces and metrics."""
import asyncio
import json
import time
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings

client = TestClient(app)


def run_scenario(scenario_id: str, name: str, payload: dict, expected_status: int = 200) -> dict:
    print(f"\n{'='*75}")
    print(f"RUNNING SCENARIO {scenario_id}: {name}")
    print(f"Request: {json.dumps(payload)}")
    print(f"{'='*75}")
    start = time.time()
    res = client.post("/api/analyze", json=payload)
    elapsed = round(time.time() - start, 2)
    print(f"HTTP Status: {res.status_code} (took {elapsed}s)")
    if res.status_code != expected_status:
        print(f"FAILED: Expected {expected_status}, got {res.status_code}: {res.text}")
        return {"scenario_id": scenario_id, "name": name, "status_code": res.status_code, "error": res.text}
    data = res.json()
    if res.status_code == 200:
        print(f"Run ID: {data.get('run_id')}")
        print(f"Status: {data.get('status')}")
        print(f"Counts: {data.get('counts')}")
        print(f"LLM Requests Used: {data.get('llm_requests_used')}")
        print(f"Overview: {data.get('overview', '')[:200]}...")
        print("Trace steps:")
        for s in data.get("agent_trace", []):
            print(f"  Step {s.get('step_number')}: [{s.get('agent_name')}] {s.get('tool_name')} ({s.get('status')}, {s.get('duration_ms')}ms) -> {s.get('output_summary')[:80]}")
    return {"scenario_id": scenario_id, "name": name, "status_code": res.status_code, "data": data, "elapsed_s": elapsed}


def main():
    records = []

    # Scenario 14: SSRF
    r14 = client.post("/api/analyze", json={"repository_url": "https://localhost/a/b", "objective": "help"})
    records.append({"scenario": 14, "name": "SSRF rejection", "status": r14.status_code, "body": r14.json()})

    # Scenario 13: 404
    r13 = client.post("/api/analyze", json={"repository_url": "https://github.com/pallets/nonexistent-flask-repo-xyz-9999", "objective": "help"})
    records.append({"scenario": 13, "name": "Non-existent repo 404", "status": r13.status_code, "body": r13.json()})

    # Scenario 4: "Only find potential duplicates"
    r4 = run_scenario("4", "Only find potential duplicates", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Only find potential duplicates",
        "state": "all",
        "max_issues": 15
    })
    records.append(r4)

    # Scenario 5: "Give me a repository summary only"
    r5 = run_scenario("5", "Give me a repository summary only", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Give me a repository summary only",
        "state": "open",
        "max_issues": 10
    })
    records.append(r5)

    # Scenario 8: "Explain issue #5673"
    r8 = run_scenario("8", "Explain issue #5673", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Explain issue #5673",
        "state": "all",
        "max_issues": 10
    })
    records.append(r8)

    # Scenario 9: "What do the comments on #5673 say?"
    r9 = run_scenario("9", "What do the comments on #5673 say?", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "What do the comments on #5673 say?",
        "state": "all",
        "max_issues": 10
    })
    records.append(r9)

    # Scenario 10: "Which release will fix #5673?"
    r10 = run_scenario("10", "Which release will fix #5673?", {
        "repository_url": "https://github.com/pallets/flask",
        "objective": "Which release will fix #5673?",
        "state": "all",
        "max_issues": 10
    })
    records.append(r10)

    # Save outputs to JSON
    with open("acceptance_results.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    print("\n>>> Saved acceptance run records to backend/acceptance_results.json")


if __name__ == "__main__":
    main()
