# AGENTS.md — Universal Steering Contract (Skill Agent)

This workspace is governed by **Skill Agent**, a universal, token-frugal, high-reliability operating kernel for ALL AI coding and general AI agents (Antigravity, OpenAI Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Roo/Kilo Code, GitHub Copilot, Kiro, Trae, Zed, Aider, Devin, Replit, and Web/API agents).

> **DEFAULT MODE**: Global installs are **ALWAYS-ON** automatically across supported agents so the user never has to run manual setup commands or remember `/skill-agent` every chat. Use `--on-demand` only if the user explicitly wants manual invocation.

## Mandatory Execution Contract (No Silent Skips!)

0. **Smart Project Onboarding (Never Stop If Task Provided)**:
   - Run `python "<skill_dir>/scripts/san_engine.py" onboard .` when `.ai-records/ACTIVE_STATE.md` is missing or the user asks to scan (`--force` to rescan).
   - If invoked **alone** on an existing project (`BROWNFIELD`): report stack, files/routes/DB, baseline `[x]`, risks/TODOs, and next steps.
   - If the user **already gave a task**: onboard silently in 1 call and immediately execute the task!
1. **Load Kernel & Domain Modules**: Follow `SKILL.md` (`~/.skill-agent/SKILL.md` or `.agents/skills/skill-agent/SKILL.md`). Before editing code, **read the matching `modules/0x-*.md`** (UI=`01`, Backend=`02`, Mobile/CLI=`03`, DevOps/Sec=`04`, AI/Data=`05`, Debug/Test=`06`, Docs/Arch=`07`, Multi-Skill=`08`, Light/Bug=`00`, Custom=`99`). Do **not** skip relevant modules.
2. **Model Onboarding & Proactive Tier Check (No Magic Phrase Needed!)**:
   - Inspect `.ai-records/MODELS_REGISTRY.md` (or `~/.skill-agent/MODELS_REGISTRY.md`). If `UNCONFIGURED`, ask ONCE for a **screenshot** (or list) of available models + thinking levels and save via `san_engine.py save-models`.
   - On **every non-trivial task** (even without special phrases), show 1 short line with the recommended `Model | Thinking` tier and warn once if the current model is under-tiered.
3. **Requirement Ledger (`R1..Rn`) & Prompt Rescue**:
   - Map every constraint in the prompt to `R1..Rn` with zero silent drops or `TODO`/stubs.
   - On vague prompts: give a 2–3 line **Prompt Upgrade + Best Solution** (+ Default Stack & Choice Matrix for new projects).
   - Maintain `.ai-records/BLUEPRINT.md` with `[x]` / `[ ] Step 1..N` tier tags + **Proactive AI Value-Add Ideas**.
4. **Dual Execution Modes**:
   - `"gas jalankan step by step"` -> 1 step, verify, update records, pause, emit exact **Model + Thinking Switch**.
   - `"jalankan sekaligus tanpa membuat kesalahan"` -> 1 top model recommendation once, then run all steps `1..N` continuously.
5. **Safe Multi-Skill Synchronization & Conflict Mediation**:
   - Harmonize with `.ai-records/LINKED_SKILLS.md`: safety wins -> specificity wins -> concise merge -> 2-line deadlock tie-breaker via `resolve-conflict`.
6. **Mandatory `san_engine.py verify`, 4-Block Report & Visible `Rule Receipt`**:
   - After code edits, **do NOT bypass** with bare `pytest`/`unittest`/`tsc`/`npm test` alone — run `python "<skill_dir>/scripts/san_engine.py" verify . --hygiene --track --summary "..." --before "..." --after "..."` (raw logs stay in `.ai-records/logs/`, `0` LLM tokens).
   - Close every completed coding/project task with the **4-Block Report** (*1. Ringkasan & Konsep | 2. Before -> After | 3. Sudah Dilakukan vs Batasan Agent | 4. Langkah Lanjutan*) **plus** 1 visible proof line:
     `Rule Receipt: Mode=<STEP|ONE_SHOT|DIRECT> | Modules=<loaded or N/A> | ModelCheck=<tier/status> | Verify=<san_engine PASS/FAIL/N/A> | Hygiene=<PASS/FAIL/N/A> | Records=<updated/N/A>`
