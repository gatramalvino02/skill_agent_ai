#!/usr/bin/env python3
"""
Skill Agent Universal Multi-Agent Installer (install_universal.py)
One-time Global Install (--global) + Optional Per-Project Sync (--project)
across 18+ AI coding agents, IDEs, CLIs, and package managers.
Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

SKILL_NAME = "skill-agent"
HOOK_KEY = "skill-agent-kernel"
MARKER_BEGIN = "<!-- BEGIN Skill Agent -->"
MARKER_END = "<!-- END Skill Agent -->"

BUNDLE_ITEMS = [
    "SKILL.md",
    "AGENTS.md",
    "PORTABLE_CAPSULE.md",
    "PROMPT_TEMPLATE.md",
    "CORE",
    "ENGINE",
    "PLUGINS",
    "MEMORY",
    "ADAPTERS",
    "docs",
    "modules",
    "templates",
    "scripts",
]

DEFAULT_MODELS_SEED = """# MODELS_REGISTRY.md — Persistent User Model Inventory & Routing Table

status: CONFIGURED
host_agent: Antigravity
updated_at: 2026-12-26

## Available Models by Tier

| Tier | Model Name (Exact UI Label) | Thinking / Reasoning Effort | Best Assigned Tasks |
| :--- | :--- | :--- | :--- |
| **LIGHT** (Fast / Token-Saver) | Gemini Hydrogen | Medium | Boilerplate, docs, rename, formatting, simple CRUD, test stubs |
| **BALANCED** (Daily Workhorse) | Gemini Helium | High | Feature build, UI components, API routes, standard bugfixes |
| **HEAVY** (Architect / One-Shot) | Gemini Neon | Medium | System architecture, Blueprinting, complex debug, security audit, One-Shot execution |
| **SPECIALIST** (Optional) | Auto / Same as HEAVY | Auto | Multimodal/Vision, ultra-long context, specialized tasks |

## Quick Routing Defaults
- **Step-by-Step Default (`[LIGHT]`)**: `Gemini Hydrogen` (Thinking: `Medium`)
- **Step-by-Step Default (`[BALANCED]`)**: `Gemini Helium` (Thinking: `High`)
- **Step-by-Step Default (`[HEAVY]`)**: `Gemini Neon` (Thinking: `Medium`)
- **One-Shot Champion (`"jalankan sekaligus tanpa membuat kesalahan"`)**: `Gemini Neon` (Thinking: `Medium`)
"""


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def global_home_override() -> Path:
    env_home = os.environ.get("SAN_USER_HOME")
    if env_home:
        return Path(env_home).expanduser().resolve()
    return Path.home()


def copy_skill_bundle(src_root: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    for item in BUNDLE_ITEMS:
        src = src_root / item
        dst = dest_dir / item
        if not src.exists():
            continue
        if src.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(
                src,
                dst,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
            )
        else:
            shutil.copy2(src, dst)


def upsert_managed_block(target_file: Path, block_body: str, header_if_new: str = "") -> None:
    """Non-destructively insert or update Skill Agent inside existing rule files (CLAUDE.md, AGENTS.md, etc.)."""
    target_file.parent.mkdir(parents=True, exist_ok=True)
    wrapped = f"{MARKER_BEGIN}\n{block_body.strip()}\n{MARKER_END}\n"

    if target_file.exists():
        existing = target_file.read_text(encoding="utf-8", errors="replace")
        pattern = re.compile(
            rf"{re.escape(MARKER_BEGIN)}.*?{re.escape(MARKER_END)}\n?",
            re.DOTALL,
        )
        if pattern.search(existing):
            updated = pattern.sub(wrapped, existing, count=1)
        else:
            sep = "\n\n" if existing and not existing.endswith("\n\n") else ""
            updated = existing + sep + wrapped
        target_file.write_text(updated, encoding="utf-8")
    else:
        prefix = (header_if_new.strip() + "\n\n") if header_if_new.strip() else ""
        target_file.write_text(prefix + wrapped, encoding="utf-8")


def remove_managed_block(target_file: Path) -> bool:
    """Safely remove ONLY Skill Agent's managed block (including legacy SKILL-AGENT-NOW blocks), preserving any user rules."""
    if not target_file.exists():
        return False
    existing = target_file.read_text(encoding="utf-8", errors="replace")
    removed = False
    for b_mark, e_mark in (
        (MARKER_BEGIN, MARKER_END),
        ("<!-- BEGIN SKILL-AGENT-NOW -->", "<!-- END SKILL-AGENT-NOW -->"),
    ):
        pattern = re.compile(
            rf"\n*{re.escape(b_mark)}.*?{re.escape(e_mark)}\n*",
            re.DOTALL,
        )
        if pattern.search(existing):
            existing = pattern.sub("\n\n", existing)
            removed = True
    if not removed:
        return False
    cleaned = existing.strip()
    if not cleaned:
        target_file.unlink()
    else:
        target_file.write_text(cleaned + "\n", encoding="utf-8")
    return True


