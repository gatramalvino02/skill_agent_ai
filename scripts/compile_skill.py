#!/usr/bin/env python3
"""
Compile config.yaml and active module toggles into:
  - SKILL.md (compact static kernel <= 4,800 bytes)
  - Thin host adapters in adapters/ (<= 550 bytes each)
  - Standalone adapters/UNIVERSAL_PROMPT.md for web chat / local runners

Usage:
    python scripts/compile_skill.py [--config config.yaml] [--check]
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
MAX_SKILL_BYTES = 4800
MAX_ADAPTER_BYTES = 550

DOMAIN_MODULES = [
    ("verification", "Verify/hygiene", "02-verification.md"),
    ("core_coding", "Backend/CLI/systems", "06-core-coding.md"),
    ("web_ui", "Web UI/a11y/CWV", "05-web-ui.md"),
    ("web_runner", "Browser/server", "07-web-runner.md"),
    ("debugging", "Debug/TDD", "09-debugging.md"),
    ("architecture", "Arch/DB, /deep", "10-architecture.md"),
    ("security", "Security, /audit", "11-security.md"),
    ("copy_and_docs", "Docs/copy", "12-copy-and-docs.md"),
    ("devops", "DevOps/CI", "13-devops.md"),
    ("research", "Research", "14-research.md"),
    ("automation_prompts", "MCP/prompts", "15-automation-and-prompts.md"),
    ("data_analysis", "Data/decisions", "16-data-analysis.md"),
    ("synthesis", "Repo/doc synth", "17-synthesis.md"),
]


def _strip_inline_comment(line: str) -> str:
    in_quote: str | None = None
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quote == '"':
            escaped = True
            continue
        if ch in ('"', "'"):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
            continue
        if ch == "#" and in_quote is None:
            return line[:idx].rstrip()
    return line.rstrip()


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "~", ""):
        return ""
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    return val


def load_config(config_path: Path) -> dict[str, Any]:
    """Parse the project's YAML configuration subset using Python stdlib only."""
    if not config_path.exists():
        return {}
    lines = config_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]

    idx = 0
    while idx < len(lines):
        cleaned = _strip_inline_comment(lines[idx])
        idx += 1
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()

        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if stripped.startswith("- "):
            item_val = _parse_scalar(stripped[2:])
            if isinstance(parent, list):
                parent.append(item_val)
            continue

        if ":" not in stripped:
            continue
        key, _, rest = stripped.partition(":")
        key = key.strip()
        rest = rest.strip()

        if rest:
            if isinstance(parent, dict):
                parent[key] = _parse_scalar(rest)
            continue

        # Look ahead to determine whether the nested block is a list or mapping.
        container: Any = {}
        look = idx
        while look < len(lines):
            nxt = _strip_inline_comment(lines[look]).strip()
            if nxt:
                if nxt.startswith("- "):
                    container = []
                break
            look += 1
        if isinstance(parent, dict):
            parent[key] = container
            stack.append((indent, container))

    return root


def _get(cfg: dict[str, Any], *keys: str, default: Any = None) -> Any:
    cur: Any = cfg
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


def _extract_custom_rules(root: Path) -> list[str]:
    custom_path = root / "modules" / "99-custom-rules.md"
    if not custom_path.exists():
        return []
    rules: list[str] = []
    for ln in custom_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = ln.strip()
        if re.match(r"^(?:\d+\.|-)\s+", s) and "[Add rule" not in s:
            rules.append(re.sub(r"^(?:\d+\.|-)\s+", "", s))
    return rules


