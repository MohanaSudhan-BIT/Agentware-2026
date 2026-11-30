# Architecture

## System Diagram

```mermaid
flowchart LR
  UI[React + Vite Dashboard] -->|REST + WebSocket| API[FastAPI]
  API --> AUTH[Single-user session auth]
  API --> SVC[Application services]
  SVC --> DB[(SQLite via SQLAlchemy)]
  SVC --> SAFE[Safety controller]
  SVC --> WF[LangGraph workflow]
  WF --> RA[Resume Analyzer]
  WF --> JD[Job Discovery]
  WF --> EX[Job Extractor]
  WF --> DD[Duplicate Detector]
  WF --> JM[Matching Agent]
  WF --> QR[Quality and Risk Agent]
  WF --> RC[Resume Customizer]
  WF --> CL[Cover Letter Agent]
  WF --> AM[Application Manager]
  WF --> RP[Reporting Agent]
  JD --> SRC[Source connectors]
  SRC --> MOCK[Mock demo source]
  SRC --> AN[Arbeitnow public API]
  SRC --> DIS[Disabled safe adapters]
  WF --> LLM[OpenRouter / OpenAI / Demo engine]
  API --> WS[WebSocket live feed]
  SAFE --> SCH[APScheduler]
```

## Data Flow

1. Resume upload extracts text and builds a candidate profile.
2. Preferences define roles, locations, salary, keywords, threshold, and schedule.
3. Discovery queries enabled connectors independently.
4. Extraction normalizes listings and computes fingerprints.
5. Duplicate detection merges identical URLs, fingerprints, and near-duplicates.
6. Matching computes weighted scores with evidence.
7. Risk analysis flags suspicious or incomplete listings.
8. Suitable jobs are saved and top matches receive drafts.
9. Approval requests are created and bound to content hashes.
10. The candidate approves or rejects.
11. Approved applications can be manually confirmed as submitted.
12. Reports and append-only audit logs are generated.

## Agent Workflow

`load_profile -> load_preferences -> check_sources -> discover_jobs -> extract_jobs -> validate_jobs -> detect_duplicates -> analyze_jobs -> score_matches -> check_quality -> save_opportunities -> prepare_drafts -> request_approval -> update_tracker -> generate_report -> save_audit`

## Reliability

- Single APScheduler job ID plus DB run lock prevents overlap.
- Source and job failures are isolated.
- Bounded retries and timeouts.
- LangGraph state checkpoints are stored in `agent_checkpoints`.
- Restart marks stale runs and clears the lock without deleting audit history.
- Idempotent job fingerprints and approval content hashes.

## Security

- Session cookie authentication.
- Backend safety controller checked at every node and sensitive action.
- Approval queue bound to job, application, content hash, destination, and expiry.
- External job text is treated as untrusted data.
- No secrets in logs.
- Disabled connectors do not bypass authentication or anti-bot controls.

## Data Stores

SQLite file at `data/jobpilot.db` by default. `DATABASE_URL` can point to PostgreSQL. Services use SQLAlchemy models and avoid SQLite-specific SQL.