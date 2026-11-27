# RepoPilot: AI-Powered GitHub Issue Intelligence & Triage Agent

RepoPilot is an open-source, evidence-grounded triage and intelligence dashboard for public GitHub repositories. Powered by the **Gemini Interactions API**, **FastAPI**, and **Next.js**, RepoPilot coordinates a supervisor agent, specialized LLM classifier, and deterministic algorithmic workers to analyze real issue backlogs—without hallucinating issue details, leaking credentials, or requiring paid cloud services.

---

## 1. Architecture Overview

RepoPilot employs a hybrid multi-agent and deterministic worker architecture. High-level planning and classification are delegated to Gemini, while arithmetic scoring, similarity calculations, data validation, and report assembly are executed strictly in deterministic Python code.

```mermaid
flowchart TD
    User([Developer / Maintainer]) -->|Enters Repo URL & Objective| Frontend[Next.js 16 Dashboard]
    Frontend -->|POST /api/analyze| API[FastAPI Backend]
    
    subgraph Security Boundary
        API -->|Regex & SSRF Check| Validator{Valid GitHub Host?}
        Validator -->|Invalid / SSRF| Reject[HTTP 422 Rejection]
        Validator -->|Valid| Guard[Zero-Cost Preflight Check]
    end
    
    Guard -->|GitHub 404 / Private| HTTP404[HTTP 404 - 0 Model Quota Used]
    Guard -->|Repo Accessible| RunInit[Initialize Stateful Run Context]
    
    subgraph Multi-Agent & Tool Loop
        RunInit --> Supervisor[Gemini Supervisor Agent<br/>gemini-3.5-flash-lite / Interactions API]
        Supervisor -->|Tool Call| Registry{6-Tool Allowlist}
        
        Registry -->|inspect_repository| GH_Meta[GitHub REST Client]
        Registry -->|fetch_repository_issues| GH_Issues[GitHub REST Client]
        Registry -->|get_issue_details| GH_Detail[GitHub REST Client]
        Registry -->|run_issue_triage| Specialist[Gemini Triage Specialist<br/>Structured Pydantic JSON + Quote Verification]
        Registry -->|find_duplicate_candidates| TFIDF[TF-IDF + Cosine Similarity Worker]
        Registry -->|calculate_attention_scores| Scorer[Deterministic Priority Scoring Worker]
        
        GH_Meta -->|Compact Result| Supervisor
        GH_Issues -->|Compact Result| Supervisor
        GH_Detail -->|Compact Result| Supervisor
        Specialist -->|Valid Items| Supervisor
        TFIDF -->|Candidate Pairs| Supervisor
        Scorer -->|Attention Table| Supervisor
    end
    
    Supervisor -->|Final Overview| Assembler[Deterministic Report Assembler]
    Assembler -->|Store| DB[(SQLite repopilot.db)]
    Assembler -->|Report JSON| Frontend
    Frontend -->|Markdown / JSON Download| Export([Report Downloads & UI])
```

---

## 2. Core Components

### 2.1 Supervisor Agent (`app/agents/supervisor.py`)
* Coordinates analysis through Gemini's modern Interactions API (`aio.interactions.create`) using a stateful `Run` object.
* Operates under a strict **6-tool allowlist**: `inspect_repository`, `fetch_repository_issues`, `get_issue_details`, `run_issue_triage`, `find_duplicate_candidates`, and `calculate_attention_scores`.
* Employs server-side memory: issue records remain in backend memory rather than streaming back and forth across model turns, saving context tokens and API quota.
* Governed by hard iteration and tool-call limits (`MAX_AGENT_ITERATIONS=8`, `MAX_TOOL_CALLS_PER_RUN=10`). If limits are reached, a partial report is returned safely.
* Audits generated overviews: if the model cites an issue number (`#1234`) that was not present in the fetched repository dataset, the overview is stripped to prevent hallucination.

### 2.2 Triage Specialist (`app/agents/triage.py`)
* Dedicated prompt and context for issue classification (`bug`, `feature_request`, `documentation`, `performance`, `security`, `other`) and severity rating (`low`, `medium`, `high`, `critical`).
* Returns strictly validated Pydantic JSON (`TriageBatch`).
* **Normalized Substring Quote Verification**: Severity score boosts are granted only if the model's `evidence_excerpt` literally exists in the issue's title or body (`len >= 8`). Unverified quotes are cleared and flagged for human review.
* **Self-Healing Loop**: If the model omits an issue number or returns an invalid item, a repair request is sent automatically for missing items. Hallucinated issue IDs are rejected immediately.

### 2.3 Duplicate Candidate Worker (`app/tools/duplicates.py`)
* Local, deterministic `scikit-learn` TF-IDF vectorizer + cosine similarity algorithm.
* Scrubs issue template noise (hidden HTML comments, code blocks, URLs, markdown headers) and applies 3x title weighting.
* Configured with an empirical similarity threshold of **0.25** (evaluated against real backlogs).
* Identifies pairwise candidates with explainable shared terms (e.g. `action`, `sitemap`, `cookies`). Output is transparently labeled as *candidates for human review*.

