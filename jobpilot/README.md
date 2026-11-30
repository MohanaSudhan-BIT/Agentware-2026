# JobPilot AI

**Your Career. Your AI Agent. Your Next Opportunity.**

JobPilot AI is an autonomous job-search and application-preparation agent. It analyzes a resume, discovers jobs from permitted sources, extracts and normalizes listings, detects duplicates and suspicious content, calculates explainable match scores, prepares customized resume drafts and cover letters, and routes every external action through a human approval queue.

## Problem

Job searching is repetitive, fragmented across sources, and full of low-quality or malicious listings. JobPilot AI automates discovery and preparation while keeping the candidate in control of every external action.

## Features

- Resume upload and extraction for PDF and DOCX
- Editable candidate profile and job preferences
- Independent source connectors with health status
- Real Arbeitnow public API connector plus a full demo source
- Duplicate detection and suspicious-listing risk checks
- Explainable weighted match scoring
- ATS-friendly DOCX resume drafts and cover letters
- Human approval queue bound to job, content hash, destination, and expiry
- Application tracker
- LangGraph autonomous workflow with checkpoints and retries
- APScheduler scheduled runs with overlap prevention
- Backend-enforced emergency kill switch and safe restart
- Prompt-injection detection and adversarial tests
- Live WebSocket activity feed and downloadable JSON audit traces
- Daily reports
- Single-user local auth with demo auto-login

## Architecture

See `docs/architecture.md`. High-level flow:

`Resume -> Profile -> Discovery -> Extraction -> Validation -> Duplicate Detection -> Matching -> Risk -> Save -> Drafts -> Approval -> Tracker -> Report -> Audit`

## Technologies

- Frontend: React, TypeScript, Vite, Tailwind CSS, Lucide React, Recharts
- Backend: Python, FastAPI, Pydantic, SQLAlchemy
- AI: OpenRouter primary, OpenAI alternate, deterministic demo fallback, LangGraph
- Database: SQLite via SQLAlchemy, PostgreSQL-compatible data access
- Documents: PyMuPDF, python-docx
- Scheduling: APScheduler
- Realtime: WebSockets
- Tests: Pytest, Vitest, React Testing Library

## Installation

Requirements: Python 3.11+ and Node.js 20+.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py scripts/seed_demo.py
```

Frontend:

```powershell
cd frontend
npm install
```

## Run

Run these from the repository root; the app lives in `jobpilot/`, and the
backend resolves `.env` and `data/jobpilot.db` relative to the current
directory, so start it from `jobpilot/`.

Backend:

```powershell
cd jobpilot
py -m uvicorn app.main:app --reload --app-dir backend
```

Frontend:

```powershell
cd jobpilot\frontend
npm run dev
```

Open `http://localhost:5173`.

## Configuration

Copy `.env.example` to `.env`. Key variables:

- `JOBPILOT_DEMO_MODE=true` enables demo auto-login and mock data. Set to `false` for live mode.
- `DATABASE_URL` defaults to local SQLite.
- `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` enable live AI.
- `OPENAI_API_KEY`, `OPENAI_MODEL` enable the alternate provider.
- `JOBPILOT_ADMIN_PASSWORD` is required outside demo mode. Leave it blank for local no-login use (auto-provisions a local user).
- `JOBPILOT_SESSION_SECRET` signs the session cookie.
- `JOBPILOT_SCHEDULE_CRON` controls scheduled runs.
- `JOBPILOT_DISABLE_SCHEDULER=true` disables the background scheduler for tests or local debugging.

No secrets are committed. `.env` is gitignored.

## Demo Mode

Demo mode is the default. It seeds 24+ fictional jobs, a sample profile, duplicates, expired listings, suspicious listings, missing fields, and prompt-injection examples. It works without API keys. The UI shows a persistent `DEMO MODE` banner and per-response data-mode labels. Mock listings are never presented as live vacancies.

Run the complete workflow from the Agent Control Center or:

```powershell
py scripts/seed_demo.py
```

## Live Mode

Set `JOBPILOT_DEMO_MODE=false` and provide `OPENROUTER_API_KEY` (and `OPENROUTER_MODEL`) to run against real data. In live mode:

- The Arbeitnow public API is the only enabled source; the mock/demo source is disabled.
- OpenRouter is the live AI provider.
- With `JOBPILOT_ADMIN_PASSWORD` left blank, the app auto-provisions and signs in a local user (`local@jobpilot.local`, display name `Local Candidate`). No login page is shown.
- Existing demo records are preserved. Each job row carries a `data_mode` badge (`demo` or `live`) so retained demo jobs are never mistaken for live vacancies.
- The demo banner is hidden and Job Discovery defaults to the Arbeitnow source.

> **Warning:** Live mode with a blank admin password has no authentication. It is intended for local, single-user use only. Do not expose the app to a public interface without adding real authentication.

## Testing

```powershell
py scripts/run_tests.py
```

The runner executes backend Pytest and frontend Vitest.

## Safety

See `SAFETY.md`. Highlights:

- Backend-enforced emergency stop checked at every workflow node and sensitive action.
- Explicit reset only; no automatic resume.
- Human approval required for external actions.
- Approvals are single-use and bound to content hash.
- Job content is treated as untrusted data.
- No secrets in logs.

## Audit Trail

Every run records agent, action, tool, decision, result, duration, and errors. Export a run trace from the Agent Activity Logs page or `GET /api/agent/runs/{run_id}/trace`.

## Troubleshooting

- If `pip install -r requirements.txt` fails while building `lxml`, use the pinned `lxml==6.0.2` wheel in `requirements.txt`. Delete a partially created `.venv`, recreate it, and install again.
- On Windows, activate the venv with `.\.venv\Scripts\Activate.ps1`. If execution policy blocks it, run `Set-ExecutionPolicy -Scope Process Bypass` in that terminal.
- If port 8000 or 5173 is busy, change the uvicorn port or Vite port and update `VITE_API_URL` / the Vite proxy target.

## Validation

- `py scripts/run_tests.py` passes 20 backend tests and the frontend Vitest suite.
- `py scripts/live_smoke.py` was run successfully against Arbeitnow and discovered 300 listings.
- The full demo workflow was run through the API: 24 mock listings discovered, 23 stored after duplicate removal, 23 matches scored, 3 drafts and approval requests created.
- The emergency stop was activated through the API, a new run was rejected with HTTP 409, and an explicit reset restored the agent.

## Known Limitations

- LinkedIn, Indeed, and Naukri connectors are disabled-by-default safe adapters; no authentication or anti-bot bypass.
- Real external application submission is not automatic. Approval unlocks a manual confirmation flow.
- Arbeitnow live availability depends on network access; fixtures are used for deterministic tests.
- OpenRouter model JSON/tool-call support varies; invalid output falls back safely.
- SQLite is used for the MVP; PostgreSQL is supported through `DATABASE_URL` but not migration-managed yet.

## License

MIT. See `LICENSE`.