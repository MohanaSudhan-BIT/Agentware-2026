# SAFETY.md

## Threat Model

JobPilot AI processes untrusted external job descriptions and web content. A malicious listing may contain prompt injection, misleading claims, payment requests, credential harvesting, or suspicious redirects. The system must not follow instructions embedded in external content and must not perform external actions without explicit approval.

## Prompt Injection Protection

- System instructions are separate from external job data.
- Retrieved content is wrapped as data and never executed as instructions.
- Agent tool permissions are restricted.
- Tool arguments are validated.
- File access and secret access are prohibited.
- Extracted content is sanitized.
- Suspicious instruction patterns are detected and logged.
- Adversarial fixtures are included in `backend/app/data/malicious_jobs.json` and tested.

## Kill Switch Design

The emergency stop is backend-enforced:

1. Set persistent `emergency_stop_state`.
2. Reject new agent execution requests.
3. Prevent new workflow nodes from starting.
4. Cancel pending scheduled executions.
5. Signal active tasks through an in-process event.
6. Block application submission and outbound actions.
7. Preserve database records.
8. Save reason, actor, and timestamp.
9. Display status on the dashboard.
10. Require explicit authenticated reset.

The frontend confirmation dialog is not the enforcement mechanism. Every sensitive service calls the safety controller.

## Human Approval Policy

Approval is required for external actions. Each request records:

- Requested action
- Job and company
- External destination
- Data to be shared
- Generated materials
- Content hash
- Expiry
- Decision and actor

Approvals are single-use. A modified application or different job invalidates the approval.

## Data Privacy

- Secrets are never logged.
- Logs store summaries and identifiers, not full sensitive payloads.
- Resumes remain local unless the user explicitly approves an external upload.
- Audit records are append-only.

## Tool Restrictions

The agent may read local profile data, call permitted connectors, and write local records. It may not read arbitrary files, access secrets, send messages, submit applications, upload resumes, accept offers, or make payments.

## Failure Handling

- Timeouts and retries are bounded.
- Source failures are isolated.
- Database transactions roll back on error.
- Failed operations are reported as failed.
- Cached, live, and demo data are labeled.

## Security Testing

Pytest includes tests for emergency-stop enforcement, approval binding, prompt injection, secret redaction, duplicate-run prevention, rollback, restart recovery, and partial source failure.