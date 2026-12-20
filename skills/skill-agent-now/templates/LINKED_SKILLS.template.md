# LINKED_SKILLS.md — Cross-Folder Multi-Skill Federation & Conflict Mediation

> Auto-populated by `python scripts/san_engine.py sync-skills`, `link-skill <path>`, and `resolve-conflict`.
> Read across ALL AI agent apps (Antigravity, Claude Code, Codex, OpenCode, Cursor, Windsurf, Cline, Copilot, etc.) so multi-skill behavior never drifts.

## Safe Middle-Ground Precedence (Aturan Jalan Tengah)
1. **User Prompt (`R1..Rn`) & Non-Destructive Safety**: Highest authority. If one skill permits risky/auto-push/destructive actions and another forbids it, **safety always wins**.
2. **Domain / Framework Specificity**: Repo manifest (`package.json`/`pyproject.toml`) + specialized domain skill beats generic defaults.
3. **Output & Workflow Synthesis**: Embed sibling skill workflows (e.g., TDD, audit checklists, UI rules) inside `BLUEPRINT.md` steps and summarize mandatory outputs inside the concise 4-Block `Before -> After` report without filler bloat.
4. **Deadlock Tie-Breaker**: If two skills irreconcilably contradict, ask the user ONE 2-line choice with a recommended middle ground and log it below.

## Discovered & Linked Skills
- _Run `san_engine.py sync-skills` to auto-index sibling skills across `.agents/`, `.claude/`, `.codex/`, `.opencode/`, `.cursor/`, `.windsurf/`, `.clinerules/`, and external paths._

## Automated Overlap & Middle-Ground Guidance
- _Populated automatically when external skills are detected._

## Active Harmonization Decisions
- _No custom conflict resolutions logged yet._