### 2.4 Priority Scoring Worker (`app/tools/priority.py`)
* Fully explainable deterministic heuristic score ($0$ to $100$):
  - **Age Contribution:** up to $+20$ points ($0.2$ pts/day up to 100 days).
  - **Comment Activity:** $+3$ pts/comment (capped at $+15$).
  - **Community Reactions:** $+2$ pts/reaction (capped at $+10$).
  - **Assignee Penalty:** $-10$ points if already assigned.
  - **Verified Severity Boost:** $+20$ for critical, $+10$ for high (applied only if `evidence_verified == True`).
  - **Verified Security Boost:** $+15$ points for security category with verified evidence.
* Exposes exact scoring breakdowns and prevents double-counting.

---

## 3. Technology Stack

| Layer | Technologies | Purpose |
|---|---|---|
| **Frontend** | Next.js 16.4 (App Router), React 19, TypeScript, Tailwind CSS, Lucide React | Responsive maintainer dashboard, interactive tables, collapsible trace, exports |
| **Backend** | Python 3.11+, FastAPI 0.165.0, Uvicorn 0.54.0 | REST API, CORS middleware, typed route handlers, structured errors |
| **LLM Orchestration** | `google-genai==3.6.1` (Interactions API) | Supervisor decision loop, tool calls, structured triage outputs |
| **Data Contracts** | Pydantic v2 (`2.14.4`), Pydantic Settings (`2.16.3`) | Strict schema enforcement, input sanitation, tool argument validation |
| **Algorithms** | `scikit-learn==1.9.1`, NumPy, SciPy | Local TF-IDF vectorization and cosine similarity calculations |
| **HTTP Client** | `httpx==0.29.0` | GitHub REST API integration with Link-header cursor pagination |
| **Persistence** | SQLite 3 via Python `sqlite3` (`repopilot.db`) | Relational run metadata, indexed execution steps, and full JSON report persistence |
| **Testing** | `pytest==9.2.0`, `pytest-asyncio==1.5.0` | Unit, integration, and mock-transport test suites (35 tests pass) |

---

## 4. Setup & Running Instructions

