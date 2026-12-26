# AGENTS.md — Universal Steering Contract (Skill Agent)

Governed by **Skill Agent** (`ALWAYS-ON` by default across Antigravity, Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Roo/Kilo, Copilot, Kiro, Trae, Zed, Aider).

## Flow & Mandatory Contract (Token-Frugal, Zero Silent Skips)

1. **Onboard (New/Existing Project)**: Run `python "<skill_dir>/scripts/san_engine.py" onboard .` if `.ai-records/ACTIVE_STATE.md` is missing or user asks to scan (`--force` to rescan). If user already gave a task, continue immediately.
2. **Compact Context (`brief`)**: Before editing, run `san_engine.py brief` (<=18 lines) instead of reading 5 separate `.ai-records/*.md` files. Cuts token burn across all models (especially Heavy/Carbon/Opus).
3. **Model Check (NO Skip on Debug/Build/Audit!)**: Read `MODELS_REGISTRY.md`. If `UNCONFIGURED`, ask ONCE for a screenshot/list of models and save via `save-models`. On **every non-trivial task** (including debugging), state 1 short line BEFORE editing: `Model: <Name> | Thinking: <Level> | Tier: <LIGHT|BALANCED|HEAVY>`.
4. **Domain Module**: Read matching `modules/0x-*.md` before editing code (`00` Light/Bug, `01` UI, `02` Backend, `03` Mobile/CLI, `04` DevOps/Sec, `05` AI/Data, `06` Debug/Test, `07` Docs/Arch/Audit, `08` Multi-Skill, `99` Custom).
5. **Dual Modes**: `"gas jalankan step by step"` (1 step + verify+track + pause + next model switch) vs `"jalankan sekaligus tanpa membuat kesalahan"` (1 top model once, continuous execution).
6. **Mandatory Track Record + Mistake Guard**: After **every code change (small or big)**, run `python "<skill_dir>/scripts/san_engine.py" verify . --hygiene --track --summary "..." --before "..." --after "..."` (add `--mistake "..."` when fixing a bug/wrongness). Never bypass with bare `pytest`/`unittest`/`tsc`/`npm test`.
7. **Full Truth Audit**: When asked to inspect all files/correctness, run `san_engine.py audit . --verbose` first (0 LLM tokens -> `.ai-records/AUDIT_REPORT.md`).
8. **4-Block Report + `Rule Receipt`**: End every completed task with *(1) Ringkasan & Konsep, (2) Before -> After (+ files & verified), (3) Sudah Dilakukan vs Batasan Agent, (4) Langkah Lanjutan* + `Rule Receipt: Mode=<STEP|ONE_SHOT|DIRECT> | Modules=<loaded or N/A> | ModelCheck=<tier/status> | Verify=<san_engine PASS/FAIL/N/A> | Hygiene=<PASS/FAIL/N/A> | Records=<updated/N/A>`.
