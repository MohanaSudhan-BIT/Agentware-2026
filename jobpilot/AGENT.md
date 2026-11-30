# AGENT.md

## Agent Roles

1. Resume Analyzer: extracts PDF/DOCX text and builds a structured candidate profile.
2. Job Discovery: queries enabled source connectors and records source metadata.
3. Job Description Extractor: normalizes title, company, location, requirements, salary, and URLs.
4. Duplicate Detector: merges identical URLs, fingerprints, and near-duplicate descriptions.
5. AI Job Matching: computes weighted scores and evidence.
6. Job Quality and Risk: flags suspicious or incomplete listings.
7. Resume Customization: creates job-specific DOCX drafts without fabrication.
8. Cover Letter: generates editable cover letters.
9. Application Management: tracks applications and approval state.
10. Reporting: creates daily metrics and error summaries.

## Workflow Nodes

`load_profile -> load_preferences -> check_sources -> discover_jobs -> extract_jobs -> validate_jobs -> detect_duplicates -> analyze_jobs -> score_matches -> check_quality -> save_opportunities -> prepare_drafts -> request_approval -> update_tracker -> generate_report -> save_audit`

The graph is implemented with LangGraph `StateGraph`. Each node checks the safety controller, records an audit entry, and uses bounded retries.

## Tool Permissions

Allowed:

- Read candidate profile and preferences from the local database.
- Call configured source connectors.
- Fetch public job pages through permitted connectors.
- Write normalized jobs, matches, drafts, approvals, and audit records.
- Generate local DOCX/text artifacts.

Forbidden:

- Reading arbitrary files.
- Reading secrets or environment variables.
- Sending recruiter messages.
- Submitting applications.
- Uploading resumes externally.
- Accepting offers or making payments.
- Bypassing authentication, CAPTCHA, or anti-bot controls.

## Execution Lifecycle

States: `idle`, `running`, `paused`, `stopping`, `emergency_stopped`, `failed`.

- Start creates a run and acquires the DB run lock.
- Pause prevents new nodes from starting.
- Resume requires explicit user action.
- Stop cooperatively cancels pending work.
- Emergency stop sets a persistent DB flag, cancels scheduled jobs, and blocks sensitive actions.
- Reset requires explicit authenticated confirmation.

## State Management

- `agent_state` stores current status and active run.
- `run_lock` prevents overlapping runs.
- `agent_checkpoints` stores serializable graph state.
- `agent_runs` stores run-level history.
- `agent_logs` stores append-only execution details.

## Retry Behavior

- HTTP timeout: 10 seconds by default.
- Retry limit: 3 attempts.
- Exponential backoff: 1s, 2s, 4s.
- Source failures are isolated.
- Job-level failures do not abort the run.
- Database writes use transactions with rollback.

## Human Approval Boundaries

Always require approval:

- Submitting an application.
- Sending recruiter messages.
- Uploading resumes externally.
- Sharing personal information.
- Accepting offers.
- Financial transactions.

Approvals expire after `JOBPILOT_APPROVAL_TTL_HOURS` and are bound to `job_id`, `application_id`, `content_hash`, action, and destination. Reusing an approval for modified content is rejected.