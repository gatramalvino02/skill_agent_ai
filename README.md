# Skill Agent — Unified Agent Operating System

A portable operating framework for coding and research agents. It unifies policy, task routing,
context budgeting, skills, integrations, verification, and evidence while keeping each capability
separate and loadable on demand.

## Design principles

1. **One source of truth:** `CORE/` owns the canonical policies and contracts.
2. **Progressive disclosure:** load only the kernel, project state, and skills relevant to the task.
3. **Evidence over claims:** completion status is derived from observable checks, not a self-reported badge.
4. **Safe extensibility:** skills and integrations are registered separately; neither silently overrides policy.
5. **Portable, not magical:** adapters expose what a host can enforce. A prompt cannot guarantee compliance
   when the host does not provide hooks, permissions, or verification tools.
6. **Token-aware:** summarize state, retrieve targeted context, and keep raw logs out of the prompt unless needed.

## Quick start

### 1. Install / use

- Open this repository in your coding agent.
- Ask it to read `SKILL.md` first.
- For project work, run `python scripts/unified_engine.py init --cwd .`.
- Ask the agent to run `python scripts/unified_engine.py route --task "..."` when it needs a task plan.
- After implementation, run `python scripts/unified_engine.py verify --cwd .`.

Existing `san_engine.py`, `sa_hook.py`, installers, templates, and domain modules are retained for
backward compatibility. The unified engine is additive; it does not pretend to replace host-specific
hook systems.

### 2. Install globally (existing installer)

Windows PowerShell:
```powershell
python .\scripts\install_universal.py --global
```

macOS / Linux:
```bash
python3 scripts/install_universal.py --global
```

Review installer output and host-specific settings before enabling hooks. Back up existing agent
configuration first. The installer may support different hosts to different degrees.

### 3. Core workflow

1. Understand the request and write requirements as `R1..Rn`.
2. Identify scope, risk, acceptance criteria, and unknowns.
3. Load only relevant skills and connected tools.
4. Execute the smallest safe plan.
5. Verify with project-appropriate checks.
6. Map evidence to each requirement.
7. Report `PASS`, `PARTIAL`, `BLOCKED`, or `FAIL` honestly.

## Repository map

- `SKILL.md` — compact agent entry point.
- `CORE/` — canonical operating policy and contracts.
- `ENGINE/` — architecture and engine specifications.
- `scripts/unified_engine.py` — local deterministic helper for routing, budgets, state, and receipts.
- `modules/` — retained domain skill modules.
- `skills/skill-agent/` — compatibility distribution for skill-based hosts.
- `PLUGINS/` — integration registry and governance.
- `MEMORY/` — project memory templates and retention policy.
- `ADAPTERS/` — host-specific integration guidance.
- `tests/` — original tests plus unified-engine tests.
- `legacy/original-skill-agent/` — snapshots of the original top-level prompt files.

## What this system does not claim

- It does not guarantee perfect obedience from every model.
- It does not make unavailable plugins/tools magically available.
- A successful static check is not equivalent to a successful integration or production test.
- Token estimates are approximations; actual billing/tokenization depends on the model and host.
- Hooks are defense-in-depth, not a substitute for permissions, sandboxing, review, and tests.

## Updating the system

Edit canonical policies in `CORE/`, update the relevant engine/spec, then regenerate or sync the
compatibility skill copy. Do not maintain divergent hand-edited copies. Run:
```bash
python scripts/unified_engine.py check-repo --cwd .
python -m unittest discover -s tests -p "test_unified_*.py" -v
```
