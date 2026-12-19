# Module 00: Runtime Capabilities, Execution Surface & Smart Model Gate

Adapts cleanly to any IDE agent, CLI runner, sub-agent, CI job, or web chat by probing live tools and execution surface instead of hardcoding vendor names.

## 1. Execution Surface Detection (Check First)

Silently classify the active runtime surface:

| Surface | Detection Signal | Gate & Memory Behavior |
| :--- | :--- | :--- |
| **`INTERACTIVE`** | Direct user chat with workspace tools | Full Smart Model Gate + Global-First Onboarding active. |
| **`SUBAGENT`** | Spawned worker with an explicit parent task packet | **Auto-bypass** onboarding and Pre-Flight pause; obey `Owned Files` lock; NEVER edit `.ai-memory/`. |
| **`HEADLESS`** | CI pipeline, cron job, or non-interactive CLI script | **Auto-bypass** onboarding and Pre-Flight pause; stay within bounded scope and fail loudly. |
| **`CHAT_ONLY`** | `HAS_FILE_EDIT=false` and `HAS_SHELL=false` | Run Smart Gate if model roster known; emit copy-paste patches, `--track` command, and 3-Edge-Case Dry-Run Trace. |

## 2. Capability Flags

Infer from tools exposed in the active session:
- `HAS_FILE_EDIT`: Read/write/patch workspace files directly (else output minimal copy-paste patches).
- `HAS_SHELL`: Run terminal commands (`verify.py`, `init_memory.py`; else 3-Edge-Case Dry-Run Trace).
- `HAS_BROWSER`: Live browser/Playwright/DevTools preview (`1440x900` + `375x812` check; else `curl` + DOM audit).
- `HAS_SEARCH_OR_MCP`: Web search, docs lookup, or external MCP tools.
- `HAS_SUBAGENTS`: Parallel worker spawning (`modules/08-model-adaptation.md`).
- `HAS_VISION`: Screenshot/image input parsing.

## 3. Global-First Model & Thinking Onboarding

1. **Check Global Profile First (`~/.agents/skills/skill-agent/MODEL_PROFILES.md`), then `.ai-memory/RULES_LOCK.md`**:
   - If a valid roster already exists in either location, inherit it silently and **do NOT ask again**.
2. **Auto-Setup + Screenshot-First Onboarding (`INTERACTIVE` only, skip for `SUBAGENT`/`HEADLESS`)**:
   - If `.ai-memory/` is missing in the workspace, silently initialize it via `init_memory.py . --scan` (never ask the user to run setup commands manually).
   - If `MODEL_PROFILES.md` is missing (or user runs `/models`), ask **ONCE** in 2–3 lines for a **screenshot** of their available models + active agent app (e.g. Antigravity, Codex, OpenCode, Cursor, Claude Code).
   - Extract the app name and all visible models from the screenshot, automatically rank them from **Light (weak/fast) -> Balanced -> Heavy**, and save them via `python .agents/skills/skill-agent/scripts/init_memory.py . --save-profile --light "..." --balanced "..." --heavy "..." --all-models "..." --environment "<detected_app>"` (updates global `MODEL_PROFILES.md` AND local `RULES_LOCK.md`).
   - Preserve any task/question already included in the user's message so they never retype it.
   - If user replies `skip` or `/fast`, fall back to generic tier labels (`Light` / `Balanced` / `Heavy`) until `/models` is run.

## 4. Resume Triggers & Blueprint Execution

- **Resume Triggers**: `gas`, `lanjut`, `lanjutkan`, `lanjutin`, `ubah kode`, `udah diubah`, `sudah diubah`, `sudah diganti`, `udah diganti`, `kerjakan`, `tetap jalan`, `continue`, `proceed`, `go`.
- **All-at-Once Triggers**: `jalankan sekaligus`, `semuanya sekaligus`, `run all`, `execute all`.
- **Bypass Triggers**: `/fast`, `skip check`, `langsung gas`, `jangan cek model`, pure read-only Q&A, or `SUBAGENT` / `HEADLESS` surfaces.

## 5. Task Complexity Tiers & Smart Model Gate (`gate_mode`)

| Task Tier | Scope & Signals | Recommended Pairing |
| :--- | :--- | :--- |
| **`RINGAN`** | Typo, rename, small CSS/config tweak, 1-file edit (`<30` lines, low risk), docs, pure brainstorming. | **Light model** + Thinking: **`Off` / `Low`** |
| **`SEDANG`** | 1–3 UI components or API endpoints, localized bugfix, unit tests, responsive polish, 1–2 file refactor, scripts. | **Balanced model** + Thinking: **`Low` / `Medium`** |
| **`BERAT`** | New app/site, multi-file refactor (`4+` files), DB/schema migration, auth/security/payment, hard debugging, algorithms/ML/quant. | **Heavy model** + Thinking: **`Medium` / `High`** |

### How `gate_mode` Works
- **`smart` (Default)**:
  1. **`SURGICAL` / `RINGAN` (`<30` lines, 1 file, low risk)** -> **Execute immediately without pausing.**
  2. **`SEDANG` / `BERAT` / New Blueprint**:
     - If active model is **known** (from host or `CURRENT_STATE.md`) AND matches the task tier -> **execute immediately**.
     - If active model is **unknown**, **underpowered** (e.g., `Light` on `BERAT`), or **overkill** on multi-step/heavy-quota work (e.g., `Heavy` on routine `SEDANG` batch) -> **STOP**, save state to `CURRENT_STATE.md` (`WAITING_MODEL_SWITCH`), and show Pre-Flight Check.
  3. **Blueprint Tier-Transition Gate (`default_blueprint_execution: tier-transition`)**:
     - Write `.ai-memory/BLUEPRINT.md` (`[ ] Step 1..N` with `Files`, `Tier`, `Done`) before coding multi-step builds.
     - After `gas`, execute consecutive steps sharing the **same `Tier`** continuously without stopping.
     - Pause ONLY when transitioning to a step whose `Tier` differs from the previous step (to advise scaling model up or down), or once upfront when user says `jalankan sekaligus` / `run all`.
- **`strict`**: Pause with Pre-Flight Check before every coding task and every individual Blueprint step.
- **`off`**: Execute continuously without Pre-Flight pauses.

```markdown
**Pre-Flight Check**
- **Agent**: Skill Agent *(active: [Active Model or "check selector"])*
- **Plan**: [1-line distilled objective or active Blueprint step <=14 words]
- **Task Tier**: **[RINGAN / SEDANG / BERAT]** — [reason <=8 words]
- **Recommended Model**: **[Exact Model from Locked Inventory]**
- **Thinking Effort**: **[Off / Low / Medium / High]**

Switch model/thinking if needed (or keep current), then reply **`gas`** / **`lanjutkan`** to run (or **`jalankan sekaligus`** for all Blueprint steps).
```
