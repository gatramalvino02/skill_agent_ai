# Module 03: Project Memory & Track Record

Maintain exact cross-session and cross-agent continuity in `.ai-memory/` without bloating active context.

## 1. Seven-File Memory Architecture

| File | Purpose | Read Behavior |
| :--- | :--- | :--- |
| `CODEBASE_MAP.md` | File index with line counts `(NL)`, key symbols, pinned versions, cached commands (or Directory Overview + `--find` on repos `>120` files). | Read on Level 2 Boot. |
| `CURRENT_STATE.md` | Active rolling snapshot (`<=30` lines): status, surface, active/recommended model, blueprint progress, `Rejected / Failed Approaches`, last 3 changes. | Read on Level 2 Boot. |
| `RULES_LOCK.md` | Locked model inventory (synced from global `MODEL_PROFILES.md`), conventions, permanent user rules. | Read on Level 2 Boot. |
| `MISTAKES.md` | Concise learned rules from user corrections (`<=30` active rules; excess graduated to `archive/MISTAKES_ARCHIVE.md`). | Read on Level 1 & Level 2 Boot. |
| `BLUEPRINT.md` | Ordered `[ ] Step 1..N` execution plan (`Files`, `Tier`, `Done`) for new apps/features. | Read when building/resuming a Blueprint. |
| `DECISIONS.md` | Short ADR log (Choice, Reason, Rejected Alternatives) for architectural/stack decisions. | Read only on `/deep`, architecture, or stack changes. |
| `TRACK_RECORD.md` | **Strict append-only** permanent line-level history (`file:Lstart-Lend`). Entries are NEVER deleted or edited. | **Do NOT read by default.** Audit/history lookup only. |

## 2. Zero-Token Python Memory Tooling (`scripts/init_memory.py`)

- **Scan Repo (`--scan`)**: `python .agents/skills/skill-agent/scripts/init_memory.py . --scan` — indexes all files without truncation, saves `.map_index.json`, inherits global `MODEL_PROFILES.md`, and preserves existing `TRACK_RECORD.md`.
- **Search Large Repos (`--find <query>`)**: `python .agents/skills/skill-agent/scripts/init_memory.py . --find auth` — prints up to 25 matching files with line counts and symbols.
- **Search Long-Term History (`--find-history <query>`)**: `python .agents/skills/skill-agent/scripts/init_memory.py . --find-history auth` — searches `TRACK_RECORD.md` by file, date, change, or reason without reading the whole log into context.
- **Auto Verify + Line-Level Track**: Prefer `verify.py . --tier 0|1|2 --hygiene --track --change "..." --reason "..."` so verification and `TRACK_RECORD.md` + `CURRENT_STATE.md` updates happen automatically in 1 command.
- **Standalone Git Track (`--from-git`)**: `python .agents/skills/skill-agent/scripts/init_memory.py . --from-git --change "..." --reason "..." --verify "PASS"` — parses `git diff -U0 HEAD` + untracked files to append exact `file:Lstart-Lend` entries at the bottom of `TRACK_RECORD.md` and updates `CURRENT_STATE.md` recent changes.
- **Manual Track (`--track`)**: Fallback when `git` is unavailable: `--track --files "src/a.py:L10-L28" --change "..." --reason "..." --verify "PASS"`.
- **Prune & Graduate (`--prune`)**: Compacts `CURRENT_STATE.md` to `<=30` lines (preserving `Rejected / Failed Approaches` and `Next Logical Step`), deduplicates `MISTAKES.md`, and moves excess rules (`>30`) to `.ai-memory/archive/MISTAKES_ARCHIVE.md`. Never touches `TRACK_RECORD.md`.
- **Archive Completed Blueprint (`--archive-blueprint`)**: Moves finished `BLUEPRINT.md` to `.ai-memory/archive/` and resets a clean template.
- **Save Global Model Profile (`--save-profile`)**: Persists model tiers to `~/.agents/skills/skill-agent/MODEL_PROFILES.md` and local `RULES_LOCK.md`.
- **Chat Context Packet (`--pack [files...]`)**: Emits a compact copy-paste Markdown bundle (`CURRENT_STATE`, `RULES_LOCK`, `MISTAKES`, and file slices) for `CHAT_ONLY` sessions.

## 3. Mandatory Update Hooks

1. **Before Coding**: Save `WAITING_MODEL_SWITCH` state to `CURRENT_STATE.md` whenever pausing at Pre-Flight Check.
2. **After Code Edits (Parent / Direct Session Only — Sub-Agents Return Findings to Parent)**:
   - Run `init_memory.py . --from-git ...` (or `--track` / direct append if `HAS_SHELL=false`).
   - Mark `[x]` on completed `BLUEPRINT.md` steps (run `--archive-blueprint` once the entire epic is done).
   - Update `CURRENT_STATE.md` (`<=30` lines), touched `CODEBASE_MAP.md` rows, `DECISIONS.md` (if architecture changed), and `MISTAKES.md` (on corrections).
3. **Anchor Refresh & Context Compaction**: Every ~10 turns or after milestones, re-read `CURRENT_STATE.md` + `MISTAKES.md`. Before compaction or switching agents, update `CURRENT_STATE.md` (including `Rejected / Failed Approaches`) and run `--from-git`.
