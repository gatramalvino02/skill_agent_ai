# SKILL-AGENT-NOW

> **Universal, Token-Frugal, High-Reliability Operating Kernel for Every AI Agent in the World.**
> Works across **Antigravity, OpenAI Codex, OpenCode, Claude Code, Cursor, Windsurf, Cline, Roo Code, Kilo Code, GitHub Copilot, Kiro, Trae, Zed, Aider, Devin, Replit**, and **Web/Chat AI Agents** (ChatGPT, Claude Web, Gemini Web, DeepSeek, Grok, Bolt, Lovable, v0, OpenWebUI).

- **Panduan Pemakaian Lengkap (Bahasa Indonesia)**: [**`PANDUAN_PENGGUNAAN.md`**](./PANDUAN_PENGGUNAAN.md) *(Cukup Sekali Install Global vs Per-Project, Cara Pakai Step-by-Step & Sekaligus)*
- **Global Open-Source Benchmark Synthesis**: [**`docs/GLOBAL_BENCHMARK_MATRIX.md`**](./docs/GLOBAL_BENCHMARK_MATRIX.md)
- **Web / Chat Copy-Paste Capsule**: [**`PORTABLE_CAPSULE.md`**](./PORTABLE_CAPSULE.md)
- **Old vs New Audit (`skill_agent_ai` -> `v2.0`)**: [**`docs/OLD_VS_NEW_COMPARISON.md`**](./docs/OLD_VS_NEW_COMPARISON.md)

---

## Architecture Overview

```mermaid
flowchart TD
    U["Invoke @skill-agent-now / /skill-agent-now / $skill-agent-now"] --> O["san_engine.py onboard . (0 LLM Token Scan)"]
    O --> T{"Empty Folder or Existing Project?"}
    T -- "Existing (BROWNFIELD)" --> PM["Auto-Build PROJECT_MEMORY, CODEBASE_MAP, BLUEPRINT [x], WORK_LOG & HANDOFF_CAPSULE"]
    T -- "Empty (GREENFIELD)" --> B["Prompt Rescue + Stack Matrix -> Living BLUEPRINT.md + Proactive AI Ideas"]
    PM --> M{"MODELS_REGISTRY Configured?"}
    B --> M
    M -- "No (First Run)" --> S["Ask Once for Model Screenshot -> LIGHT / BALANCED / HEAVY"]
    S --> E{"Execution Branch"}
    M -- "Yes (Auto-Remembered)" --> E
    E -- "gas jalankan step by step" --> E1["Run 1 Step -> Verify -> Recommend Exact Model + Thinking Switch"]
    E -- "jalankan sekaligus tanpa membuat kesalahan" --> E2["Recommend 1 Top Model Once -> Run All Steps 1..N Continuously"]
    E1 --> V["PREP-V Cognitive Guard + san_engine.py Parallel Zero-Noise Runner"]
    E2 --> V
    V --> O2["Concise 4-Block Report (Summary & Concept | Before->After | Done vs Limits | Next)"]
```

---

## 11 Core Capabilities (+ Built-In Upgrades)

