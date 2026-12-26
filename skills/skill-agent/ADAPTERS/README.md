# Host adapters

The core policy is host-neutral. Actual enforcement depends on the host's supported instruction files,
hooks, permissions, and tool APIs.

| Host family | Typical steering | Hooks / enforcement |
|---|---|---|
| Claude Code | `CLAUDE.md`, skills | settings/hooks where supported |
| Codex | `AGENTS.md`, skills | host-specific configuration |
| Gemini / Antigravity | `GEMINI.md`, skills | host-specific hooks, if supported |
| Cursor | project rules | hooks/rules depending on version |
| Windsurf | rules/skills | hooks/rules depending on version |
| GitHub Copilot | repository instructions | supported agent/hook features |
| Other agents | system/project prompt | manual verification if no hooks |

Do not assume one hook schema works across hosts. Validate against current host documentation and test a
non-destructive fixture before enabling. A missing hook means enforcement is advisory, not automatic.
