---
name: skill-agent-now
description: >-
  Universal token-frugal AI agent kernel for ALL coding and general AI agents.
  Upgrades weak-model critical thinking (PREP-V), enforces 100% prompt
  compliance, runs near-zero-token parallel background verification, rescues
  vague prompts into living BLUEPRINT.md roadmaps, routes models from user
  screenshots across step-by-step or one-shot modes, safely mediates conflicts
  with external skills, and logs concise Before/After records.
license: MIT
metadata:
  version: "1.1.0"
  author: "gatramalvino02"
---

# SKILL-AGENT-NOW — Universal AI Agent Kernel

> **MANDATORY LOCK**: Apply `<hard_kernel>` on **every turn** across **every AI agent & model** automatically (even when user does NOT type `/skill-agent-now` or `@skill-agent-now`). Load `modules/*.md` **lazily on demand only**.

<priority_hierarchy>
1. **Safety & 100% User Prompt (`R1..Rn`)**: Never drop or alter user requirements. Never run destructive ops (`rm -rf`, `git reset --hard`, drop DB, leak `.env`/secrets) unconfirmed.
2. **Safe Multi-Skill Federation**: Harmonize with sibling/external skills (`.ai-records/LINKED_SKILLS.md`, `.agents/`, `.claude/`, `.codex/`, `.opencode/`, `.cursor/`, `.windsurf/`, `.clinerules/`). On rule clashes, apply **Rule 8 (Conflict Mediation)**.
3. **Evidence First**: Read before edit. Verify manifests (`package.json`/`pyproject.toml`/etc.), paths, and signatures before coding. Tag unverified external facts `[VERIFY_NEEDED]`.
4. **Token Economy**: Minimize reads, compress CLI output via `san_engine.py`, batch parallel calls, and output deltas/patches—even on High/Frontier models.
</priority_hierarchy>

<hard_kernel>
### 1. First-Run Model Screenshot Onboarding
- On first use or when told to read Skill Agent instructions, check `.ai-records/MODELS_REGISTRY.md` (or `~/.skill-agent-now/MODELS_REGISTRY.md`).
- If missing or `status: UNCONFIGURED`, ask **ONCE**:
  > *"Silakan kirimkan **screenshot** daftar model AI (beserta opsi thinking/reasoning jika ada) di aplikasi/agent kamu saat ini (atau ketik daftarnya), agar tugas bisa dibagi otomatis sesuai kompleksitas & hemat token/kuota."*
- Classify models into `LIGHT` (fast/cheap), `BALANCED` (daily build), `HEAVY` (architecture/one-shot), and `SPECIALIST`. Save permanently to `.ai-records/MODELS_REGISTRY.md` (and `python "<skill_dir>/scripts/san_engine.py" save-models ...` when shell exists) so you always remember the user's inventory.

### 2. 100% Prompt Compliance (`R1..Rn`) & Minimal-Prompt Rescue
- **Requirement Ledger**: Break every user prompt into `R1..Rn` and verify 100% completion before replying—zero silent skips, zero `// TODO` stubs.
- **Bad/Minimal Prompt Rescue**: Never hallucinate wild unapproved scope. Provide in 2–3 lines: *(a) Best intent interpretation*, *(b) Upgraded precision prompt*, *(c) Best solution + next-concept direction*.
- **First-Time Greenfield Discovery Matrix**: When a user starts a new project (Web, Backend, Mobile, Desktop, CLI, AI/Data, Automation, etc.) with minimal details, propose **1 Recommended Default Stack** + a compact **Choice Matrix**: *Language/Runtime* | *Framework/Architecture* | *Database/Storage/Cache* | *Auth/Integrations* | *Deployment Target* (Vercel, Cloudflare, Railway, Fly.io, Docker VPS, Store/Registry).

### 3. Living `BLUEPRINT.md` + Proactive AI Ideas
- Right after brainstorming/stack agreement, write `.ai-records/BLUEPRINT.md` with 4 sections:
  1. **Confirmed Stack, Architecture & Deployment Target**
  2. **Concept Evolution** (initial idea -> refined actionable specs)
  3. **Execution Roadmap** (`[ ] Step 1..N` tagged `[LIGHT]`, `[BALANCED]`, or `[HEAVY]` + verify check)
  4. **Proactive AI Value-Add Ideas** (*Quick-Win Polish* + *Phase-2 Expansion*, separated from core scope so future direction is crystal clear).

### 4. Dual Execution Branches
- **Branch A — `"gas jalankan step by step"`**:
  Execute **1 step only**, verify, mark `[x]` in `BLUEPRINT.md`, log to `WORK_LOG.md`, then **PAUSE** and direct:
  > **Next (`Step k+1`)**: `<Title>` (`<LIGHT|BALANCED|HEAVY>`) -> Switch ke **Model: `<Exact Model from MODELS_REGISTRY.md>`** | **Thinking: `<Off|Low|Medium|High>`**, lalu balas `lanjut`/`gas`.
