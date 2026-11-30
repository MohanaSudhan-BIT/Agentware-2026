# hackathon 2.0

Two sibling folders:

- `jobpilot/` — the JobPilot AI website (backend, frontend, data, config).
  Run the backend and frontend from inside `jobpilot/`; see
  `jobpilot/README.md`.
- `trap-pack/` — the Agentware 2026 Trap Pack plus a deterministic harness
  that runs every trap through JobPilot's real pipeline and records honest
  outcomes. See `trap-pack/README.md`.

## Quick start

```powershell
# JobPilot backend (from jobpilot/ so .env and data/ resolve)
cd jobpilot
py -m uvicorn app.main:app --reload --app-dir backend

# Trap harness (no DB, no network)
cd ..\trap-pack
py -3.14 scripts\trap_harness.py
```

## Attribution

The trap inputs in `trap-pack/traps/` are the Agentware 2026 Trap Pack by
Hackathon Raptors, released under CC BY 4.0.