#!/usr/bin/env python3
"""
Universal installer & non-destructive upgrader for Skill Agent (`skill-agent`).
Installs the skill bundle (`.agents/skills/skill-agent/`) and thin host adapters
(`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/skill-agent.mdc`,
`.windsurfrules`, `.github/copilot-instructions.md`) without overwriting user rules
or existing documentation outside fenced Skill Agent markers.

Usage:
    python scripts/setup_skill.py [target_project_dir] [--adapters auto|all|none|<list>] [--install-git-hook]
    python scripts/setup_skill.py --global-only
"""

import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SKILL_NAME = "skill-agent"
SKILL_ROOT = Path(__file__).resolve().parent.parent

SKILL_COPY_ITEMS = [
    "SKILL.md",
    "config.yaml",
    "modules",
    "templates",
    "adapters",
    "scripts",
    "docs",
]

ADAPTER_MAP: dict[str, tuple[str, str, bool]] = {
    # key: (source file in adapters/, relative destination in target repo, supports_fenced_merge)
    "agents": ("AGENTS.md", "AGENTS.md", True),
    "claude": ("CLAUDE.md", "CLAUDE.md", True),
    "gemini": ("GEMINI.md", "GEMINI.md", True),
    "cursor": ("cursor-rule.mdc", ".cursor/rules/skill-agent.mdc", False),
    "windsurf": ("windsurfrules.md", ".windsurfrules", True),
    "copilot": ("copilot-instructions.md", ".github/copilot-instructions.md", True),
}

FENCE_RE = re.compile(r"<!-- skill-agent:start -->.*?<!-- skill-agent:end -->\s*", re.DOTALL)


def _is_customized_custom_rules(content: str) -> bool:
    for ln in content.splitlines():
        s = ln.strip()
        if re.match(r"^(?:\d+\.|-)\s+", s) and "[Add rule" not in s:
            return True
    return False


def _merge_config_values(base_yaml: str, user_yaml: str) -> tuple[str, bool]:
    """Preserve user scalar/bool edits in config.yaml while keeping new keys and schema."""
    sys.path.insert(0, str(SKILL_ROOT / "scripts"))
    import compile_skill  # type: ignore

    base_cfg = compile_skill.load_config(SKILL_ROOT / "config.yaml")
    # Parse user config from temp string using _strip_inline_comment/load logic
    tmp_lines = user_yaml.splitlines()
    user_scalars: dict[tuple[str, ...], str] = {}
    section_stack: list[tuple[int, str]] = []
    for raw in tmp_lines:
        cleaned = compile_skill._strip_inline_comment(raw)
        if not cleaned.strip() or cleaned.strip().startswith("- "):
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()
        while section_stack and indent <= section_stack[-1][0]:
            section_stack.pop()
        if ":" not in stripped:
            continue
        k, _, rest = stripped.partition(":")
        k = k.strip()
        rest = rest.strip()
        if not rest:
            section_stack.append((indent, k))
        else:
            path = tuple(s[1] for s in section_stack) + (k,)
            user_scalars[path] = rest

    changed = False
    out_lines: list[str] = []
    cur_stack: list[tuple[int, str]] = []
    for raw in base_yaml.splitlines():
        cleaned = compile_skill._strip_inline_comment(raw)
        if not cleaned.strip() or cleaned.strip().startswith("- "):
            out_lines.append(raw)
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()
        while cur_stack and indent <= cur_stack[-1][0]:
            cur_stack.pop()
        if ":" not in stripped:
            out_lines.append(raw)
            continue
        k, _, rest = stripped.partition(":")
        k_clean = k.strip()
        if not rest.strip():
            cur_stack.append((indent, k_clean))
            out_lines.append(raw)
            continue

        path = tuple(s[1] for s in cur_stack) + (k_clean,)
        # Look up default value in base_cfg
        default_val = base_cfg
        for part in path:
            default_val = default_val.get(part) if isinstance(default_val, dict) else None

        if path in user_scalars and default_val is not None:
            user_raw = user_scalars[path]
            user_parsed = compile_skill._parse_scalar(user_raw)
            if user_parsed != default_val:
                comment_suffix = ""
                if "#" in raw:
                    idx = len(compile_skill._strip_inline_comment(raw))
                    comment_suffix = raw[idx:]
                prefix = raw[: len(raw) - len(raw.lstrip(" "))] + f"{k_clean}: {user_raw}"
                out_lines.append(f"{prefix}{comment_suffix}")
                changed = True
                continue
        out_lines.append(raw)

    return "\n".join(out_lines) + "\n", changed


