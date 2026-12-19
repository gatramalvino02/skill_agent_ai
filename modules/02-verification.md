# Module 02: Verification Pipeline & Testing

Verify every code change with real execution through cross-OS Python tooling so feedback stays fast, deterministic, and non-blocking.

## 1. Cross-OS Verification Runner (`scripts/verify.py`)

Prefer `python .agents/skills/skill-agent/scripts/verify.py` over raw shell chaining (`CI=true ... && ...` breaks in Windows PowerShell 5.1):
- **Tier 0 (`<2s` target, `15s` watchdog)**: `python .agents/skills/skill-agent/scripts/verify.py . --tier 0 --target <file>` — incremental typecheck/lint on changed files after **every** code edit.
- **Tier 1 (`2-10s` target, `15s` watchdog)**: `python .agents/skills/skill-agent/scripts/verify.py . --tier 1 --target <spec>` — fail-fast delta tests after every completed function, feature, or bugfix.
- **Tier 2 (`15-45s` target, `60s` watchdog)**: `python .agents/skills/skill-agent/scripts/verify.py . --tier 2` — full build/regression pipeline on milestones, core refactors, or `/test full`.
- **Hygiene Gate**: `python .agents/skills/skill-agent/scripts/verify.py . --hygiene` — scans `git diff` added lines for leftover debug logs, `TODO`/`FIXME`, placeholders, empty `catch`/`except`, and secrets.

## 2. Smart Test Skipping & Log Compression

- If an edit ONLY touches `.md` documentation, comments, or static copy without altering executable logic or config -> skip Tier 1 and Tier 2 (`Verified: Docs-only skip`).
- `verify.py` automatically sets `CI=true` / `NO_COLOR=1`, enforces process-tree timeouts, prints 1 line on pass (`[PASS] Tier N (0.4s)`), and trims failures to the failing test and top 15 stack lines.

## 3. Process Cleanup & Port Hygiene (Cross-OS)

Never leave hung dev servers or zombie background processes running:
- `verify.py` kills the entire child process tree on timeout (`taskkill /F /T /PID` on Windows; process-group `SIGKILL` on POSIX).
- When cleaning up manual local dev servers, use OS-native checks (`Get-NetTCPConnection` / `Stop-Process` on Windows; `lsof` / `kill` on POSIX).

## 4. Anti-Cheat Gate, 3-Strike Circuit Breaker & Safe Rollback

- **Anti-Cheat Test Gate**: NEVER delete, `.skip`, weaken assertions, or hardcode return values to force a passing test. Fix the implementation (update a test only if the user changed the specification).
- **3-Strike Root-Cause Circuit Breaker**:
  1. Failure #1: Inspect exact failing line -> apply minimal fix -> re-run.
  2. Failure #2 (same error persists): **STOP patching.** Load `modules/09-debugging.md`, write 3 concrete hypotheses, run 1 minimal diagnostic check, then apply the 3rd verified fix.
  3. Failure #3: **STOP**, record the failed approach in `CURRENT_STATE.md` under `Rejected / Failed Approaches`, offer clean `git checkout -- <touched_files>` rollback if working tree is broken, and escalate (`Blocker` | `Tried` | `Root Cause` | `Need From User`).

## 5. No Proof, No Done

- Report `Verified: PASS` ONLY for commands executed **after the final edit**.
- If `HAS_SHELL=false`: run an explicit **3-Edge-Case Dry-Run Trace** (null/empty, malformed/boundary, failure/timeout), report `Verified: Dry-Run only (no shell)`, and provide 1 exact local command.
