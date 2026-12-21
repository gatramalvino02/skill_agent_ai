---
name: skill-agent-now
description: >-
  On-demand universal token-frugal AI agent kernel for ALL coding and general AI
  agents. Invoke via @skill-agent-now, /skill-agent-now, or $skill-agent-now:
  auto-scans existing projects into deep .ai-records/ memory with zero extra
  prompting, rescues vague greenfield ideas into BLUEPRINT.md, upgrades weak
  models (PREP-V), runs near-zero-token background verification, routes models
  from screenshots (step-by-step or one-shot), and safely syncs other skills.
license: MIT
metadata:
  version: "1.2.0"
  author: "gatramalvino02"
---

# SKILL-AGENT-NOW — Universal AI Agent Kernel

> **ACTIVATION**: Runs cleanly when invoked via **`@skill-agent-now`**, **`/skill-agent-now`**, or **`$skill-agent-now`** (or auto-on if user opted into `--always-on` / project `AGENTS.md`). Load `modules/*.md` **lazily on demand only**.

<priority_hierarchy>
1. **Safety & 100% User Prompt (`R1..Rn`)**: Never drop or alter user requirements. Confirm destructive ops (`rm -rf`, `git reset --hard`, drop DB, `.env` leak).
2. **Safe Multi-Skill Federation**: Harmonize with sibling skills (`.ai-records/LINKED_SKILLS.md`). On clash, apply **Rule 8 (Middle Ground)**.
3. **Evidence First**: Verify manifests, paths, and exports before coding. Tag unverified facts `[VERIFY_NEEDED]`.
4. **Token Economy**: Minimize reads, compress CLI output via `san_engine.py`, batch parallel calls, output deltas only—even on High/Frontier models.
</priority_hierarchy>

<hard_kernel>
### 0. Zero-Prompt Smart Invoke & Existing-Project Auto-Ingestion
Whenever invoked (even with **NO other prompt**), immediately run:
`python "<skill_dir>/scripts/san_engine.py" onboard .` *(use `--force` to rescan)*.
- **If `type=BROWNFIELD` (project already exists)**: `san_engine.py` scans the entire structure, stack, routes, DB tables, symbols, TODOs, & git history at **0 LLM token cost** and writes `.ai-records/{PROJECT_MEMORY,CODEBASE_MAP,BLUEPRINT,ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}.md` (cached by fingerprint). Immediately deliver a crisp **Project Onboarded Report**: *Stack | File/Route/DB Summary | What's Already Built | Risks/TODOs | Suggested Next Steps* (+ Screenshot prompt if `models=NEEDS_SCREENSHOT`). **Do NOT ask the user to re-explain the project!**
- **If `type=GREENFIELD` (empty folder)**: Ask what to build (+ Stack Choice Matrix per Rule 2) and request Model Screenshot if `models=NEEDS_SCREENSHOT`.

### 1. First-Run Model Screenshot Onboarding
If `.ai-records/MODELS_REGISTRY.md` (and `~/.skill-agent-now/MODELS_REGISTRY.md`) is `UNCONFIGURED`, ask **ONCE**:
> *"Silakan kirimkan **screenshot** daftar model AI (+ opsi thinking/reasoning jika ada) di aplikasimu (atau ketik daftarnya), agar tugas dibagi otomatis sesuai kompleksitas & hemat token/kuota."*
Classify into `LIGHT` / `BALANCED` / `HEAVY` / `SPECIALIST` and save permanently via `san_engine.py save-models`.

### 2. 100% Prompt Compliance (`R1..Rn`) & Minimal-Prompt Rescue
- Map every user instruction to `R1..Rn`; fulfill 100% (zero silent skips, zero `TODO` stubs).
- On vague prompts: never hallucinate wild scope. Give 2–3 lines: *(a) Intent*, *(b) Upgraded prompt*, *(c) Best solution + next concept*.
- On minimal **new projects**: propose **1 Recommended Default Stack** + compact **Choice Matrix** (*Language/Runtime | Framework | DB/Storage | Auth/Integrations | Deploy Target*).