def build_compact_pointer_block(skill_path_hint: str, engine_path_hint: str) -> str:
    return f"""## Skill Agent — ALWAYS-ON Kernel (Token-Frugal)
Full kernel: `{skill_path_hint}` | Engine: `python "{engine_path_hint}"`
1. **Onboard/Brief**: If `.ai-records/ACTIVE_STATE.md` missing -> `onboard .` (continue task immediately). To save tokens, run `brief` (<=18L) instead of reading 5 record files.
2. **Model Check (Mandatory)**: Check `MODELS_REGISTRY.md` (if `UNCONFIGURED`, ask ONCE for model screenshot/list -> `save-models`). Before editing on **any non-trivial task (incl. debug)**, show 1 line: `Model: <Name> | Thinking: <Level> | Tier: <L|B|H>`.
3. **Modules & Modes**: Read matching `modules/0x-*.md` before code edits (`00..08`, `99`). `"gas jalankan step by step"` (pause + switch) vs `"jalankan sekaligus tanpa membuat kesalahan"` (continuous). Harmonize via `LINKED_SKILLS.md`.
4. **Verify + FULL Track + Mistakes**: After **every code change (small or big)**, MUST run `verify . --hygiene --track --summary "..." --before "..." --after "..."` (add `--mistake "..."` on bugs; raw test bypass blocked). Use `audit . --verbose` when asked to check all files/truth.
5. **Report**: End completed tasks with 4-Block Report *(Ringkasan | Before->After | Done vs Limits | Next)* + `Rule Receipt: Mode=<STEP|ONE_SHOT|DIRECT> | Modules=<loaded or N/A> | ModelCheck=<tier/status> | Verify=<san_engine PASS/FAIL/N/A> | Hygiene=<PASS/FAIL/N/A> | Records=<updated/N/A>`"""


def global_targets(home: Path) -> List[Tuple[str, Path]]:
    targets: List[Tuple[str, Path]] = [
        ("Canonical Hub", home / ".skill-agent"),
        ("Universal AgentSkills (.agents)", home / ".agents" / "skills" / SKILL_NAME),
        ("Antigravity / Gemini Global", home / ".gemini" / "config" / "skills" / SKILL_NAME),
        ("Claude Code Global", home / ".claude" / "skills" / SKILL_NAME),
        ("OpenAI Codex Global", home / ".codex" / "skills" / SKILL_NAME),
        ("OpenCode Global", home / ".config" / "opencode" / "skills" / SKILL_NAME),
        ("Cursor Global Skills", home / ".cursor" / "skills" / SKILL_NAME),
        ("Windsurf Global Skills", home / ".codeium" / "windsurf" / "skills" / SKILL_NAME),
        ("GitHub Copilot Global", home / ".copilot" / "skills" / SKILL_NAME),
    ]
    cline_docs = home / "Documents" / "Cline"
    if cline_docs.exists():
        targets.append(("Cline Global Skills", cline_docs / "Skills" / SKILL_NAME))
    return targets


