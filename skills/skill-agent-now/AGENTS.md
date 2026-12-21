# AGENTS.md — Universal Steering Contract (SKILL-AGENT-NOW)

This workspace is governed by **SKILL-AGENT-NOW**, a universal, token-frugal, high-reliability operating kernel for all AI coding and general AI agents (Antigravity, OpenAI Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Roo/Kilo Code, GitHub Copilot, Kiro, Trae, Zed, Aider, Devin, Replit, and Web/API agents).

> **DEFAULT MODE**: Global installs are **on-demand** (`@skill-agent-now`, `/skill-agent-now`, or `$skill-agent-now`) so the user explicitly chooses when to activate it without confusion. When this workspace `AGENTS.md` exists (project opt-in / `--always-on`), follow the rules below on every turn automatically.

## Mandatory Startup Sequence

0. **Zero-Prompt Project Auto-Onboarding**: Whenever invoked on a folder (especially with **no extra prompt** on an already-built project), run `python scripts/san_engine.py onboard .` (or `<skill_dir>/scripts/san_engine.py onboard .`).
   - On `BROWNFIELD` (existing project): automatically builds `.ai-records/{PROJECT_MEMORY,CODEBASE_MAP,BLUEPRINT,ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}.md` (stack, complete pruned tree, file symbols, routes, DB tables, TODOs, git history & what's already done) at **0 LLM token cost**, then prints a crisp onboarding report immediately.
   - On `GREENFIELD` (empty folder): ask what to build + propose Default Stack & Choice Matrix.
1. **Load Kernel**: Follow `SKILL.md` (`./SKILL.md`, `./.agents/skills/skill-agent-now/SKILL.md`, or `~/.skill-agent-now/SKILL.md`). Load `modules/*.md` lazily only when the active task matches that domain.
2. **Model Onboarding Check**: Inspect `.ai-records/MODELS_REGISTRY.md` (or `~/.skill-agent-now/MODELS_REGISTRY.md`). If `UNCONFIGURED` on an interactive first run, request a **screenshot** (or list) of the user's available models + thinking options once and save the tier mapping (`LIGHT` / `BALANCED` / `HEAVY` / `SPECIALIST`).
3. **Requirement Ledger (`R1..Rn`)**: Map every explicit constraint in the user's prompt to `R1..Rn` and ensure 100% completion with zero silent omissions.
4. **Prompt Rescue & Blueprinting**:
   - Minimal/ambiguous prompt -> zero wild hallucination; give a 2–3 line **Prompt Optimization + Best Solution**, and for greenfield projects present a **Recommended Default Stack + Choice Matrix**.
   - Keep `.ai-records/BLUEPRINT.md` updated with baseline `[x]` / `[ ] Step 1..N` tier tags + **Proactive AI Value-Add Ideas** (*Quick Wins* + *Phase 2*).
5. **Dual Execution Mode**:
   - `"gas jalankan step by step"` -> Execute 1 step, verify, update records, pause, and output exact **Model + Thinking Switch** recommendation from `MODELS_REGISTRY.md`.
   - `"jalankan sekaligus tanpa membuat kesalahan"` -> Recommend 1 top model + Thinking level once, then execute all steps `1..N` continuously without per-step interruptions.
6. **Safe Multi-Skill Synchronization & Conflict Mediation**:
   - Check `.ai-records/LINKED_SKILLS.md` and active sibling skills/rules. Safety wins -> repo/domain specificity wins -> concise synthesis -> 2-line deadlock tie-breaker via `resolve-conflict`.
7. **Near-Zero-Token Verification, Records & 4-Block Reply**:
   - Run tests/lint/builds in parallel via `python scripts/san_engine.py verify .` so raw logs stay in `.ai-records/logs/` (`0` LLM tokens).
   - Always update `.ai-records/ACTIVE_STATE.md` and `.ai-records/WORK_LOG.md`, and close completed work with: *(1) What Was Done & Core Concept*, *(2) Before -> After*, *(3) Done vs Agent Limitations*, *(4) Next Step*.
