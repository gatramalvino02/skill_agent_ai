#!/usr/bin/env python3
"""
Skill Agent Universal Multi-Agent Installer (install_universal.py)
One-time Global Install (--global) + Optional Per-Project Sync (--project)
across 18+ AI coding agents, IDEs, CLIs, and package managers.
Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

SKILL_NAME = "skill-agent"
MARKER_BEGIN = "<!-- BEGIN Skill Agent -->"
MARKER_END = "<!-- END Skill Agent -->"

BUNDLE_ITEMS = [
    "SKILL.md",
    "AGENTS.md",
    "PORTABLE_CAPSULE.md",
    "modules",
    "templates",
    "scripts",
]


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
    return f"""## Skill Agent — Active Universal Operating Kernel

Follow all rules in `{skill_path_hint}`:
0. **Zero-Prompt Project Onboarding**: When invoked on a folder (especially an existing built project), run `python "{engine_path_hint}" onboard .` first so `.ai-records/{{PROJECT_MEMORY,CODEBASE_MAP,BLUEPRINT,ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}}.md` are built automatically at 0 LLM token cost.
1. **Model Onboarding**: Check `.ai-records/MODELS_REGISTRY.md` (or `~/.skill-agent/MODELS_REGISTRY.md`). If `UNCONFIGURED`, ask ONCE for a **screenshot** (or list) of available models + thinking levels, rank `LIGHT` / `BALANCED` / `HEAVY`, and save.
2. **100% Prompt Compliance (`R1..Rn`) & Prompt Rescue**: Fulfill every prompt requirement with zero silent skips. Rescue minimal/vague prompts with a 2-line Prompt Upgrade + Best Solution; for new greenfield projects present a **Recommended Default Stack + Choice Matrix**.
3. **Living `BLUEPRINT.md`**: Keep `.ai-records/BLUEPRINT.md` updated with baseline `[x]` / `[ ] Step 1..N` tier tags + **Proactive AI Value-Add Ideas** (*Quick Wins* & *Phase 2*).
4. **Dual Execution Modes**: `"gas jalankan step by step"` (1 step + model switch guide) vs `"jalankan sekaligus tanpa membuat kesalahan"` (1 top model recommendation once, then run all steps continuously).
5. **Safe Multi-Skill Sync & Conflict Mediation**: Harmonize with `.ai-records/LINKED_SKILLS.md` (safety wins -> specificity wins -> concise merge -> 2-line deadlock tie-breaker via `resolve-conflict`).
6. **Token Economy, `PREP-V` & Zero-Noise Background Runner**: Load `modules/*.md` lazily, run checks via `python "{engine_path_hint}" verify .`, log via `record`, and end with the concise **4-Block Report**."""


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


def global_steering_files(home: Path) -> List[Tuple[str, Path]]:
    return [
        ("Claude Global CLAUDE.md", home / ".claude" / "CLAUDE.md"),
        ("Codex Global AGENTS.md", home / ".codex" / "AGENTS.md"),
        ("OpenCode Global AGENTS.md", home / ".config" / "opencode" / "AGENTS.md"),
        ("Antigravity Global GEMINI.md", home / ".gemini" / "GEMINI.md"),
    ]


def install_global(src_root: Path, sync_global_steering: bool = False) -> Tuple[List[Tuple[str, Path]], List[str]]:
    home = global_home_override()
    installed: List[Tuple[str, Path]] = []
    removed_steering: List[str] = []

    # Preserve existing global MODELS_REGISTRY.md if already configured
    hub = home / ".skill-agent"
    existing_models = None
    if (hub / "MODELS_REGISTRY.md").exists():
        existing_models = (hub / "MODELS_REGISTRY.md").read_text(encoding="utf-8")

    for label, dest in global_targets(home):
        copy_skill_bundle(src_root, dest)
        installed.append((label, dest))

    if existing_models:
        (hub / "MODELS_REGISTRY.md").write_text(existing_models, encoding="utf-8")

    if sync_global_steering:
        engine_path = (hub / "scripts" / "san_engine.py").as_posix()
        skill_path = (hub / "SKILL.md").as_posix()
        block = build_compact_pointer_block(skill_path, engine_path)
        for steering_label, steering_file in global_steering_files(home):
            upsert_managed_block(steering_file, block)
            installed.append((steering_label, steering_file))
    else:
        # Clean default: explicit on-demand invoke (@skill-agent / /skill-agent / $skill-agent)
        for steering_label, steering_file in global_steering_files(home):
            if remove_managed_block(steering_file):
                removed_steering.append(f"{steering_label}: {steering_file}")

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
        for label, sf in global_steering_files(home)
        if sf.exists() and MARKER_BEGIN in sf.read_text(encoding="utf-8", errors="ignore")
    ]
    if steering_active:
        print(f"DOCTOR: Activation Mode = ALWAYS-ON ({len(steering_active)} global steering files)")
    else:
        print("DOCTOR: Activation Mode = ON-DEMAND (@skill-agent / /skill-agent / $skill-agent)")

    g_models = home / ".skill-agent" / "MODELS_REGISTRY.md"
    if g_models.exists() and re.search(
        r"^status:\s*CONFIGURED\b",
        g_models.read_text(encoding="utf-8", errors="ignore"),
        re.MULTILINE,
    ):
        print("DOCTOR: Global MODELS_REGISTRY = CONFIGURED")
    else:
        print("DOCTOR: Global MODELS_REGISTRY = UNCONFIGURED (will trigger Screenshot Onboarding once)")

    if project_dir:
        p = project_dir.resolve()
        has_agents = (p / "AGENTS.md").exists()
        has_rec = (p / ".ai-records" / "ACTIVE_STATE.md").exists()
        print(f"DOCTOR: Project ({p.name}) -> AGENTS.md={has_agents} | .ai-records={has_rec}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Skill Agent Universal Multi-Agent Installer")
    p.add_argument("--global", dest="do_global", action="store_true", help="One-time global install across all AI agents (on-demand @/$/ invoke by default)")
    p.add_argument("--always-on", action="store_true", help="Opt-in: inject Skill Agent into global CLAUDE.md / AGENTS.md / GEMINI.md so it runs every turn automatically")
    p.add_argument("--no-global-steering", action="store_true", help="Deprecated alias (on-demand is now the default)")
    p.add_argument("--project", default="", help="Install workspace adapters into target project directory")
    p.add_argument(
        "--adapters",
        default="all",
        help="Adapters for --project: 'all', 'minimal', or comma-separated (agents,claude,gemini,codex,opencode,cursor,windsurf,cline,roo,kilo,copilot,kiro,trae,zed,aider)",
    )
    p.add_argument("--init-records", action="store_true", help="Also initialize .ai-records/ in --project")
    p.add_argument("--package-repo", action="store_true", help="Sync skills/skill-agent/ for npx skills / registry compatibility")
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
        want_steering = bool(args.always_on and not args.no_global_steering)
        installed, removed_steering = install_global(src, sync_global_steering=want_steering)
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
