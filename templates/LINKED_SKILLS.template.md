# LINKED_SKILLS.md — Cross-Folder Multi-Skill Federation Index

> Auto-populated by `python scripts/san_engine.py sync-skills` or `link-skill <path>`.
> **Synchronization Rule**: `SKILL-AGENT-NOW` acts as the overarching execution, token-saving, record-keeping, and verification kernel. When a task matches any linked skill below, load that skill's domain instructions and execute them under `SKILL-AGENT-NOW` discipline.

## Precedence Order (Zero Conflict)
1. Explicit User Prompt Instructions (`R1..Rn`) & Safety Guards
2. Linked Project / Domain Skill Contracts (framework/API/UI specifics)
3. `SKILL-AGENT-NOW` Kernel (token economy, `PREP-V`, `.ai-records/`, model routing, 4-block Before/After report)

## Discovered & Linked Skills
- _Run `san_engine.py sync-skills` to auto-index sibling skills across `.agents/`, `.claude/`, `.codex/`, `.opencode/`, `.cursor/`, `.windsurf/`, `.clinerules/`, and external paths._