### 4.1 Prerequisites
* **Python**: Version 3.11 or newer (Python 3.14 verified).
* **Node.js**: Version 18 LTS or newer (v24 LTS verified).
* **Git**: Installed and available in PATH.
* **Gemini API Key**: Free API key from [Google AI Studio](https://aistudio.google.com/).

---

### 4.2 Windows Setup (PowerShell)

```powershell
# 1. Clone repository
git clone https://github.com/parth/repopilot.git
cd repopilot

# 2. Configure Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Create .env file
Copy-Item .env.example .env
# Edit .env and paste your GEMINI_API_KEY
# Optional: set GITHUB_TOKEN to raise rate limits from 60 to 5,000 req/hr

# 4. Start Backend Server (runs on port 8000)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. In a second terminal, configure and start Frontend
cd ..\frontend
npm install
npm run dev
# Open http://localhost:3000 in your browser
```

---

### 4.3 macOS / Linux Setup (Bash)

```bash
# 1. Clone repository
git clone https://github.com/parth/repopilot.git
cd repopilot

# 2. Configure Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Create .env file
cp .env.example .env
# Edit backend/.env and paste your GEMINI_API_KEY

# 4. Start Backend Server (port 8000)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 5. In a second terminal, configure and start Frontend
cd ../frontend
npm install
npm run dev
# Open http://localhost:3000 in your browser
```

---

## 5. Environment Configuration (`backend/.env`)

```ini
# Google AI Studio Gemini API Key (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# Model selection: gemini-3.5-flash-lite for development (large daily quota)
# Use gemini-3.8-flash for high-reasoning evaluation runs
GEMINI_MODEL=gemini-3.5-flash-lite

# Optional GitHub Token (raises GitHub limit from 60 to 5,000 requests/hour)
GITHUB_TOKEN=

# GitHub REST API version header
GITHUB_API_VERSION=2026-03-10

# Database path
DATABASE_PATH=./repopilot.db

# Frontend origin allowed by CORS
FRONTEND_ORIGIN=http://localhost:3000

# Safety and execution boundaries
MAX_AGENT_ITERATIONS=8
MAX_TOOL_CALLS_PER_RUN=10
MAX_LLM_REQUESTS_PER_RUN=14
TRIAGE_BATCH_SIZE=25
MAX_BODY_CHARS_PER_ISSUE=1500
DUPLICATE_SIMILARITY_THRESHOLD=0.25
```

---

## 6. Rate Limits & Quota Strategy

1. **Model Selection**: Development defaults to `gemini-3.5-flash-lite` (500–1,500 requests/day free tier).
2. **SDK Retries Disabled**: Default SDK retries (`attempts=1`) are turned off to prevent silent exhaustion of per-minute quotas.
3. **Custom Exponential Backoff**: Transient errors (429 per-minute rate limits, 500, 502, 503, 504) wait 20s and 40s before retrying. Daily 429 quota exhaustion is detected immediately and does not retry.
4. **Zero-Cost Preflight**: `inspect_repository` runs before the agent loop starts. Non-existent repositories or SSRF attempts terminate immediately with **zero Gemini API calls**.
5. **Multi-Turn Interactions Context**: Stateful conversation IDs (`previous_interaction_id`) eliminate re-sending large message histories.

---

## 7. Security & Prompt-Injection Defenses

* **Read-Only Scope**: The app requires no GitHub OAuth or write permissions; it only reads public repository data.
* **SSRF Protection**: Repository URLs must match `^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$`. Localhost, internal IPs, and arbitrary hosts are rejected with HTTP 422.
* **Defense-in-Depth Against Indirect Prompt Injection**:
  1. *Untrusted Data Boundary*: Issue content is treated as untrusted data and wrapped inside JSON data blocks in prompts.
  2. *Capability Constraints*: The supervisor only has access to 6 read-only allowlisted tools; it cannot execute shell commands, code, or arbitrary network requests.
  3. *Structured Schema Validation*: Responses must satisfy strict Pydantic schemas.
  4. *Server-Side Evidence Verification*: Severity boosts are conditional upon normalized substring quote verification (`len >= 8`) against the original issue text.
  5. *Human Review Flags*: Ambiguous or unverified issues are flagged for maintainer review.
* **No `dangerouslySetInnerHTML`**: All GitHub text in the frontend is rendered as inert React string literals. Issue hyperlinks enforce `safeGitHubUrl()` validation against `https://github.com/` and include `rel="noopener noreferrer"`.
* **Credential Isolation**: API keys exist exclusively on the server in `backend/.env`. No secrets are exposed to the browser or tracked in Git (`.gitignore`).

---

## 8. Verification & Test Suite

### 8.1 Backend Automated Tests (35 Tests Passing)
```powershell
cd backend
python -m pytest -q
```
**Output:**
```text
...................................                                      [100%]
35 passed in 13.70s
```

### 8.2 Frontend Production Build
```powershell
cd frontend
npm run lint
npm run build
```
**Output:**
```text
✓ Compiled successfully in 934ms
  Generating static pages using 5 workers (4/4) in 1047ms
Route (app)
┌ ○ /
└ ○ /_not-found
○ (Static) prerendered as static content
```

### 8.3 Working-Tree Secret Audit
```powershell
git grep --untracked -nI -E "(AIza|AQ\.|github_pat_|ghp_)[0-9A-Za-z_-]{30,}"
```
*(Returns 0 results. A repository working-tree scan found no matches for Google API key or GitHub token patterns; sensitive environment files are excluded via `.gitignore`).*

---

## 9. Live Evaluation & Measurements

Detailed in [`docs/evaluation.md`](docs/evaluation.md):

* **GitHub Fetch Success Rate**: **100%** (14/14 live runs successful across Flask, FastAPI, Next.js, and Flask Website; 966 pull requests excluded).
* **Issue Link Validity**: **100%** (25/25 sampled issue links open real, active GitHub issues at the time of testing; 0 pull requests).
* **Observed Category Agreement**: **95.0%** (19/20 issues correctly categorized against independent human annotations on an exploratory sample).
* **Duplicate Detection Threshold Sensitivity**: Tested at $0.20$, $0.25$, $0.30$, and $0.40$ across 50 issues (1,225 potential pairs). Threshold **0.25** yielded 100% observed precision on flagged candidate pairs with zero false positives.
* **Tool Choice Accuracy**: **100%** (8/8 objective scenarios invoked the correct allowlisted tools).
* **Hallucination Prevention**: In Scenario 10 ("Which release will fix #5673?"), the model strictly refrained from inventing release numbers.

---

## 10. Known Limitations

* **Issue Cap**: Analyzes up to 100 issues per run (a representative snapshot, not the complete repository history).
* **Lexical Matching**: TF-IDF detects shared vocabulary, not deep semantic intent. Paraphrased duplicates using completely different terminology are missed.
* **Body Truncation**: Issue bodies are truncated to 1,500 characters to conserve context budget.
* **Synchronous Single-User Flow**: Analyses execute as a single request cycle without background task workers or WebSocket streaming.
* **Heuristic Scoring**: Priority scores reflect observable GitHub signals (age, comments, reactions), not business impact.

---

## 11. 3-Minute Demo Script

1. **Set the Stage (30s)**: Introduce RepoPilot as a read-only GitHub issue intelligence agent with zero paid services.
2. **Run Analysis (60s)**: Paste `https://github.com/pallets/flask`, set state to "Open", choose 10 issues, and click **Analyze Repository**.
3. **Inspect the Trace (30s)**: Expand the **Observable Agent Trace** to show the supervisor's dynamic decisions (`inspect_repository` $\rightarrow$ `fetch_repository_issues` $\rightarrow$ `run_issue_triage` $\rightarrow$ `calculate_attention_scores`).
4. **Verify Findings (30s)**:
   - Point out the **Deterministic Priority Table** and explain why an issue scored highest based on age and comments.
   - Show the **Duplicate Candidates** card with similarity percentage and shared terms.
   - Click an issue link to prove it opens the actual live GitHub issue.
5. **Show Defenses (30s)**: Enter `https://localhost/a/b` to demonstrate SSRF rejection, and download the verified **Markdown Export**.
