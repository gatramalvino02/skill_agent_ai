<div align="center">

![Skill Agent Banner](./assets/banner.jpg)

# Skill Agent

**Universal, Token-Frugal, High-Reliability Operating Kernel for Every AI Agent**

One lightweight skill (`~1,875 tokens`) that auto-activates globally (`ALWAYS-ON` default), auto-onboards existing projects at **0 LLM tokens**, enforces domain modules + model tier checks on every task, runs near-zero-token parallel checks (`san_engine.py verify --hygiene --track`), and proves compliance with a visible `Rule Receipt`.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](./LICENSE)
[![Python 3.8+ Zero Deps](https://img.shields.io/badge/python-3.8%2B%20stdlib%20only-3776AB?style=flat-square&logo=python&logoColor=white)](./scripts/san_engine.py)
[![Tests](https://img.shields.io/badge/tests-15%2F15%20passing-10B981?style=flat-square)](./tests/test_skill_agent.py)
[![Core Budget](https://img.shields.io/badge/SKILL.md-~1.88k%20tokens-0F172A?style=flat-square)](./SKILL.md)
[![Agents](https://img.shields.io/badge/platforms-18%2B%20AI%20agents-F59E0B?style=flat-square)](#supported-platforms)

[**Panduan Penggunaan**](./PANDUAN_PENGGUNAAN.md) · [**Quick Install**](#one-time-install) · [**How It Works**](#architecture) · [**Evolution Audit**](./docs/OLD_VS_NEW_COMPARISON.md) · [**Benchmark Matrix**](./docs/GLOBAL_BENCHMARK_MATRIX.md) · [**Web/Chat Capsule**](./PORTABLE_CAPSULE.md)

</div>

---

## Why Skill Agent?

Most AI coding agents waste **40–60% of tokens** dumping verbose test logs, re-reading giant files, forgetting project context between tools, hallucinating outdated package APIs, or silently skipping instructions.

**Skill Agent** fixes that in one clean, zero-dependency package—active automatically every turn across supported agents (with optional `--on-demand` mode if preferred).

| Capability | What It Solves |
| :--- | :--- |
| **Zero-Prompt Deep Auto-Onboarding** | Invoke `/skill-agent` or `@skill-agent` alone inside an **already-built project** → Python scans the tree, stack + **major versions** (`Next.js 15`, `React 19`, `Tailwind 4`), routes, DB models, symbols, TODOs, & Git history at **0 LLM token cost**, saving `.ai-records/{PROJECT_MEMORY,CODEBASE_MAP,BLUEPRINT,ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}.md` with smart fingerprint caching. |
| **Extreme Token Economy** | `SKILL.md` core stays at `~1,650` tokens with **10 lazy domain modules**, **4-level context boot (`L0..L3`)**, `find` / `find-history` jump queries, automatic `prune` rotation, and delta-only replies—even on expensive frontier models. |
| **Near-Zero-Token Parallel & Background Runner** | `san_engine.py verify` / `run-parallel` runs checks simultaneously with `CI=true` & cross-OS process-tree kill. Full raw logs stay on disk (`0` LLM tokens); stdout returns **`1` line (`~12 tokens`) on PASS** or `<=15` root-error lines on FAIL. Long jobs run detached via `run-bg`. |
| **Hygiene, Secret Redaction & Diff-Budget** | Built-in `hygiene` gate scans added code for leaked secrets (`***REDACTED***`), `console.log`/`debugger`/`breakpoint()`, `TODO`/`FIXME`, placeholder copy, and single- or **multi-line** empty `catch {}`/`except: pass`. `diff-budget` guards surgical edits (`<=3f / <=150L`). |
| **Weak-Model Upgrade (`PREP-V` + 3-Pass)** | Equips small/budget models with Manifest & Version Locks, 3-Pass Grounding, 10-word Mental Dry-Run, Untrusted-Data Immunity, Anti-Cheat Test Gate, and a **3-Strike Root-Cause Circuit Breaker**—while keeping Heavy/High-Thinking models fast with zero SOP overthinking. |
| **Screenshot Model Routing & 2 Modes** | Send **1 screenshot** of your AI app's model dropdown once → saved globally (`LIGHT` / `BALANCED` / `HEAVY`). Choose **`"gas jalankan step by step"`** (model-switch guidance per step) or **`"jalankan sekaligus tanpa membuat kesalahan"`** (1 top model once, continuous execution). |
| **Prompt Rescue & Living `BLUEPRINT.md`** | Minimal/vague prompt? Zero wild hallucination—gives an upgraded prompt, **1 Recommended Default Stack + Choice Matrix** for new projects, and a living `BLUEPRINT.md` with **Proactive AI Value-Add Ideas** (*Quick Wins* + *Phase 2*). |
| **Safe Multi-Skill Mediation** | Combines cleanly with any other skill/rule from any folder (`sync-skills` / `link-skill`). On rule clashes, applies the **4-Rule Middle Ground** (*Safety Wins → Specificity Wins → Concise Merge → 2-Line Deadlock Tie-Breaker* via `resolve-conflict`). |
| **Transparent 4-Block Reports & All Jobs** | Every completed task ends with **(1) Ringkasan & Konsep**, **(2) Before → After (+ verified)**, **(3) Sudah Dilakukan vs Batasan Agent**, and **(4) Next Step**—across Web/UI (anti-slop 4-lane + WCAG 2.2 AA + CWV + `375px` mobile check), Backend/DB, Mobile/CLI, DevOps/Security, AI/Data, Debug/Test, and Docs/Research. |

---

## Architecture

```mermaid
flowchart TD
    U["Invoke @skill-agent · /skill-agent · $skill-agent"] --> O["san_engine.py onboard . (0 LLM Token Scan)"]
    O --> T{"Empty Folder or Existing Project?"}
    T -- "Existing (BROWNFIELD)" --> PM["Auto-Build PROJECT_MEMORY, CODEBASE_MAP, BLUEPRINT [x], WORK_LOG & HANDOFF"]
    T -- "Empty (GREENFIELD)" --> B["Prompt Rescue + Stack Matrix → Living BLUEPRINT.md + Proactive AI Ideas"]
    PM --> M{"MODELS_REGISTRY Configured?"}
    B --> M
    M -- "No (First Run)" --> S["Ask Once for Model Screenshot → LIGHT / BALANCED / HEAVY"]
    S --> E{"Execution Branch"}
    M -- "Yes (Auto-Remembered)" --> E
    E -- "gas jalankan step by step" --> E1["Run 1 Step → Verify → Guide Exact Model + Thinking Switch"]
    E -- "jalankan sekaligus tanpa membuat kesalahan" --> E2["Recommend 1 Top Model Once → Execute Steps 1..N Continuously"]
    E1 --> V["PREP-V Guard + 1-Roundtrip verify --hygiene --diff-budget --track"]
    E2 --> V
    V --> R["Concise 4-Block Report (Summary & Concept · Before→After · Limits · Next)"]
```

---

## One-Time Install

> **Install ONCE globally** — after installation, it stays **`ALWAYS-ON`** across supported agents automatically (plus an Antigravity `SessionStart` hook). Just open a new chat and type your task *(pass `--on-demand` if you prefer manual `/skill-agent` invocation)*.

### Windows (PowerShell)
```powershell
git clone https://github.com/gatramalvino02/skill_agent_ai.git
cd skill_agent_ai
.\install.ps1
```

### macOS / Linux
```bash
git clone https://github.com/gatramalvino02/skill_agent_ai.git
cd skill_agent_ai
chmod +x install.sh && ./install.sh
```

### Node.js (`npx skills`)
```bash
npx skills add gatramalvino02/skill_agent_ai -g
```

### Shared Team Repo / Local-Only IDEs (`--project`)
```bash
# Run from inside your project folder (uses your global install, no re-clone needed)
python ~/.skill-agent/scripts/install_universal.py --project . --adapters all --init-records
```

### Web / Browser / Cloud AI Agents (Zero Install)
Copy the capsule inside [**`PORTABLE_CAPSULE.md`**](./PORTABLE_CAPSULE.md) into Custom Instructions / System Prompt / Project Instructions for **ChatGPT, Claude Web, Gemini Web, DeepSeek, Grok, Bolt.new, Lovable, Replit, v0, or OpenWebUI**.

---

## Everyday Usage

After global install, **Skill Agent is `ALWAYS-ON` automatically** — just open a new chat and type your task directly. Optional manual triggers if you switched to `--on-demand`:

| Platform | Optional Manual Invoke | Global Auto-Rule & Hard Hook Synced |
| :--- | :--- | :--- |
| **Antigravity** | `/skill-agent` or `@skill-agent` | `~/.gemini/GEMINI.md` + `~/.gemini/config/hooks.json` (5 events) |
| **Claude Code** | `/skill-agent` | `~/.claude/CLAUDE.md` + `~/.claude/settings.json` (3 events) |
| **OpenAI Codex** | `$skill-agent` | `~/.codex/AGENTS.md` + `~/.codex/hooks.json` (3 events, approve once via `/hooks`) |
| **Cursor** | `@skill-agent` | `~/.cursor/rules/skill-agent.mdc` + `~/.cursor/hooks.json` (`beforeShellExecution`) |
| **Windsurf** | `@skill-agent` | `~/.codeium/windsurf/rules/skill-agent.md` + `~/.codeium/windsurf/hooks.json` (`pre_run_command`) |
| **Gemini CLI** | `/skill-agent` | `~/.gemini/GEMINI.md` + `~/.gemini/settings.json` (`BeforeTool`) |
| **GitHub Copilot** | `"Aktifkan skill-agent"` | `~/.copilot/copilot-instructions.md` + `~/.copilot/hooks/skill-agent.json` (`preToolUse`) |
| **OpenCode** | `/skill-agent` | `~/.config/opencode/AGENTS.md` |
| **Kiro / Trae / Zed / Aider / Cline** | Run `--project .` once | Non-destructive merge into native rule files |

> See [**`PANDUAN_PENGGUNAAN.md`**](./PANDUAN_PENGGUNAAN.md) for the short, practical install & daily-use guide.

---

## Supported Platforms

| Layer | Paths Synced Automatically |
| :--- | :--- |
| **Global Hub & Universal** | `~/.skill-agent/` · `~/.agents/skills/skill-agent/` |
| **IDEs & CLI Agents** | `~/.gemini/config/skills/` · `~/.claude/skills/` · `~/.codex/skills/` · `~/.config/opencode/skills/` · `~/.cursor/skills/` · `~/.codeium/windsurf/skills/` · `~/.copilot/skills/` · `~/Documents/Cline/Skills/` |
| **Project Adapters (`--project`)** | `AGENTS.md` · `CLAUDE.md` · `GEMINI.md` · `.cursor/rules/` · `.windsurf/rules/` · `.clinerules/` · `.roo/rules/` · `.kilocode/rules/` · `.github/copilot-instructions.md` · `.kiro/steering/` · `.trae/rules/` · `.rules` · `CONVENTIONS.md` |

---

## Unified Engine Quick Reference (`scripts/san_engine.py`)

Zero external dependencies — Python 3.8+ standard library on Windows, macOS, and Linux:

```bash
# Auto-detect GREENFIELD vs BROWNFIELD & build deep .ai-records/ memory (cached by fingerprint)
python scripts/san_engine.py onboard .
python scripts/san_engine.py onboard . --force

# 1-roundtrip parallel verify + secret/debug/TODO hygiene + surgical diff-budget + auto-record
python scripts/san_engine.py verify . --hygiene --diff-budget --track --summary "Added RBAC guard" --before "Open route" --after "Protected route"

# Fast detached background runner (zero polling token waste)
python scripts/san_engine.py run-bg --cwd . --name tests -- pytest -q
python scripts/san_engine.py bg-status --cwd . --name tests

# Instant zero-read search & memory rotation
python scripts/san_engine.py find "orders"
python scripts/san_engine.py find-history "auth"
python scripts/san_engine.py prune --max-mistakes 30

# Cross-folder multi-skill sync & safe middle-ground conflict logging
python scripts/san_engine.py link-skill /path/to/other-skill --cwd .
python scripts/san_engine.py resolve-conflict --cwd . --skills "tdd-skill vs skill-agent" --decision "Run TDD inside Blueprint steps via san_engine verify"

# Cumulative token savings telemetry
python scripts/san_engine.py stats --cwd .
```

---

## Documentation & Deep Dives

- [**`PANDUAN_PENGGUNAAN.md`**](./PANDUAN_PENGGUNAAN.md) — Simple, zero-confusion Indonesian playbook covering every install & daily-use scenario.
- [**`docs/OLD_VS_NEW_COMPARISON.md`**](./docs/OLD_VS_NEW_COMPARISON.md) — Side-by-side evolution audit of what was kept, improved, and dropped.
- [**`docs/GLOBAL_BENCHMARK_MATRIX.md`**](./docs/GLOBAL_BENCHMARK_MATRIX.md) — Benchmark synthesis against `anthropics/skills`, `obra/superpowers`, `garrytan/gstack`, `rtk-ai/rtk`, `Cline Memory Bank`, `vercel-labs/agent-skills`, and `steipete/agent-rules`.
- [**`PORTABLE_CAPSULE.md`**](./PORTABLE_CAPSULE.md) — Copy-paste / upload capsule for browser & chat AI agents.
- [**`modules/99-custom-rules.md`**](./modules/99-custom-rules.md) — Optional personal rules slot preserved across updates.

---

<div align="center">

**MIT License** © [gatramalvino02](https://github.com/gatramalvino02)

*If Skill Agent saves you tokens and prevents AI headaches, consider giving this repo a ⭐!*

</div>
