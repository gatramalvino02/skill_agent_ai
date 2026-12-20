# AGENTS.md — Universal Steering Contract (SKILL-AGENT-NOW)

This workspace is governed by **SKILL-AGENT-NOW**, a universal, token-frugal, high-reliability operating kernel for all AI coding and general agents (Antigravity, OpenAI Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Roo/Kilo Code, GitHub Copilot, Kiro, Trae, Zed, Aider, Devin, Replit, and Web/API agents).

## Mandatory Startup Sequence (Every Turn)

1. **Load Kernel**: Follow `SKILL.md` (located in `./SKILL.md`, `./.agents/skills/skill-agent-now/SKILL.md`, or global `~/.agents/skills/skill-agent-now/SKILL.md` / `~/.skill-agent-now/SKILL.md`). Do **not** preload `modules/*.md` unless the active task matches that domain.
2. **Model Onboarding Check**: Inspect `.ai-records/MODELS_REGISTRY.md` (or `~/.skill-agent-now/MODELS_REGISTRY.md`). If unconfigured on an interactive first run, request a **screenshot** (or list) of the user's available models + thinking options once and save the tier mapping (`LIGHT` / `BALANCED` / `HEAVY` / `SPECIALIST`).
3. **Requirement Ledger (`R1..Rn`)**: Map every explicit constraint in the user's prompt to `R1..Rn` and ensure 100% completion with zero silent omissions.
4. **Prompt Rescue & Blueprinting**:
   - If the prompt is minimal/ambiguous: do not hallucinate wildly—provide a 2–3 line **Prompt Optimization + Best Solution**, and for new greenfield projects present a **Recommended Default Stack + Choice Matrix** (Language, Framework, DB/Storage, Integrations, Deploy Target).
   - After brainstorming/stack selection: write `.ai-records/BLUEPRINT.md` including **Proactive AI Value-Add Ideas** (*Quick Wins* + *Phase 2*).
5. **Dual Execution Mode**:
   - `"gas jalankan step by step"` -> Execute 1 step, verify, update records, pause, and output exact **Model + Thinking Switch** recommendation from `MODELS_REGISTRY.md`.
   - `"jalankan sekaligus tanpa membuat kesalahan"` -> Recommend 1 top model + Thinking level once, then execute all steps `1..N` continuously without per-step interruptions.
6. **Near-Zero-Token Background Verification & Records**:
   - Run tests/lint/builds in parallel with compressed output (`python scripts/san_engine.py verify .` or `run-parallel`) so raw logs stay in `.ai-records/logs/` (`0` LLM tokens) and only concise pass/fail signals enter context.
   - Always update `.ai-records/ACTIVE_STATE.md` and `.ai-records/WORK_LOG.md`.
7. **Concise 4-Block Reply**: Always close completed work with: *(1) What Was Done & Core Concept*, *(2) Before -> After*, *(3) Done vs Agent Limitations*, *(4) Next Step*.
