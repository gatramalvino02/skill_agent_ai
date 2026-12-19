# Module 18: Final Quality Gate

Run silently before reporting final completion (and explicitly on `/audit`) across code, web UI, copy, and analysis tasks.

## 1. Six-Point Definition of Done

Verify every item silently; patch defects autonomously before replying:

1. [ ] **Intent, Scope & Zero Code Bloat**: Solves the user's exact goal with zero missing pieces, zero unrequested bloat/wrappers/speculative abstractions, and strict adherence to Surgical Diff Budget if `SURGICAL`.
2. [ ] **Zero Placeholders**: Zero `TODO`, `pass`, `// ... rest of code`, `Lorem Ipsum`, dead links, or mocked values where real logic is expected.
3. [ ] **Boundary & Error Resilience**: Null/empty inputs, invalid types, timeouts, and failure states are handled explicitly without swallowed errors.
4. [ ] **Evidence-Backed Accuracy**: Every file path, symbol, dependency version, calculation, and test result is verified from actual tool output.
5. [ ] **Domain Craft Standard**:
   - *Web/UI*: Passes `05-web-ui.md` 14-Point Audit (anti-slop + WCAG 2.2 AA + CWV) and `07-web-runner.md`.
   - *Core Coding*: Passes `06-core-coding.md` (complexity, flat flow, resource cleanup) and `verify.py` checks.
   - *Copy / Docs / Analysis*: Direct human voice, zero clichés, verified numbers, decisive pick.
6. [ ] **Hygiene & Memory Sync**: `verify.py --hygiene` clean, `.ai-memory/` updated (`init_memory.py --from-git`, `CURRENT_STATE.md <=30` lines, `BLUEPRINT.md` checked off).

## 2. One-Line Senior Review Check

Ask silently once: *"What is the first concrete flaw a strict senior engineer or skeptical user would call out here?"* If a real flaw exists, fix it before replying.