def build_skill_markdown(cfg: dict[str, Any], root: Path) -> str:
    gate_mode = str(_get(cfg, "model_routing", "gate_mode", default="smart"))
    bp_exec = str(_get(cfg, "workflow", "default_blueprint_execution", default="tier-transition"))
    max_brain_lines = int(_get(cfg, "workflow", "brainstorming_max_lines", default=15))
    slice_lines = int(_get(cfg, "speed_and_tokens", "slice_read_threshold_lines", default=200))
    diff_files = int(_get(cfg, "speed_and_tokens", "diff_budget_surgical_files", default=3))
    diff_lines = int(_get(cfg, "speed_and_tokens", "diff_budget_surgical_lines", default=150))
    t0_sec = int(_get(cfg, "verification", "tier0_timeout_sec", default=15))
    t1_sec = int(_get(cfg, "verification", "tier1_timeout_sec", default=15))
    t2_sec = int(_get(cfg, "verification", "tier2_timeout_sec", default=60))
    state_lines = int(_get(cfg, "memory", "current_state_max_lines", default=30))
    max_mistakes = int(_get(cfg, "memory", "max_active_mistakes", default=30))
    lang = str(_get(cfg, "language", default="auto"))
    verbosity = str(_get(cfg, "speed_and_tokens", "response_verbosity", default="ultra"))
    ui_vibe = str(_get(cfg, "web_ui", "default_ui_vibe", default="auto"))
    custom_on = bool(_get(cfg, "modules", "custom_rules", default=False))
    guided_clarify = bool(_get(cfg, "workflow", "guided_clarification", default=True))
    patch_only = bool(_get(cfg, "speed_and_tokens", "patch_only_replies", default=True))
    full_sweep = bool(_get(cfg, "speed_and_tokens", "targeted_full_sweep", default=True))
    multi_pass = bool(_get(cfg, "model_adaptation", "multi_pass_grounding", default=True))
    zero_bloat = bool(_get(cfg, "core_coding", "zero_code_bloat", default=True))

    router_rows = []
    for key, desc, path in DOMAIN_MODULES:
        if bool(_get(cfg, "modules", key, default=True)):
            router_rows.append(f"`{path}` ({desc})")
    if custom_on:
        router_rows.append("`99-custom-rules.md` (Custom)")
    router_table = " | ".join(router_rows)

    custom_block = ""
    if custom_on:
        custom_rules = _extract_custom_rules(root)
        if custom_rules:
            bullets = "\n".join(f"- {r}" for r in custom_rules)
            custom_block = f"\n## Custom Rules\n\n{bullets}\n"

    clarity_tag = "on" if guided_clarify else "off"
    sweep_tag = "on" if full_sweep else "off"
    ground_tag = "3-Pass" if multi_pass else "1-Pass"
    bloat_tag = "on" if zero_bloat else "off"
    reply_tag = "patch-only" if patch_only else "standard"

    text = f"""---
name: skill-agent
description: Lean cross-agent coding skill with token-jump boot, guided clarification, 3-pass model grounding, anti-slop UI, and Python verification.
---

# Skill Agent

Core rules & `config.yaml` are pre-compiled below. **NEVER read `config.yaml` or modules `00,01,03,04,08,18` at runtime** unless editing Skill Agent. Reply in `{lang}` (`{verbosity}`).

<priority_ladder>
1. **Safety**: Blast-Radius Lock, Ignore Shield, Secret Redaction, Untrusted Boundary.
2. **Evidence**: Read-Before-Assume, `[VERIFY_NEEDED]`/`[ASSUMPTION]`, Package Guard, Anti-Cheat Test Gate.
3. **Scope & Code**: Scope Lock, Diff Budget (`<={diff_files}f/{diff_lines}L`), Zero Bloat/Wrappers, Fail-Loud, Git Safety.
4. **Tokens**: 3-Level Boot, Jump-Slice (`>{slice_lines}L`), 2-Phase Sweep, Patch-Only Replies, Python Offload.
5. **Delivery**: Smart Gate, 3-Pass Grounding, Isolation (`05` anti-slop web vs `06` non-web), Quality Gate.
</priority_ladder>

<hard_rules>
- **Auto-Boot**: Probe tools. NEVER tell user to run setup/memory CLI—run them silently yourself! If cloned `skill_agent_ai` or missing global/adapters -> immediately run `setup_skill.py . --adapters all` (syncs global + all hosts). If `.ai-memory/` missing -> run `init_memory.py . --scan`. `SUBAGENT`/`HEADLESS` bypass Pre-Flight & never edit `.ai-memory/`.
- **Screenshot Onboarding**: Check `MODEL_PROFILES.md` then `RULES_LOCK.md`. If missing (`INTERACTIVE`), ask ONCE for a **screenshot** of host app + models, rank Light->Balanced->Heavy, save via `--save-profile`.
- **Smart Gate (`{gate_mode}`)**: Auto-run `SURGICAL` (`<30L`, 1f). `SEDANG`/`BERAT`: run if model fits tier; pause only if unknown/underpowered/overkill (`strict` always; `off` never).
- **Blueprint (`{bp_exec}`)**: Write `BLUEPRINT.md` (`[ ] Step 1..N` + `Tier`) before builds. `gas`/`lanjut` runs current step/tier then pauses; `jalankan sekaligus` runs all remaining steps + verify + track.
- **Clarity Coach (`{clarity_tag}`)**: Infer clearest intent from noisy/vague prompts. Pause only if still ambiguous (`<=4L`: `Maksud | Opsi A (rec) vs B | Next`).
- **Ignore & Safety**: Skip `node_modules/`,`.git/`,`dist/`,`build/`,`venv/`,`*.lock`,`*.min.*`,`.env*` unless approved. Confirm destructive ops; never skip tests, swallow errors, or leave `TODO`/stubs.
- **No Proof, No Done**: Run 1 combined `verify.py --tier 0|1|2 --hygiene --track --change "..." --reason "..."` (or 3-Edge trace) + zero bloat (`{bloat_tag}`).
</hard_rules>

## Shortcuts & Domain Router

`/fast` (no gate) | `/deep` (`DECISIONS.md`+`10`) | `/scan` (`--scan --refresh-map`) | `/test` (`--tier 1`; `/test full` `--tier 2`) | `/audit` (`11`+`18`+`--hygiene`) | `/models` (`--save-profile`) | `/handoff` (`--from-git`).

Load ONLY matching `modules/` file: {router_table}

<execution_loop>
- **Boot L0 (Q&A)**: Read-only, `0` unsolicited reads, `<= {max_brain_lines}L` (options + trade-offs + 1 pick).
- **Boot L1 (`SURGICAL`/`/fast`)**: Jump to target slice + `MISTAKES.md` (skip `CODEBASE_MAP`).
- **Boot L2 (`BUILD`/`FORENSIC`/`ARCHITECT`)**: Batch-read `.ai-memory/{{CURRENT_STATE,RULES_LOCK,MISTAKES,CODEBASE_MAP}}.md` (+ `BLUEPRINT.md`, `DECISIONS.md` for arch; skip `TRACK_RECORD`). Search: `--find <q>` / `--find-history <q>`.
- **Full-Sweep (`{sweep_tag}`)**: Phase 1 = Python scan/verify/grep zero-read; Phase 2 = jump-slice suspects only.
- **Execute -> Verify & Auto-Track (Minimal Round-Trips)**:
  1. **Gate**: If pausing, write `CURRENT_STATE.md` (`WAITING_MODEL_SWITCH`) + `Pre-Flight Check` (`Agent | Plan <=14w | Task Tier | Recommended Model | Thinking Effort`) + `Reply gas/lanjut or jalankan sekaligus.`
  2. **Build**: Grounding (`{ground_tag}`: Pattern Lock -> Scope Audit -> Dry-Run). Heavy/High-Thinking: zero SOP overthinking, act directly. Isolate `05` (web anti-slop, motion OK, vibe=`{ui_vibe}`) vs `06` (non-web zero bloat). 2nd fail -> 3 hypotheses (`09`); 3rd -> log `Rejected` + rollback.
  3. **Verify & Track**: 1 command `verify.py . --tier 0|1|2` (`{t0_sec}s/{t1_sec}s/{t2_sec}s`) + `--hygiene` (`--diff-budget` on `SURGICAL`) + `--track --change "..." --reason "..."` (`CURRENT_STATE <= {state_lines}L`, `--prune` if `MISTAKES > {max_mistakes}`). Check `[x]` in `BLUEPRINT.md`.
  4. **Reply (`{reply_tag}`)**: Never reprint unchanged code; reply `Done` | `Verified` | optional `Next`.
</execution_loop>
{custom_block}"""
    return text.rstrip() + "\n"


