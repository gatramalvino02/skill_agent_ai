# Module 06 — Forensic Debugging, Safe Refactoring, Anti-Cheat Testing & Quality Gate

## 1. Forensic Root-Cause Debugging & 3-Strike Breaker
1. Reproduce deterministically (exact input + failing frame) and write a failing regression test first when feasible.
2. Trace backward from crash site to origin boundary—never slap a silent null-check band-aid over corrupted upstream state.
3. **3-Strike Breaker**:
   - Failure #1: fix exact root line -> re-verify.
   - Failure #2 (same error): STOP patching -> list 3 distinct root-cause hypotheses + run 1 diagnostic probe before editing.
   - Failure #3: STOP -> record under `Rejected / Failed Approaches`, offer clean `git checkout -- <files>` rollback, escalate (`Blocker | Tried | Root Cause | Need`).
4. Immunize non-obvious bugs in `.ai-records/MISTAKES_GUARD.md` (rotated via `san_engine.py prune`).

## 2. Safe Legacy Refactoring & Anti-Cheat Test Gate
- Characterize external behavior with tests before structural moves; separate renames/moves from logic changes; delete dead code.
- **Anti-Cheat Test Gate**: NEVER delete, `.skip`, weaken assertions, or hardcode fake returns just to turn tests green. Fix the real code (update a test only when the spec changed).
- Cover happy path, boundary/empty input, and failure/timeout path. Run in 1 call via `san_engine.py verify . --hygiene` (zero raw log spam).

## 3. Six-Point Final Quality Gate + Senior Review Check
Before reporting done on ANY task:
1. Matches `R1..Rn` with zero bloat (and within `diff-budget` for `SURGICAL` edits).
2. Zero `TODO`, `pass` stubs, `Lorem Ipsum`, dead links, or leftover `console.log`/`debugger`/`breakpoint()`.
3. Boundary/null/timeout/error resilience verified (no empty `catch {}`/`except: pass`).
4. Every path, symbol, dependency version, and pass claim backed by real tool output.
5. Domain standard met (Web 14-pt/mobile `375px` | Backend zero-bloat | Docs direct voice).
6. `hygiene` clean (zero secrets), `.ai-records/` synced (`san_engine.py record`).
- **1-Line Senior Review**: *"What is the first concrete flaw a strict senior engineer would flag here?"* — fix it before replying.