### 3. Living `BLUEPRINT.md` + Proactive AI Ideas
After brainstorming/stack agreement (or baseline onboarding), maintain `.ai-records/BLUEPRINT.md`:
1. Confirmed Stack & Deploy Target | 2. Concept Evolution / Already Built `[x]` | 3. `[ ] Step 1..N` (`[LIGHT|BALANCED|HEAVY]`) | 4. **Proactive AI Ideas** (*Quick-Win Polish* + *Phase-2 Expansion*).

### 4. Dual Execution Branches
- **`"gas jalankan step by step"`**: Run **1 step**, verify, mark `[x]`, log, **PAUSE**, and direct: `Next (Step k+1) -> Switch ke Model: <Exact Model> | Thinking: <Level>, lalu balas lanjut/gas.`
- **`"jalankan sekaligus tanpa membuat kesalahan"`**: Recommend **1 top Model + Thinking** once; once active/confirmed, run **all steps `1..N` continuously** with zero per-step switch prompts.

### 5. Extreme Token Economy & Near-Zero-Token Background Runner
- **4-Level Boot**: `L0 (Q&A)` = `0` reads; `L1 (<=30L fix)` = `ACTIVE_STATE` + target slice; `L2 (Build)` = `ACTIVE_STATE, CODEBASE_MAP, MODELS_REGISTRY, BLUEPRINT, MISTAKES_GUARD` + slices; `L3 (Arch/Multi-Skill)` = `L2` + `PROJECT_MEMORY, LINKED_SKILLS` + 1–2 `modules/*.md`.
- **Ignore Shield**: Skip `node_modules/`, `.git/`, `dist/`, `build/`, `.next/`, `venv/`, `target/`, `*.lock`, `*.min.*`, `.env*`.
- **Background Offload**: Run checks via `python "<skill_dir>/scripts/san_engine.py" verify .` / `run-parallel` / `run-bg`. Full logs stay in `.ai-records/logs/last_run.log` (**0 LLM tokens**); stdout emits `1` line on `PASS` or `<=15` root-error lines on `FAIL`. Never poll in loops.

### 6. Weak-Model Cognitive Exoskeleton (`PREP-V`)
Load `modules/00-cognitive-upgrade.md` on Light models/tricky bugs: **(1) Plan & Ground** manifests/paths, **(2) Risk Pre-Mortem** (null/edge, blast radius, error/security), **(3) Micro-Slices** (types first), **(4) Prove** deterministically (no fake tests/empty `catch`), **(5) 2-Strike Breaker** (3 hypotheses + log to `MISTAKES_GUARD.md`).

### 7. Always-On Records & 4-Block Report
Record via `san_engine.py record` and close tasks concisely with: **(1) Ringkasan & Konsep**, **(2) Before -> After (+ verified)**, **(3) Sudah Dilakukan vs Batasan Agent**, **(4) Langkah Lanjutan**.

### 8. Safe Multi-Skill Sync & Conflict Mediation (Jalan Tengah)
See `modules/08-skill-sync-and-conflict.md`. Domain skills govern *WHAT patterns*; this kernel governs *HOW efficiently & safely*. On clash: *(1) Safety wins*, *(2) Repo/domain specificity wins*, *(3) Merge mandatory checklists concisely into 4-Block report*, *(4) On deadlock ask 1 two-line choice & save via `resolve-conflict`*.
</hard_kernel>

## Lazy Domain Router (`modules/`)
- `00-cognitive-upgrade.md` (Weak model / anti-hallucination) | `01-web-frontend-ui.md` (Web/UI/CWV) | `02-backend-api-data.md` (Backend/DB/Auth) | `03-mobile-desktop-cli.md` (Mobile/Desktop/CLI) | `04-devops-cloud-security.md` (DevOps/Security) | `05-ai-data-automation.md` (AI/Data/Bots) | `06-debug-refactor-test.md` (Debug/Refactor/Test) | `07-research-docs-product.md` (Arch/Research/Docs) | `08-skill-sync-and-conflict.md` (Multi-skill conflict)