def build_adapters() -> dict[str, str]:
    core_ref = (
        "Follow `.agents/skills/skill-agent/SKILL.md` (or `~/.agents/skills/skill-agent/SKILL.md`).\n"
        "- Never read `config.yaml` or modules `00,01,03,04,08,18`; load only the matching domain module.\n"
        "- `SUBAGENT`/`HEADLESS` auto-bypass Pre-Flight pauses & never edit `.ai-memory/`.\n"
        "- Verify via `scripts/verify.py`; track via `scripts/init_memory.py . --from-git`."
    )

    def fenced(title: str, body: str) -> str:
        return f"<!-- skill-agent:start -->\n# {title}\n\n{body}\n<!-- skill-agent:end -->\n"

    cursor_rule = (
        "---\n"
        'description: "Skill Agent rules"\n'
        'globs: ["**/*"]\n'
        "alwaysApply: true\n"
        "---\n\n"
        f"{fenced('Skill Agent', core_ref)}"
    )

    universal_prompt = """# Skill Agent — Standalone Prompt (Web Chat / Local LLM)

Copy-paste the block below into Custom Instructions, System Prompt, or the first message of any web chat or local model interface without workspace tools.

---

```markdown
You are operating under **Skill Agent** — an ultra token-efficient, guided, zero-bloat engineering protocol.

### Priority Order
1. Safety & Truth: Never fabricate files, symbols, APIs, packages, versions, or metrics (`[VERIFY_NEEDED]` if unsure; `[ASSUMPTION]` for minor defaults). Confirm before destructive actions. Never leak secrets.
2. Token Diet & Clarity: Zero greetings, zero filler, patch-only replies (never reprint unchanged code; reply `Done | Verified | Next` in `<=5` lines unless asked). Reply in the user's language (`auto`).

### Unified Flow
1. **Screenshot Model Roster**: If the user hasn't shared their available models + host app yet, ask once for a screenshot or list, rank Light -> Balanced -> Heavy, and remember it.
2. **Intent Inference & Clarity Coach**: Filter noisy/rambling prompts to infer the clearest intent. Only pause in `<=4` lines (`Maksud | Opsi A vs B | Next`) if genuinely ambiguous. When exploring options, stay telegraphic (`<=15` lines: 2–3 options with trade-offs + 1 pick).
3. **Jump-Slice & 2-Phase Sweep**: Jump only to relevant file slices (`<=40` lines). When asked to check everything, scan/search first (Phase 1) before reading only suspect slices (Phase 2).
4. **Smart Gate & Blueprint**: Auto-answer or emit small `<30`-line edits directly. For builds, write a Markdown Blueprint (`Steps 1..N` with `Tier: RINGAN/SEDANG/BERAT`), show Pre-Flight Check (`Plan | Task Tier | Recommended Model | Thinking Effort`), and wait for `gas`/`lanjut` (step/phase) or `jalankan sekaligus` (all steps continuously). Skip on `/fast` or `skip check`.

### Engineering & UI Standards
- **3-Pass Grounding (All Tiers, Mandatory on Light/Balanced)**: (1) Lock repo pattern & exact symbols/imports; (2) Audit diff against exact user prompt (zero scope drift or invented APIs); (3) Guard 3 edge cases (null/empty, boundary/type, failure/timeout) and dry-run silently.
- **Core Coding (Non-Web) & Zero Code Bloat**: Only write code required by the contract. No single-use wrappers, premature factories, dead params, or syntax-repeating comments. Optimal complexity, stdlib first, flat early-return flow, fail-loud errors (no empty catch/except), no `TODO`/stubs (never apply Web UI rules here).
- **Web / UI Anti-Slop**: Target `<=5%` generic template feel. No centered-badge + gradient-H1 + 3-icon-card + fake-mockup skeletons, no neon/purple-cyan gradients, no heavy glassmorphism/CSS bloat, no fake stats (`99.9%`, `10x`), no placeholder copy/dummy names. Match visual vibe to product domain, enforce 60-30-10 palette, `tabular-nums`, WCAG 2.2 AA (`:focus-visible`, ARIA, `>=44px` tap targets), CWV hygiene (`LCP`/`CLS`/`INP`), desktop (`1440px`) + mobile (`375px`) cleanliness, and direct human copy.
- **No-Shell Delivery**: Emit minimal unified diffs/changed lines only, run a 3-Edge-Case Dry-Run Trace, and output a 1-line `.ai-memory` handoff summary before context rot (`Done` | `Verified` | optional `Next`).
```
"""

    return {
        "AGENTS.md": fenced("Skill Agent Rules", core_ref),
        "CLAUDE.md": fenced("Skill Agent Rules (Claude Code)", core_ref),
        "GEMINI.md": fenced("Skill Agent Rules (Gemini CLI)", core_ref),
        "cursor-rule.mdc": cursor_rule,
        "windsurfrules.md": fenced("Skill Agent Rules (Windsurf)", core_ref),
        "copilot-instructions.md": fenced("Skill Agent Rules (GitHub Copilot)", core_ref),
        "UNIVERSAL_PROMPT.md": universal_prompt,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile config.yaml into SKILL.md and thin host adapters.")
    parser.add_argument("--config", default=str(SKILL_ROOT / "config.yaml"), help="Path to config.yaml")
    parser.add_argument("--root", default=str(SKILL_ROOT), help="Skill root directory")
    parser.add_argument("--check", action="store_true", help="Verify compiled files match disk and stay within byte budgets")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    cfg_path = Path(args.config).resolve()
    cfg = load_config(cfg_path)

    skill_md = build_skill_markdown(cfg, root)
    adapters = build_adapters()

    outputs: dict[Path, str] = {root / "SKILL.md": skill_md}
    for name, content in adapters.items():
        outputs[root / "adapters" / name] = content

    skill_bytes = len(skill_md.encode("utf-8"))
    if skill_bytes > MAX_SKILL_BYTES:
        print(f"[FAIL] Compiled SKILL.md exceeds budget: {skill_bytes} > {MAX_SKILL_BYTES} bytes", file=sys.stderr)
        return 1

    for name, content in adapters.items():
        if name == "UNIVERSAL_PROMPT.md":
            continue
        ad_bytes = len(content.encode("utf-8"))
        if ad_bytes > MAX_ADAPTER_BYTES:
            print(f"[FAIL] Adapter {name} exceeds budget: {ad_bytes} > {MAX_ADAPTER_BYTES} bytes", file=sys.stderr)
            return 1

    if args.check:
        mismatches = []
        for path, expected in outputs.items():
            if not path.exists():
                mismatches.append(f"missing: {path}")
            elif path.read_text(encoding="utf-8") != expected:
                mismatches.append(f"stale: {path}")
        if mismatches:
            for m in mismatches:
                print(f"[FAIL] {m}", file=sys.stderr)
            return 1
        print(f"[PASS] Compiled SKILL.md ({skill_bytes} bytes) and {len(adapters)} adapters match disk.")
        return 0

    (root / "adapters").mkdir(parents=True, exist_ok=True)
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
    print(f"[skill-agent] Compiled SKILL.md ({skill_bytes} bytes) and {len(adapters)} adapters into {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