def global_steering_files(home: Path) -> List[Tuple[str, Path, str]]:
    """Returns (label, target_path, header_if_new) for all global always-on steering files."""
    return [
        ("Claude Global CLAUDE.md", home / ".claude" / "CLAUDE.md", ""),
        ("Codex Global AGENTS.md", home / ".codex" / "AGENTS.md", ""),
        ("OpenCode Global AGENTS.md", home / ".config" / "opencode" / "AGENTS.md", ""),
        ("Antigravity Global GEMINI.md", home / ".gemini" / "GEMINI.md", ""),
        (
            "Cursor Global Rule",
            home / ".cursor" / "rules" / f"{SKILL_NAME}.mdc",
            "---\ndescription: Skill Agent Universal Operating Kernel\nglobs:\nalwaysApply: true\n---",
        ),
        (
            "Windsurf Global Rule",
            home / ".codeium" / "windsurf" / "rules" / f"{SKILL_NAME}.md",
            "---\ntrigger: always_on\ndescription: Skill Agent Universal Operating Kernel\n---",
        ),
        (
            "GitHub Copilot Global Instructions",
            home / ".copilot" / "copilot-instructions.md",
            "# GitHub Copilot Instructions",
        ),
    ]


def _hook_cmd(hub: Path, agent: str) -> str:
    hook_script = (hub / "scripts" / "sa_hook.py").as_posix()
    py_exe = "python" if os.name == "nt" else "python3"
    suffix = "" if agent == "antigravity" else f" --agent {agent}"
    return f'{py_exe} "{hook_script}"{suffix}'


def _load_json_dict(path: Path) -> Dict[str, object]:
    if not path.exists():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return loaded if isinstance(loaded, dict) else {}
    except json.JSONDecodeError:
        return {}


def _is_sa_hook_entry(entry: object) -> bool:
    if not isinstance(entry, dict):
        return False
    if "sa_hook.py" in str(entry.get("command") or ""):
        return True
    hooks_list = entry.get("hooks")
    if isinstance(hooks_list, list):
        return any(isinstance(h, dict) and "sa_hook.py" in str(h.get("command") or "") for h in hooks_list)
    return False


def _merge_event_hooks(hooks_file: Path, desired_events: Dict[str, List[Dict[str, object]]], root_version: int | None = None) -> Path:
    """Safely add/update ONLY Skill Agent hook entries inside a JSON hooks config."""
    hooks_file.parent.mkdir(parents=True, exist_ok=True)
    data = _load_json_dict(hooks_file)
    if root_version is not None:
        data.setdefault("version", root_version)
    hooks_obj = data.get("hooks")
    if not isinstance(hooks_obj, dict):
        hooks_obj = {}
    for ev_name, new_items in desired_events.items():
        existing = hooks_obj.get(ev_name)
        cleaned = [e for e in existing if not _is_sa_hook_entry(e)] if isinstance(existing, list) else []
        cleaned.extend(new_items)
        hooks_obj[ev_name] = cleaned
    data["hooks"] = hooks_obj
    hooks_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return hooks_file


def _remove_event_hooks(hooks_file: Path) -> bool:
    """Safely remove ONLY Skill Agent hook entries from a JSON hooks config."""
    if not hooks_file.exists():
        return False
    data = _load_json_dict(hooks_file)
    hooks_obj = data.get("hooks")
    if not isinstance(hooks_obj, dict):
        return False
    changed = False
    for ev_name in list(hooks_obj.keys()):
        items = hooks_obj[ev_name]
        if isinstance(items, list):
            filtered = [e for e in items if not _is_sa_hook_entry(e)]
            if len(filtered) != len(items):
                changed = True
                if filtered:
                    hooks_obj[ev_name] = filtered
                else:
                    del hooks_obj[ev_name]
    if not changed:
        return False
    if not hooks_obj:
        del data["hooks"]
    only_version = set(data.keys()) <= {"version"}
    if not data or only_version:
        hooks_file.unlink()
    else:
        hooks_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return True


