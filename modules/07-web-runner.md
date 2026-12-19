# Module 07: Local Server & Browser Verification

Verify web apps with real builds and live rendering checks before reporting completion, then clean up background servers.

## 1. Build Gate First

1. Run Tier 0 static checks via `python .agents/skills/skill-agent/scripts/verify.py . --tier 0`.
2. Run Tier 2 production build via `python .agents/skills/skill-agent/scripts/verify.py . --tier 2` when applicable to catch bundling, CSS, SSR, or import errors.

## 2. Isolated Background Server & Live Inspection

1. Start dev/preview server in the background on a free port (`4173` / `5173` / `8080`) with a `15s` startup timeout (`server_boot_timeout_sec`).
   - Node projects: use detected package manager (`pnpm`/`bun`/`yarn`/`npm`) with `CI=true` in env.
   - Static HTML/CSS/JS: `python -m http.server <port>`.
2. **If `HAS_BROWSER=true`** (browser tool or Playwright/DevTools MCP):
   - Open the local URL and verify **zero** uncaught JS errors, **zero** hydration warnings, and **zero** 404 assets.
   - Inspect **Desktop (`1440x900`)** and **Mobile (`375x812`)**:
     - Verify `document.documentElement.scrollWidth <= window.innerWidth` (zero mobile horizontal overflow).
     - Verify visual hierarchy, contrast, clipped/overlapping elements, and compliance with `modules/05-web-ui.md`.
   - Trigger primary interactive controls (nav, tabs, forms, dialogs) to confirm real state changes.
3. **If `HAS_SHELL=true` and `HAS_BROWSER=false`**:
   - Fetch rendered HTML with HTTP status check (confirm HTTP 200 and zero error overlays/tracebacks), run installed headless UI tests (`playwright`/`vitest`), and check server stderr.
4. **If `HAS_SHELL=false`**:
   - Audit responsive layout and DOM states manually and output 1 exact local preview command.

## 3. Process & Port Cleanup

- Always terminate the temporary server process tree after verification (`cleanup_background_server: true`) unless the user explicitly requested keeping it open.
- Check port/process termination using OS-native commands (`Get-NetTCPConnection` / `Stop-Process` on Windows; `lsof` / `kill` on POSIX).
