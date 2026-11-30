# Blank Page Fix (Vite base + proxy)

## Root Cause

`jobpilot/frontend/vite.config.ts` is now:

```ts
export default defineConfig({ plugins: [react()], base: '/Agentware-2026/' })
```

- `base: '/Agentware-2026/'` serves the app at `http://localhost:5173/Agentware-2026/`; opening the root `/` yields a blank page.
- The previous `server` block (port 5173 + `/api` and `/ws` proxy to `127.0.0.1:8000`) was removed, so API/WebSocket calls have no proxy in dev.

## Decisions

- Keep `/Agentware-2026/` only for production builds (GitHub Pages); use `/` in dev.
- Restore the dev server proxy for `/api` and `/ws`.
- No other files change.

## Tasks

1. Edit `jobpilot/frontend/vite.config.ts` to a mode-aware config:
   ```ts
   import { defineConfig } from 'vite'
   import react from '@vitejs/plugin-react'

   export default defineConfig(({ mode }) => ({
     plugins: [react()],
     base: mode === 'production' ? '/Agentware-2026/' : '/',
     server: {
       port: 5173,
       proxy: {
         '/api': 'http://127.0.0.1:8000',
         '/ws': { target: 'ws://127.0.0.1:8000', ws: true },
       },
     },
   }))
   ```
2. Restart Vite (config changes require a restart): stop `npm run dev`, then from `jobpilot/frontend` run `npm run dev`.
3. Open `http://localhost:5173/` (root).
4. Ensure the backend is running from `jobpilot/` on `:8000`.

## Risks

- If `5173` is occupied, Vite picks `5174`; use the URL it prints.
- A stale `node_modules/.vite` cache from the old path can cause module errors; delete `jobpilot/frontend/node_modules/.vite` and restart if the page is still blank.
- `dist/` was built with the subpath base; only relevant for static hosting, not dev.

## Validation

1. `http://localhost:5173/` renders the JobPilot shell (not blank).
2. Top bar shows **Live** (WebSocket proxied).
3. Job Discovery loads jobs (API proxied).
4. `npm run build` still succeeds; production `base` remains `/Agentware-2026/`.

## Out of Scope

- GitHub Pages deployment workflow.
- Backend changes.