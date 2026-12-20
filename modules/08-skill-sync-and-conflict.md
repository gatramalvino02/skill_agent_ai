# Module 08 — Safe Multi-Skill Synchronization & Conflict Mediation

Load when 2+ skills, rules, plugins, or workspace instruction files (`CLAUDE.md`, `GEMINI.md`, `AGENTS.md`, `.cursor/rules/*`, `.windsurf/rules/*`, `.clinerules/*`, external linked skills) are active simultaneously.

## 1. Universal Harmonization Principle ("Orthogonal Layering")
Never treat another skill as an enemy. Divide responsibilities cleanly across layers:
- **Layer 1 (Highest) — User Explicit Prompt (`R1..Rn`) & Safety Locks**: Overrides every skill default.
- **Layer 2 — Domain / Framework / Product Skills**: Dictate *specialized implementation details* (e.g., Next.js App Router rules, Gemini SDK syntax, Chrome Extension MV3 rules, Stripe webhook patterns, design system tokens).
- **Layer 3 — `SKILL-AGENT-NOW` Operating Kernel**: Wraps execution with *token compression (`san_engine.py`), `PREP-V` verification, `.ai-records/` persistence, model routing (`MODELS_REGISTRY.md`), and concise 4-Block Before/After reporting*.

## 2. Deterministic Middle-Ground Matrix (Jalan Tengah Saat Bentrok)

| Conflict Type | Example Clash | Mandatory Safe Middle Ground (Jalan Tengah) |
| :--- | :--- | :--- |
| **Output Style / Verbosity** | Skill A asks for detailed audit report; `SKILL-AGENT-NOW` asks for ultra-short reply. | Include 100% of Skill A's required data points as dense bullets/tables inside the 4-Block Before/After report—strip conversational fluff & unchanged code dumps. |
| **Workflow / TDD Order** | Skill B requires Red-Green TDD or worktree flow; `SKILL-AGENT-NOW` uses `BLUEPRINT.md` steps. | Embed Skill B's TDD stages inside each `BLUEPRINT.md` step (`Red -> Green -> Refactor`), running tests via `san_engine.py verify` so TDD stays near-zero-token. |
| **Safety / Git / Side Effects** | Skill C says "auto-commit & push after every edit"; Safety guard says "confirm first". | **Safest rule wins**: stage/verify locally, never force-push/delete/deploy externally without explicit user consent. |
| **Competing Tech / Library Rules** | Skill D prescribes Tailwind/Vitest; Skill E prescribes CSS Modules/Jest. | Match existing repo manifest (`package.json`/`pyproject.toml`) first. On greenfield with true tie, ask user **1 concise 2-line choice** with a recommended middle option. |

## 3. Persist Resolution Across All Agents
- Record every resolved skill conflict under `## Active Harmonization Decisions` in `.ai-records/LINKED_SKILLS.md` (`1` line per decision).
- Because Antigravity, Codex, OpenCode, Claude Code, Cursor, Windsurf, and Cline all read `.ai-records/LINKED_SKILLS.md`, switching apps mid-project preserves identical conflict resolution with zero drift.