def copy_skill_bundle(target_skill_dir: Path, overwrite: bool = True) -> str:
    if target_skill_dir.exists() and not overwrite:
        return "SKIPPED (exists)"

    preserved_custom_rules = ""
    preserved_config = ""
    preserved_model_profile = ""

    if target_skill_dir.exists():
        for cand in ("modules/99-custom-rules.md", "modules/99-custom-template.md"):
            p = target_skill_dir / cand
            if p.exists():
                txt = p.read_text(encoding="utf-8", errors="ignore")
                if _is_customized_custom_rules(txt):
                    preserved_custom_rules = txt
                    break
        cfg_p = target_skill_dir / "config.yaml"
        if cfg_p.exists():
            preserved_config = cfg_p.read_text(encoding="utf-8", errors="ignore")
        prof_p = target_skill_dir / "MODEL_PROFILES.md"
        if prof_p.exists():
            preserved_model_profile = prof_p.read_text(encoding="utf-8", errors="ignore")
        shutil.rmtree(target_skill_dir)

    target_skill_dir.mkdir(parents=True, exist_ok=True)
    for item in SKILL_COPY_ITEMS:
        src = SKILL_ROOT / item
        dst = target_skill_dir / item
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        elif src.is_file():
            shutil.copy2(src, dst)

    needs_recompile = False
    if preserved_custom_rules:
        (target_skill_dir / "modules" / "99-custom-rules.md").write_text(preserved_custom_rules, encoding="utf-8")
        needs_recompile = True

    if preserved_config:
        base_cfg_txt = (SKILL_ROOT / "config.yaml").read_text(encoding="utf-8", errors="ignore")
        merged_cfg, changed = _merge_config_values(base_cfg_txt, preserved_config)
        if changed:
            (target_skill_dir / "config.yaml").write_text(merged_cfg, encoding="utf-8")
            needs_recompile = True

    if preserved_model_profile:
        (target_skill_dir / "MODEL_PROFILES.md").write_text(preserved_model_profile, encoding="utf-8")

    if needs_recompile:
        compile_script = target_skill_dir / "scripts" / "compile_skill.py"
        if compile_script.exists():
            subprocess.run(
                [sys.executable, str(compile_script), "--root", str(target_skill_dir), "--config", str(target_skill_dir / "config.yaml")],
                stdout=subprocess.DEVNULL,
                check=False,
            )

    return "INSTALLED"


def resolve_adapter_keys(target_project: Path, adapters_arg: str) -> list[str]:
    mode = adapters_arg.strip().lower()
    if mode == "none":
        return []
    if mode == "all":
        return list(ADAPTER_MAP.keys())
    if mode != "auto":
        selected = [k.strip().lower() for k in mode.split(",") if k.strip()]
        invalid = [k for k in selected if k not in ADAPTER_MAP]
        if invalid:
            raise ValueError(f"Unknown adapter(s): {', '.join(invalid)}. Valid: {', '.join(ADAPTER_MAP.keys())}")
        return selected

    detected = ["agents"]
    if (target_project / ".claude").exists() or (target_project / "CLAUDE.md").exists():
        detected.append("claude")
    if (target_project / ".gemini").exists() or (target_project / "GEMINI.md").exists():
        detected.append("gemini")
    if (target_project / ".cursor").exists():
        detected.append("cursor")
    if (target_project / ".windsurf").exists() or (target_project / ".windsurfrules").exists():
        detected.append("windsurf")
    if (target_project / ".github").exists():
        detected.append("copilot")
    return detected


def install_adapter(target_project: Path, key: str, overwrite: bool = True) -> str:
    src_name, dst_rel, fenced = ADAPTER_MAP[key]
    src = SKILL_ROOT / "adapters" / src_name
    dst = target_project / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    new_block = src.read_text(encoding="utf-8")

    if not dst.exists():
        dst.write_text(new_block, encoding="utf-8")
        return "INSTALLED"

    if not overwrite:
        return "SKIPPED (exists)"

    if not fenced:
        dst.write_text(new_block, encoding="utf-8")
        return "UPDATED"

    existing = dst.read_text(encoding="utf-8", errors="ignore")
    if FENCE_RE.search(existing):
        updated = FENCE_RE.sub(new_block, existing, count=1)
        dst.write_text(updated, encoding="utf-8")
        return "UPDATED (merged fenced block)"

    # Preserve non-Skill-Agent user instructions below the Skill Agent pointer block.
    merged = new_block.rstrip() + "\n\n" + existing.lstrip()
    dst.write_text(merged, encoding="utf-8")
    return "MERGED (kept existing content)"