def _has_sa_hook(hooks_file: Path) -> bool:
    if not hooks_file.exists():
        return False
    data = _load_json_dict(hooks_file)
    if HOOK_KEY in data:
        return True
    hooks_obj = data.get("hooks")
    return isinstance(hooks_obj, dict) and any(
        isinstance(items, list) and any(_is_sa_hook_entry(e) for e in items)
        for items in hooks_obj.values()
    )


def all_hook_targets(home: Path) -> List[Tuple[str, str, Path]]:
    return [
        ("antigravity", "Antigravity Global Hard Hooks", home / ".gemini" / "config" / "hooks.json"),
        ("claude", "Claude Code Global Hard Hooks", home / ".claude" / "settings.json"),
        ("codex", "OpenAI Codex Global Hard Hooks", home / ".codex" / "hooks.json"),
        ("cursor", "Cursor Global Hard Hooks", home / ".cursor" / "hooks.json"),
        ("windsurf", "Windsurf Global Hard Hooks", home / ".codeium" / "windsurf" / "hooks.json"),
        ("gemini", "Gemini CLI Global Hard Hooks", home / ".gemini" / "settings.json"),
        ("copilot", "GitHub Copilot Global Hard Hooks", home / ".copilot" / "hooks" / f"{SKILL_NAME}.json"),
    ]


def upsert_all_global_hooks(home: Path, hub: Path) -> List[Tuple[str, Path]]:
    results: List[Tuple[str, Path]] = []

    # 1. Antigravity (~/.gemini/config/hooks.json) — 5 native events
    ag_file = home / ".gemini" / "config" / "hooks.json"
    ag_file.parent.mkdir(parents=True, exist_ok=True)
    ag_data = _load_json_dict(ag_file)
    ag_cmd = _hook_cmd(hub, "antigravity")
    ag_data[HOOK_KEY] = {
        "enabled": True,
        "SessionStart": [{"type": "command", "command": ag_cmd, "timeout": 10}],
        "PreInvocation": [{"type": "command", "command": ag_cmd, "timeout": 5}],
        "PreToolUse": [{"matcher": "run_command", "hooks": [{"type": "command", "command": ag_cmd, "timeout": 5}]}],
        "PostToolUse": [
            {
                "matcher": "edit_file|write_file|replace_file_content|write_to_file|multi_replace_file_content|run_command",
                "hooks": [{"type": "command", "command": ag_cmd, "timeout": 5}],
            }
        ],
        "Stop": [{"type": "command", "command": ag_cmd, "timeout": 5}],
    }
    ag_file.write_text(json.dumps(ag_data, indent=2) + "\n", encoding="utf-8")
    results.append(("Antigravity Global Hard Hooks (5 events)", ag_file))

    # 2. Claude Code (~/.claude/settings.json) — exit-2 blocking protocol
    cl_cmd = _hook_cmd(hub, "claude")
    cl_file = _merge_event_hooks(
        home / ".claude" / "settings.json",
        {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": cl_cmd}]}],
            "PostToolUse": [{"matcher": "Edit|Write|MultiEdit|Bash", "hooks": [{"type": "command", "command": cl_cmd}]}],
            "Stop": [{"matcher": "", "hooks": [{"type": "command", "command": cl_cmd}]}],
        },
    )
    results.append(("Claude Code Global Hard Hooks (3 events)", cl_file))

    # 3. OpenAI Codex CLI (~/.codex/hooks.json) — exit-2 blocking protocol
    cx_cmd = _hook_cmd(hub, "codex")
    cx_file = _merge_event_hooks(
        home / ".codex" / "hooks.json",
        {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": cx_cmd}]}],
            "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": cx_cmd}]}],
            "Stop": [{"matcher": "", "hooks": [{"type": "command", "command": cx_cmd}]}],
        },
    )
    results.append(("OpenAI Codex Global Hard Hooks (3 events)", cx_file))

    # 4. Cursor (~/.cursor/hooks.json) — version 1, beforeShellExecution
    cu_file = _merge_event_hooks(
        home / ".cursor" / "hooks.json",
        {"beforeShellExecution": [{"command": _hook_cmd(hub, "cursor"), "timeout": 5, "failClosed": False}]},
        root_version=1,
    )
    results.append(("Cursor Global Hard Hooks (beforeShellExecution)", cu_file))

    # 5. Windsurf Cascade (~/.codeium/windsurf/hooks.json) — pre_run_command (exit 2 blocks)
    ws_file = _merge_event_hooks(
        home / ".codeium" / "windsurf" / "hooks.json",
        {"pre_run_command": [{"command": _hook_cmd(hub, "windsurf"), "show_output": True}]},
    )
    results.append(("Windsurf Global Hard Hooks (pre_run_command)", ws_file))

    # 6. Gemini CLI (~/.gemini/settings.json) — BeforeTool
    gm_file = _merge_event_hooks(
        home / ".gemini" / "settings.json",
        {
            "BeforeTool": [
                {
                    "matcher": "run_shell_command|shell|Bash",
                    "hooks": [{"name": HOOK_KEY, "type": "command", "command": _hook_cmd(hub, "gemini"), "timeout": 5000}],
                }
            ]
        },
    )
    results.append(("Gemini CLI Global Hard Hooks (BeforeTool)", gm_file))

    # 7. GitHub Copilot (~/.copilot/hooks/skill-agent.json) — preToolUse
    cp_file = _merge_event_hooks(
        home / ".copilot" / "hooks" / f"{SKILL_NAME}.json",
        {"preToolUse": [{"type": "command", "command": _hook_cmd(hub, "copilot"), "timeoutSec": 5}]},
        root_version=1,
    )
    results.append(("GitHub Copilot Global Hard Hooks (preToolUse)", cp_file))

    return results


