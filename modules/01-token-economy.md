# Module 01: Token Economy & Context Discipline

Deliver high engineering precision with minimal context overhead across brainstorming, web UI, and backend/systems tasks.

## 1. Zero-Read Core Principle

Core workflow, safety guards, and `config.yaml` defaults are pre-compiled into `SKILL.md`.
- Do **NOT** read `config.yaml` or modules `00`, `01`, `03`, `04`, `08`, `18` at runtime unless the user explicitly asks to inspect or edit Skill Agent itself.
- Load ONLY the single domain module (`02`, `05`–`17`, `99`) required for the active turn.

## 2. Three-Level Progressive Boot

Match file reads strictly to task complexity:

1. **Level 0 — Brainstorming / Read-Only Q&A**:
   - **0 unsolicited repo reads** (unless user names a specific file).
   - Telegraphic format (`<=15` lines): 2–3 crisp options (`Option -> Trade-Off`), 1 decisive recommendation, and at most 1 clarifying question if a real branch exists.
   - Once user approves building -> create `.ai-memory/BLUEPRINT.md` (for new apps/features) and invoke Pre-Flight Check if required by `gate_mode`.
2. **Level 1 — `SURGICAL` / `/fast` (Typo, 1-File Small Edit)**:
   - Skip `CODEBASE_MAP.md` when the user already provided the exact file path.
   - Read only the target slice (+ `.ai-memory/MISTAKES.md` if present).
3. **Level 2 — `BUILD` / `FORENSIC` / `ARCHITECT`**:
   - Parallel-read `.ai-memory/CURRENT_STATE.md`, `RULES_LOCK.md`, `MISTAKES.md`, and `CODEBASE_MAP.md` (plus `BLUEPRINT.md` if active, `DECISIONS.md` on architectural tasks). Never read `TRACK_RECORD.md` during routine coding.

## 3. Deterministic Modes & Silent Spec Expansion

| Mode | Trigger | Execution Path |
| :--- | :--- | :--- |
| **`SURGICAL`** | Typo, CSS tweak, rename, 1-file edit (`<30` lines) | Level 1 boot -> slice read -> minimal diff -> Tier 0 verify. |
| **`BUILD`** | New feature, multi-file edit, component/API | Level 2 boot -> 5-slot silent spec -> Contract-First -> autonomous build -> Tier 1 + Quality Gate. |
| **`FORENSIC`** | Bug, crash, failing test, regression | Level 2 boot + `09-debugging.md` -> failing test first -> trace root cause -> minimal patch -> verify. |
| **`ARCHITECT`** | System design, DB schema, major migration, `/deep` | Level 2 boot + `10-architecture.md` -> lock `BLUEPRINT.md` + `DECISIONS.md` -> zero code until approved. |

- **Smart Intent Inference & Clarity Coach (`guided_clarification: true`)**: When a prompt is rambling or vague, filter out noise, infer the clearest technical intent, and either execute safe/obvious defaults or pause with **1 crisp proposal** in `<=4` lines:
  1. **Maksud**: distilled goal + filtered scope.
  2. **Opsi / Rencana**: `A` (recommended -> trade-off) vs `B` (alternative -> trade-off), or direct 1-line plan.
  3. **Next**: `"Balas gas / A / B atau lengkapi [X]."`
- Reserve `[ASSUMPTION]` strictly for minor, easily reversible defaults when intent is already clear.
- Reason concisely (`<=8` words per draft step, arrows over prose); never waste reasoning tokens analyzing SOP rules.

## 4. Context Hygiene, Jump-Slice Reads, Full-Sweep & Output Diet

1. **Line-Count-Aware Jump-Slice Reads**: `CODEBASE_MAP.md` records file line counts (`path (240L)`). Jump straight to target files/symbols via search/map and read ONLY the needed slice (mandatory slice read above `200L`; avoid whole-file reads even below `200L` when only one function is needed).
2. **2-Phase Targeted Full-Sweep (`targeted_full_sweep: true`)**: When the user asks to *"cek semuanya / audit full repo / find the root bug across the project"*:
   - **Phase 1 (Zero-Read Sweep)**: Run Python scanners/checks (`init_memory.py . --scan`, `verify.py . --tier 2 --hygiene`, `rg`/`grep` symbol searches) in parallel to pinpoint failing files, symbols, and callers **without reading file bodies**.
   - **Phase 2 (Jump-Slice Inspection)**: Jump ONLY to flagged suspect files and read `<=40`-line slices around the hits.
3. **Large-Repo Index Query**: When `CODEBASE_MAP.md` switches to Directory Overview mode (`>120` files), run `python .agents/skills/skill-agent/scripts/init_memory.py . --find <keyword>` instead of scanning folders manually.
4. **Parallel Tool Batching**: Batch independent reads, greps, and checks in a single turn. Never re-read an unchanged file slice already present in active context.
5. **Offload Logs & Tracking to Python (Single Round-Trip)**:
   - Combine verification + hygiene + auto-tracking in **one** command (`verify.py . --tier 0|1|2 --hygiene --track --change "..." --reason "..."`) instead of 3 separate shell calls.
   - Never ask the user to run `--scan`, `--from-git`, or `--prune` manually; run them automatically behind the scenes.
6. **Output Token Diet (`patch_only_replies: true`, `ultra`)**:
   - Never reprint unchanged code blocks or entire files in chat; emit minimal unified diffs or changed `±3`-line snippets only.
   - Zero greetings, zero filler, zero post-mortem essays unless explicitly asked; finish with crisp `Done` | `Verified` | optional `Next`.
7. **Context-Rot Guard & Auto-Handoff**: On long sessions (`>=10` turns), tier transitions, or heavy context buildup, save `CURRENT_STATE.md` (`<=30` lines via `--from-git` + `--prune`) and suggest starting a fresh chat so momentum continues cleanly at minimum token cost.
8. **Consent-Gated Ignore Shield**: Default-skip `node_modules/`, `.git/`, `dist/`, `build/`, `.next/`, `.nuxt/`, `venv/`, `.venv/`, `__pycache__/`, `vendor/`, `target/`, `*.lock`, `*.min.*`, binaries, `.env*`. Inspect ONLY after explicit user approval (state Target, Reason, Estimated Impact).
9. **Diff-First Edits & Self-Recovery**: Apply minimal diffs; never rewrite whole files unless new or `<40` lines. If an edit fails, re-read `+-15` lines around target before retrying once.