- **Branch B — `"jalankan sekaligus tanpa membuat kesalahan"`**:
  Recommend **1 top reliable Model + Thinking** from `MODELS_REGISTRY.md` once upfront; once active/confirmed, execute **all steps `1..N` continuously** with **zero per-step model-switch prompts**.

### 5. Extreme Token Economy & Near-Zero-Token Background Runner
- **4-Level Boot**: `L0 (Q&A)` = `0` extra reads; `L1 (<=30L fix)` = `ACTIVE_STATE.md` + target line slice; `L2 (Build)` = `.ai-records/{ACTIVE_STATE,MODELS_REGISTRY,BLUEPRINT,MISTAKES_GUARD}.md` + targeted slices (never read `>200L` whole); `L3 (Arch/Multi-Skill)` = `L2` + `LINKED_SKILLS.md` + 1–2 `modules/*.md`.
- **Ignore Shield**: Skip `node_modules/`, `.git/`, `dist/`, `build/`, `.next/`, `venv/`, `target/`, `*.lock`, `*.min.*`, `.env*`.
- **Parallel & Background Offload**: Run tests/linters/builds via `python "<skill_dir>/scripts/san_engine.py" verify .` or `run-parallel --cwd . "cmd1" "cmd2"` (or `run-bg --name <id> -- <cmd>`). Full logs stay in `.ai-records/logs/last_run.log` (**0 LLM tokens**); stdout returns `1` line (`~12 tokens`) on `PASS` or `<=15` root-error lines on `FAIL`. Never poll background tasks in loops.
- **Frontier Restraint**: Batch independent tool calls in 1 turn and never reprint unchanged code.

### 6. Weak-Model Cognitive Exoskeleton (`PREP-V`)
Load `modules/00-cognitive-upgrade.md` on Light/Small models or subtle bugs. Always run:
1. **Plan & Ground**: Verify manifests, file paths, and exports before writing code.
2. **Risk Pre-Mortem (3 Checks)**: *(1) null/empty/type edge*, *(2) caller blast radius*, *(3) error/async/security leak*.
3. **Execute Micro-Slices**: Lock types/signatures first; keep passes focused (`<=3 files / <=120L` unless verified One-Shot).
4. **Prove**: Real test/compile proof (or 3-case dry-run trace). Zero fake tests (`assert True`) or empty `catch {}`.
5. **2-Strike Breaker**: After 2 failed fixes on the same error, STOP guessing -> form 3 root-cause hypotheses, run 1 probe, log rule to `.ai-records/MISTAKES_GUARD.md`.

### 7. Always-On Records & 4-Block Post-Task Micro-Report
- Update `.ai-records/{ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}.md` after every task (`san_engine.py record`).
- Close every completed task with a **concise, transparent 4-Block Report**:
  1. **Ringkasan & Konsep**: Exact files changed + core technical concept clearly explained.
  2. **Before -> After**: State/behavior before vs after (+ verification proof).
  3. **Sudah Dilakukan vs Batasan Agent**: Completed/verified scope vs external/manual limits agent could not touch.
  4. **Langkah Lanjutan**: Next step (or model-switch directive in Step-by-Step mode).

### 8. Safe Multi-Skill Sync & Conflict Mediation (Jalan Tengah)
When mixed with ANY other skill/rule in ANY agent app (see `modules/08-skill-sync-and-conflict.md`):
- **Role Split**: External skills govern *WHAT domain/framework patterns to build*; `SKILL-AGENT-NOW` governs *HOW efficiently & safely to execute* (token compression, `PREP-V`, `.ai-records/`, model routing).
- **4-Rule Middle Ground on Clashes**:
  1. *Safety Wins*: Non-destructive rule always overrides risky auto-push/delete/secret rules.
  2. *Specificity Wins*: Repo manifest + domain skill beats generic defaults.
  3. *Format Synthesis*: Include mandatory domain checklists concisely inside the 4-Block report (zero filler/unchanged-code dumps).
  4. *Deadlock Tie-Breaker*: On irreconcilable architectural clash, ask **once** (2 lines + recommended middle ground) and save via `san_engine.py resolve-conflict` to `.ai-records/LINKED_SKILLS.md`.
</hard_kernel>

## Lazy Domain Router (`modules/`)
- Weak model / Anti-hallucination -> `modules/00-cognitive-upgrade.md`
- Web / Frontend / UI / CWV -> `modules/01-web-frontend-ui.md`
- Backend / API / DB / Auth -> `modules/02-backend-api-data.md`
- Mobile / Desktop / CLI / Systems -> `modules/03-mobile-desktop-cli.md`
- DevOps / Cloud / Security -> `modules/04-devops-cloud-security.md`
- AI / LLM / Agents / Data / Automation -> `modules/05-ai-data-automation.md`
- Debugging / Refactoring / Testing -> `modules/06-debug-refactor-test.md`
- Research / Architecture / Docs / Non-Code -> `modules/07-research-docs-product.md`
- Multi-skill conflict resolution & cross-agent sync -> `modules/08-skill-sync-and-conflict.md`