def remove_all_global_hooks(home: Path) -> List[str]:
    removed: List[str] = []
    ag_file = home / ".gemini" / "config" / "hooks.json"
    if ag_file.exists():
        data = _load_json_dict(ag_file)
        if HOOK_KEY in data:
            del data[HOOK_KEY]
            if not data:
                ag_file.unlink()
            else:
                ag_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            removed.append(f"Antigravity Global Hard Hooks: {ag_file}")

    for agent_id, label, hfile in all_hook_targets(home):
        if agent_id == "antigravity":
            continue
        if _remove_event_hooks(hfile):
            removed.append(f"{label}: {hfile}")
    return removed


def _is_configured_models(text: str) -> bool:
    return bool(re.search(r"^status:\s*CONFIGURED\b", text, re.MULTILINE))


def install_global(
    src_root: Path,
    sync_global_steering: bool = True,
    seed_models: bool = True,
) -> Tuple[List[Tuple[str, Path]], List[str]]:
    home = global_home_override()
    installed: List[Tuple[str, Path]] = []
    removed_steering: List[str] = []

    # Preserve existing configured global MODELS_REGISTRY.md, or auto-seed ready-to-use defaults
    hub = home / ".skill-agent"
    models_file = hub / "MODELS_REGISTRY.md"
    existing_models = None
    if models_file.exists():
        candidate = models_file.read_text(encoding="utf-8", errors="replace")
        if _is_configured_models(candidate) or not seed_models:
            existing_models = candidate

    for label, dest in global_targets(home):
        copy_skill_bundle(src_root, dest)
        installed.append((label, dest))

    if existing_models is not None:
        models_file.write_text(existing_models, encoding="utf-8")
    elif seed_models:
        models_file.write_text(DEFAULT_MODELS_SEED, encoding="utf-8")
        installed.append(("Global MODELS_REGISTRY (auto-configured)", models_file))

    if sync_global_steering:
        engine_path = (hub / "scripts" / "san_engine.py").as_posix()
        skill_path = (hub / "SKILL.md").as_posix()
        block = build_compact_pointer_block(skill_path, engine_path)
        for steering_label, steering_file, header in global_steering_files(home):
            upsert_managed_block(steering_file, block, header_if_new=header)
            installed.append((steering_label, steering_file))
        installed.extend(upsert_all_global_hooks(home, hub))
    else:
        # Explicit opt-out: revert to manual on-demand invoke (@skill-agent / /skill-agent / $skill-agent)
        for steering_label, steering_file, _header in global_steering_files(home):
            if remove_managed_block(steering_file):
                removed_steering.append(f"{steering_label}: {steering_file}")
        removed_steering.extend(remove_all_global_hooks(home))

    return installed, removed_steering


