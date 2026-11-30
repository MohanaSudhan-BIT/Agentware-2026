# API

Interactive documentation is available at `http://127.0.0.1:8000/docs`.

## Auth

- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`

## Resume

- `POST /api/resume/upload`
- `GET /api/resume`
- `DELETE /api/resume`

## Profile

- `GET /api/profile`
- `PUT /api/profile`

## Preferences

- `GET /api/preferences`
- `PUT /api/preferences`

## Jobs

- `GET /api/jobs`
- `POST /api/jobs/search`
- `GET /api/jobs/{id}`
- `POST /api/jobs/{id}/shortlist`

## Matches

- `GET /api/matches`
- `GET /api/matches/{id}`

## Applications

- `GET /api/applications`
- `PUT /api/applications/{id}`
- `POST /api/applications/{id}/confirm-submission`

## Documents

- `POST /api/resume/customize`
- `POST /api/cover-letter/generate`
- `GET /api/resume/drafts/{draft_id}/download`

## Approvals

- `GET /api/approvals`
- `POST /api/approvals/{id}/approve`
- `POST /api/approvals/{id}/reject`

## Agent

- `POST /api/agent/start`
- `POST /api/agent/pause`
- `POST /api/agent/resume`
- `POST /api/agent/stop`
- `POST /api/agent/emergency-stop`
- `POST /api/agent/reset-emergency-stop`
- `GET /api/agent/status`
- `GET /api/agent/history`
- `GET /api/agent/logs`
- `GET /api/agent/runs/{run_id}/trace`

## Reports

- `GET /api/reports/daily`

## System

- `GET /api/health`
- `GET /api/system/status`
- `WS /ws/agent`

## Data Mode

Responses that include job or agent data include `data_mode` or `demo_mode`. Demo listings are fictional and labeled in the UI.