1. **Extreme Token Economy (Even on Frontier Models)**: 4-Level Context Boot (`L0..L3`), progressive disclosure (`modules/00..07` loaded lazily on demand), surgical line-slice reads, batched parallel tool calls, and delta-only replies.
2. **Weak-Model Critical Thinking Upgrade (`PREP-V`)**: Elevates small/budget models via Manifest & Path Anti-Hallucination Locks, 3-Point Risk Pre-Mortem, Skeleton-Then-Fill micro-edits, Deterministic Proof, and a 2-Strike Hypothesis Circuit Breaker with `MISTAKES_GUARD.md`.
3. **Near-Zero-Token Parallel & Background Runner (`san_engine.py`)**: Executes linters, typechecks, builds, and tests simultaneously in parallel (`run-parallel` / `verify`) or detached in the background (`run-bg`). Full logs stay on disk (`.ai-records/logs/last_run.log` = **0 LLM tokens**); stdout emits `1` line (`~12 tokens`) on `PASS` or `<=15` stripped root-error lines on `FAIL`.
4. **Minimal/Bad Prompt Rescue & Anti-Hallucination**: Never invents wild unapproved scope. Refines vague prompts into sharp upgraded prompts and proposes best-practice solutions + follow-up concepts.
5. **Concise 4-Block Before/After Post-Task Report**: Every completed task reports *(1) What Changed & Core Technical Concept*, *(2) Before -> After Delta*, *(3) Completed Scope vs Agent Limitations*, and *(4) Next Logical Step*.
6. **Always-On Activity Record & Greenfield Discovery Matrix**: Records every session in `.ai-records/WORK_LOG.md` & `ACTIVE_STATE.md`. When starting any new project from a minimal prompt, presents **1 Recommended Default Stack + Choice Matrix** (Language, Framework, Database/Storage, Integrations, Deployment Target).
7. **Living `BLUEPRINT.md` + Proactive AI Ideas**: Automatically generates `.ai-records/BLUEPRINT.md` after brainstorming with `[ ] Step 1..N` model-tier tags plus **Proactive AI Value-Add Ideas** (*Quick-Win Polish* & *Phase-2 Expansion*).
8. **All-Domain Universal Jobs & Universal Platform Obedience**: Covers Web/UI, Backend/DB, Mobile/Desktop/CLI, DevOps/Cloud/Security, AI/Data/Automation, Debugging/Testing, and Research/Docs across every major AI platform.
9. **First-Run Screenshot Model Onboarding**: Requests a screenshot of available models + thinking options once on first setup, maps them to `LIGHT` / `BALANCED` / `HEAVY` / `SPECIALIST`, and persists them globally & locally in `MODELS_REGISTRY.md`.
10. **Dual Execution Branches**:
    - `"gas jalankan step by step"` -> Step-by-step execution with automatic per-step **Model + Thinking** switch guidance.
    - `"jalankan sekaligus tanpa membuat kesalahan"` -> Recommends 1 top model upfront and executes the entire blueprint end-to-end without interruption.
11. **Safe Multi-Skill Synchronization, Conflict Mediation & 100% Prompt Compliance**: Auto-discovers and links external skills across any folder (`san_engine.py sync-skills` / `link-skill` -> `.ai-records/LINKED_SKILLS.md`), detects rule overlaps (`git`, `TDD`, `output verbosity`, `tech stack`), mediates safe middle-ground resolutions (`resolve-conflict` + `modules/08-skill-sync-and-conflict.md`) across all AI apps, and enforces `R1..Rn` requirement checklists so zero user prompt instructions are ever skipped.

---

## One-Time Global Installation (Recommended)

> **Install ONCE (`--global`)** — then simply invoke **`@skill-agent-now`**, **`/skill-agent-now`**, or **`$skill-agent-now`** (zero extra prompting needed!). On **existing projects**, it auto-scans the entire codebase, routes, DB schema, symbols, & git history into `.ai-records/` at **0 LLM token cost**. *(Want always-on mode? Pass `--always-on`.)*

```bash
git clone https://github.com/gatramalvino02/SKILL-AGENT-NOW.git
cd SKILL-AGENT-NOW
python scripts/install_universal.py --global --doctor
```

Compatible with `npx skills` ecosystem as well:
```bash
npx skills add gatramalvino02/SKILL-AGENT-NOW -g
```

### Optional: Sync Into a Shared Team Repository
```bash
python scripts/install_universal.py --project /path/to/your-project --adapters all --init-records
```

### Web / Chat / Cloud AI Agents (Zero CLI Needed)
Copy the capsule inside [**`PORTABLE_CAPSULE.md`**](./PORTABLE_CAPSULE.md) into your AI's *Custom Instructions / System Prompt / Project Instructions*.

---

## Supported AI Platforms Out of the Box