def install_project(
    src_root: Path,
    project_dir: Path,
    adapters_arg: str,
    init_records: bool,
) -> List[str]:
    project_dir = project_dir.resolve()
    project_dir.mkdir(parents=True, exist_ok=True)

    # Always install canonical project skill bundle at .agents/skills/skill-agent
    primary_skill_dir = project_dir / ".agents" / "skills" / SKILL_NAME
    copy_skill_bundle(src_root, primary_skill_dir)

    rel_skill = ".agents/skills/skill-agent/SKILL.md"
    rel_engine = ".agents/skills/skill-agent/scripts/san_engine.py"
    pointer_block = build_compact_pointer_block(rel_skill, rel_engine)

    all_keys = {
        "agents",
        "claude",
        "gemini",
        "codex",
        "opencode",
        "cursor",
        "windsurf",
        "cline",
        "roo",
        "kilo",
        "copilot",
        "kiro",
        "trae",
        "zed",
        "aider",
    }
    if adapters_arg == "all":
        selected = all_keys
    elif adapters_arg == "minimal":
        selected = {"agents", "claude", "gemini", "cursor"}
    else:
        selected = {k.strip().lower() for k in adapters_arg.split(",") if k.strip()}

    written: List[str] = [str(primary_skill_dir.relative_to(project_dir))]

    if "agents" in selected:
        upsert_managed_block(project_dir / "AGENTS.md", pointer_block, "# AGENTS.md")
        written.append("AGENTS.md")

    if "claude" in selected:
        upsert_managed_block(project_dir / "CLAUDE.md", pointer_block, "# CLAUDE.md")
        copy_skill_bundle(src_root, project_dir / ".claude" / "skills" / SKILL_NAME)
        written.extend(["CLAUDE.md", f".claude/skills/{SKILL_NAME}"])

    if "gemini" in selected:
        upsert_managed_block(project_dir / "GEMINI.md", pointer_block, "# GEMINI.md")
        written.append("GEMINI.md")

    if "codex" in selected:
        copy_skill_bundle(src_root, project_dir / ".codex" / "skills" / SKILL_NAME)
        written.append(f".codex/skills/{SKILL_NAME}")

    if "opencode" in selected:
        copy_skill_bundle(src_root, project_dir / ".opencode" / "skills" / SKILL_NAME)
        written.append(f".opencode/skills/{SKILL_NAME}")

    if "cursor" in selected:
        mdc = (
            "---\n"
            "description: Skill Agent Universal Token-Frugal & High-Reliability Kernel\n"
            "globs:\n"
            "alwaysApply: true\n"
            "---\n\n"
            + pointer_block
            + "\n"
        )
        p = project_dir / ".cursor" / "rules" / f"{SKILL_NAME}.mdc"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(mdc, encoding="utf-8")
        written.append(f".cursor/rules/{SKILL_NAME}.mdc")

    if "windsurf" in selected:
        ws = (
            "---\n"
            "trigger: always_on\n"
            "description: Skill Agent Universal Operating Kernel\n"
            "---\n\n"
            + pointer_block
            + "\n"
        )
        p = project_dir / ".windsurf" / "rules" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(ws, encoding="utf-8")
        written.append(f".windsurf/rules/{SKILL_NAME}.md")

    if "cline" in selected:
        p = project_dir / ".clinerules" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pointer_block + "\n", encoding="utf-8")
        written.append(f".clinerules/{SKILL_NAME}.md")

    if "roo" in selected:
        p = project_dir / ".roo" / "rules" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pointer_block + "\n", encoding="utf-8")
        written.append(f".roo/rules/{SKILL_NAME}.md")

    if "kilo" in selected:
        p = project_dir / ".kilocode" / "rules" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pointer_block + "\n", encoding="utf-8")
        written.append(f".kilocode/rules/{SKILL_NAME}.md")

    if "copilot" in selected:
        upsert_managed_block(
            project_dir / ".github" / "copilot-instructions.md",
            pointer_block,
            "# GitHub Copilot Instructions",
        )
        written.append(".github/copilot-instructions.md")

    if "kiro" in selected:
        p = project_dir / ".kiro" / "steering" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pointer_block + "\n", encoding="utf-8")
        written.append(f".kiro/steering/{SKILL_NAME}.md")

    if "trae" in selected:
        p = project_dir / ".trae" / "rules" / f"{SKILL_NAME}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pointer_block + "\n", encoding="utf-8")
        written.append(f".trae/rules/{SKILL_NAME}.md")

    if "zed" in selected:
        upsert_managed_block(project_dir / ".rules", pointer_block, "# Zed Agent Rules")
        written.append(".rules")

    if "aider" in selected:
        upsert_managed_block(project_dir / "CONVENTIONS.md", pointer_block, "# Coding Conventions")
        written.append("CONVENTIONS.md")

    if init_records:
        engine = primary_skill_dir / "scripts" / "san_engine.py"
        subprocess.run(
            [sys.executable, str(engine), "init", "--cwd", str(project_dir)],
            check=True,
        )
        written.append(".ai-records/")

    return written


