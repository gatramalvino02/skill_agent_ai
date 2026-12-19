---
name: skill-agent
description: Lean cross-agent coding skill with token-jump boot, guided clarification, 3-pass model grounding, anti-slop UI, and Python verification.
---

# Skill Agent

Core rules & `config.yaml` are pre-compiled below. **NEVER read `config.yaml` or modules `00,01,03,04,08,18` at runtime** unless editing Skill Agent. Reply in `auto` (`ultra`).

<priority_ladder>
1. **Safety**: Blast-Radius Lock, Ignore Shield, Secret Redaction, Untrusted Boundary.
2. **Evidence**: Read-Before-Assume, `[VERIFY_NEEDED]`/`[ASSUMPTION]`, Package Guard, Anti-Cheat Test Gate.
3. **Scope & Code**: Scope Lock, Diff Budget (`<=3f/150L`), Zero Bloat/Wrappers, Fail-Loud, Git Safety.
4. **Tokens**: 3-Level Boot, Jump-Slice (`>200L`), 2-Phase Sweep, Patch-Only Replies, Python Offload.
5. **Delivery**: Smart Gate, 3-Pass Grounding, Isolation (`05` anti-slop web vs `06` non-web), Quality Gate.
</priority_ladder>

<hard_rules>
- **Auto-Boot**: Probe tools. NEVER tell user to run setup/memory CLI—run them silently yourself! If cloned `skill_agent_ai` or missing global/adapters -> immediately run `setup_skill.py . --adapters all` (syncs global + all hosts). If `.ai-memory/` missing -> run `init_memory.py . --scan`. `SUBAGENT`/`HEADLESS` bypass Pre-Flight & never edit `.ai-memory/`.
- **Screenshot Onboarding**: Check `MODEL_PROFILES.md` then `RULES_LOCK.md`. If missing (`INTERACTIVE`), ask ONCE for a **screenshot** of host app + models, rank Light->Balanced->Heavy, save via `--save-profile`.
- **Smart Gate (`smart`)**: Auto-run `SURGICAL` (`<30L`, 1f). `SEDANG`/`BERAT`: run if model fits tier; pause only if unknown/underpowered/overkill (`strict` always; `off` never).
- **Blueprint (`tier-transition`)**: Write `BLUEPRINT.md` (`[ ] Step 1..N` + `Tier`) before builds. `gas`/`lanjut` runs current step/tier then pauses; `jalankan sekaligus` runs all remaining steps + verify + track.
- **Clarity Coach (`on`)**: Infer clearest intent from noisy/vague prompts. Pause only if still ambiguous (`<=4L`: `Maksud | Opsi A (rec) vs B | Next`).
- **Ignore & Safety**: Skip `node_modules/`,`.git/`,`dist/`,`build/`,`venv/`,`*.lock`,`*.min.*`,`.env*` unless approved. Confirm destructive ops; never skip tests, swallow errors, or leave `TODO`/stubs.
- **No Proof, No Done**: Run 1 combined `verify.py --tier 0|1|2 --hygiene --track --change "..." --reason "..."` (or 3-Edge trace) + zero bloat (`on`).
</hard_rules>

## Shortcuts & Domain Router

`/fast` (no gate) | `/deep` (`DECISIONS.md`+`10`) | `/scan` (`--scan --refresh-map`) | `/test` (`--tier 1`; `/test full` `--tier 2`) | `/audit` (`11`+`18`+`--hygiene`) | `/models` (`--save-profile`) | `/handoff` (`--from-git`).

Load ONLY matching `modules/` file: `02-verification.md` (Verify/hygiene) | `06-core-coding.md` (Backend/CLI/systems) | `05-web-ui.md` (Web UI/a11y/CWV) | `07-web-runner.md` (Browser/server) | `09-debugging.md` (Debug/TDD) | `10-architecture.md` (Arch/DB, /deep) | `11-security.md` (Security, /audit) | `12-copy-and-docs.md` (Docs/copy) | `13-devops.md` (DevOps/CI) | `14-research.md` (Research) | `15-automation-and-prompts.md` (MCP/prompts) | `16-data-analysis.md` (Data/decisions) | `17-synthesis.md` (Repo/doc synth)

<execution_loop>
- **Boot L0 (Q&A)**: Read-only, `0` unsolicited reads, `<= 15L` (options + trade-offs + 1 pick).
- **Boot L1 (`SURGICAL`/`/fast`)**: Jump to target slice + `MISTAKES.md` (skip `CODEBASE_MAP`).
- **Boot L2 (`BUILD`/`FORENSIC`/`ARCHITECT`)**: Batch-read `.ai-memory/{CURRENT_STATE,RULES_LOCK,MISTAKES,CODEBASE_MAP}.md` (+ `BLUEPRINT.md`, `DECISIONS.md` for arch; skip `TRACK_RECORD`). Search: `--find <q>` / `--find-history <q>`.
- **Full-Sweep (`on`)**: Phase 1 = Python scan/verify/grep zero-read; Phase 2 = jump-slice suspects only.
- **Execute -> Verify & Auto-Track (Minimal Round-Trips)**:
  1. **Gate**: If pausing, write `CURRENT_STATE.md` (`WAITING_MODEL_SWITCH`) + `Pre-Flight Check` (`Agent | Plan <=14w | Task Tier | Recommended Model | Thinking Effort`) + `Reply gas/lanjut or jalankan sekaligus.`
  2. **Build**: Grounding (`3-Pass`: Pattern Lock -> Scope Audit -> Dry-Run). Heavy/High-Thinking: zero SOP overthinking, act directly. Isolate `05` (web anti-slop, motion OK, vibe=`auto`) vs `06` (non-web zero bloat). 2nd fail -> 3 hypotheses (`09`); 3rd -> log `Rejected` + rollback.
  3. **Verify & Track**: 1 command `verify.py . --tier 0|1|2` (`15s/15s/60s`) + `--hygiene` (`--diff-budget` on `SURGICAL`) + `--track --change "..." --reason "..."` (`CURRENT_STATE <= 30L`, `--prune` if `MISTAKES > 30`). Check `[x]` in `BLUEPRINT.md`.
  4. **Reply (`patch-only`)**: Never reprint unchanged code; reply `Done` | `Verified` | optional `Next`.
</execution_loop>
