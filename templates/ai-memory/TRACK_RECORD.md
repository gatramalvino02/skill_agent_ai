# Track Record (Strict Append-Only History)

> PERMANENT APPEND-ONLY LOG.
> HARD RULE: NEVER delete, edit, or truncate previous entries. Always append new entries at the BOTTOM via `init_memory.py --from-git` or `--track`.
> Every code change MUST record exact modified files and line ranges (`file:Lstart-Lend`, `file:new`, `file:deleted`).
> Do NOT load this entire file on routine prompts — read `CURRENT_STATE.md` instead.
> Format: `- [YYYY-MM-DD HH:MM] | file:Lstart-Lend | what changed | why | Verify: STATUS`