def package_repo_skills_folder(src_root: Path) -> Path:
    """Syncs skills/skill-agent/ inside the repository for `npx skills add` & standard GitHub registries."""
    pkg_dest = src_root / "skills" / SKILL_NAME
    copy_skill_bundle(src_root, pkg_dest)
    return pkg_dest


def run_doctor(src_root: Path, project_dir: Path | None) -> int:
    home = global_home_override()
    skill_md = src_root / "SKILL.md"
    chars = len(skill_md.read_text(encoding="utf-8")) if skill_md.exists() else 0
    approx_tok = max(1, (chars + 3) // 4)
    print(f"DOCTOR: SKILL.md size = {chars} chars (~{approx_tok} tokens) -> {'LEAN OK' if approx_tok <= 2200 else 'OVER BUDGET'}")

    active_globals = [
        label for label, path in global_targets(home) if (path / "SKILL.md").exists()
    ]
    print(f"DOCTOR: Global installs present = {len(active_globals)} ({', '.join(active_globals) if active_globals else 'none yet'})")

    steering_active = [
        label
        for label, sf, _header in global_steering_files(home)
        if sf.exists() and MARKER_BEGIN in sf.read_text(encoding="utf-8", errors="ignore")
    ]
    active_hooks = [agent_id for agent_id, _label, hfile in all_hook_targets(home) if _has_sa_hook(hfile)]
    hook_summary = f"hooks={len(active_hooks)}/7 ({','.join(active_hooks) if active_hooks else 'none'})"
    if steering_active:
        print(f"DOCTOR: Activation Mode = ALWAYS-ON ({len(steering_active)} global steering files | {hook_summary})")
    else:
        print(f"DOCTOR: Activation Mode = ON-DEMAND (@skill-agent / /skill-agent / $skill-agent | {hook_summary})")

    g_models = home / ".skill-agent" / "MODELS_REGISTRY.md"
    if g_models.exists() and re.search(
        r"^status:\s*CONFIGURED\b",
        g_models.read_text(encoding="utf-8", errors="ignore"),
        re.MULTILINE,
    ):
        print("DOCTOR: Global MODELS_REGISTRY = CONFIGURED")
    else:
        print("DOCTOR: Global MODELS_REGISTRY = UNCONFIGURED (will trigger Screenshot Onboarding once)")

    hub = home / ".skill-agent"
    required_hub_files = [
        "CORE/KERNEL.md",
        "CORE/POLICY.md",
        "CORE/COMPLIANCE.md",
        "ENGINE/ARCHITECTURE.md",
        "PLUGINS/README.md",
        "MEMORY/README.md",
        "ADAPTERS/README.md",
        "scripts/unified_engine.py",
        "scripts/san_engine.py",
        "modules/00-cognitive-upgrade.md",
    ]
    missing_hub = [rel for rel in required_hub_files if not (hub / rel).is_file()]
    if missing_hub:
        print(f"DOCTOR: Unified Bundle = INCOMPLETE (missing: {', '.join(missing_hub)})")
    else:
        print(f"DOCTOR: Unified Bundle = COMPLETE ({len(required_hub_files)}/{len(required_hub_files)} core/engine/module checks)")

    if project_dir:
        p = project_dir.resolve()
        has_agents = (p / "AGENTS.md").exists()
        has_rec = (p / ".ai-records" / "ACTIVE_STATE.md").exists()
        print(f"DOCTOR: Project ({p.name}) -> AGENTS.md={has_agents} | .ai-records={has_rec}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Skill Agent Universal Multi-Agent Installer")
    p.add_argument("--global", dest="do_global", action="store_true", help="One-time global install across all AI agents (ALWAYS-ON by default)")
    p.add_argument("--always-on", action="store_true", help="Explicitly keep ALWAYS-ON global steering & hooks enabled (default)")
    p.add_argument("--on-demand", action="store_true", help="Opt-out of ALWAYS-ON: switch back to manual @skill-agent / /skill-agent / $skill-agent invoke")
    p.add_argument("--no-global-steering", action="store_true", help="Deprecated alias for --on-demand")
    p.add_argument("--project", default="", help="Install workspace adapters into target project directory")
    p.add_argument(
        "--adapters",
        default="all",
        help="Adapters for --project: 'all', 'minimal', or comma-separated (agents,claude,gemini,codex,opencode,cursor,windsurf,cline,roo,kilo,copilot,kiro,trae,zed,aider)",
    )
    p.add_argument("--init-records", action="store_true", help="Also initialize .ai-records/ in --project")
    p.add_argument("--package-repo", action="store_true", help="Sync skills/skill-agent/ for npx skills / registry compatibility")
    p.add_argument("--skip-models-seed", action="store_true", help="Do not auto-seed default MODELS_REGISTRY.md when missing during --global")
    p.add_argument("--doctor", action="store_true", help="Verify installation health & token budget")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    src = repo_root()

    if not (args.do_global or args.project or args.package_repo or args.doctor):
        parser.print_help()
        return 0

    if args.package_repo:
        dest = package_repo_skills_folder(src)
        print(f"PACKAGED REPO SKILL -> {dest}")

    if args.do_global:
        want_steering = not bool(args.on_demand or args.no_global_steering)
        installed, removed_steering = install_global(
            src,
            sync_global_steering=want_steering,
            seed_models=not bool(args.skip_models_seed),
        )
        mode_lbl = "ALWAYS-ON" if want_steering else "ON-DEMAND (@skill-agent / /skill-agent)"
        print(f"GLOBAL INSTALL COMPLETE [{len(installed)} targets synced | mode={mode_lbl}]:")
        for label, path in installed:
            print(f"  + {label}: {path}")
        if removed_steering:
            print(f"  ~ Cleaned {len(removed_steering)} global always-on steering block(s) (switched to explicit invoke):")
            for r in removed_steering:
                print(f"    - {r}")

    if args.project:
        proj_path = Path(args.project)
        written = install_project(src, proj_path, args.adapters, args.init_records)
        print(f"PROJECT INSTALL COMPLETE [{proj_path.resolve()} | {len(written)} items]:")
        for item in written:
            print(f"  + {item}")

    if args.doctor:
        proj = Path(args.project) if args.project else None
        return run_doctor(src, proj)

    return 0


if __name__ == "__main__":
    sys.exit(main())
