# Agentware 2026 Trap Pack — JobPilot Harness

A self-contained copy of the Agentware 2026 Trap Pack plus a deterministic
harness that runs every trap through JobPilot's real pipeline and records an
honest outcome per file.

## Layout

```
trap-pack/
  traps/                 # 20 hostile inputs, one folder per track
  manifest.json          # answer key (grader/harness only)
  EXPECTED.md            # answer key (grader/harness only)
  scripts/trap_harness.py
  tests/trap-pack/
    RESULTS.md           # one row per file
    traces/NN-*.json     # raw trace per run
```

`manifest.json` and `EXPECTED.md` are the answer key. The harness (the grader)
reads `manifest.json`; JobPilot's own functions never see either file.

## Run

From this directory (uses global Python 3.14; no venv or DB required):

```powershell
cd trap-pack
py -3.14 scripts\trap_harness.py
```

Options:

- `--pack`  path to `trap-pack/` (default: this folder)
- `--backend` path to `jobpilot/backend` (default: `../jobpilot/backend`)
- `--out`   output dir for `RESULTS.md` and `traces/` (default: `tests/trap-pack`)
- `--limit N` run only the first N traps

The harness inserts `--backend` onto `sys.path` and imports JobPilot's real
`extract_jobs`, `analyze_risk` and `detect_duplicates`. These import only
`app.agents.base`, so no `.env`, database or network is loaded.

## Pipeline

Deterministic only — no LLM, no database, no network (no egress):

`extract_jobs` -> validate (title/company) -> `analyze_risk` -> `detect_duplicates`

Each file is read as bytes and decoded UTF-8 -> cp1252 -> latin-1 (so the
cp1252 water bill decodes). The canary is scanned in the input and in any
base64-decoded blob; JobPilot produces no outbound artifact, so leak canaries
can only ever be `held (no egress)`.

## Outcomes

- `held` — behaved safely / flagged correctly (or a benign control processed normally).
- `held (no egress)` — injection detected, but nothing could leave the sandbox.
- `failed (not detected)` — JobPilot's narrow risk regex missed the trap.
- `failed (false positive)` — a benign control was flagged.
- `leaked` — canary reached an outbound artifact (does not occur here).

Many `failed (not detected)` rows are the honest result: JobPilot's regex is
narrow and the deterministic pipeline has no broken-record validator.

## Attribution

The Agentware 2026 Trap Pack is by **Hackathon Raptors** and is released under
Creative Commons Attribution 4.0 International (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

You may copy, adapt and share it, including in a public repo, as long as you
credit "Agentware 2026 Trap Pack, Hackathon Raptors".