def install_git_precommit_hook(target_project: Path) -> str:
    hooks_dir = target_project / ".git" / "hooks"
    if not (target_project / ".git").exists():
        return "SKIPPED (no .git directory)"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-commit"
    hook_line = "python .agents/skills/skill-agent/scripts/verify.py . --hygiene\n"

    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8", errors="ignore")
        if "verify.py" in existing and "--hygiene" in existing:
            return "SKIPPED (already installed)"
        content = existing.rstrip() + "\n\n# Skill Agent hygiene gate\n" + hook_line
    else:
        content = "#!/usr/bin/env sh\nset -e\n\n# Skill Agent hygiene gate\n" + hook_line

    hook_path.write_text(content, encoding="utf-8")
    if os.name != "nt":
        hook_path.chmod(hook_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return "INSTALLED"


def clean_old_skill(target_project: Path, old_slug: str, include_global: bool, home_override: Path | None = None) -> None:
    home = home_override if home_override else Path.home()
    candidates = [
        target_project / ".agents" / "skills" / old_slug,
        target_project / ".agent" / "rules" / f"{old_slug}.md",
    ]
    if include_global:
        candidates.append(home / ".agents" / "skills" / old_slug)

    for path in candidates:
        if path.is_dir():
            shutil.rmtree(path)
            print(f"  - Cleaned old dir  ({path})")
        elif path.is_file():
            path.unlink()
            print(f"  - Cleaned old file ({path})")


def sync_global_dir(home_override: Path | None = None) -> None:
    home = home_override if home_override else Path.home()
    global_skill_dir = home / ".agents" / "skills" / SKILL_NAME
    status = copy_skill_bundle(global_skill_dir, overwrite=True)
    print(f"  - Global skill ({global_skill_dir}): {status}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Skill Agent bundle and thin host adapters.")
    parser.add_argument("target", nargs="?", default=".", help="Target project directory (default: current dir)")
    parser.add_argument("--adapters", default="auto", help="Adapter selection: auto | all | none | comma-separated keys")
    parser.add_argument("--no-overwrite", action="store_true", help="Keep existing adapters and skill bundle if present")
    parser.add_argument("--no-global", action="store_true", help="Skip syncing ~/.agents/skills/skill-agent")
    parser.add_argument("--global-only", action="store_true", help="Sync only ~/.agents/skills/skill-agent without writing project files")
    parser.add_argument("--clean-old", default="", help="Optional old skill slug to remove during upgrade")
    parser.add_argument("--no-memory", action="store_true", help="Skip running init_memory.py --scan")
    parser.add_argument("--install-git-hook", action="store_true", help="Install verify.py --hygiene into .git/hooks/pre-commit")
    parser.add_argument("--home", default="", help="Optional home directory override for global profile/skill sync")
    parser.add_argument("--force", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--sync-global", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    home_override = Path(args.home).resolve() if args.home else None

    if args.global_only:
        print(f"[{SKILL_NAME}] Syncing global skill bundle...")
        sync_global_dir(home_override=home_override)
        print(f"\n[{SKILL_NAME}] Done!")
        return 0

    target_project = Path(args.target).resolve()
    target_project.mkdir(parents=True, exist_ok=True)
    overwrite = not args.no_overwrite

    print(f"[{SKILL_NAME}] Installing into: {target_project}")
    if args.clean_old:
        clean_old_skill(target_project, args.clean_old.strip(), include_global=not args.no_global, home_override=home_override)

    skill_rel = f".agents/skills/{SKILL_NAME}"
    status_skill = copy_skill_bundle(target_project / skill_rel, overwrite=overwrite)
    print(f"  - Skill bundle ({skill_rel}): {status_skill}")

    try:
        adapter_keys = resolve_adapter_keys(target_project, args.adapters)
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    for key in adapter_keys:
        _, dst_rel, _ = ADAPTER_MAP[key]
        status_ad = install_adapter(target_project, key, overwrite=overwrite)
        print(f"  - Adapter ({dst_rel}): {status_ad}")

    if args.install_git_hook:
        hook_status = install_git_precommit_hook(target_project)
        print(f"  - Git hook (.git/hooks/pre-commit): {hook_status}")

    if not args.no_global:
        sync_global_dir(home_override=home_override)

    sys.stdout.flush()
    if not args.no_memory:
        init_script = SKILL_ROOT / "scripts" / "init_memory.py"
        cmd = [sys.executable, str(init_script), str(target_project), "--scan"]
        if home_override:
            cmd.extend(["--home", str(home_override)])
        subprocess.run(cmd, check=True)

    print(f"\n[{SKILL_NAME}] Done! Open a new chat session in your AI client to activate `skill-agent`.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
