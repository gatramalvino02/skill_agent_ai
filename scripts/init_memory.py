#!/usr/bin/env python3
"""
Zero-token repository scanner, git-diff line-level tracker, memory manager,
and global model profile synchronizer for Skill Agent.

Usage:
    python scripts/init_memory.py [target_repo_dir] [--scan] [--refresh-map] [--force] [--prune]
    python scripts/init_memory.py [target_repo_dir] --find <query>
    python scripts/init_memory.py [target_repo_dir] --from-git --change "..." [--reason "..."] [--verify "PASS"]
    python scripts/init_memory.py [target_repo_dir] --track --files "src/a.py:L10-L28" --change "..." [--reason "..."] [--verify "PASS"]
    python scripts/init_memory.py [target_repo_dir] --save-profile --light "..." --balanced "..." --heavy "..." [--all-models "..."]
    python scripts/init_memory.py [target_repo_dir] --archive-blueprint
    python scripts/init_memory.py [target_repo_dir] --pack [file1 file2 ...]
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

IGNORE_DIRS = {
    ".git", ".ai-memory", ".agent", ".agents", ".claude", ".cursor", ".opencode",
    ".windsurf", ".roo", ".gemini", "node_modules", "dist", "build", ".next",
    ".nuxt", ".svelte-kit", "out", "coverage", "__pycache__", ".venv", "venv",
    "env", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".idea", ".vscode",
    "vendor", "target", ".turbo", ".cache", "tmp", "logs", "_tmp_skill",
}

IGNORE_EXTS = {
    ".lock", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg",
    ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3", ".pdf", ".zip",
    ".tar", ".gz", ".pyc", ".pyo", ".map", ".min.js", ".min.css", ".wasm",
}

IGNORE_FILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb",
    "poetry.lock", "Cargo.lock", "composer.lock", ".DS_Store", "Thumbs.db",
    ".clinerules", ".roorules", ".cursorrules", ".windsurfrules", "AGENTS.md",
    "CLAUDE.md", "GEMINI.md", "copilot-instructions.md",
}

WEB_FRONTEND_DEPS = {
    "react", "next", "vue", "nuxt", "svelte", "astro", "vite",
    "tailwindcss", "@angular/core", "solid-js", "remix",
}

KEY_JS_DEPS = [
    "next", "react", "vue", "nuxt", "svelte", "astro", "vite",
    "tailwindcss", "typescript", "express", "fastify", "hono", "prisma", "drizzle-orm",
]

WEB_EXTS = {".html", ".css", ".scss", ".tsx", ".jsx", ".vue", ".svelte", ".astro"}
BACKEND_EXTS = {".py", ".go", ".rs", ".java", ".php", ".rb", ".cs", ".cpp", ".c", ".mq5", ".mq4", ".sh", ".ps1"}

MAX_SCAN_FILES = 5000
INLINE_MAP_THRESHOLD = 120
MAX_FILE_BYTES_FOR_SYMBOLS = 160_000
MAX_SYMBOLS_PER_FILE = 8

SYMBOL_PATTERNS: dict[str, re.Pattern[str]] = {
    ".py": re.compile(r"^(?:async\s+def|def|class)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".ts": re.compile(
        r"^export\s+(?:default\s+)?(?:async\s+)?(?:function|class|const|let|interface|type|enum)\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    ),
    ".tsx": re.compile(
        r"^export\s+(?:default\s+)?(?:async\s+)?(?:function|class|const|let|interface|type|enum)\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    ),
    ".js": re.compile(
        r"^(?:export\s+(?:default\s+)?(?:async\s+)?(?:function|class|const|let)|function|class)\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    ),
    ".jsx": re.compile(
        r"^(?:export\s+(?:default\s+)?(?:async\s+)?(?:function|class|const|let)|function|class)\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    ),
    ".go": re.compile(r"^func\s+(?:\([^)]*\)\s*)?([A-Za-z_][A-Za-z0-9_]*)|^type\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".rs": re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".php": re.compile(r"^(?:final\s+|abstract\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)|^\s*(?:public|protected)\s+function\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".java": re.compile(r"\b(?:class|interface|enum|record)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".cs": re.compile(r"\b(?:class|interface|struct|enum|record)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".rb": re.compile(r"^\s*(?:class|module|def)\s+([A-Za-z_][A-Za-z0-9_!?]*)", re.MULTILINE),
    ".c": re.compile(r"^(?:typedef\s+struct|struct|[A-Za-z_][A-Za-z0-9_*\s]+\s+)([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE),
    ".cpp": re.compile(r"^(?:class|struct)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".h": re.compile(r"^(?:typedef\s+struct|struct|class)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".mq4": re.compile(r"^(?:int|void|double|bool|string|datetime|class)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".mq5": re.compile(r"^(?:int|void|double|bool|string|datetime|class|struct)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE),
    ".sh": re.compile(r"^(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(\)", re.MULTILINE),
    ".ps1": re.compile(r"^\s*function\s+([A-Za-z_][A-Za-z0-9_-]*)", re.MULTILINE | re.IGNORECASE),
    ".sql": re.compile(r"CREATE\s+(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW|FUNCTION|INDEX)\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Za-z_][A-Za-z0-9_.]*)", re.MULTILINE | re.IGNORECASE),
}

TRACK_RECORD_HEADER = (
    "# Track Record (Strict Append-Only History)\n\n"
    "> PERMANENT APPEND-ONLY LOG.\n"
    "> HARD RULE: NEVER delete, edit, or truncate previous entries. Always append new entries at the BOTTOM via `init_memory.py --from-git` or `--track`.\n"
    "> Every code change MUST record exact modified files and line ranges (`file:Lstart-Lend`, `file:new`, `file:deleted`).\n"
    "> Do NOT load this entire file on routine prompts — read `CURRENT_STATE.md` instead.\n"
    "> Format: `- [YYYY-MM-DD HH:MM] | file:Lstart-Lend | what changed | why | Verify: STATUS`\n\n"
)


def inspect_file(full_path: Path) -> tuple[int, list[str]]:
    """Count file lines and extract key symbols cleanly in one read."""
    ext = full_path.suffix.lower()
    pattern = SYMBOL_PATTERNS.get(ext)
    try:
        size = full_path.stat().st_size
        if size > MAX_FILE_BYTES_FOR_SYMBOLS:
            with full_path.open("rb") as fh:
                lines = sum(1 for _ in fh)
            return lines, []
        text = full_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return 0, []

    line_count = len(text.splitlines())
    if not pattern:
        return line_count, []

    found: list[str] = []
    seen: set[str] = set()
    for match in pattern.finditer(text):
        sym = next((g for g in match.groups() if g), None)
        if sym and not sym.startswith("_") and sym not in seen:
            seen.add(sym)
            found.append(sym)
            if len(found) >= MAX_SYMBOLS_PER_FILE:
                break
    return line_count, found


def guess_role(rel_path: Path) -> str:
    name = rel_path.name.lower()
    parts = [p.lower() for p in rel_path.parts]
    ext = rel_path.suffix.lower()

    if name in ("package.json", "pyproject.toml", "requirements.txt", "cargo.toml", "go.mod", "composer.json"):
        return "Project manifest"
    if name in ("tsconfig.json", "vite.config.ts", "vite.config.js", "next.config.ts", "next.config.mjs", "next.config.js", "tailwind.config.js", "tailwind.config.ts"):
        return "Build/framework config"
    if name.startswith("readme"):
        return "Documentation"
    if name in ("dockerfile", "docker-compose.yml", "docker-compose.yaml"):
        return "Container config"
    if "test" in name or "spec" in name or any(p in ("tests", "test", "__tests__") for p in parts):
        return "Automated tests"
    if any(p in ("components", "ui") for p in parts):
        return "UI component"
    if any(p in ("pages", "app", "routes", "views") for p in parts):
        return "Route/page"
    if any(p in ("api", "controllers", "handlers", "services") for p in parts):
        return "Service/endpoint"
    if any(p in ("hooks", "composables") for p in parts):
        return "State/hook"
    if any(p in ("utils", "lib", "helpers") for p in parts):
        return "Utility"
    if any(p in ("styles", "css") for p in parts) or ext in (".css", ".scss"):
        return "Stylesheet"
    if any(p in ("models", "schemas", "types", "db", "prisma") for p in parts):
        return "Schema/types"
    if ext == ".html":
        return "HTML entry"
    if ext in (".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".php", ".rb", ".cpp", ".c", ".cs", ".mq5", ".mq4"):
        return "Source module"
    if ext in (".yml", ".yaml", ".json", ".toml", ".env.example"):
        return "Config"
    return "Project file"


def scan_repo(root: Path) -> list[Path]:
    collected: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
        for fname in sorted(filenames):
            if fname in IGNORE_FILES or fname.startswith(".env"):
                continue
            if any(fname.endswith(ext) for ext in IGNORE_EXTS):
                continue
            full = Path(dirpath) / fname
            collected.append(full.relative_to(root))
            if len(collected) >= MAX_SCAN_FILES:
                return collected
    return collected


def detect_package_manager(root: Path) -> str:
    if (root / "pnpm-lock.yaml").exists():
        return "pnpm"
    if (root / "bun.lockb").exists() or (root / "bun.lock").exists():
        return "bun"
    if (root / "yarn.lock").exists():
        return "yarn"
    return "npm"


def clean_major(raw_ver: str) -> str:
    m = re.search(r"(\d+)", str(raw_ver))
    return m.group(1) if m else str(raw_ver).strip()


def detect_profile_and_commands(
    root: Path, files: list[Path]
) -> tuple[str, list[str], dict[str, str], dict[str, list[list[str]]]]:
    if not files:
        return (
            "new-project (greenfield)",
            ["Empty/New repo"],
            {
                "tier0": "TBD after scaffold",
                "tier1": "TBD after scaffold",
                "tier2": "TBD after scaffold",
            },
            {"tier0": [], "tier1": [], "tier2": []},
        )

    pinned: list[str] = []
    has_web = False
    has_backend = False
    specs: dict[str, list[list[str]]] = {"tier0": [], "tier1": [], "tier2": []}

    pkg_file = root / "package.json"
    if pkg_file.exists():
        pm = detect_package_manager(root)
        run_prefix = [pm, "run"] if pm == "npm" else [pm]
        npx_bin = "bunx" if pm == "bun" else "npx"
        try:
            pkg = json.loads(pkg_file.read_text(encoding="utf-8", errors="ignore"))
            deps: dict[str, str] = {}
            deps.update(pkg.get("dependencies", {}))
            deps.update(pkg.get("devDependencies", {}))
            scripts = pkg.get("scripts", {})

            if set(deps.keys()) & WEB_FRONTEND_DEPS:
                has_web = True
            elif deps:
                has_backend = True

            for dep in KEY_JS_DEPS:
                if dep in deps:
                    pinned.append(f"{dep}@{clean_major(deps[dep])}.x")

            if "typecheck" in scripts:
                specs["tier0"].append(run_prefix + ["typecheck"])
            elif "typescript" in deps:
                specs["tier0"].append([npx_bin, "tsc", "--noEmit", "--incremental"])
            if "lint" in scripts:
                specs["tier0"].append(run_prefix + ["lint"])

            if "vitest" in deps:
                specs["tier1"].append([npx_bin, "vitest", "run", "<target>", "--bail", "1", "--silent"])
            elif "jest" in deps:
                specs["tier1"].append([npx_bin, "jest", "--findRelatedTests", "<target>", "--bail", "--watchAll=false", "--silent"])
            elif "test" in scripts:
                specs["tier1"].append(run_prefix + ["test"])

            if "build" in scripts:
                specs["tier2"].append(run_prefix + ["build"])
        except Exception:
            pinned.append("node")

    pyproject = root / "pyproject.toml"
    req_txt = root / "requirements.txt"
    has_py_tests = any("test" in f.name.lower() and f.suffix.lower() == ".py" for f in files)
    if pyproject.exists() or req_txt.exists() or any(f.suffix.lower() == ".py" for f in files):
        has_backend = True
        if "python" not in pinned:
            pinned.append("python")
        if not specs["tier0"]:
            specs["tier0"].append(["python", "-m", "compileall", "-q", "."])
        if not specs["tier1"] and has_py_tests:
            specs["tier1"].append(["python", "-m", "unittest", "discover", "-s", "tests", "-v"])
        if not specs["tier2"] and has_py_tests:
            specs["tier2"].append(["python", "-m", "unittest", "discover", "-v"])

    go_mod = root / "go.mod"
    if go_mod.exists():
        has_backend = True
        go_text = go_mod.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"^go\s+([0-9.]+)", go_text, re.MULTILINE)
        pinned.append(f"go@{m.group(1)}" if m else "go")
        if not specs["tier0"]:
            specs["tier0"].append(["go", "vet", "./..."])
        if not specs["tier1"]:
            specs["tier1"].append(["go", "test", "./<pkg>", "-failfast"])
        if not specs["tier2"]:
            specs["tier2"].append(["go", "test", "./..."])
            specs["tier2"].append(["go", "build", "./..."])

    if (root / "Cargo.toml").exists():
        has_backend = True
        pinned.append("rust")
        if not specs["tier0"]:
            specs["tier0"].append(["cargo", "check", "--quiet"])
        if not specs["tier1"]:
            specs["tier1"].append(["cargo", "test", "<target>"])
        if not specs["tier2"]:
            specs["tier2"].append(["cargo", "test"])
            specs["tier2"].append(["cargo", "build"])

    if (root / "composer.json").exists():
        has_backend = True
        pinned.append("php")

    exts = {f.suffix.lower() for f in files}
    if exts & WEB_EXTS:
        has_web = True
    if exts & BACKEND_EXTS:
        has_backend = True

    if has_web and has_backend:
        mode = "fullstack"
    elif has_web:
        mode = "web"
    elif has_backend:
        mode = "non-web"
    else:
        mode = "auto"

    display_cmds: dict[str, str] = {}
    for tier_key in ("tier0", "tier1", "tier2"):
        tier_specs = specs[tier_key]
        if tier_specs:
            display_cmds[tier_key] = " ; ".join(" ".join(argv) for argv in tier_specs)
        else:
            display_cmds[tier_key] = "Detect on first run"

    return mode, (pinned or ["General project"]), display_cmds, specs


def write_if_needed(path: Path, content: str, force: bool) -> str:
    existed = path.exists()
    if existed and not force:
        return "SKIPPED (exists)"
    path.write_text(content, encoding="utf-8")
    return "UPDATED" if existed else "CREATED"


def _global_profile_path(home_override: Path | None = None) -> Path:
    home = home_override if home_override else Path.home()
    return home / ".agents" / "skills" / "skill-agent" / "MODEL_PROFILES.md"


def parse_global_profile(home_override: Path | None = None) -> dict[str, str]:
    path = _global_profile_path(home_override)
    if not path.exists():
        return {}
    data: dict[str, str] = {}
    for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^- \*\*(Environment|Light Tier|Balanced Tier|Heavy Tier|All Available Models)\*\*:\s*(.+)$", ln.strip())
        if m:
            data[m.group(1)] = m.group(2).strip()
    return data


def save_model_profile(
    repo_root: Path,
    light: str,
    balanced: str,
    heavy: str,
    all_models: str,
    environment: str,
    home_override: Path | None = None,
) -> tuple[Path, Path]:
    """Save model roster to global MODEL_PROFILES.md and update project RULES_LOCK.md."""
    global_path = _global_profile_path(home_override)
    global_path.parent.mkdir(parents=True, exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    roster_lines = [
        f"- **Environment**: `{environment}`",
        f"- **Light Tier**: {light}",
        f"- **Balanced Tier**: {balanced}",
        f"- **Heavy Tier**: {heavy}",
        f"- **All Available Models**: {all_models or f'{light}, {balanced}, {heavy}'}",
    ]
    global_content = (
        "# Global Model & Thinking Profiles\n\n"
        f"> Updated {now_str}. Inherited automatically by new projects in `.ai-memory/RULES_LOCK.md`.\n\n"
        "## Locked Model Inventory\n\n"
        + "\n".join(roster_lines)
        + "\n"
    )
    global_path.write_text(global_content, encoding="utf-8")

    mem_dir = repo_root / ".ai-memory"
    mem_dir.mkdir(parents=True, exist_ok=True)
    rules_path = mem_dir / "RULES_LOCK.md"
    if not rules_path.exists():
        rules_path.write_text(
            "# Rules Lock (Hard Invariants)\n\n"
            "> Standing user rules, locked model roster, and codebase invariants.\n\n"
            "## Locked Model Inventory\n\n"
            + "\n".join(roster_lines)
            + "\n\n## Stack & Conventions\n\n"
            "- Follow existing folder structure, formatting, and naming conventions in this repo.\n\n"
            "## User Rules\n\n"
            "<!-- Add permanent project rules here -->\n",
            encoding="utf-8",
        )
    else:
        raw = rules_path.read_text(encoding="utf-8", errors="ignore")
        new_block = "## Locked Model Inventory\n\n" + "\n".join(roster_lines) + "\n"
        pattern = re.compile(r"## Locked Model Inventory\n.*?(?=\n## |\Z)", re.DOTALL)
        if pattern.search(raw):
            updated = pattern.sub(new_block.rstrip(), raw, count=1)
        else:
            updated = raw.rstrip() + "\n\n" + new_block
        rules_path.write_text(updated.rstrip() + "\n", encoding="utf-8")
    return global_path, rules_path


def _update_current_state_recent(mem_dir: Path, summary_line: str) -> None:
    state_path = mem_dir / "CURRENT_STATE.md"
    if not state_path.exists():
        return
    lines = state_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    out: list[str] = []
    recent: list[str] = []
    in_recent = False
    found_recent = False
    for ln in lines:
        if ln.startswith("## Recent Changes"):
            in_recent = True
            found_recent = True
            out.append(ln)
            continue
        if in_recent and ln.startswith("## "):
            in_recent = False
            recent.append(summary_line)
            out.append("")
            out.extend(recent[-3:])
            out.append("")
            out.append(ln)
            continue
        if in_recent:
            if ln.strip().startswith("- "):
                recent.append(ln)
            continue
        out.append(ln)

    if in_recent:
        recent.append(summary_line)
        out.append("")
        out.extend(recent[-3:])

    if not found_recent:
        out.extend(["", "## Recent Changes (Last 3 Only)", "", summary_line])

    state_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    prune_memory(mem_dir)


def append_track_record(
    mem_dir: Path,
    files_spec: str,
    change: str,
    reason: str,
    verify: str,
    update_state: bool = False,
) -> str:
    """Strictly append a single line-level record at the bottom of TRACK_RECORD.md."""
    mem_dir.mkdir(parents=True, exist_ok=True)
    track_path = mem_dir / "TRACK_RECORD.md"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    def clean_field(val: str) -> str:
        return " ".join(val.replace("|", "/").splitlines()).strip()

    clean_files = clean_field(files_spec)
    clean_change = clean_field(change)
    clean_reason = clean_field(reason)
    clean_verify = clean_field(verify)

    entry = f"- [{now_str}] | `{clean_files}` | {clean_change} | {clean_reason} | Verify: {clean_verify}\n"

    if not track_path.exists():
        track_path.write_text(TRACK_RECORD_HEADER + entry, encoding="utf-8")
        status = "CREATED"
    else:
        needs_newline = False
        if track_path.stat().st_size > 0:
            with track_path.open("rb") as rf:
                rf.seek(-1, os.SEEK_END)
                needs_newline = rf.read(1) != b"\n"
        with track_path.open("a", encoding="utf-8") as fh:
            if needs_newline:
                fh.write("\n")
            fh.write(entry)
        status = "APPENDED (history preserved)"

    if update_state:
        _update_current_state_recent(mem_dir, f"- [{now_str}] {clean_change} (`{clean_files}`, {clean_verify})")
    return status


def _parse_git_diff_ranges(diff_text: str) -> dict[str, list[str]]:
    """Parse git diff -U0 output into exact file:Lstart-Lend / :new / :deleted tags."""
    file_ranges: dict[str, list[str]] = {}
    current_old = ""
    current_new = ""
    is_new = False
    is_deleted = False

    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_old = ""
            current_new = ""
            is_new = False
            is_deleted = False
            continue
        if line.startswith("new file mode"):
            is_new = True
            continue
        if line.startswith("deleted file mode"):
            is_deleted = True
            continue
        if line.startswith("--- "):
            p = line[4:].strip()
            if p.startswith("a/"):
                current_old = p[2:]
            continue
        if line.startswith("+++ "):
            p = line[4:].strip()
            if p == "/dev/null":
                is_deleted = True
            elif p.startswith("b/"):
                current_new = p[2:]
            target = current_new or current_old
            if not target or target.startswith(".ai-memory/") or target.startswith(".agents/"):
                continue
            if is_new:
                file_ranges[target] = ["new"]
            elif is_deleted:
                file_ranges[target] = ["deleted"]
            else:
                file_ranges.setdefault(target, [])
            continue
        if line.startswith("@@ "):
            target = current_new or current_old
            if not target or target.startswith(".ai-memory/") or target.startswith(".agents/"):
                continue
            if is_new or is_deleted:
                continue
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            if not m:
                continue
            start = int(m.group(1))
            count = int(m.group(2)) if m.group(2) is not None else 1
            if count <= 1:
                tag = f"L{start}"
            else:
                tag = f"L{start}-L{start + count - 1}"
            file_ranges.setdefault(target, []).append(tag)
    return file_ranges


def collect_git_files_spec(repo_root: Path) -> str:
    """Inspect git working tree & staged changes to extract exact modified files and lines."""
    has_head = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        cwd=str(repo_root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode == 0

    diff_outputs: list[str] = []
    if has_head:
        res = subprocess.run(
            ["git", "diff", "--unified=0", "HEAD"],
            cwd=str(repo_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        diff_outputs.append(res.stdout)
    else:
        for cmd in (["git", "diff", "--cached", "--unified=0"], ["git", "diff", "--unified=0"]):
            res = subprocess.run(
                cmd,
                cwd=str(repo_root),
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            diff_outputs.append(res.stdout)

    merged: dict[str, list[str]] = {}
    for out in diff_outputs:
        parsed = _parse_git_diff_ranges(out)
        for fpath, tags in parsed.items():
            if tags in (["new"], ["deleted"]):
                merged[fpath] = tags
            else:
                existing = merged.setdefault(fpath, [])
                for t in tags:
                    if t not in existing:
                        existing.append(t)

    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=str(repo_root),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    for rel in untracked.stdout.splitlines():
        rel_clean = rel.strip().replace("\\", "/")
        if not rel_clean or rel_clean.startswith(".ai-memory/") or rel_clean.startswith(".agents/"):
            continue
        merged.setdefault(rel_clean, ["new"])

    specs: list[str] = []
    for fpath in sorted(merged.keys()):
        tags = merged[fpath]
        if tags == ["new"]:
            specs.append(f"{fpath}:new")
        elif tags == ["deleted"]:
            specs.append(f"{fpath}:deleted")
        elif tags:
            specs.append(f"{fpath}:{','.join(tags[:4])}")
        else:
            specs.append(fpath)
    return ", ".join(specs)


def prune_memory(mem_dir: Path, max_active_mistakes: int = 30) -> list[str]:
    """Compact CURRENT_STATE.md (<=30 lines) safely and graduate excess MISTAKES.md rules."""
    notes: list[str] = []
    state_path = mem_dir / "CURRENT_STATE.md"
    if state_path.exists():
        raw_lines = state_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        if len(raw_lines) > 30:
            active_lines: list[str] = []
            recent_bullets: list[str] = []
            next_lines: list[str] = []
            section = "header"
            for ln in raw_lines:
                if ln.startswith("## Active Task State"):
                    section = "active"
                    active_lines.append(ln)
                elif ln.startswith("## Recent Changes"):
                    section = "recent"
                elif ln.startswith("## Next Logical Step"):
                    section = "next"
                    next_lines.append(ln)
                elif section == "recent":
                    if ln.strip().startswith("- "):
                        recent_bullets.append(ln)
                elif section == "next":
                    if ln.strip():
                        next_lines.append(ln)
                else:
                    if ln.strip() or (active_lines and active_lines[-1].strip()):
                        active_lines.append(ln)

            header_and_active = [ln for ln in active_lines if not ln.startswith("> ")]
            recent_block = ["## Recent Changes (Last 3 Only)"] + recent_bullets[-3:]
            next_block = next_lines[:3] if next_lines else ["## Next Logical Step"]

            # Reserve lines for recent_block and next_block so Next Logical Step is never dropped.
            max_active = max(8, 30 - len(recent_block) - len(next_block) - 2)
            trimmed_active = header_and_active[:max_active]
            rebuilt = trimmed_active + [""] + recent_block + [""] + next_block
            state_path.write_text("\n".join(rebuilt[:30]) + "\n", encoding="utf-8")
            notes.append(f"CURRENT_STATE.md compacted ({len(raw_lines)} -> {min(len(rebuilt), 30)} lines)")

    mistakes_path = mem_dir / "MISTAKES.md"
    if mistakes_path.exists():
        lines = mistakes_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        seen: set[str] = set()
        header_lines: list[str] = []
        rule_lines: list[str] = []
        removed_dups = 0
        for ln in lines:
            if ln.strip().startswith("- "):
                key = ln.strip().lower()
                if key in seen:
                    removed_dups += 1
                    continue
                seen.add(key)
                rule_lines.append(ln)
            else:
                header_lines.append(ln)

        graduated: list[str] = []
        if len(rule_lines) > max_active_mistakes:
            overflow = len(rule_lines) - max_active_mistakes
            graduated = rule_lines[:overflow]
            rule_lines = rule_lines[overflow:]
            archive_dir = mem_dir / "archive"
            archive_dir.mkdir(parents=True, exist_ok=True)
            archive_file = archive_dir / "MISTAKES_ARCHIVE.md"
            if not archive_file.exists():
                archive_file.write_text("# Graduated Mistakes Archive\n\n", encoding="utf-8")
            with archive_file.open("a", encoding="utf-8") as fh:
                for g in graduated:
                    fh.write(g + "\n")

        if removed_dups or graduated:
            while header_lines and not header_lines[-1].strip():
                header_lines.pop()
            final_mistakes = header_lines + [""] + rule_lines
            mistakes_path.write_text("\n".join(final_mistakes) + "\n", encoding="utf-8")
            if removed_dups:
                notes.append(f"MISTAKES.md deduplicated (-{removed_dups} duplicates)")
            if graduated:
                notes.append(f"MISTAKES.md graduated {len(graduated)} older rules to archive/MISTAKES_ARCHIVE.md")
    return notes


def archive_blueprint(mem_dir: Path) -> str:
    bp_path = mem_dir / "BLUEPRINT.md"
    if not bp_path.exists():
        return "No BLUEPRINT.md found"
    archive_dir = mem_dir / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = archive_dir / f"BLUEPRINT_{stamp}.md"
    dest.write_text(bp_path.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")

    clean_template = (
        "# Project Blueprint (Execution Plan)\n\n"
        "> Structural plan created before coding new projects, websites, or multi-step features.\n"
        "> Default execution (`tier-transition`): runs consecutive steps of the same `Tier` continuously after `gas`; pauses ONLY when transitioning to a different `Tier` (or runs all remaining steps when user says `jalankan sekaligus` / `run all`).\n\n"
        "## Overview\n\n"
        "- **Goal**: \n"
        "- **Mode & Stack**: \n"
        "- **Architecture Notes**: \n\n"
        "## Ordered Steps\n\n"
        "<!-- Format: - [ ] **Step 1**: [Title] | Files: `path/file` | Tier: RINGAN/SEDANG/BERAT | Done: [Criteria] -->\n"
    )
    bp_path.write_text(clean_template, encoding="utf-8")
    return f"Archived to {dest.relative_to(mem_dir.parent).as_posix()}"


def _priority_rank(entry: dict) -> tuple[int, str]:
    role = entry["role"]
    if role == "Project manifest":
        return (0, entry["path"])
    if role in ("Build/framework config", "Container config"):
        return (1, entry["path"])
    if role in ("Schema/types", "Route/page", "Service/endpoint"):
        return (2, entry["path"])
    if role == "Documentation":
        return (3, entry["path"])
    return (4, entry["path"])


def run_stage1_scan(
    repo_root: Path,
    force: bool,
    refresh_map: bool,
    do_prune: bool,
    home_override: Path | None = None,
) -> None:
    mem_dir = repo_root / ".ai-memory"
    mem_dir.mkdir(parents=True, exist_ok=True)

    scanned = scan_repo(repo_root)
    detected_mode, pinned_versions, fast_cmds, command_specs = detect_profile_and_commands(repo_root, scanned)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    file_entries: list[dict] = []
    for rel in scanned:
        posix = rel.as_posix()
        role = guess_role(rel)
        line_count, syms = inspect_file(repo_root / rel)
        file_entries.append({
            "path": posix,
            "lines": line_count,
            "role": role,
            "symbols": syms,
        })

    # Write machine-readable index used by --find and verify.py
    index_data = {
        "scanned_at": now_str,
        "detected_mode": detected_mode,
        "pinned_versions": pinned_versions,
        "command_specs": command_specs,
        "files": file_entries,
    }
    (mem_dir / ".map_index.json").write_text(json.dumps(index_data, indent=2), encoding="utf-8")

    map_lines = [
        "# Codebase Map",
        "",
        f"> Scanned on {now_str} via `scripts/init_memory.py --scan` ({len(file_entries)} files, 0 AI tokens).",
        "> Format: `path/to/file` (NL) - Role | Key exports/symbols",
        "",
        "## Project Profile",
        "",
        f"- **Detected Mode**: `{detected_mode}`",
        f"- **Pinned Major Versions**: {', '.join(pinned_versions)}",
        "",
        "## Cached Fast Commands",
        "",
        f"- **Tier 0 (Static)**: `{fast_cmds['tier0']}`",
        f"- **Tier 1 (Delta Test)**: `{fast_cmds['tier1']}`",
        f"- **Tier 2 (Full Pipeline)**: `{fast_cmds['tier2']}`",
        "",
    ]

    if not file_entries:
        map_lines.extend([
            "## Indexed Files",
            "",
            "<!-- New project detected. Agent updates rows incrementally on first edit. -->",
        ])
    elif len(file_entries) <= INLINE_MAP_THRESHOLD:
        map_lines.extend(["## Indexed Files", ""])
        for entry in file_entries:
            sym_part = f" | `{', '.join(entry['symbols'])}`" if entry["symbols"] else ""
            map_lines.append(f"- `{entry['path']}` ({entry['lines']}L) - {entry['role']}{sym_part}")
    else:
        dir_stats: dict[str, dict] = defaultdict(lambda: {"count": 0, "lines": 0, "roles": set()})
        for entry in file_entries:
            parent = Path(entry["path"]).parent.as_posix()
            top = "." if parent == "." else parent.split("/")[0]
            dir_stats[top]["count"] += 1
            dir_stats[top]["lines"] += entry["lines"]
            dir_stats[top]["roles"].add(entry["role"])

        map_lines.extend([
            f"## Directory Overview ({len(file_entries)} files total — query details with `init_memory.py . --find <keyword>`)",
            "",
        ])
        for dname in sorted(dir_stats.keys()):
            st = dir_stats[dname]
            roles_str = ", ".join(sorted(st["roles"])[:4])
            map_lines.append(f"- `{dname}/` ({st['count']} files, {st['lines']}L) - {roles_str}")

        map_lines.extend(["", "## Key Entrypoints & Priority Files", ""])
        for entry in sorted(file_entries, key=_priority_rank)[:50]:
            sym_part = f" | `{', '.join(entry['symbols'])}`" if entry["symbols"] else ""
            map_lines.append(f"- `{entry['path']}` ({entry['lines']}L) - {entry['role']}{sym_part}")

    map_content = "\n".join(map_lines) + "\n"

    current_state_content = (
        "# Current State & Session Handoff\n\n"
        "> Active task snapshot (keep <=30 lines so sessions resume cleanly without reading full TRACK_RECORD.md).\n\n"
        "## Active Task State\n\n"
        "- **Status**: `IDLE`\n"
        "- **Surface**: `INTERACTIVE`\n"
        "- **Active Model & Thinking**: `unset`\n"
        "- **Task Tier**: `none`\n"
        "- **Recommended Model & Thinking**: `none`\n"
        "- **Blueprint Progress**: `none`\n"
        "- **Goal**: \n"
        "- **Key Decisions / Constraints**: \n"
        "- **Target Files**: \n"
        "- **Done Criteria**: \n"
        "- **Rejected / Failed Approaches**: none\n\n"
        "## Recent Changes (Last 3 Only)\n\n"
        f"- [{now_str}] Initialized `.ai-memory/` ({len(file_entries)} files indexed, mode: `{detected_mode}`).\n\n"
        "## Next Logical Step\n\n"
        "<!-- Optional 1-line handoff note -->\n"
    )

    blueprint_content = (
        "# Project Blueprint (Execution Plan)\n\n"
        "> Structural plan created before coding new projects, websites, or multi-step features.\n"
        "> Default execution (`tier-transition`): runs consecutive steps of the same `Tier` continuously after `gas`; pauses ONLY when transitioning to a different `Tier` (or runs all remaining steps when user says `jalankan sekaligus` / `run all`).\n\n"
        "## Overview\n\n"
        "- **Goal**: \n"
        "- **Mode & Stack**: \n"
        "- **Architecture Notes**: \n\n"
        "## Ordered Steps\n\n"
        "<!-- Format: - [ ] **Step 1**: [Title] | Files: `path/file` | Tier: RINGAN/SEDANG/BERAT | Done: [Criteria] -->\n"
    )

    global_roster = parse_global_profile(home_override)
    env_val = global_roster.get("Environment", "`universal`")
    light_val = global_roster.get("Light Tier", "`unset` *(Thinking: unset)*")
    bal_val = global_roster.get("Balanced Tier", "`unset` *(Thinking: unset)*")
    heavy_val = global_roster.get("Heavy Tier", "`unset` *(Thinking: unset)*")
    all_val = global_roster.get("All Available Models", "`unset`")

    rules_content = (
        "# Rules Lock (Hard Invariants)\n\n"
        "> Standing user rules, locked model roster, and codebase invariants.\n\n"
        "## Locked Model Inventory\n\n"
        f"- **Environment**: {env_val}\n"
        f"- **Light Tier**: {light_val}\n"
        f"- **Balanced Tier**: {bal_val}\n"
        f"- **Heavy Tier**: {heavy_val}\n"
        f"- **All Available Models**: {all_val}\n\n"
        "## Stack & Conventions\n\n"
        f"- Detected project mode: `{detected_mode}` ({', '.join(pinned_versions)}).\n"
        "- Follow existing folder structure, formatting, and naming conventions in this repo.\n"
        "- Obey installed major dependency versions listed in `CODEBASE_MAP.md`.\n"
        "- Do not add third-party dependencies without clear justification or user approval.\n\n"
        "## User Rules\n\n"
        "<!-- Add permanent project rules here -->\n"
    )

    mistakes_content = (
        "# Mistakes & Learned Rules\n\n"
        "> Permanent rules captured from user corrections and resolved regressions.\n"
        "> Keep concise (1 line per rule, max 30 active rules; older rules graduate via --prune).\n\n"
        "<!-- Example: - Never replace native fetch with axios in this project. -->\n"
    )

    decisions_content = (
        "# Architecture Decisions (ADR Log)\n\n"
        "> Concise log of permanent architectural, schema, and library choices.\n"
        "> Format: `- [YYYY-MM-DD] **Decision**: Choice | Reason: ... | Alternatives Rejected: ...`\n"
    )

    track_record_path = mem_dir / "TRACK_RECORD.md"
    if not track_record_path.exists():
        s_track = append_track_record(
            mem_dir,
            ".ai-memory/*:new",
            f"Stage 1 scan initialized memory ({len(file_entries)} files, mode: {detected_mode})",
            "Repo bootstrap",
            "PASS",
        )
    elif refresh_map or force:
        s_track = append_track_record(
            mem_dir,
            ".ai-memory/CODEBASE_MAP.md:refresh",
            f"Stage 1 refreshed repo map ({len(file_entries)} files, mode: {detected_mode})",
            "Map sync",
            "PASS",
        )
    else:
        s_track = "PRESERVED (append-only)"

    s_map = write_if_needed(mem_dir / "CODEBASE_MAP.md", map_content, force or refresh_map)
    s_state = write_if_needed(mem_dir / "CURRENT_STATE.md", current_state_content, force)
    s_blueprint = write_if_needed(mem_dir / "BLUEPRINT.md", blueprint_content, force)
    s_rules = write_if_needed(mem_dir / "RULES_LOCK.md", rules_content, force)
    s_mistakes = write_if_needed(mem_dir / "MISTAKES.md", mistakes_content, force)
    s_decisions = write_if_needed(mem_dir / "DECISIONS.md", decisions_content, force)

    print(f"[skill-agent] Stage 1 Memory Scan ready at: {mem_dir}")
    print(f"  - Detected Mode    : {detected_mode} ({', '.join(pinned_versions)})")
    print(f"  - CODEBASE_MAP.md  : {s_map} ({len(file_entries)} files indexed)")
    print(f"  - CURRENT_STATE.md : {s_state}")
    print(f"  - BLUEPRINT.md     : {s_blueprint}")
    print(f"  - RULES_LOCK.md    : {s_rules}" + (" (synced global profile)" if global_roster else ""))
    print(f"  - MISTAKES.md      : {s_mistakes}")
    print(f"  - DECISIONS.md     : {s_decisions}")
    print(f"  - TRACK_RECORD.md  : {s_track}")
    if do_prune:
        prune_notes = prune_memory(mem_dir)
        for note in (prune_notes or ["Memory already compact (TRACK_RECORD.md untouched)"]):
            print(f"  - Prune            : {note}")


def find_in_index(repo_root: Path, query: str) -> int:
    index_path = repo_root / ".ai-memory" / ".map_index.json"
    entries: list[dict] = []
    if index_path.exists():
        try:
            entries = json.loads(index_path.read_text(encoding="utf-8", errors="ignore")).get("files", [])
        except Exception:
            entries = []
    if not entries:
        for rel in scan_repo(repo_root):
            lc, syms = inspect_file(repo_root / rel)
            entries.append({"path": rel.as_posix(), "lines": lc, "role": guess_role(rel), "symbols": syms})

    q = query.strip().lower()
    matches: list[tuple[int, dict]] = []
    for entry in entries:
        p = entry["path"].lower()
        r = entry["role"].lower()
        syms = [s.lower() for s in entry.get("symbols", [])]
        score = 0
        if q in Path(p).name:
            score += 4
        if q in p:
            score += 2
        if any(q in s for s in syms):
            score += 3
        if q in r:
            score += 1
        if score > 0:
            matches.append((score, entry))

    matches.sort(key=lambda item: (-item[0], item[1]["path"]))
    if not matches:
        print(f"[skill-agent] No indexed matches for '{query}'.")
        return 0
    print(f"[skill-agent] Matches for '{query}' ({len(matches)} total, showing top {min(len(matches), 25)}):")
    for _, entry in matches[:25]:
        sym_part = f" | `{', '.join(entry['symbols'])}`" if entry.get("symbols") else ""
        print(f"  - `{entry['path']}` ({entry['lines']}L) - {entry['role']}{sym_part}")
    return 0


def find_in_history(repo_root: Path, query: str) -> int:
    """Search append-only TRACK_RECORD.md entries without reading the full file into AI context."""
    tr_path = repo_root / ".ai-memory" / "TRACK_RECORD.md"
    if not tr_path.exists():
        print("[skill-agent] No TRACK_RECORD.md found yet.")
        return 0
    q = query.strip().lower()
    hits: list[str] = []
    for ln in tr_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = ln.strip()
        if not (s.startswith("- [") or (s.startswith("|") and not s.startswith("| Timestamp") and not s.startswith("| :---"))):
            continue
        if q in s.lower():
            hits.append(s)
    if not hits:
        print(f"[skill-agent] No history matches for '{query}'.")
        return 0
    recent = hits[-20:]
    print(f"[skill-agent] History matches for '{query}' ({len(hits)} total, showing latest {len(recent)}):")
    for item in recent:
        print(f"  {item}")
    return 0


def build_context_pack(repo_root: Path, files: list[str]) -> int:
    mem_dir = repo_root / ".ai-memory"
    sections = ["# Skill Agent Context Packet", ""]
    for name in ("CURRENT_STATE.md", "RULES_LOCK.md", "MISTAKES.md"):
        p = mem_dir / name
        if p.exists():
            sections.append(f"## {name}\n\n{p.read_text(encoding='utf-8', errors='ignore').strip()}\n")

    for rel in files:
        fp = (repo_root / rel).resolve()
        if fp.is_file():
            lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
            preview = "\n".join(f"{i}: {ln}" for i, ln in enumerate(lines[:180], start=1))
            truncated = f"\n... ({len(lines) - 180} more lines)" if len(lines) > 180 else ""
            sections.append(f"## File: {rel} ({len(lines)}L)\n\n```text\n{preview}{truncated}\n```\n")
    print("\n".join(sections))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Repository scanner, git-diff line-level tracker, and memory manager for Skill Agent."
    )
    parser.add_argument("target", nargs="?", default=".", help="Target repository directory (default: current dir)")
    parser.add_argument("--scan", action="store_true", help="Scan repo folders/files into CODEBASE_MAP.md")
    parser.add_argument("--find", default="", help="Search indexed files and symbols")
    parser.add_argument("--find-history", default="", help="Search TRACK_RECORD.md history entries")
    parser.add_argument("--from-git", action="store_true", help="Parse git diff -U0 to append exact line ranges to TRACK_RECORD.md")
    parser.add_argument("--track", action="store_true", help="Append line-level edit record to TRACK_RECORD.md manually")
    parser.add_argument("--files", default="", help="Changed files with line numbers, e.g. 'src/app.py:L10-L35'")
    parser.add_argument("--change", default="", help="Concise summary of what changed")
    parser.add_argument("--reason", default="Task edit", help="Why the change was made")
    parser.add_argument("--verify", default="PASS", help="Verification status/command")
    parser.add_argument("--force", action="store_true", help="Overwrite non-history memory files during scan")
    parser.add_argument("--refresh-map", action="store_true", help="Refresh CODEBASE_MAP.md during scan")
    parser.add_argument("--prune", action="store_true", help="Compact CURRENT_STATE.md and graduate excess MISTAKES.md rules")
    parser.add_argument("--archive-blueprint", action="store_true", help="Archive completed BLUEPRINT.md and reset template")
    parser.add_argument("--save-profile", action="store_true", help="Save locked model inventory globally and locally")
    parser.add_argument("--light", default="unset", help="Light tier model + thinking description")
    parser.add_argument("--balanced", default="unset", help="Balanced tier model + thinking description")
    parser.add_argument("--heavy", default="unset", help="Heavy tier model + thinking description")
    parser.add_argument("--all-models", default="", help="Full available model list")
    parser.add_argument("--environment", default="universal", help="Active AI client label")
    parser.add_argument("--home", default="", help="Optional home directory override for global profile path")
    parser.add_argument("--pack", nargs="*", default=None, help="Emit compact copy-paste context packet for given files")
    args = parser.parse_args()

    repo_root = Path(args.target).resolve()
    mem_dir = repo_root / ".ai-memory"
    home_override = Path(args.home).resolve() if args.home else None

    if args.find.strip():
        return find_in_index(repo_root, args.find)

    if args.find_history.strip():
        return find_in_history(repo_root, args.find_history)

    if args.save_profile:
        g_path, r_path = save_model_profile(
            repo_root,
            args.light,
            args.balanced,
            args.heavy,
            args.all_models,
            args.environment,
            home_override=home_override,
        )
        print(f"[skill-agent] Saved model profile: {g_path} & {r_path}")
        return 0

    if args.archive_blueprint:
        msg = archive_blueprint(mem_dir)
        print(f"[skill-agent] Blueprint: {msg}")
        return 0

    if args.pack is not None:
        return build_context_pack(repo_root, args.pack)

    if args.from_git:
        if not args.change.strip():
            parser.error("--from-git requires --change")
        files_spec = collect_git_files_spec(repo_root)
        if not files_spec:
            print("[skill-agent] No modified workspace files detected in git diff; TRACK_RECORD.md unchanged.")
            return 0
        status = append_track_record(mem_dir, files_spec, args.change, args.reason, args.verify, update_state=True)
        print(f"[skill-agent] Git Track Record ({files_spec}): {status}")
        return 0

    if args.track:
        if not args.files.strip() or not args.change.strip():
            parser.error("--track requires --files (e.g. 'app.py:L10-L24') and --change")
        status = append_track_record(mem_dir, args.files, args.change, args.reason, args.verify, update_state=True)
        print(f"[skill-agent] Track Record ({mem_dir / 'TRACK_RECORD.md'}): {status}")
        return 0

    if args.prune and not args.scan and not args.refresh_map and not args.force:
        notes = prune_memory(mem_dir)
        for note in (notes or ["Memory already compact (TRACK_RECORD.md untouched)"]):
            print(f"[skill-agent] Prune: {note}")
        return 0

    run_stage1_scan(
        repo_root,
        force=args.force,
        refresh_map=args.refresh_map,
        do_prune=args.prune,
        home_override=home_override,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