| Platform / Agent | Global Path Installed | Workspace Adapter (`--project`) |
| :--- | :--- | :--- |
| **Antigravity / Gemini CLI** | `~/.gemini/config/skills/skill-agent-now/` & `~/.gemini/GEMINI.md` | `.agents/skills/skill-agent-now/`, `GEMINI.md`, `AGENTS.md` |
| **OpenAI Codex** | `~/.codex/skills/skill-agent-now/` & `~/.codex/AGENTS.md` | `.codex/skills/skill-agent-now/`, `AGENTS.md` |
| **OpenCode** | `~/.config/opencode/skills/skill-agent-now/` & `~/.config/opencode/AGENTS.md` | `.opencode/skills/skill-agent-now/`, `AGENTS.md` |
| **Claude Code** | `~/.claude/skills/skill-agent-now/` & `~/.claude/CLAUDE.md` | `.claude/skills/skill-agent-now/`, `CLAUDE.md` |
| **Cursor** | `~/.cursor/skills/skill-agent-now/` | `.cursor/rules/skill-agent-now.mdc`, `AGENTS.md` |
| **Windsurf** | `~/.codeium/windsurf/skills/skill-agent-now/` | `.windsurf/rules/skill-agent-now.md`, `AGENTS.md` |
| **GitHub Copilot** | `~/.copilot/skills/skill-agent-now/` | `.github/copilot-instructions.md`, `AGENTS.md` |
| **Cline / Roo / Kilo** | `~/Documents/Cline/Skills/skill-agent-now/` | `.clinerules/`, `.roo/rules/`, `.kilocode/rules/` |
| **Kiro / Trae / Zed / Aider** | `~/.agents/skills/skill-agent-now/` | `.kiro/steering/`, `.trae/rules/`, `.rules`, `CONVENTIONS.md` |
| **ChatGPT / Claude Web / Gemini Web / Bolt / Lovable / Replit** | `PORTABLE_CAPSULE.md` (System / Custom Instructions) | `AGENTS.md` / `PORTABLE_CAPSULE.md` |

---

## CLI Toolkit Quick Reference (`scripts/san_engine.py`)

Zero external dependencies (Python 3.8+ standard library, Windows/macOS/Linux):

```bash
# Zero-prompt deep auto-onboarding for existing projects (or GREENFIELD check for empty folders)
python scripts/san_engine.py onboard .
python scripts/san_engine.py onboard . --force   # ignore fingerprint cache & rescan

# Initialize .ai-records/ (auto-inherits global MODELS_REGISTRY.md & syncs sibling skills)
python scripts/san_engine.py init --cwd .

# Run lint + typecheck + tests in parallel with near-zero-token compressed stdout
python scripts/san_engine.py run-parallel --cwd . "npm run lint" "npm test"

# Auto-detect stack & run parallel verification
python scripts/san_engine.py verify .

# Run long task/daemon detached in background with zero polling loop waste
python scripts/san_engine.py run-bg --cwd . --name test_suite -- pytest -v
python scripts/san_engine.py bg-status --cwd . --name test_suite

# Link external skill from any folder on disk & scan for rule overlaps
python scripts/san_engine.py link-skill /path/to/another-skill --cwd .

# Persist a safe middle-ground resolution across all AI agent apps when two skills clash
python scripts/san_engine.py resolve-conflict --cwd . --skills "tdd-skill vs skill-agent-now" --decision "Run Red-Green TDD inside Blueprint steps via san_engine verify"

# Atomically record Before->After + check off Blueprint step
python scripts/san_engine.py record --cwd . --summary "Added JWT auth" --before "Open routes" --after "Protected RBAC routes" --check-step 2

# 1-roundtrip verify + secret/debug/TODO hygiene + surgical diff-budget + auto-record
python scripts/san_engine.py verify . --hygiene --diff-budget --track --summary "Fixed auth guard" --before "Bypassed RBAC" --after "Enforced RBAC"

# Fast zero-read memory search & mistake rotation
python scripts/san_engine.py find "orders"
python scripts/san_engine.py find-history "auth"
python scripts/san_engine.py prune --max-mistakes 30

# Standalone hygiene & diff-budget gates
python scripts/san_engine.py hygiene .
python scripts/san_engine.py diff-budget . --max-files 3 --max-lines 150

# View cumulative CLI tokens saved
python scripts/san_engine.py stats --cwd .
```

---

## License

MIT © [gatramalvino02](https://github.com/gatramalvino02)
