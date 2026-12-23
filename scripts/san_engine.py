#!/usr/bin/env python3
"""
Skill Agent Engine (san_engine.py)
Zero-dependency Python 3 stdlib toolkit for:
  1. Near-zero-token parallel & detached background command execution (RTK-style compression)
  2. Persistent .ai-records/ initialization & atomic single-call logging
  3. Screenshot model inventory persistence (project + global sync)
  4. Cross-folder multi-skill discovery & federation indexing
  5. Token savings telemetry
"""

from __future__ import annotations

import argparse
import ast
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from contextlib import suppress
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

IS_WINDOWS = os.name == "nt"

SECRET_PATTERNS = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ("OpenAI/API Key Prefix", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    (
        "Hardcoded Secret Literal",
        re.compile(
            r"""(?i)\b(?:api_key|apikey|secret_key|client_secret|access_token|auth_token|private_key)\b\s*[:=]\s*["'][^"'\s]{10,}["']"""
        ),
    ),
]
DEBUG_PATTERNS = [
    ("Leftover console.log", re.compile(r"\bconsole\.log\s*\(")),
    ("Leftover debugger", re.compile(r"(?:^|;)\s*debugger\s*;?(?:\s*(?://|/\*).*)?$")),
    ("Leftover Python debugger", re.compile(r"\b(?:breakpoint\s*\(|pdb\.set_trace\s*\()")),
]
PLACEHOLDER_PATTERNS = [
    ("Unresolved TODO/FIXME", re.compile(r"\b(?:TODO|FIXME)\b(?:\s*[:(]|\s+[A-Za-z])")),
    ("Placeholder Copy", re.compile(r"\b(?:Lorem\s+ipsum|John\s+Doe|Acme\s+Corp)\b", re.IGNORECASE)),
    ("Empty Catch/Except", re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}|\bexcept(?:\s+[A-Za-z0-9_., ()]+)?:\s*pass\b")),
]

ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
NOISE_LINE_RE = re.compile(
    r"^(\s*|"
    r"\[[=\-#>\.\s]+\]\s*\d*%?.*|"
    r"(?:PASS|ok|✓|✔|PASSED)\s+\S+.*|"
    r"\.{3,}|"
    r"npm warn .*|"
    r"Downloading .*|"
    r"Progress: .*)$",
    re.IGNORECASE,
)
ERROR_SIGNAL_RE = re.compile(
    r"(error|exception|traceback|fail|failed|fatal|panic|assert|syntaxerror|"
    r"typeerror|referenceerror|undefined|cannot find|not found|exit code|"
    r"line \d+|:\d+:\d+)",
    re.IGNORECASE,
)

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".cache",
    "coverage",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "target",
    "vendor",
    "bin",
    "obj",
    "out",
    ".idea",
    ".vscode",
    ".gradle",
    "Pods",
    ".dart_tool",
    ".ai-records",
}

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".svgz",
    ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".avi", ".mov",
    ".zip", ".tar", ".gz", ".rar", ".7z", ".whl", ".jar", ".war",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".o", ".a", ".class", ".pyc", ".pyo",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".sqlite", ".sqlite3", ".db", ".lockb", ".parquet",
}

LOCK_FILES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lock",
    "bun.lockb",
    "poetry.lock",
    "pipfile.lock",
    "cargo.lock",
    "composer.lock",
    "gemfile.lock",
    "go.sum",
    "pubspec.lock",
}

CODE_LANG_MAP = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript/React",
    ".js": "JavaScript",
    ".jsx": "JavaScript/React",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".cs": "C#",
    ".cpp": "C++",
    ".cc": "C++",
    ".c": "C",
    ".h": "C/C++ Header",
    ".hpp": "C++ Header",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".dart": "Dart",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".astro": "Astro",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SASS",
    ".less": "LESS",
    ".sql": "SQL",
    ".prisma": "Prisma",
    ".graphql": "GraphQL",
    ".gql": "GraphQL",
    ".sh": "Shell",
    ".ps1": "PowerShell",
    ".bat": "Batch",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".toml": "TOML",
    ".json": "JSON",
    ".md": "Markdown",
    ".mdx": "MDX",
}

FRAMEWORK_SIGNATURES = {
    "next": "Next.js",
    "react": "React",
    "react-dom": "React",
    "vue": "Vue.js",
    "nuxt": "Nuxt",
    "svelte": "Svelte",
    "@sveltejs/kit": "SvelteKit",
    "astro": "Astro",
    "express": "Express.js",
    "fastify": "Fastify",
    "koa": "Koa",
    "@nestjs/core": "NestJS",
    "hono": "Hono",
    "tailwindcss": "Tailwind CSS",
    "prisma": "Prisma ORM",
    "@prisma/client": "Prisma ORM",
    "drizzle-orm": "Drizzle ORM",
    "mongoose": "Mongoose (MongoDB)",
    "sequelize": "Sequelize",
    "typeorm": "TypeORM",
    "pg": "PostgreSQL (pg)",
    "mysql2": "MySQL (mysql2)",
    "better-sqlite3": "SQLite",
    "redis": "Redis",
    "ioredis": "Redis",
    "@supabase/supabase-js": "Supabase",
    "firebase": "Firebase",
    "stripe": "Stripe",
    "next-auth": "NextAuth",
    "@auth/core": "Auth.js",
    "zod": "Zod",
    "vitest": "Vitest",
    "jest": "Jest",
    "playwright": "Playwright",
    "@playwright/test": "Playwright",
    "vite": "Vite",
    "electron": "Electron",
    "@tauri-apps/api": "Tauri",
    "react-native": "React Native",
    "expo": "Expo",
}

PY_FRAMEWORK_SIGNATURES = {
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "sqlalchemy": "SQLAlchemy",
    "sqlmodel": "SQLModel",
    "pydantic": "Pydantic",
    "pytest": "pytest",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "torch": "PyTorch",
    "tensorflow": "TensorFlow",
    "scikit-learn": "scikit-learn",
    "streamlit": "Streamlit",
    "gradio": "Gradio",
    "celery": "Celery",
    "redis": "Redis",
    "psycopg": "PostgreSQL (psycopg)",
    "psycopg2": "PostgreSQL (psycopg2)",
    "pymongo": "MongoDB (PyMongo)",
    "httpx": "HTTPX",
    "requests": "Requests",
    "uvicorn": "Uvicorn",
    "playwright": "Playwright",
}

TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b[:\s-]*(.{0,80})")
JS_EXPORT_RE = re.compile(
    r"^\s*export\s+(?:default\s+)?(?:async\s+)?(?:function\*?|class|const|let|var|interface|type|enum)\s+([A-Za-z_][A-Za-z0-9_]*)",
    re.MULTILINE,
)
JS_ROUTE_RE = re.compile(
    r"\b(?:app|router|server)\.(get|post|put|patch|delete|all)\s*\(\s*['\"`]([^'\"`]+)['\"`]",
    re.IGNORECASE,
)
PY_ROUTE_RE = re.compile(
    r"@(?:app|router|bp|api)\.(get|post|put|patch|delete|route)\s*\(\s*['\"]([^'\"]+)['\"]",
    re.IGNORECASE,
)
GO_DEF_RE = re.compile(r"^(?:func\s+(?:\([^)]+\)\s*)?([A-Za-z_][A-Za-z0-9_]*)|type\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:struct|interface))", re.MULTILINE)
RUST_DEF_RE = re.compile(r"^\s*pub\s+(?:async\s+)?(?:fn|struct|enum|trait)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE)
JAVA_CS_DEF_RE = re.compile(r"\b(?:public|internal|export)?\s*(?:abstract|final|static|async)?\s*(?:class|interface|enum|record)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE)
PHP_DEF_RE = re.compile(r"^\s*(?:class|interface|trait|function)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE)
SQL_TABLE_RE = re.compile(r"\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"'\[]?([A-Za-z0-9_.\-]+)[`\"'\]]?", re.IGNORECASE)
PRISMA_MODEL_RE = re.compile(r"^\s*model\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{", re.MULTILINE)
HTML_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
ENV_KEY_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]{1,64})\s*=")
CPP_DEF_RE = re.compile(r"^\s*(?:class|struct)\s+([A-Za-z_][A-Za-z0-9_]*)\s*[:{]|^\s*(?:int|void|bool|auto|double|float|std::\w+|string)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE)


def now_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def today_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d")


def global_hub_dir() -> Path:
    env_override = os.environ.get("SAN_GLOBAL_HOME")
    if env_override:
        return Path(env_override).expanduser().resolve()
    return Path.home() / ".skill-agent"


def skill_root_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def atomic_write_text(path: Path, content: str) -> None:
    """Write text atomically (temp file -> replace) to prevent corrupted state/memory files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".san_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as tf:
            tf.write(content)
            tf.flush()
        os.replace(tmp_name, path)
    except Exception:
        with suppress(OSError):
            os.unlink(tmp_name)
        raise


def kill_process_tree(proc: subprocess.Popen) -> None:
    try:
        if IS_WINDOWS:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        with suppress(OSError, ProcessLookupError):
            proc.kill()


def clean_major(raw_ver: str) -> str:
    m = re.search(r"(\d+)(?:\.\d+)?", str(raw_ver or ""))
    return m.group(1) if m else ""


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def strip_ansi_and_cr(text: str) -> str:
    cleaned = ANSI_RE.sub("", text)
    # Collapse carriage-return spinner overwrites: keep final segment on line
    lines: List[str] = []
    for raw_line in cleaned.splitlines():
        if "\r" in raw_line:
            parts = [p for p in raw_line.split("\r") if p.strip()]
            raw_line = parts[-1] if parts else ""
        lines.append(raw_line.rstrip())
    return "\n".join(lines)


def compress_failure_output(raw_text: str, max_lines: int = 15) -> List[str]:
    """Extract high-signal root error lines while discarding passing spam & duplicate frames."""
    cleaned = strip_ansi_and_cr(raw_text)
    all_lines = [ln for ln in cleaned.splitlines() if not NOISE_LINE_RE.match(ln)]

    # Deduplicate consecutive identical or near-identical lines
    deduped: List[str] = []
    seen_counts: Dict[str, int] = {}
    for ln in all_lines:
        norm = re.sub(r"\s+", " ", ln.strip())
        if not norm:
            continue
        seen_counts[norm] = seen_counts.get(norm, 0) + 1
        if seen_counts[norm] <= 2:
            deduped.append(ln.strip()[:220])

    if len(deduped) <= max_lines:
        return deduped

    # Prioritize lines matching error signals + surrounding context line
    picked_indices: List[int] = []
    for idx, ln in enumerate(deduped):
        if ERROR_SIGNAL_RE.search(ln):
            if idx > 0 and (idx - 1) not in picked_indices:
                picked_indices.append(idx - 1)
            if idx not in picked_indices:
                picked_indices.append(idx)
            if idx + 1 < len(deduped) and (idx + 1) not in picked_indices:
                picked_indices.append(idx + 1)
        if len(picked_indices) >= max_lines - 3:
            break

    if not picked_indices:
        return deduped[-max_lines:]

    result = [deduped[i] for i in sorted(picked_indices)[: max_lines - 2]]
    tail = deduped[-2:]
    for t in tail:
        if t not in result:
            result.append(t)
    return result[:max_lines]


def ensure_records_dir(cwd: Path) -> Path:
    rec = cwd / ".ai-records"
    (rec / "logs").mkdir(parents=True, exist_ok=True)
    return rec


def load_template_text(name: str, fallback: str) -> str:
    tpl = skill_root_dir() / "templates" / f"{name}.template.md"
    if tpl.exists():
        return tpl.read_text(encoding="utf-8")
    return fallback


def is_secret_file(filename: str) -> bool:
    low = filename.lower()
    if low in {".env.example", ".env.sample", ".env.template"}:
        return False
    if low == ".env" or low.startswith(".env."):
        return True
    if low.endswith((".pem", ".key", ".pfx", ".p12", ".keystore")):
        return True
    if low in {"id_rsa", "id_ed25519", "credentials.json", "secrets.json"}:
        return True
    return False


def is_ignored_file(path: Path) -> bool:
    low = path.name.lower()
    if low in LOCK_FILES or low.endswith((".min.js", ".min.css", ".map")):
        return True
    if path.suffix.lower() in BINARY_EXTS:
        return True
    return False


def classify_file_role(rel_posix: str) -> str:
    low = rel_posix.lower()
    name = Path(low).name
    parts = set(Path(low).parts)
    if name in {"dockerfile", "docker-compose.yml", "docker-compose.yaml", "vercel.json", "wrangler.toml", "netlify.toml", "fly.toml", "railway.json", "procfile"} or ".github" in parts:
        return "deploy/infra"
    if name in {"package.json", "tsconfig.json", "pyproject.toml", "requirements.txt", "go.mod", "cargo.toml", "composer.json", "pom.xml", "build.gradle", "gemfile", "pubspec.yaml", "cmakelists.txt", "makefile"} or low.endswith((".csproj", ".sln", ".env.example", ".env.sample")):
        return "config/manifest"
    if "tests" in parts or "test" in parts or "__tests__" in parts or name.startswith("test_") or re.search(r"\.(test|spec)\.[a-z0-9]+$", name):
        return "test"
    if name.endswith((".md", ".mdx", ".rst", ".txt")) or "docs" in parts:
        return "docs"
    if name in {"schema.prisma"} or low.endswith((".sql", ".prisma")) or "migrations" in parts or "models" in parts or "entities" in parts:
        return "db/schema"
    if "api" in parts or "routes" in parts or "controllers" in parts or name in {"route.ts", "route.js", "urls.py", "views.py"}:
        return "api/route"
    if "components" in parts or "pages" in parts or "app" in parts or name in {"page.tsx", "page.jsx", "layout.tsx", "app.tsx", "app.vue"} or low.endswith((".tsx", ".jsx", ".vue", ".svelte", ".astro", ".css", ".scss", ".html")):
        return "ui/frontend"
    if name in {"main.py", "app.py", "server.py", "index.ts", "index.js", "server.ts", "server.js", "main.go", "main.rs", "main.cpp", "main.c", "program.cs", "manage.py", "cli.py"}:
        return "entrypoint"
    if "scripts" in parts:
        return "script"
    return "core/module"


def extract_file_metadata(full_path: Path, rel_posix: str) -> Dict[str, Any]:
    meta: Dict[str, Any] = {
        "path": rel_posix,
        "role": classify_file_role(rel_posix),
        "lang": CODE_LANG_MAP.get(full_path.suffix.lower(), full_path.suffix.lower().lstrip(".") or "Other"),
        "lines": 0,
        "symbols": [],
        "routes": [],
        "tables": [],
        "todos": [],
        "summary": "",
    }
    if is_secret_file(full_path.name):
        meta["role"] = "secret/skipped"
        meta["summary"] = "Skipped secret file content"
        return meta

    try:
        raw = full_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return meta

    if len(raw) > 250_000:
        lines = raw[:250_000].splitlines()
        meta["lines"] = raw.count("\n") + 1
    else:
        lines = raw.splitlines()
        meta["lines"] = len(lines)

    ext = full_path.suffix.lower()
    low_name = full_path.name.lower()

    if low_name in {".env.example", ".env.sample", ".env.template"}:
        keys = [m.group(1) for m in ENV_KEY_RE.finditer(raw)][:12]
        meta["symbols"] = keys
        meta["summary"] = f"Env keys: {', '.join(keys[:6])}" if keys else "Env template"
        return meta

    sample = "\n".join(lines[:400])
    for tm in TODO_RE.finditer(raw[:100_000]):
        if len(meta["todos"]) < 3:
            note = f"{tm.group(1)}: {tm.group(2).strip()}" if tm.group(2).strip() else tm.group(1)
            meta["todos"].append(note[:90])

    if ext == ".py":
        try:
            tree = ast.parse(raw)
            doc = ast.get_docstring(tree)
            if doc:
                meta["summary"] = doc.splitlines()[0].strip()[:100]
            syms: List[str] = []
            for node in tree.body:
                if isinstance(node, ast.ClassDef):
                    syms.append(f"class {node.name}")
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                    syms.append(f"{node.name}()")
            meta["symbols"] = syms[:8]
        except SyntaxError:
            meta["symbols"] = []
        for rm in PY_ROUTE_RE.finditer(raw[:100_000]):
            meta["routes"].append(f"{rm.group(1).upper()} {rm.group(2)}")
    elif ext in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro"}:
        syms = JS_EXPORT_RE.findall(raw[:120_000])
        meta["symbols"] = list(dict.fromkeys(syms))[:8]
        for rm in JS_ROUTE_RE.finditer(raw[:120_000]):
            meta["routes"].append(f"{rm.group(1).upper()} {rm.group(2)}")
        if low_name in {"route.ts", "route.js"}:
            route_path = "/" + re.sub(r"^(?:src/)?app/", "", rel_posix)
            route_path = re.sub(r"/route\.(ts|js)$", "", route_path) or "/"
            meta["routes"].append(f"API {route_path}")
        elif low_name in {"page.tsx", "page.jsx", "page.ts", "page.js"}:
            page_path = "/" + re.sub(r"^(?:src/)?app/", "", rel_posix)
            page_path = re.sub(r"/?page\.(tsx|jsx|ts|js)$", "", page_path) or "/"
            meta["routes"].append(f"PAGE {page_path}")
    elif ext == ".go":
        syms = [a or b for a, b in GO_DEF_RE.findall(raw[:120_000])]
        meta["symbols"] = list(dict.fromkeys(syms))[:8]
    elif ext == ".rs":
        meta["symbols"] = list(dict.fromkeys(RUST_DEF_RE.findall(raw[:120_000])))[:8]
    elif ext in {".java", ".kt", ".kts", ".cs"}:
        meta["symbols"] = list(dict.fromkeys(JAVA_CS_DEF_RE.findall(raw[:120_000])))[:8]
    elif ext == ".php":
        meta["symbols"] = list(dict.fromkeys(PHP_DEF_RE.findall(raw[:120_000])))[:8]
    elif ext in {".cpp", ".cc", ".c", ".h", ".hpp"}:
        syms = [a or b for a, b in CPP_DEF_RE.findall(raw[:120_000])]
        meta["symbols"] = list(dict.fromkeys(s for s in syms if s not in {"if", "for", "while", "switch", "return"}))[:8]
    elif ext == ".sql":
        tables = SQL_TABLE_RE.findall(raw[:150_000])
        meta["tables"] = list(dict.fromkeys(tables))[:15]
        meta["symbols"] = [f"table:{t}" for t in meta["tables"][:6]]
    elif ext == ".prisma":
        models = PRISMA_MODEL_RE.findall(raw[:150_000])
        meta["tables"] = list(dict.fromkeys(models))[:20]
        meta["symbols"] = [f"model:{m}" for m in meta["tables"][:6]]
    elif ext in {".html", ".htm"}:
        tm = HTML_TITLE_RE.search(sample)
        if tm:
            meta["summary"] = re.sub(r"\s+", " ", tm.group(1)).strip()[:90]
    elif ext in {".md", ".mdx"}:
        for ln in lines[:30]:
            s = ln.strip()
            if s.startswith("# "):
                meta["summary"] = s[2:].strip()[:90]
                break

    return meta


def detect_manifests_and_stack(cwd: Path, rel_paths: List[str]) -> Dict[str, Any]:
    stack: Dict[str, Any] = {
        "project_name": cwd.name,
        "package_manager": None,
        "frameworks": [],
        "scripts": {},
        "deps_sample": [],
        "infra": [],
        "env_keys": [],
        "readme_summary": "",
    }
    fw_seen: List[str] = []

    def add_fw(label: str) -> None:
        if label and label not in fw_seen:
            fw_seen.append(label)

    # Package manager hints
    if (cwd / "pnpm-lock.yaml").exists():
        stack["package_manager"] = "pnpm"
    elif (cwd / "yarn.lock").exists():
        stack["package_manager"] = "yarn"
    elif (cwd / "bun.lock").exists() or (cwd / "bun.lockb").exists():
        stack["package_manager"] = "bun"
    elif (cwd / "package-lock.json").exists() or (cwd / "package.json").exists():
        stack["package_manager"] = "npm"

    pkg_json = cwd / "package.json"
    if pkg_json.exists():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
            if pkg.get("name"):
                stack["project_name"] = str(pkg["name"])
            deps = pkg.get("dependencies", {}) or {}
            dev_deps = pkg.get("devDependencies", {}) or {}
            all_deps = {**deps, **dev_deps}
            for k, v in all_deps.items():
                if k in FRAMEWORK_SIGNATURES:
                    mj = clean_major(v)
                    label = FRAMEWORK_SIGNATURES[k]
                    add_fw(f"{label} {mj}" if mj and k in {"next", "react", "vue", "nuxt", "svelte", "tailwindcss", "prisma", "express", "fastify", "zod", "vite"} else label)
            if (cwd / "tsconfig.json").exists() or "typescript" in all_deps:
                add_fw("TypeScript")
            stack["scripts"] = {k: str(v)[:80] for k, v in (pkg.get("scripts", {}) or {}).items()}
            stack["deps_sample"] = sorted(list(deps.keys()))[:18]
        except (OSError, json.JSONDecodeError):
            stack["scripts"] = {}

    req_txt = cwd / "requirements.txt"
    if req_txt.exists():
        stack["package_manager"] = stack["package_manager"] or "pip"
        raw_req = req_txt.read_text(encoding="utf-8", errors="ignore")
        pkgs = []
        for ln in raw_req.splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            pkg_name = re.split(r"[=<>!~\[;\s]", s, maxsplit=1)[0].strip().lower()
            if pkg_name:
                pkgs.append(pkg_name)
                if pkg_name in PY_FRAMEWORK_SIGNATURES:
                    add_fw(PY_FRAMEWORK_SIGNATURES[pkg_name])
        if not stack["deps_sample"]:
            stack["deps_sample"] = pkgs[:18]

    pyproj = cwd / "pyproject.toml"
    if pyproj.exists():
        stack["package_manager"] = stack["package_manager"] or ("uv" if (cwd / "uv.lock").exists() else "pip/pyproject")
        raw_pp = pyproj.read_text(encoding="utf-8", errors="ignore").lower()
        for key, label in PY_FRAMEWORK_SIGNATURES.items():
            if re.search(rf"\b{re.escape(key)}\b", raw_pp):
                add_fw(label)

    if (cwd / "go.mod").exists():
        stack["package_manager"] = stack["package_manager"] or "go modules"
        add_fw("Go")
    if (cwd / "Cargo.toml").exists():
        stack["package_manager"] = stack["package_manager"] or "cargo"
        add_fw("Rust")
    if (cwd / "composer.json").exists():
        stack["package_manager"] = stack["package_manager"] or "composer"
        add_fw("PHP")
        raw_comp = (cwd / "composer.json").read_text(encoding="utf-8", errors="ignore").lower()
        if "laravel" in raw_comp:
            add_fw("Laravel")
    if (cwd / "pubspec.yaml").exists():
        add_fw("Flutter/Dart")
    if any(p.endswith(".csproj") or p.endswith(".sln") for p in rel_paths):
        add_fw(".NET / C#")
    if (cwd / "CMakeLists.txt").exists() or any(p.endswith((".cpp", ".cc")) for p in rel_paths):
        add_fw("C/C++")

    # Infra / Deploy signals
    infra_map = {
        "Dockerfile": "Docker",
        "docker-compose.yml": "Docker Compose",
        "docker-compose.yaml": "Docker Compose",
        "vercel.json": "Vercel",
        "wrangler.toml": "Cloudflare Workers",
        "netlify.toml": "Netlify",
        "fly.toml": "Fly.io",
        "railway.json": "Railway",
        "Procfile": "PaaS/Procfile",
    }
    for fname, label in infra_map.items():
        if (cwd / fname).exists():
            stack["infra"].append(label)
    if any(p.startswith(".github/workflows/") for p in rel_paths):
        stack["infra"].append("GitHub Actions CI")

    for env_tpl in [".env.example", ".env.sample", ".env.template"]:
        ep = cwd / env_tpl
        if ep.exists():
            raw_env = ep.read_text(encoding="utf-8", errors="ignore")
            stack["env_keys"] = [m.group(1) for m in ENV_KEY_RE.finditer(raw_env)][:20]
            break

    readme = cwd / "README.md"
    if readme.exists():
        r_lines = readme.read_text(encoding="utf-8", errors="ignore").splitlines()
        desc_parts: List[str] = []
        for ln in r_lines[:40]:
            s = ln.strip()
            if not s or s.startswith(("#", "![", "[![", "```", "---", "<", "|")):
                continue
            desc_parts.append(s)
            if len(" ".join(desc_parts)) >= 180:
                break
        stack["readme_summary"] = " ".join(desc_parts)[:220]

    stack["frameworks"] = fw_seen
    return stack


def collect_git_forensics(cwd: Path) -> Dict[str, Any]:
    info: Dict[str, Any] = {
        "is_git": False,
        "branch": None,
        "dirty_count": 0,
        "dirty_sample": [],
        "commits": [],
    }
    if not (cwd / ".git").exists():
        return info
    info["is_git"] = True

    def run_git(git_args: List[str]) -> str:
        try:
            proc = subprocess.run(
                ["git", *git_args],
                cwd=str(cwd),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
            )
            return proc.stdout.strip() if proc.returncode == 0 else ""
        except Exception:
            return ""

    info["branch"] = run_git(["branch", "--show-current"]) or "HEAD"
    status_out = run_git(["status", "--short"])
    if status_out:
        st_lines = [ln for ln in status_out.splitlines() if ln.strip()]
        info["dirty_count"] = len(st_lines)
        info["dirty_sample"] = st_lines[:10]

    log_out = run_git(["log", "-n", "12", "--date=short", "--pretty=format:%h | %ad | %s"])
    if log_out:
        info["commits"] = [ln.strip()[:140] for ln in log_out.splitlines() if ln.strip()]
    return info


def build_pruned_tree(rel_paths: List[str], max_lines: int = 220) -> str:
    """Compact deterministic directory tree with smart rollup for huge folders."""
    tree: Dict[str, Any] = {}
    for rp in sorted(rel_paths):
        parts = rp.split("/")
        node = tree
        for part in parts[:-1]:
            node = node.setdefault(part + "/", {})
        node[parts[-1]] = None

    lines: List[str] = []

    def render(node: Dict[str, Any], prefix: str = "") -> None:
        if len(lines) >= max_lines:
            return
        keys = sorted(node.keys(), key=lambda k: (not k.endswith("/"), k.lower()))
        dirs = [k for k in keys if k.endswith("/")]
        files = [k for k in keys if not k.endswith("/")]
        ordered = dirs + files
        shown_limit = 25 if len(ordered) > 30 else len(ordered)
        for idx, k in enumerate(ordered[:shown_limit]):
            if len(lines) >= max_lines:
                return
            is_last = idx == shown_limit - 1 and len(ordered) <= shown_limit
            connector = "`-- " if is_last else "|-- "
            lines.append(f"{prefix}{connector}{k}")
            if node[k] is not None:
                ext_prefix = prefix + ("    " if is_last else "|   ")
                render(node[k], ext_prefix)
        if len(ordered) > shown_limit and len(lines) < max_lines:
            lines.append(f"{prefix}`-- ... (+{len(ordered) - shown_limit} more items)")

    render(tree)
    if len(lines) >= max_lines:
        lines.append("... (tree capped for token efficiency)")
    return "\n".join(lines) if lines else "(empty directory)"


def build_fingerprint(cwd: Path, rel_files: List[Tuple[str, Path]]) -> Tuple[str, int]:
    h = hashlib.sha256()
    for rel_posix, fp in sorted(rel_files, key=lambda x: x[0]):
        try:
            st = fp.stat()
            h.update(f"{rel_posix}|{st.st_size}|{st.st_mtime_ns}\n".encode("utf-8"))
        except OSError:
            continue
    return h.hexdigest()[:24], len(rel_files)


def collect_project_files(cwd: Path, max_files: int = 1500) -> Tuple[List[Tuple[str, Path]], bool]:
    collected: List[Tuple[str, Path]] = []
    truncated = False
    for root, dirs, files in os.walk(cwd):
        dirs[:] = sorted([d for d in dirs if d not in IGNORE_DIRS])
        for fname in sorted(files):
            fp = Path(root) / fname
            if is_ignored_file(fp):
                continue
            rel_posix = fp.relative_to(cwd).as_posix()
            collected.append((rel_posix, fp))
            if len(collected) >= max_files:
                truncated = True
                return collected, truncated
    return collected, truncated


def is_models_configured(text: str) -> bool:
    return bool(re.search(r"^status:\s*CONFIGURED\b", text, re.MULTILINE))


def should_auto_populate_blueprint(bp_path: Path) -> bool:
    if not bp_path.exists():
        return True
    txt = bp_path.read_text(encoding="utf-8", errors="ignore")
    if "status: DRAFT" in txt and "_Summary of what is being built_" in txt:
        return True
    if "status: DRAFT" in txt and len(txt.splitlines()) <= 12:
        return True
    return False


def cmd_onboard(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)

    # Ensure base .ai-records files exist & inherit global MODELS_REGISTRY.md + sync sibling skills
    defaults = {
        "ACTIVE_STATE.md": f"# ACTIVE_STATE.md\n\nphase: INIT\nupdated_at: {now_str()}\n",
        "BLUEPRINT.md": f"# BLUEPRINT.md\n\nproject_name: {cwd.name}\nstatus: DRAFT\nupdated_at: {today_str()}\n",
        "WORK_LOG.md": f"# WORK_LOG.md\n\n### [{now_str()}] Initialized .ai-records/\n",
        "MISTAKES_GUARD.md": "# MISTAKES_GUARD.md\n",
        "LINKED_SKILLS.md": "# LINKED_SKILLS.md\n",
        "HANDOFF_CAPSULE.md": f"# HANDOFF_CAPSULE.md\n\n- **Project**: {cwd.name}\n- **Updated**: {now_str()}\n",
        "MODELS_REGISTRY.md": f"# MODELS_REGISTRY.md\n\nstatus: UNCONFIGURED\nupdated_at: {today_str()}\n",
    }
    global_models = global_hub_dir() / "MODELS_REGISTRY.md"
    for filename, fallback in defaults.items():
        dest = rec / filename
        if dest.exists():
            continue
        if (
            filename == "MODELS_REGISTRY.md"
            and global_models.exists()
            and is_models_configured(global_models.read_text(encoding="utf-8", errors="ignore"))
        ):
            dest.write_text(global_models.read_text(encoding="utf-8"), encoding="utf-8")
            continue
        stem = filename.replace(".md", "")
        content = (
            load_template_text(stem, fallback)
            .replace("YYYY-MM-DD HH:MM", now_str())
            .replace("YYYY-MM-DD", today_str())
            .replace("project_name: Pending", f"project_name: {cwd.name}")
            .replace("- **Project**: Pending", f"- **Project**: {cwd.name}")
        )
        dest.write_text(content, encoding="utf-8")

    linked_count = sync_linked_skills(cwd, extra_paths=[])
    models_text = (rec / "MODELS_REGISTRY.md").read_text(encoding="utf-8", errors="ignore")
    model_state = "CONFIGURED" if is_models_configured(models_text) else "NEEDS_SCREENSHOT"

    rel_files, truncated = collect_project_files(cwd)
    meaningful_files = [
        (rp, fp) for rp, fp in rel_files if not rp.startswith(".ai-records/")
    ]

    if not meaningful_files:
        print(
            f"ONBOARD [type=GREENFIELD | files=0 | models={model_state} | linked_skills={linked_count} | action=ASK_GOAL_AND_STACK]"
        )
        return 0

    fp_hash, file_count = build_fingerprint(cwd, meaningful_files)
    fp_file = rec / "project_fingerprint.json"
    proj_mem = rec / "PROJECT_MEMORY.md"
    code_map = rec / "CODEBASE_MAP.md"

    if not args.force and fp_file.exists() and proj_mem.exists() and code_map.exists():
        try:
            cached = json.loads(fp_file.read_text(encoding="utf-8"))
            if cached.get("hash") == fp_hash and cached.get("file_count") == file_count:
                stack_str = ", ".join(cached.get("frameworks", [])[:6]) or cached.get("top_lang", "Mixed")
                print(
                    f"ONBOARD [type=BROWNFIELD | cached=HIT | project={cached.get('project_name', cwd.name)} "
                    f"| files={file_count} | lines={cached.get('total_lines', 0)} | stack={stack_str} "
                    f"| routes={cached.get('routes_count', 0)} | tables={cached.get('tables_count', 0)} "
                    f"| models={model_state} | linked_skills={linked_count} "
                    f"| memory=.ai-records/PROJECT_MEMORY.md]"
                )
                return 0
        except (OSError, json.JSONDecodeError):
            fp_hash_stale = True
            _ = fp_hash_stale

    # Full deep brownfield scan (0 LLM tokens!)
    rel_paths = [rp for rp, _ in meaningful_files]
    stack = detect_manifests_and_stack(cwd, rel_paths)
    git_info = collect_git_forensics(cwd)

    file_metas: List[Dict[str, Any]] = []
    lang_files: Counter[str] = Counter()
    lang_lines: Counter[str] = Counter()
    role_counts: Counter[str] = Counter()
    all_routes: List[Tuple[str, str]] = []
    all_tables: List[Tuple[str, str]] = []
    all_todos: List[Tuple[str, str]] = []
    entrypoints: List[str] = []
    total_lines = 0

    for rp, fp in meaningful_files:
        m = extract_file_metadata(fp, rp)
        file_metas.append(m)
        total_lines += m["lines"]
        lang_files[m["lang"]] += 1
        lang_lines[m["lang"]] += m["lines"]
        role_counts[m["role"]] += 1
        if m["role"] == "entrypoint":
            entrypoints.append(rp)
        for rt in m["routes"]:
            all_routes.append((rt, rp))
        for tb in m["tables"]:
            all_tables.append((tb, rp))
        for td in m["todos"]:
            all_todos.append((rp, td))

    top_langs = [f"{lg} ({lang_files[lg]}f/{lang_lines[lg]}L)" for lg, _ in lang_lines.most_common(6)]
    top_lang_label = lang_lines.most_common(1)[0][0] if lang_lines else "Mixed"
    frameworks = stack["frameworks"] or [top_lang_label]
    tree_text = build_pruned_tree(rel_paths, max_lines=220)
    ts = now_str()

    # Infer "what has already been completed" from code roles + git commits
    built_summary: List[str] = []
    if stack["readme_summary"]:
        built_summary.append(f"**Project Intent (from README)**: {stack['readme_summary']}")
    if role_counts.get("config/manifest"):
        built_summary.append(f"**Project Setup & Dependencies**: {role_counts['config/manifest']} config/manifest file(s) (`{', '.join(frameworks[:8])}`).")
    if role_counts.get("ui/frontend"):
        built_summary.append(f"**Frontend / UI Layer**: {role_counts['ui/frontend']} file(s) implemented.")
    if role_counts.get("api/route") or all_routes:
        built_summary.append(f"**API / Route Layer**: {role_counts.get('api/route', 0)} route/controller file(s), {len(all_routes)} route(s) detected.")
    if role_counts.get("db/schema") or all_tables:
        built_summary.append(f"**Database / Schema Layer**: {role_counts.get('db/schema', 0)} schema/model file(s), {len(all_tables)} table/model(s) detected.")
    if role_counts.get("core/module") or role_counts.get("script"):
        built_summary.append(f"**Core Logic & Scripts**: {role_counts.get('core/module', 0)} module(s), {role_counts.get('script', 0)} script(s).")
    if role_counts.get("test"):
        built_summary.append(f"**Tests Present**: {role_counts['test']} test file(s).")
    if role_counts.get("deploy/infra"):
        infra_cnt = role_counts["deploy/infra"]
        built_summary.append(f"**Deployment / CI Infra**: {', '.join(stack['infra']) or f'{infra_cnt} infra file(s)'}.")

    # Build PROJECT_MEMORY.md
    pm_lines: List[str] = [
        "# PROJECT_MEMORY.md — Auto-Generated Master Project Memory",
        "",
        "status: ONBOARDED_EXISTING",
        f"project_name: {stack['project_name']}",
        f"root_path: {cwd.as_posix()}",
        f"scanned_at: {ts}",
        f"fingerprint: {fp_hash}",
        f"total_files: {file_count}{' (capped at 1500)' if truncated else ''}",
        f"total_lines: {total_lines}",
        "",
        "## 1. Executive Summary & Tech Stack",
        f"- **Detected Stack / Frameworks**: {', '.join(frameworks)}",
        f"- **Package Manager**: {stack['package_manager'] or 'None / Manual'}",
        f"- **Languages**: {', '.join(top_langs)}",
        f"- **Deploy / CI Infra**: {', '.join(stack['infra']) or 'None detected yet'}",
        f"- **Entrypoints**: {', '.join(f'`{e}`' for e in entrypoints[:8]) or 'See CODEBASE_MAP.md'}",
    ]
    if stack["env_keys"]:
        pm_lines.append(f"- **Required Env Keys (from template, values never read)**: {', '.join(f'`{k}`' for k in stack['env_keys'][:15])}")
    if stack["deps_sample"]:
        pm_lines.append(f"- **Key Dependencies**: {', '.join(f'`{d}`' for d in stack['deps_sample'][:18])}")

    if stack["scripts"]:
        pm_lines.extend(["", "## 2. Run / Build / Test Commands"])
        for sk, sv in list(stack["scripts"].items())[:14]:
            pm_lines.append(f"- `{sk}`: `{sv}`")

    pm_lines.extend(["", "## 3. What Has Already Been Built (Baseline Inventory)"])
    for bs in built_summary:
        pm_lines.append(f"- {bs}")

    if git_info["is_git"]:
        pm_lines.extend(["", "## 4. Recent Git History & Working Tree"])
        pm_lines.append(
            f"- **Branch**: `{git_info['branch']}` | **Working Tree**: "
            + ("Clean" if git_info["dirty_count"] == 0 else f"{git_info['dirty_count']} uncommitted change(s)")
        )
        if git_info["dirty_sample"]:
            pm_lines.append("- **Uncommitted Sample**: " + ", ".join(f"`{d}`" for d in git_info["dirty_sample"][:6]))
        if git_info["commits"]:
            pm_lines.append("- **Recent Commits**:")
            for cm in git_info["commits"][:10]:
                pm_lines.append(f"  - `{cm}`")

    if all_routes:
        pm_lines.extend(["", f"## 5. Detected Routes & Endpoints ({len(all_routes)})"])
        for rt, rp in all_routes[:30]:
            pm_lines.append(f"- `{rt}` -> `{rp}`")
        if len(all_routes) > 30:
            pm_lines.append(f"- _... (+{len(all_routes) - 30} more routes; check CODEBASE_MAP.md)_")

    if all_tables:
        pm_lines.extend(["", f"## 6. Detected Database Tables / Models ({len(all_tables)})"])
        for tb, rp in all_tables[:30]:
            pm_lines.append(f"- `{tb}` (`{rp}`)")

    pm_lines.extend(["", f"## 7. Health Signals & Open TODO/FIXME ({len(all_todos)})"])
    if role_counts.get("test", 0) == 0:
        pm_lines.append("- **Risk**: No automated test files detected yet.")
    if not stack["infra"]:
        pm_lines.append("- **Note**: No Docker/CI/cloud deploy config detected yet.")
    for rp, td in all_todos[:15]:
        pm_lines.append(f"- `{rp}`: {td}")
    if not all_todos and role_counts.get("test", 0) > 0:
        pm_lines.append("- No TODO/FIXME markers found in scanned source sample.")

    pm_lines.extend(["", "## 8. Complete Pruned Directory Tree", "```text", tree_text, "```", ""])
    proj_mem.write_text("\n".join(pm_lines), encoding="utf-8")

    # Build CODEBASE_MAP.md (sorted with important roles first, capped at 180 rows)
    role_priority = {
        "entrypoint": 0,
        "config/manifest": 1,
        "db/schema": 2,
        "api/route": 3,
        "ui/frontend": 4,
        "core/module": 5,
        "script": 6,
        "deploy/infra": 7,
        "test": 8,
        "docs": 9,
        "secret/skipped": 10,
    }
    ordered_metas = sorted(file_metas, key=lambda x: (role_priority.get(x["role"], 99), x["path"]))
    cm_lines: List[str] = [
        "# CODEBASE_MAP.md — Compact File & Symbol Jump Index",
        "",
        f"project_name: {stack['project_name']}",
        f"updated_at: {ts}",
        f"total_indexed: {len(ordered_metas)}",
        "",
        "| File | Role | Lines | Key Exports / Symbols / Summary |",
        "| :--- | :--- | ---: | :--- |",
    ]
    for m in ordered_metas[:180]:
        details_parts: List[str] = []
        if m["symbols"]:
            details_parts.append(", ".join(m["symbols"][:6]))
        if m["routes"]:
            details_parts.append("Routes: " + ", ".join(m["routes"][:3]))
        if m["summary"] and not m["symbols"]:
            details_parts.append(m["summary"])
        detail = "; ".join(details_parts).replace("|", "/")[:140] or "-"
        cm_lines.append(f"| `{m['path']}` | {m['role']} | {m['lines']} | {detail} |")
    if len(ordered_metas) > 180:
        cm_lines.append(f"\n_... (+{len(ordered_metas) - 180} additional files listed in PROJECT_MEMORY.md tree)_")
    code_map.write_text("\n".join(cm_lines) + "\n", encoding="utf-8")

    # Non-destructive BLUEPRINT.md baseline population
    bp_path = rec / "BLUEPRINT.md"
    bp_updated = False
    if should_auto_populate_blueprint(bp_path):
        bp_lines = [
            "# BLUEPRINT.md — Living Project Architecture & Roadmap",
            "",
            f"project_name: {stack['project_name']}",
            "execution_mode: UNSET # STEP_BY_STEP | ONE_SHOT",
            "status: ONBOARDED_EXISTING",
            f"updated_at: {today_str()}",
            "",
            "## 1. Confirmed Core Stack & Architecture (Auto-Detected)",
            f"- **Detected Stack**: {', '.join(frameworks)}",
            f"- **Package Manager**: {stack['package_manager'] or 'None / Manual'}",
            f"- **Languages**: {', '.join(top_langs[:4])}",
            f"- **Deploy / Infra**: {', '.join(stack['infra']) or 'Not configured yet'}",
            f"- **Scale**: {file_count} files, {total_lines} lines, {len(all_routes)} routes, {len(all_tables)} tables/models",
            "",
            "## 2. Already Completed Baseline (Auto-Ingested)",
        ]
        for bs in built_summary[:6]:
            bp_lines.append(f"- [x] {bs}")
        bp_lines.extend([
            "",
            "## 3. Recommended Next Steps (`Step 1..N`)",
        ])
        step_idx = 1
        if role_counts.get("test", 0) == 0:
            bp_lines.append(f"- [ ] **Step {step_idx}** `[BALANCED]` — Add baseline automated tests & verification checks *(Verify: `san_engine.py verify .`)*")
            step_idx += 1
        if all_todos:
            bp_lines.append(f"- [ ] **Step {step_idx}** `[BALANCED]` — Review & resolve {len(all_todos)} open TODO/FIXME marker(s) found in scan")
            step_idx += 1
        bp_lines.append(f"- [ ] **Step {step_idx}** `[BALANCED]` — Implement next user-requested feature / fix using `CODEBASE_MAP.md`")
        step_idx += 1
        if not stack["infra"]:
            bp_lines.append(f"- [ ] **Step {step_idx}** `[LIGHT]` — Add deployment/CI configuration if ready to ship")
        bp_lines.extend([
            "",
            "## 4. Ide Tambahan Otomatis dari AI (Proactive Value-Add Ideas)",
            "### A. Quick-Win Polish",
            "- [ ] Audit error boundaries, input validation, and `.env.example` documentation.",
            "- [ ] Add/verify CI check running lint + tests automatically.",
            "### B. Phase-2 Expansion Ideas",
            "- [ ] Expand modular observability, caching, or automated regression coverage as traffic grows.",
        ])
        bp_path.write_text("\n".join(bp_lines) + "\n", encoding="utf-8")
        bp_updated = True

    # Update ACTIVE_STATE.md (strictly <= 35 lines)
    active_text = (
        "# ACTIVE_STATE.md — Live Session Snapshot (<= 35 Lines)\n\n"
        "phase: ONBOARDED_EXISTING\n"
        "execution_mode: UNSET\n"
        "current_step: Baseline ingested\n"
        f"last_verified: {ts} (Auto-scan OK)\n"
        f"updated_at: {ts}\n\n"
        "## Project Snapshot\n"
        f"- Project: `{stack['project_name']}` ({file_count} files, {total_lines} lines)\n"
        f"- Stack: {', '.join(frameworks[:6])}\n"
        f"- Memory: `.ai-records/PROJECT_MEMORY.md` & `.ai-records/CODEBASE_MAP.md`\n\n"
        "## Last Completed Action\n"
        f"- Auto-ingested full project structure, symbols, routes ({len(all_routes)}), tables ({len(all_tables)}), and git history.\n\n"
        "## Pending Next Action\n"
        "- Await user's next feature/fix request (or Screenshot Model Onboarding if `MODELS_REGISTRY.md` is `UNCONFIGURED`).\n"
    )
    (rec / "ACTIVE_STATE.md").write_text(active_text, encoding="utf-8")

    # Update HANDOFF_CAPSULE.md
    handoff_text = (
        "# HANDOFF_CAPSULE.md — Instant Cross-Agent Continuity Capsule\n\n"
        f"- **Project**: {stack['project_name']}\n"
        f"- **Stack**: {', '.join(frameworks[:6])}\n"
        f"- **Scale**: {file_count} files / {total_lines} lines / {len(all_routes)} routes / {len(all_tables)} tables\n"
        f"- **Branch**: {git_info['branch'] or 'Non-Git'} (dirty={git_info['dirty_count']})\n"
        "- **Master Memory**: `.ai-records/PROJECT_MEMORY.md`\n"
        "- **File Jump Index**: `.ai-records/CODEBASE_MAP.md`\n"
        f"- **Last Action**: Full brownfield project onboarded ({ts})\n"
        "- **Next Exact Action**: Ready for feature/bugfix requests using `CODEBASE_MAP.md`.\n"
    )
    (rec / "HANDOFF_CAPSULE.md").write_text(handoff_text, encoding="utf-8")

    # Append WORK_LOG.md
    work_log = rec / "WORK_LOG.md"
    if not work_log.exists():
        work_log.write_text("# WORK_LOG.md — Always-On Chronological Activity Record\n\n---\n", encoding="utf-8")
    with work_log.open("a", encoding="utf-8") as wf:
        wf.write(
            f"\n### [{ts}] Existing Project Auto-Onboarded ({stack['project_name']})\n"
            f"- **Before -> After**: No AI memory of existing repo -> Indexed {file_count} files ({total_lines}L), {len(all_routes)} routes, {len(all_tables)} tables, stack ({', '.join(frameworks[:6])}), and {len(git_info['commits'])} git commits.\n"
            f"- **Generated**: `PROJECT_MEMORY.md`, `CODEBASE_MAP.md`, `ACTIVE_STATE.md`, `HANDOFF_CAPSULE.md`"
            + (", `BLUEPRINT.md` (baseline)" if bp_updated else "")
            + "\n"
            f"- **Verified**: Deterministic Python scan (`fingerprint={fp_hash}`)\n"
            f"- **Limitations**: Secret files (`.env*`, `*.key`) skipped; runtime/live DB state not queried.\n"
        )

    # Persist fingerprint cache
    fp_data = {
        "hash": fp_hash,
        "file_count": file_count,
        "total_lines": total_lines,
        "project_name": stack["project_name"],
        "frameworks": frameworks,
        "top_lang": top_lang_label,
        "routes_count": len(all_routes),
        "tables_count": len(all_tables),
        "todos_count": len(all_todos),
        "scanned_at": ts,
    }
    fp_file.write_text(json.dumps(fp_data, indent=2), encoding="utf-8")

    # Emit ultra-compact high-signal digest for the AI agent
    out_lines = [
        f"ONBOARD [type=BROWNFIELD | cached=MISS | project={stack['project_name']} | files={file_count} | lines={total_lines}]",
        f"STACK: {', '.join(frameworks[:8])} | PM={stack['package_manager'] or '-'} | INFRA={', '.join(stack['infra']) or '-'}",
        f"MAP: routes={len(all_routes)} | tables={len(all_tables)} | tests={role_counts.get('test', 0)} | todos={len(all_todos)} | entry={', '.join(entrypoints[:4]) or '-'}",
        f"STATE: models={model_state} | linked_skills={linked_count} | blueprint={'BASELINE_CREATED' if bp_updated else 'KEPT_EXISTING'}",
    ]
    if git_info["is_git"]:
        top_c = "; ".join(c[:65] for c in git_info["commits"][:3]) or "no commits"
        out_lines.append(f"GIT: branch={git_info['branch']} | dirty={git_info['dirty_count']} | recent={top_c}")
    out_lines.append("SAVED: .ai-records/{PROJECT_MEMORY,CODEBASE_MAP,BLUEPRINT,ACTIVE_STATE,WORK_LOG,HANDOFF_CAPSULE}.md")
    print("\n".join(out_lines))
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)

    defaults = {
        "ACTIVE_STATE.md": f"# ACTIVE_STATE.md\n\nphase: INIT\nupdated_at: {now_str()}\n",
        "BLUEPRINT.md": f"# BLUEPRINT.md\n\nproject_name: {cwd.name}\nstatus: DRAFT\nupdated_at: {today_str()}\n",
        "WORK_LOG.md": f"# WORK_LOG.md\n\n### [{now_str()}] Initialized .ai-records/\n",
        "MISTAKES_GUARD.md": "# MISTAKES_GUARD.md\n",
        "LINKED_SKILLS.md": "# LINKED_SKILLS.md\n",
        "HANDOFF_CAPSULE.md": f"# HANDOFF_CAPSULE.md\n\n- **Project**: {cwd.name}\n- **Updated**: {now_str()}\n",
        "MODELS_REGISTRY.md": f"# MODELS_REGISTRY.md\n\nstatus: UNCONFIGURED\nupdated_at: {today_str()}\n",
    }

    created: List[str] = []
    global_models = global_hub_dir() / "MODELS_REGISTRY.md"

    for filename, fallback in defaults.items():
        dest = rec / filename
        if dest.exists() and not args.force:
            continue
        if (
            filename == "MODELS_REGISTRY.md"
            and global_models.exists()
            and is_models_configured(global_models.read_text(encoding="utf-8", errors="ignore"))
        ):
            dest.write_text(global_models.read_text(encoding="utf-8"), encoding="utf-8")
            created.append(f"{filename}(inherited-global)")
            continue

        stem = filename.replace(".md", "")
        content = (
            load_template_text(stem, fallback)
            .replace("YYYY-MM-DD HH:MM", now_str())
            .replace("YYYY-MM-DD", today_str())
            .replace("project_name: Pending", f"project_name: {cwd.name}")
            .replace("- **Project**: Pending", f"- **Project**: {cwd.name}")
        )
        dest.write_text(content, encoding="utf-8")
        created.append(filename)

    # Sync linked skills silently
    linked_count = sync_linked_skills(cwd, extra_paths=[])
    models_text = (rec / "MODELS_REGISTRY.md").read_text(encoding="utf-8", errors="ignore")
    model_state = "CONFIGURED" if is_models_configured(models_text) else "NEEDS_SCREENSHOT"

    print(
        f"INIT OK [.ai-records | created={len(created)} | linked_skills={linked_count} | models={model_state}]"
    )
    return 0


def cmd_save_models(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    one_shot = args.one_shot or args.heavy
    specialist = args.specialist or "Auto / Same as HEAVY"

    content = f"""# MODELS_REGISTRY.md — Persistent User Model Inventory & Routing Table

status: CONFIGURED
host_agent: {args.host}
updated_at: {today_str()}

## Available Models by Tier

| Tier | Model Name (Exact UI Label) | Thinking / Reasoning Effort | Best Assigned Tasks |
| :--- | :--- | :--- | :--- |
| **LIGHT** (Fast / Token-Saver) | {args.light} | {args.light_thinking} | Boilerplate, docs, rename, formatting, simple CRUD, test stubs |
| **BALANCED** (Daily Workhorse) | {args.balanced} | {args.balanced_thinking} | Feature build, UI components, API routes, standard bugfixes |
| **HEAVY** (Architect / One-Shot) | {args.heavy} | {args.heavy_thinking} | System architecture, Blueprinting, complex debug, security audit, One-Shot execution |
| **SPECIALIST** (Optional) | {specialist} | Auto | Multimodal/Vision, ultra-long context, specialized tasks |

## Quick Routing Defaults
- **Step-by-Step Default (`[LIGHT]`)**: `{args.light}` (Thinking: `{args.light_thinking}`)
- **Step-by-Step Default (`[BALANCED]`)**: `{args.balanced}` (Thinking: `{args.balanced_thinking}`)
- **Step-by-Step Default (`[HEAVY]`)**: `{args.heavy}` (Thinking: `{args.heavy_thinking}`)
- **One-Shot Champion (`"jalankan sekaligus tanpa membuat kesalahan"`)**: `{one_shot}` (Thinking: `{args.heavy_thinking}`)
"""
    if args.notes:
        content += f"\n## Additional Inventory Notes\n{args.notes.strip()}\n"

    (rec / "MODELS_REGISTRY.md").write_text(content, encoding="utf-8")

    if not args.no_global_sync:
        ghub = global_hub_dir()
        ghub.mkdir(parents=True, exist_ok=True)
        (ghub / "MODELS_REGISTRY.md").write_text(content, encoding="utf-8")

    print(
        f"MODELS SAVED [host={args.host} | L={args.light} | B={args.balanced} | H={args.heavy} | global_sync={not args.no_global_sync}]"
    )
    return 0


def run_single_command(cmd: str, cwd: Path, timeout: int) -> Dict[str, Any]:
    start = time.perf_counter()
    env = os.environ.copy()
    env["CI"] = "true"
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"
    kwargs: Dict[str, Any] = {
        "cwd": str(cwd),
        "shell": True,
        "env": env,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
    }
    if IS_WINDOWS:
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kwargs["start_new_session"] = True

    try:
        proc = subprocess.Popen(cmd, **kwargs)
    except Exception as exc:
        elapsed = round(time.perf_counter() - start, 2)
        return {
            "cmd": cmd,
            "returncode": 127,
            "elapsed": elapsed,
            "output": f"Failed to launch command: {exc}",
            "timed_out": False,
        }

    try:
        out, _ = proc.communicate(timeout=timeout)
        elapsed = round(time.perf_counter() - start, 2)
        return {
            "cmd": cmd,
            "returncode": proc.returncode or 0,
            "elapsed": elapsed,
            "output": out or "",
            "timed_out": False,
        }
    except subprocess.TimeoutExpired:
        kill_process_tree(proc)
        try:
            out, _ = proc.communicate(timeout=2)
        except Exception:
            out = ""
        elapsed = round(time.perf_counter() - start, 2)
        return {
            "cmd": cmd,
            "returncode": 124,
            "elapsed": elapsed,
            "output": (out or "") + f"\nTIMEOUT after {timeout}s (process tree terminated)",
            "timed_out": True,
        }


def execute_parallel_commands(cwd: Path, commands: List[str], timeout: int) -> int:
    rec = ensure_records_dir(cwd)
    logs_dir = rec / "logs"
    t0 = time.perf_counter()

    max_workers = min(max(1, len(commands)), 8)
    results: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {
            pool.submit(run_single_command, cmd, cwd, timeout): idx
            for idx, cmd in enumerate(commands)
        }
        ordered: List[Optional[Dict[str, Any]]] = [None] * len(commands)
        for fut in concurrent.futures.as_completed(future_map):
            ordered[future_map[fut]] = fut.result()
        results = [r for r in ordered if r is not None]

    total_elapsed = round(time.perf_counter() - t0, 2)

    # Write full raw log to disk (0 LLM tokens!)
    raw_sections: List[str] = [f"# Skill Agent Parallel Run ({now_str()})\n"]
    raw_char_total = 0
    for idx, res in enumerate(results, 1):
        raw_out = res["output"]
        raw_char_total += len(raw_out) + len(res["cmd"])
        raw_sections.append(
            f"\n## [{idx}] CMD: {res['cmd']} (exit={res['returncode']}, {res['elapsed']}s)\n{raw_out}\n"
        )
    log_file = logs_dir / "last_run.log"
    log_file.write_text("".join(raw_sections), encoding="utf-8")

    failed = [r for r in results if r["returncode"] != 0]
    if not failed:
        summary_out = (
            f"PASS [{len(results)}/{len(results)} tasks | {total_elapsed}s"
        )
        raw_tokens = estimate_tokens("".join(raw_sections))
        comp_tokens = estimate_tokens(summary_out) + 8
        saved = max(0, raw_tokens - comp_tokens)
        final_msg = f"{summary_out} | saved ~{saved} tokens -> .ai-records/logs/last_run.log]"
    else:
        lines: List[str] = [
            f"FAIL [{len(failed)}/{len(results)} failed | {total_elapsed}s | full log: .ai-records/logs/last_run.log]"
        ]
        per_cmd_budget = max(5, 15 // max(1, len(failed)))
        for r in failed:
            lines.append(f"--- FAILED (exit {r['returncode']}): {r['cmd']} ---")
            lines.extend(compress_failure_output(r["output"], max_lines=per_cmd_budget))
        final_msg = "\n".join(lines)

    # Record token telemetry
    raw_tokens = estimate_tokens("".join(raw_sections))
    emitted_tokens = estimate_tokens(final_msg)
    metric = {
        "ts": now_str(),
        "tasks": len(results),
        "failed": len(failed),
        "raw_tokens": raw_tokens,
        "emitted_tokens": emitted_tokens,
        "saved_tokens": max(0, raw_tokens - emitted_tokens),
    }
    with (logs_dir / "token_metrics.jsonl").open("a", encoding="utf-8") as mf:
        mf.write(json.dumps(metric) + "\n")

    print(final_msg)
    return 0 if not failed else 1


def cmd_run_parallel(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    if not args.commands:
        print("NO COMMANDS PROVIDED")
        return 1
    return execute_parallel_commands(cwd, args.commands, args.timeout)


def detect_verify_commands(cwd: Path, tier: int) -> List[str]:
    cmds: List[str] = []

    pkg_json = cwd / "package.json"
    if pkg_json.exists():
        try:
            pkg = json.loads(pkg_json.read_text(encoding="utf-8"))
            scripts = pkg.get("scripts", {}) or {}
            pm = "pnpm" if (cwd / "pnpm-lock.yaml").exists() else (
                "yarn" if (cwd / "yarn.lock").exists() else (
                    "bun" if (cwd / "bun.lockb").exists() or (cwd / "bun.lock").exists() else "npm"
                )
            )
            run_prefix = f"{pm} run"
            if "typecheck" in scripts:
                cmds.append(f"{run_prefix} typecheck")
            elif (cwd / "tsconfig.json").exists():
                cmds.append("npx --no-install tsc --noEmit")
            if "lint" in scripts:
                cmds.append(f"{run_prefix} lint")
            if "test" in scripts and "no test specified" not in scripts["test"]:
                cmds.append(f"{run_prefix} test")
            if tier >= 2 and "build" in scripts:
                cmds.append(f"{run_prefix} build")
        except (OSError, json.JSONDecodeError):
            cmds = [c for c in cmds]

    if (cwd / "Cargo.toml").exists():
        cmds.append("cargo test" if tier >= 2 else "cargo check")

    if (cwd / "go.mod").exists():
        cmds.append("go test ./...")

    py_files: List[Path] = []
    for root, dirs, files in os.walk(cwd):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for f in files:
            if f.endswith(".py"):
                py_files.append(Path(root) / f)
        if len(py_files) >= 60:
            break

    if py_files:
        py_exe = f'"{sys.executable}"'
        has_tests = (cwd / "tests").is_dir() or any(
            p.name.startswith("test_") or p.name.endswith("_test.py") for p in py_files
        )
        if has_tests:
            cmds.append(f"{py_exe} -m unittest discover -s tests -p \"test_*.py\"" if (cwd / "tests").is_dir() else f"{py_exe} -m unittest")
        # Fast syntax compilation check across discovered python files
        rel_targets = " ".join(f'"{p.relative_to(cwd)}"' for p in py_files[:40])
        cmds.append(f"{py_exe} -m py_compile {rel_targets}")

    if not cmds:
        # Fallback lightweight JSON syntax validation if any json files exist
        py_exe = f'"{sys.executable}"'
        cmds.append(
            f'{py_exe} -c "import pathlib,json; [json.loads(p.read_text(encoding=\'utf-8\')) for p in pathlib.Path(\'.\').glob(\'*.json\')]; print(\'Syntax sanity OK\')"'
        )
    return cmds


def _is_ignored_hygiene_path(rel_posix: str) -> bool:
    low = rel_posix.lower().replace("\\", "/")
    name = Path(low).name
    if low.startswith((".ai-records/", ".agents/", ".claude/", ".codex/", ".opencode/", "skills/")):
        return True
    if low.endswith(".md"):
        return True
    if name.startswith("test_") or ".test." in name or ".spec." in name or "/tests/" in f"/{low}":
        return True
    return False


def _git_has_head(cwd: Path) -> bool:
    return (
        subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=str(cwd),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        ).returncode
        == 0
    )


def _git_added_lines(cwd: Path) -> List[Tuple[str, int, str]]:
    results: List[Tuple[str, int, str]] = []
    diff_cmd = ["git", "diff", "--unified=0"] + (["HEAD"] if _git_has_head(cwd) else [])
    diff_res = subprocess.run(
        diff_cmd,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    current_file = ""
    current_line = 0
    for raw in diff_res.stdout.splitlines():
        if raw.startswith("+++ b/"):
            current_file = raw[6:].strip()
            continue
        if raw.startswith("@@ "):
            m = re.search(r"\+(\d+)(?:,\d+)?", raw)
            current_line = int(m.group(1)) if m else 1
            continue
        if raw.startswith("+") and not raw.startswith("+++"):
            if current_file and not _is_ignored_hygiene_path(current_file):
                results.append((current_file, current_line, raw[1:]))
            current_line += 1

    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    for rel in untracked.stdout.splitlines():
        rel_clean = rel.strip().replace("\\", "/")
        if not rel_clean or _is_ignored_hygiene_path(rel_clean):
            continue
        full = cwd / rel_clean
        if not full.is_file() or is_ignored_file(full) or is_secret_file(full.name) or full.stat().st_size > 200_000:
            continue
        for lineno, text in enumerate(full.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            results.append((rel_clean, lineno, text))
    return results


def run_hygiene_check(cwd: Path, explicit_files: Optional[List[str]] = None) -> int:
    lines_to_scan: List[Tuple[str, int, str]] = []
    if explicit_files:
        for f in explicit_files:
            p = (cwd / f).resolve()
            if p.is_file():
                rel = p.relative_to(cwd).as_posix()
                if _is_ignored_hygiene_path(rel) or is_secret_file(p.name):
                    continue
                for lineno, text in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                    lines_to_scan.append((rel, lineno, text))
    elif (cwd / ".git").exists():
        lines_to_scan = _git_added_lines(cwd)
    else:
        rel_files, _ = collect_project_files(cwd, max_files=300)
        for rel, full in rel_files:
            if _is_ignored_hygiene_path(rel) or is_secret_file(full.name):
                continue
            if full.stat().st_size > 200_000:
                continue
            for lineno, text in enumerate(full.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                lines_to_scan.append((rel, lineno, text))

    findings: List[str] = []
    for i, (rel, lineno, text) in enumerate(lines_to_scan):
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                findings.append(f"{rel}:L{lineno} | {label}: ***REDACTED***")
        for label, pat in DEBUG_PATTERNS + PLACEHOLDER_PATTERNS:
            if pat.search(text):
                findings.append(f"{rel}:L{lineno} | {label}: `{text.strip()[:60]}`")
        # Catch multi-line empty Python except:\n    pass & JS catch (...) {\n}
        if i + 1 < len(lines_to_scan):
            n_rel, n_lineno, n_text = lines_to_scan[i + 1]
            if n_rel == rel and n_lineno == lineno + 1:
                if re.match(r"^\s*except\b[^:]*:\s*$", text) and re.match(r"^\s*pass\s*(?:#.*)?$", n_text):
                    findings.append(f"{rel}:L{lineno} | Empty Catch/Except: `{text.strip()} pass`")
                elif re.match(r"^\s*\}?\s*catch\s*(?:\([^)]*\))?\s*\{\s*$", text) and re.match(r"^\s*\}\s*$", n_text):
                    findings.append(f"{rel}:L{lineno} | Empty Catch/Except: `{text.strip()} }}`")

    if findings:
        print(f"HYGIENE FAIL [{len(findings)} issue(s)]:")
        for item in findings[:15]:
            print(f"  - {item}")
        return 1
    print("HYGIENE PASS [0 secrets, debug leftovers, TODOs, placeholders, or empty catches]")
    return 0


def run_diff_budget_check(cwd: Path, max_files: int = 3, max_lines: int = 150) -> int:
    if not (cwd / ".git").exists():
        print("DIFF_BUDGET SKIP [not a git repository]")
        return 0
    cmd = ["git", "diff", "--numstat"] + (["HEAD"] if _git_has_head(cwd) else [])
    res = subprocess.run(
        cmd,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    touched_files = 0
    total_changed_lines = 0
    for ln in res.stdout.splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        rel = parts[2].strip().replace("\\", "/")
        if rel.startswith((".ai-records/", ".agents/")):
            continue
        touched_files += 1
        adds = int(parts[0]) if parts[0].isdigit() else 0
        dels = int(parts[1]) if parts[1].isdigit() else 0
        total_changed_lines += adds + dels

    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    for rel in untracked.stdout.splitlines():
        rel_clean = rel.strip().replace("\\", "/")
        if not rel_clean or rel_clean.startswith((".ai-records/", ".agents/")):
            continue
        full = cwd / rel_clean
        if full.is_file() and not is_ignored_file(full):
            touched_files += 1
            total_changed_lines += len(full.read_text(encoding="utf-8", errors="ignore").splitlines())

    if touched_files > max_files or total_changed_lines > max_lines:
        print(
            f"DIFF_BUDGET OVER [{touched_files}/{max_files} files, {total_changed_lines}/{max_lines} lines -> escalate to BUILD/BLUEPRINT]"
        )
        return 1
    print(f"DIFF_BUDGET PASS [{touched_files}/{max_files} files, {total_changed_lines}/{max_lines} lines]")
    return 0


def cmd_hygiene(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    explicit = [f.strip() for f in args.files.split(",") if f.strip()] if args.files else None
    return run_hygiene_check(cwd, explicit)


def cmd_diff_budget(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    return run_diff_budget_check(cwd, args.max_files, args.max_lines)


def cmd_find(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    q = args.query.strip().lower()
    if not q:
        print("FIND ERROR: empty query")
        return 1
    rec = cwd / ".ai-records"
    targets = [rec / "CODEBASE_MAP.md", rec / "PROJECT_MEMORY.md"]
    hits: List[str] = []
    for t in targets:
        if not t.exists():
            continue
        for ln in t.read_text(encoding="utf-8", errors="ignore").splitlines():
            if q in ln.lower() and not ln.startswith("#"):
                hits.append(f"[{t.name}] {ln.strip()[:160]}")
                if len(hits) >= args.limit:
                    break
        if len(hits) >= args.limit:
            break
    if not hits:
        print(f"FIND [{args.query}]: 0 matches (run `san_engine.py onboard .` first if not scanned)")
        return 0
    print(f"FIND [{args.query}] ({len(hits)} hit(s)):")
    for h in hits:
        print(f"  {h}")
    return 0


def cmd_find_history(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    q = args.query.strip().lower()
    if not q:
        print("FIND_HISTORY ERROR: empty query")
        return 1
    rec = cwd / ".ai-records"
    hits: List[str] = []
    for name in ("WORK_LOG.md", "MISTAKES_GUARD.md", "MISTAKES_ARCHIVE.md"):
        t = rec / name
        if not t.exists():
            continue
        for idx, ln in enumerate(t.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if q in ln.lower():
                hits.append(f"[{name}:L{idx}] {ln.strip()[:160]}")
                if len(hits) >= args.limit:
                    break
        if len(hits) >= args.limit:
            break
    if not hits:
        print(f"FIND_HISTORY [{args.query}]: 0 matches")
        return 0
    print(f"FIND_HISTORY [{args.query}] ({len(hits)} hit(s)):")
    for h in hits:
        print(f"  {h}")
    return 0


def cmd_prune(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    mg = rec / "MISTAKES_GUARD.md"
    arch = rec / "MISTAKES_ARCHIVE.md"
    archived_count = 0

    if mg.exists():
        lines = mg.read_text(encoding="utf-8", errors="ignore").splitlines()
        headers = [ln for ln in lines if not ln.lstrip().startswith("- ")]
        rules = [ln for ln in lines if ln.lstrip().startswith("- ")]
        if len(rules) > args.max_mistakes:
            keep = rules[-args.max_mistakes :]
            overflow = rules[: len(rules) - args.max_mistakes]
            archived_count = len(overflow)
            prev_arch = arch.read_text(encoding="utf-8", errors="ignore") if arch.exists() else "# MISTAKES_ARCHIVE.md\n"
            atomic_write_text(
                arch,
                prev_arch.rstrip() + f"\n\n## Archived {today_str()}\n" + "\n".join(overflow) + "\n",
            )
            atomic_write_text(mg, "\n".join(headers).rstrip() + "\n\n" + "\n".join(keep) + "\n")

    active_trimmed = False
    active_p = rec / "ACTIVE_STATE.md"
    if active_p.exists():
        a_lines = active_p.read_text(encoding="utf-8", errors="ignore").splitlines()
        if len(a_lines) > 35:
            atomic_write_text(active_p, "\n".join(a_lines[:35]) + "\n")
            active_trimmed = True

    print(f"PRUNE OK [archived_mistakes={archived_count} | max={args.max_mistakes} | active_trimmed={active_trimmed}]")
    return 0


def parse_models_registry(cwd: Path) -> Dict[str, Any]:
    """Read configured model inventory from local .ai-records/ or global hub."""
    candidates = [
        cwd / ".ai-records" / "MODELS_REGISTRY.md",
        global_hub_dir() / "MODELS_REGISTRY.md",
    ]
    result: Dict[str, Any] = {
        "status": "UNCONFIGURED",
        "LIGHT": ("LIGHT model", "Low"),
        "BALANCED": ("BALANCED model", "Medium"),
        "HEAVY": ("HEAVY model", "High"),
        "SPECIALIST": ("SPECIALIST model", "Auto"),
        "source": "",
    }
    for path in candidates:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if is_models_configured(text):
            result["status"] = "CONFIGURED"
            result["source"] = str(path)
            for tier in ("LIGHT", "BALANCED", "HEAVY", "SPECIALIST"):
                m = re.search(
                    rf"\|\s*\*\*{tier}\*\*[^|]*\|\s*([^|]+)\|\s*([^|]+)\|",
                    text,
                )
                if m:
                    result[tier] = (m.group(1).strip(), m.group(2).strip())
            return result
    return result


def classify_prompt_text(prompt: str) -> Dict[str, Any]:
    """Deterministic 0-token task classifier for Indonesian & English prompts."""
    low = prompt.strip().lower()
    if not low:
        return {"kind": "QA", "tier": "LIGHT", "module": "NONE", "needs_model_notice": False, "reason": "empty prompt"}

    # Heavy / Architect / Audit / One-Shot patterns
    if any(k in low for k in (
        "jalankan sekaligus", "one-shot", "one shot", "arsitektur", "architecture",
        "security audit", "audit keamanan", "migrasi besar", "rewrite", "seluruh project",
        "semua file", "periksa semua", "cek kebenaran", "full audit", "deep debug",
        "upgrade skill", "redesign",
    )):
        is_audit = any(k in low for k in ("periksa semua", "semua file", "cek kebenaran", "audit"))
        return {
            "kind": "AUDIT" if is_audit else "HEAVY_BUILD",
            "tier": "HEAVY",
            "module": "07-research-docs-product" if is_audit else "06-debug-refactor-test",
            "needs_model_notice": True,
            "reason": "multi-file audit/architecture/one-shot task",
        }

    # Debug / Fix / Crash / Wrongness patterns
    if any(k in low for k in (
        "debug", "bug", "error", "err", "crash", "fail", "gagal", "rusak", "benerin",
        "perbaiki", "fix", "traceback", "exception", "tidak jalan", "gak jalan", "nggak jalan",
        "wrong", "salah", "stuck", "hang", "timeout",
    )):
        is_complex = any(k in low for k in ("complex", "rumit", "parah", "berulang", "intermittent", "race", "deadlock", "memory leak", "multi"))
        return {
            "kind": "DEBUG",
            "tier": "HEAVY" if is_complex else "BALANCED",
            "module": "06-debug-refactor-test",
            "needs_model_notice": True,
            "reason": "debugging/bugfix task (recommend model before patching)",
        }

    # Onboarding / Scan patterns
    if any(k in low for k in ("onboard", "scan project", "telusuri project", "baca semua", "peta project")):
        return {
            "kind": "ONBOARD",
            "tier": "LIGHT",
            "module": "07-research-docs-product",
            "needs_model_notice": True,
            "reason": "project scan (use san_engine.py onboard . at 0 LLM tokens)",
        }

    # Feature Build / Refactor / UI / Backend patterns
    if any(k in low for k in (
        "buat ", "bikin ", "tambah ", "implement", "refactor", "build", "create ",
        "update ", "ubah ", "ganti ", "edit ", "pasang ", "install", "integrasi",
        "deploy", "api ", "endpoint", "database", "schema", "komponen", "halaman",
        "ui ", "frontend", "backend", "test ", "unit test",
    )):
        mod = "02-backend-api-data" if any(k in low for k in ("api", "db", "database", "sql", "schema", "backend", "endpoint")) else (
            "01-web-frontend-ui" if any(k in low for k in ("ui", "css", "html", "halaman", "komponen", "frontend", "react", "next", "tailwind")) else (
                "04-devops-cloud-security" if any(k in low for k in ("docker", "ci", "deploy", "security", "auth", "env")) else "00-cognitive-upgrade"
            )
        )
        return {
            "kind": "BUILD",
            "tier": "BALANCED",
            "module": mod,
            "needs_model_notice": True,
            "reason": "code modification / feature build task",
        }

    # Pure Q&A / Brainstorming / Basic Explanation
    return {
        "kind": "QA",
        "tier": "LIGHT",
        "module": "NONE",
        "needs_model_notice": False,
        "reason": "basic Q&A or short follow-up",
    }


def detect_changed_files(cwd: Path, limit: int = 25) -> List[str]:
    """Return list of changed/untracked files outside .ai-records/ using git status."""
    if not (cwd / ".git").exists():
        return []
    res = subprocess.run(
        ["git", "status", "--short"],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    files: List[str] = []
    for ln in res.stdout.splitlines():
        if len(ln) < 4:
            continue
        rel = ln[3:].strip().replace("\\", "/")
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip()
        if rel.startswith(".ai-records/"):
            continue
        if rel and rel not in files:
            files.append(rel)
        if len(files) >= limit:
            break
    return files


def append_mistake_rule(cwd: Path, category: str, issue: str, fix: str, max_mistakes: int = 30) -> Tuple[bool, int]:
    """Atomically append a deduplicated mistake/wrongness guard rule and rotate overflow."""
    rec = ensure_records_dir(cwd)
    mg = rec / "MISTAKES_GUARD.md"
    arch = rec / "MISTAKES_ARCHIVE.md"
    if not mg.exists():
        mg.write_text("# MISTAKES_GUARD.md — Learned Mistakes & Anti-Regression Rules\n\n", encoding="utf-8")

    issue_clean = re.sub(r"\s+", " ", issue.strip())
    fix_clean = re.sub(r"\s+", " ", fix.strip())
    cat_clean = (category or "GENERAL").strip().upper()
    entry = f"- [{today_str()}] [{cat_clean}] {issue_clean} -> FIX: {fix_clean}"

    existing = mg.read_text(encoding="utf-8", errors="ignore")
    if issue_clean.lower() in existing.lower():
        return False, 0

    lines = existing.splitlines()
    headers = [ln for ln in lines if not ln.lstrip().startswith("- ")]
    rules = [ln for ln in lines if ln.lstrip().startswith("- ")]
    rules.append(entry)

    archived_count = 0
    if len(rules) > max_mistakes:
        keep = rules[-max_mistakes:]
        overflow = rules[: len(rules) - max_mistakes]
        archived_count = len(overflow)
        prev_arch = arch.read_text(encoding="utf-8", errors="ignore") if arch.exists() else "# MISTAKES_ARCHIVE.md\n"
        atomic_write_text(
            arch,
            prev_arch.rstrip() + f"\n\n## Archived {today_str()}\n" + "\n".join(overflow) + "\n",
        )
        rules = keep

    atomic_write_text(mg, "\n".join(headers).rstrip() + "\n\n" + "\n".join(rules) + "\n")
    return True, archived_count


def write_verify_stamp(cwd: Path, ok: bool, tier: int, hygiene: bool, tracked: bool, summary: str, changed_files: List[str]) -> None:
    """Write deterministic verification stamp consumed by sa_hook.py."""
    rec = ensure_records_dir(cwd)
    stamp = {
        "ts": now_str(),
        "epoch": time.time(),
        "ok": ok,
        "tier": tier,
        "hygiene": hygiene,
        "tracked": tracked,
        "summary": summary,
        "changed_files": changed_files[:20],
    }
    atomic_write_text(rec / ".last_verified.json", json.dumps(stamp, indent=2) + "\n")


def cmd_classify_task(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    info = classify_prompt_text(args.prompt)
    models = parse_models_registry(cwd)
    tier = info["tier"]
    model_name, thinking = models.get(tier, (f"{tier} model", "Auto"))
    print(
        f"ROUTE [kind={info['kind']} | tier={tier} | module={info['module']} "
        f"| model={model_name} | thinking={thinking} | models_status={models['status']} "
        f"| notice={'YES' if info['needs_model_notice'] else 'NO'}]"
    )
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    """Ultra-compact <=20-line digest replacing reading 5 separate .ai-records files."""
    cwd = Path(args.cwd).resolve()
    rec = cwd / ".ai-records"
    if not rec.exists():
        print("BRIEF [MISSING .ai-records -> run: san_engine.py onboard .]")
        return 0

    models = parse_models_registry(cwd)
    lines = [
        f"BRIEF [{cwd.name} | models={models['status']} | L={models['LIGHT'][0]}({models['LIGHT'][1]}) | B={models['BALANCED'][0]}({models['BALANCED'][1]}) | H={models['HEAVY'][0]}({models['HEAVY'][1]})]"
    ]

    fp_file = rec / "project_fingerprint.json"
    if fp_file.exists():
        try:
            fp = json.loads(fp_file.read_text(encoding="utf-8", errors="ignore"))
            fw = ", ".join(fp.get("frameworks", [])[:5]) or fp.get("top_lang", "-")
            lines.append(
                f"MAP: {fp.get('file_count', 0)}f/{fp.get('total_lines', 0)}L | stack={fw} | routes={fp.get('routes_count', 0)} | tables={fp.get('tables_count', 0)} | todos={fp.get('todos_count', 0)}"
            )
        except (OSError, json.JSONDecodeError):
            lines.append("MAP: fingerprint unreadable (run `san_engine.py onboard --force`)")

    active_p = rec / "ACTIVE_STATE.md"
    if active_p.exists():
        a_txt = active_p.read_text(encoding="utf-8", errors="ignore")
        kv = {}
        for k in ("phase", "execution_mode", "current_step", "last_verified"):
            m = re.search(rf"^{k}:\s*(.+)$", a_txt, re.MULTILINE)
            if m:
                kv[k] = m.group(1).strip()[:70]
        if kv:
            lines.append("STATE: " + " | ".join(f"{k}={v}" for k, v in kv.items()))

    bp_p = rec / "BLUEPRINT.md"
    if bp_p.exists():
        bp_lines = bp_p.read_text(encoding="utf-8", errors="ignore").splitlines()
        done_cnt = sum(1 for ln in bp_lines if re.match(r"^\s*-\s*\[x\]", ln, re.IGNORECASE))
        pending = [ln.strip()[:90] for ln in bp_lines if re.match(r"^\s*-\s*\[\s\]", ln)]
        lines.append(f"ROADMAP: done={done_cnt} | pending={len(pending)}" + (f" | next={pending[0]}" if pending else ""))

    mg_p = rec / "MISTAKES_GUARD.md"
    if mg_p.exists():
        rules = [ln.strip()[:100] for ln in mg_p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.lstrip().startswith("- ")]
        if rules:
            lines.append(f"MISTAKES ({len(rules)} active, latest): {rules[-1]}")

    wl_p = rec / "WORK_LOG.md"
    if wl_p.exists():
        entries = [ln.strip() for ln in wl_p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.startswith("### [")]
        if entries:
            lines.append(f"LAST_LOG: {entries[-1][:110]} (total={len(entries)})")

    changed = detect_changed_files(cwd, limit=8)
    if changed:
        lines.append(f"DIRTY ({len(changed)}): {', '.join(changed[:6])}")

    print("\n".join(lines[:18]))
    return 0


def cmd_log_mistake(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    added, archived = append_mistake_rule(cwd, args.category, args.issue, args.fix, args.max_mistakes)
    if not added:
        print(f"MISTAKE SKIP [already logged]: {args.issue[:80]}")
        return 0
    if args.track:
        rec = ensure_records_dir(cwd)
        wl = rec / "WORK_LOG.md"
        if not wl.exists():
            wl.write_text("# WORK_LOG.md — Always-On Chronological Activity Record\n\n---\n", encoding="utf-8")
        with wl.open("a", encoding="utf-8") as wf:
            wf.write(
                f"\n### [{now_str()}] Mistake Guarded [{args.category.upper()}]\n"
                f"- **Issue / Wrongness**: {args.issue}\n"
                f"- **Fix / Prevention**: {args.fix}\n"
            )
    print(f"MISTAKE LOGGED [{args.category.upper()} | archived={archived} -> .ai-records/MISTAKES_GUARD.md]")
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    """0-token full project truth & integrity check (records, drift, hygiene, tests)."""
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    ts = now_str()
    checks: List[Tuple[str, str, str]] = []
    has_fail = False

    # 1. Check .ai-records completeness
    required_files = [
        "ACTIVE_STATE.md", "BLUEPRINT.md", "CODEBASE_MAP.md", "HANDOFF_CAPSULE.md",
        "LINKED_SKILLS.md", "MISTAKES_GUARD.md", "MODELS_REGISTRY.md",
        "PROJECT_MEMORY.md", "WORK_LOG.md",
    ]
    missing = [f for f in required_files if not (rec / f).exists()]
    if missing:
        checks.append(("Records", "WARN", f"Missing: {', '.join(missing)} (run `onboard .`)"))
    else:
        checks.append(("Records", "PASS", f"All {len(required_files)} core record files present"))

    # 2. Check ACTIVE_STATE line cap
    active_p = rec / "ACTIVE_STATE.md"
    if active_p.exists():
        al = len(active_p.read_text(encoding="utf-8", errors="ignore").splitlines())
        checks.append(("ACTIVE_STATE Cap", "PASS" if al <= 35 else "WARN", f"{al}/35 lines"))

    # 3. Check fingerprint drift (have project files changed since last onboard?)
    fp_file = rec / "project_fingerprint.json"
    rel_files, _ = collect_project_files(cwd)
    meaningful = [(rp, fp) for rp, fp in rel_files if not rp.startswith(".ai-records/")]
    cur_hash, cur_count = build_fingerprint(cwd, meaningful)
    if fp_file.exists():
        try:
            cached = json.loads(fp_file.read_text(encoding="utf-8", errors="ignore"))
            if cached.get("hash") == cur_hash and cached.get("file_count") == cur_count:
                checks.append(("Codebase Map Drift", "PASS", f"In sync ({cur_count} files)"))
            else:
                checks.append(("Codebase Map Drift", "WARN", f"Changed since last scan (cached={cached.get('file_count')}f, now={cur_count}f) -> run `onboard --force`"))
        except Exception:
            checks.append(("Codebase Map Drift", "WARN", "Unreadable project_fingerprint.json"))
    else:
        checks.append(("Codebase Map Drift", "WARN", "Never onboarded -> run `onboard .`"))

    # 4. Models registry
    models = parse_models_registry(cwd)
    checks.append(("Models Registry", "PASS" if models["status"] == "CONFIGURED" else "WARN", models["status"]))

    # 5. Track record alignment (last verify stamp vs dirty files)
    dirty = detect_changed_files(cwd, limit=20)
    stamp_p = rec / ".last_verified.json"
    if stamp_p.exists():
        try:
            st = json.loads(stamp_p.read_text(encoding="utf-8", errors="ignore"))
            tracked_lbl = "tracked=YES" if st.get("tracked") else "tracked=NO (gap!)"
            status = "PASS" if st.get("ok") and st.get("tracked") else "WARN"
            checks.append(("Last Verify Stamp", status, f"{st.get('ts')} | ok={st.get('ok')} | {tracked_lbl}"))
        except Exception:
            checks.append(("Last Verify Stamp", "WARN", "Corrupt .last_verified.json"))
    else:
        checks.append(("Last Verify Stamp", "WARN", "No verified run recorded yet"))
    if dirty:
        checks.append(("Uncommitted Files", "INFO", f"{len(dirty)} file(s): {', '.join(dirty[:8])}"))

    # 6. Full hygiene scan (secrets, debug leftovers, TODOs, placeholders, empty catches)
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        h_rc = run_hygiene_check(cwd, None)
    h_out = buf.getvalue().strip().splitlines()
    if h_rc == 0:
        checks.append(("Hygiene Scan", "PASS", h_out[0] if h_out else "Clean"))
    else:
        has_fail = True
        checks.append(("Hygiene Scan", "FAIL", " | ".join(ln.strip() for ln in h_out[:6])))

    # 7. Optional automated tests/syntax verification
    if not args.skip_tests:
        cmds = detect_verify_commands(cwd, args.tier)
        tbuf = io.StringIO()
        with redirect_stdout(tbuf):
            t_rc = execute_parallel_commands(cwd, cmds, args.timeout)
        t_out = tbuf.getvalue().strip().splitlines()
        if t_rc == 0:
            checks.append(("Tests & Syntax", "PASS", t_out[0] if t_out else "PASS"))
        else:
            has_fail = True
            checks.append(("Tests & Syntax", "FAIL", " | ".join(ln.strip() for ln in t_out[:6])))

    # 8. Write AUDIT_REPORT.md
    report_lines = [
        "# AUDIT_REPORT.md — Full Project Truth & Integrity Audit",
        "",
        f"audited_at: {ts}",
        f"project: {cwd.name}",
        f"files_scanned: {cur_count}",
        f"overall: {'FAIL' if has_fail else 'PASS'}",
        "",
        "| Check | Status | Details |",
        "| :--- | :--- | :--- |",
    ]
    for name, st, det in checks:
        safe_det = det.replace("|", "/")[:180]
        report_lines.append(f"| {name} | **{st}** | {safe_det} |")
    atomic_write_text(rec / "AUDIT_REPORT.md", "\n".join(report_lines) + "\n")

    # Emit compact stdout digest
    print(f"AUDIT [{'FAIL' if has_fail else 'PASS'} | {cwd.name} | files={cur_count} | report=.ai-records/AUDIT_REPORT.md]")
    for name, st, det in checks:
        if st != "PASS" or args.verbose:
            print(f"  - [{st}] {name}: {det[:140]}")
    return 1 if has_fail else 0


def cmd_verify(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    cmds = detect_verify_commands(cwd, args.tier)
    rc = execute_parallel_commands(cwd, cmds, args.timeout)
    changed_files = (
        [f.strip() for f in args.files.split(",") if f.strip()]
        if args.files
        else detect_changed_files(cwd)
    )
    if rc != 0:
        write_verify_stamp(cwd, False, args.tier, bool(args.hygiene), False, args.summary.strip(), changed_files)
        return rc

    if args.hygiene:
        explicit = [f.strip() for f in args.files.split(",") if f.strip()] if args.files else None
        h_rc = run_hygiene_check(cwd, explicit)
        if h_rc != 0:
            write_verify_stamp(cwd, False, args.tier, True, False, args.summary.strip(), changed_files)
            return h_rc

    if args.diff_budget:
        d_rc = run_diff_budget_check(cwd, args.max_files, args.max_lines)
        if d_rc != 0:
            write_verify_stamp(cwd, False, args.tier, bool(args.hygiene), False, args.summary.strip(), changed_files)
            return d_rc

    if args.track:
        summary = args.summary.strip() or f"Verified changes (tier {args.tier})"
        rec_ns = argparse.Namespace(
            cwd=str(cwd),
            summary=summary,
            before=args.before or "Previous workspace state",
            after=args.after or summary,
            verified=f"PASS (tier {args.tier}" + (" + hygiene" if args.hygiene else "") + ")",
            limits=args.limits,
            phase=args.phase,
            mode=args.mode,
            step=args.step,
            check_step=args.check_step,
            next=args.next,
            files=",".join(changed_files),
            mistake=getattr(args, "mistake", ""),
            mistake_category=getattr(args, "mistake_category", "DEBUG"),
        )
        cmd_record(rec_ns)
        write_verify_stamp(cwd, True, args.tier, bool(args.hygiene), True, summary, changed_files)
    else:
        write_verify_stamp(cwd, True, args.tier, bool(args.hygiene), False, args.summary.strip(), changed_files)
        print("WARN [UNTRACKED]: verify passed without --track. Run `san_engine.py record` or pass `--track` so every change is logged.")

    return 0


def cmd_bg_worker(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    status_path = Path(args.status_file).resolve()
    log_path = Path(args.log_file).resolve()
    t0 = time.perf_counter()

    with log_path.open("w", encoding="utf-8", errors="replace") as lf:
        proc = subprocess.Popen(
            args.command,
            cwd=str(cwd),
            shell=True,
            stdout=lf,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        status_data = {
            "name": args.name,
            "cmd": args.command,
            "pid": proc.pid,
            "status": "RUNNING",
            "started_at": now_str(),
            "log_file": str(log_path),
        }
        status_path.write_text(json.dumps(status_data, indent=2), encoding="utf-8")
        rc = proc.wait()

    elapsed = round(time.perf_counter() - t0, 2)
    raw = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    tail = ["PASS"] if rc == 0 else compress_failure_output(raw, max_lines=10)
    status_data.update(
        {
            "status": "PASS" if rc == 0 else "FAIL",
            "exit_code": rc,
            "elapsed_sec": elapsed,
            "finished_at": now_str(),
            "signal_summary": tail,
        }
    )
    status_path.write_text(json.dumps(status_data, indent=2), encoding="utf-8")
    return rc


def cmd_run_bg(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    logs_dir = rec / "logs"
    safe_name = re.sub(r"[^a-zA-Z0-9_\-]", "_", args.name)
    status_file = logs_dir / f"bg_{safe_name}.json"
    log_file = logs_dir / f"bg_{safe_name}.log"
    command_str = " ".join(args.cmd).strip()
    if command_str.startswith("-- "):
        command_str = command_str[3:].strip()
    elif command_str == "--":
        command_str = ""
    if not command_str:
        print("ERROR: missing background command after --")
        return 1

    worker_cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        "_bg-worker",
        "--cwd",
        str(cwd),
        "--name",
        safe_name,
        "--status-file",
        str(status_file),
        "--log-file",
        str(log_file),
        "--command",
        command_str,
    ]

    creationflags = 0
    popen_kwargs: Dict[str, Any] = {
        "cwd": str(cwd),
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
    }
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(
            subprocess, "DETACHED_PROCESS", 0
        )
        popen_kwargs["creationflags"] = creationflags
    else:
        popen_kwargs["start_new_session"] = True

    proc = subprocess.Popen(worker_cmd, **popen_kwargs)
    # Wait briefly (up to 0.35s) for initial status file creation
    for _ in range(7):
        if status_file.exists():
            break
        time.sleep(0.05)

    print(
        f"BG STARTED [job={safe_name} | worker_pid={proc.pid} | status=.ai-records/logs/bg_{safe_name}.json]"
    )
    return 0


def cmd_bg_status(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    logs_dir = ensure_records_dir(cwd) / "logs"
    files = (
        [logs_dir / f"bg_{re.sub(r'[^a-zA-Z0-9_-]', '_', args.name)}.json"]
        if args.name
        else sorted(logs_dir.glob("bg_*.json"))
    )
    if not files or not files[0].exists():
        print("BG STATUS: no matching background jobs")
        return 0

    for sf in files:
        data = json.loads(sf.read_text(encoding="utf-8"))
        line = f"BG [{data.get('name')}] {data.get('status')} (pid={data.get('pid')}, exit={data.get('exit_code', '-')}, elapsed={data.get('elapsed_sec', '-')}s)"
        print(line)
        if data.get("status") == "FAIL":
            for err_ln in data.get("signal_summary", [])[:8]:
                print(f"  ! {err_ln}")
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    ts = now_str()

    raw_files = getattr(args, "files", "") or ""
    changed_files = [f.strip() for f in raw_files.split(",") if f.strip()] if raw_files else detect_changed_files(cwd)
    files_line = ", ".join(f"`{f}`" for f in changed_files[:15]) if changed_files else "_not reported (non-git or metadata-only)_"
    if len(changed_files) > 15:
        files_line += f" (+{len(changed_files) - 15} more)"

    mistake_note = (getattr(args, "mistake", "") or "").strip()
    mistake_cat = (getattr(args, "mistake_category", "DEBUG") or "DEBUG").strip().upper()
    mistake_logged = False
    if mistake_note:
        added, _arch = append_mistake_rule(cwd, mistake_cat, mistake_note, args.after)
        mistake_logged = added

    # 1. Append WORK_LOG.md
    work_log = rec / "WORK_LOG.md"
    if not work_log.exists():
        work_log.write_text("# WORK_LOG.md — Always-On Chronological Activity Record\n\n---\n", encoding="utf-8")

    entry = (
        f"\n### [{ts}] {args.summary}\n"
        f"- **Mode / Step**: `{args.mode}` | `{args.step}`\n"
        f"- **Files Changed**: {files_line}\n"
        f"- **Before -> After**: {args.before} -> {args.after}\n"
        f"- **Verified**: {args.verified}\n"
    )
    if mistake_note:
        entry += f"- **Mistake / Wrongness Guarded**: [{mistake_cat}] {mistake_note}\n"
    entry += f"- **Limitations / Manual Scope**: {args.limits}\n"
    with work_log.open("a", encoding="utf-8") as wf:
        wf.write(entry)

    # 2. Update ACTIVE_STATE.md (strictly <= 35 lines!)
    active_state = (
        f"# ACTIVE_STATE.md — Live Session Snapshot (<= 35 Lines)\n\n"
        f"phase: {args.phase}\n"
        f"execution_mode: {args.mode}\n"
        f"current_step: {args.step}\n"
        f"last_verified: {ts} ({args.verified})\n"
        f"updated_at: {ts}\n\n"
        f"## Last Completed Action\n"
        f"- {args.summary}\n"
        f"- Files: {files_line}\n"
        f"- Before -> After: {args.before} -> {args.after}\n\n"
        f"## Pending Next Action\n"
        f"- {args.next}\n\n"
        f"## Known Agent Limitations / External Scope\n"
        f"- {args.limits}\n"
    )
    atomic_write_text(rec / "ACTIVE_STATE.md", active_state)

    # 3. Update HANDOFF_CAPSULE.md
    handoff = (
        f"# HANDOFF_CAPSULE.md — Instant Cross-Agent Continuity Capsule\n\n"
        f"- **Project**: {cwd.name}\n"
        f"- **Execution Mode**: {args.mode}\n"
        f"- **Current Blueprint Step**: {args.step}\n"
        f"- **Last Change**: {args.summary}\n"
        f"- **Files Changed**: {files_line}\n"
        f"- **Before -> After**: {args.before} -> {args.after}\n"
        f"- **Verification Status**: {args.verified} ({ts})\n"
        f"- **Limitations**: {args.limits}\n"
        f"- **Next Exact Action**: {args.next}\n"
    )
    atomic_write_text(rec / "HANDOFF_CAPSULE.md", handoff)

    # 4. Optional: mark step [x] in BLUEPRINT.md
    bp = rec / "BLUEPRINT.md"
    checked_msg = ""
    if args.check_step and bp.exists():
        bp_text = bp.read_text(encoding="utf-8")
        pattern = re.compile(
            rf"^(\s*-\s*)\[\s\](\s*\*\*Step\s+{re.escape(str(args.check_step))}\b.*)$",
            re.MULTILINE,
        )
        new_bp, count = pattern.subn(r"\1[x]\2", bp_text, count=1)
        if count > 0:
            atomic_write_text(bp, new_bp)
            checked_msg = f" | blueprint=Step {args.check_step}[x]"

    mistake_msg = " | mistake=LOGGED" if mistake_logged else ""
    print(f"RECORDED OK [{ts} | mode={args.mode} | files={len(changed_files)}{checked_msg}{mistake_msg}]")
    return 0


def parse_skill_frontmatter(md_path: Path) -> Tuple[str, str]:
    try:
        head = md_path.read_text(encoding="utf-8", errors="ignore")[:2500]
    except Exception:
        return md_path.parent.name, "Unreadable skill file"

    name = md_path.parent.name if md_path.name.upper() == "SKILL.MD" else md_path.stem
    desc = ""
    fm_match = re.match(r"^---\s*\n(.*?)\n---", head, re.DOTALL)
    if fm_match:
        fm = fm_match.group(1)
        nm = re.search(r"^name:\s*['\"]?([^'\"\n]+)['\"]?", fm, re.MULTILINE)
        if nm:
            name = nm.group(1).strip()
        # Handle single-line or folded >- / | YAML description
        dm = re.search(
            r"^description:\s*(?:>-\s*\n|\|\s*\n|>?\s*\n)?((?:[ \t]+.+\n?)+|.+)",
            fm,
            re.MULTILINE,
        )
        if dm:
            raw_desc = dm.group(1)
            desc = " ".join(ln.strip().strip("'\"") for ln in raw_desc.splitlines() if ln.strip())
    if not desc:
        for ln in head.splitlines():
            s = ln.strip()
            if s and not s.startswith(("---", "#")):
                desc = s
                break
    return name, (desc[:160] + "..." if len(desc) > 160 else desc or "External agent rule/skill")


def detect_skill_overlap_hints(skill_name: str, md_path: Path) -> List[str]:
    """Scan an external skill for common rule areas that might overlap with Skill Agent or other skills."""
    try:
        body = md_path.read_text(encoding="utf-8", errors="ignore")[:8000].lower()
    except Exception:
        return []

    hints: List[str] = []
    if any(k in body for k in ("git push", "auto-commit", "autocommit", "force-push", "reset --hard", "worktree")):
        hints.append(
            f"`{skill_name}` (Git/Execution overlap) -> Middle Ground: preserve its branch/worktree discipline, but enforce non-destructive confirmation before `git push` or history rewrites."
        )
    if any(k in body for k in ("tdd", "failing test first", "red-green", "red/green")):
        hints.append(
            f"`{skill_name}` (TDD/Testing overlap) -> Middle Ground: run its Red-Green-Refactor cycle inside each `BLUEPRINT.md` step using `san_engine.py verify` for near-zero token logs."
        )
    if any(k in body for k in ("verbose", "detailed report", "full code", "complete file", "walkthrough")):
        hints.append(
            f"`{skill_name}` (Output Verbosity overlap) -> Middle Ground: include 100% of its mandatory technical sections/checklists concisely inside the 4-Block `Before -> After` report without reprinting unchanged code."
        )
    return hints


def extract_existing_harmonization_decisions(linked_file: Path) -> List[str]:
    if not linked_file.exists():
        return []
    text = linked_file.read_text(encoding="utf-8", errors="ignore")
    marker = "## Active Harmonization Decisions"
    if marker not in text:
        return []
    tail = text.split(marker, 1)[1]
    decisions: List[str] = []
    for ln in tail.splitlines():
        s = ln.strip()
        if s.startswith("## "):
            break
        if s.startswith("- ") and "_No custom conflict" not in s:
            decisions.append(s)
    return decisions


def sync_linked_skills(cwd: Path, extra_paths: List[Path]) -> int:
    rec = ensure_records_dir(cwd)
    reg_json = rec / "external_skill_paths.json"
    saved_paths: List[str] = []
    if reg_json.exists():
        try:
            saved_paths = json.loads(reg_json.read_text(encoding="utf-8"))
        except Exception:
            saved_paths = []

    for ep in extra_paths:
        ep_str = str(ep.resolve())
        if ep_str not in saved_paths:
            saved_paths.append(ep_str)
    if saved_paths:
        reg_json.write_text(json.dumps(saved_paths, indent=2), encoding="utf-8")

    home = Path.home()
    candidate_roots = [
        cwd / ".agents" / "skills",
        cwd / ".claude" / "skills",
        cwd / ".codex" / "skills",
        cwd / ".opencode" / "skills",
        cwd / ".cursor" / "skills",
        cwd / ".cursor" / "rules",
        cwd / ".windsurf" / "skills",
        cwd / ".windsurf" / "rules",
        cwd / ".clinerules",
        cwd / ".roo" / "rules",
        cwd / ".kilocode" / "rules",
        cwd / ".github" / "skills",
        home / ".agents" / "skills",
        home / ".gemini" / "config" / "skills",
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".config" / "opencode" / "skills",
    ] + [Path(p) for p in saved_paths]

    discovered: Dict[str, Tuple[str, Path]] = {}
    for root in candidate_roots:
        if not root.exists():
            continue
        if root.is_file() and root.suffix.lower() in {".md", ".mdc"}:
            files = [root]
        else:
            files = list(root.glob("*/SKILL.md")) + list(root.glob("*.md")) + list(root.glob("*.mdc"))
            if (root / "SKILL.md").exists():
                files.append(root / "SKILL.md")

        for f in files:
            name, desc = parse_skill_frontmatter(f)
            norm = name.lower().strip()
            if norm in {"skill-agent", "skill_agent"}:
                continue
            if norm not in discovered:
                discovered[norm] = (desc, f.resolve())

    lines = [
        "# LINKED_SKILLS.md — Cross-Folder Multi-Skill Federation & Conflict Mediation",
        "",
        f"updated_at: {now_str()}",
        f"total_linked: {len(discovered)}",
        "",
        "## Safe Middle-Ground Precedence (Aturan Jalan Tengah)",
        "1. **User Prompt (`R1..Rn`) & Non-Destructive Safety**: Highest authority. Safer non-destructive rule always wins.",
        "2. **Domain / Framework Specificity**: Repo manifest + specialized domain skill beats generic defaults.",
        "3. **Workflow & Output Synthesis**: Embed domain workflows inside `BLUEPRINT.md` steps (`san_engine.py verify`) and summarize required domain outputs concisely inside the 4-Block `Before -> After` report.",
        "4. **Deadlock Tie-Breaker**: On irreconcilable clash, ask user ONE 2-line choice with a recommended middle ground and save via `san_engine.py resolve-conflict`.",
        "",
        "## Discovered Sibling & External Skills",
    ]
    overlap_notes: List[str] = []
    if not discovered:
        lines.append("- _No external sibling skills detected yet. Use `san_engine.py link-skill <path>` to link any external skill folder or rule file._")
    else:
        for norm_key in sorted(discovered.keys()):
            desc, fpath = discovered[norm_key]
            lines.append(f"- **`{norm_key}`** (`{fpath}`): {desc}")
            overlap_notes.extend(detect_skill_overlap_hints(norm_key, fpath))

    lines.extend(["", "## Automated Overlap & Middle-Ground Guidance"])
    if overlap_notes:
        for note in overlap_notes:
            lines.append(f"- {note}")
    else:
        lines.append("- No hard rule collisions detected; apply orthogonal layering (Domain Skill = *WHAT*, Skill Agent = *HOW*).")

    linked_md_path = rec / "LINKED_SKILLS.md"
    existing_decisions = extract_existing_harmonization_decisions(linked_md_path)
    lines.extend(["", "## Active Harmonization Decisions"])
    if existing_decisions:
        lines.extend(existing_decisions)
    else:
        lines.append("- _No custom conflict resolutions logged yet._")

    linked_md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(discovered)


def cmd_sync_skills(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    extras = [Path(p) for p in (args.extra_path or [])]
    count = sync_linked_skills(cwd, extras)
    print(f"SKILLS SYNCED [linked={count} -> .ai-records/LINKED_SKILLS.md]")
    return 0


def cmd_link_skill(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    target = Path(args.skill_path).expanduser().resolve()
    if not target.exists():
        print(f"ERROR: skill path not found: {target}")
        return 1
    count = sync_linked_skills(cwd, [target])
    print(f"SKILL LINKED [source={target} | total_linked={count}]")
    return 0


def cmd_resolve_conflict(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    rec = ensure_records_dir(cwd)
    linked_md = rec / "LINKED_SKILLS.md"
    if not linked_md.exists():
        sync_linked_skills(cwd, [])

    decisions = extract_existing_harmonization_decisions(linked_md)
    entry = f"- **[{today_str()}] {args.skills}**: {args.decision}"
    if entry not in decisions:
        decisions.append(entry)

    text = linked_md.read_text(encoding="utf-8")
    marker = "## Active Harmonization Decisions"
    head = text.split(marker, 1)[0] if marker in text else text.rstrip() + "\n\n"
    rebuilt = head + marker + "\n" + "\n".join(decisions) + "\n"
    linked_md.write_text(rebuilt, encoding="utf-8")
    print(f"CONFLICT RESOLVED [{args.skills} -> saved to .ai-records/LINKED_SKILLS.md]")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    mf = cwd / ".ai-records" / "logs" / "token_metrics.jsonl"
    if not mf.exists():
        print("STATS: 0 runs recorded yet")
        return 0

    runs = 0
    raw_sum = 0
    emit_sum = 0
    for ln in mf.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        row = json.loads(ln)
        runs += 1
        raw_sum += int(row.get("raw_tokens", 0))
        emit_sum += int(row.get("emitted_tokens", 0))

    saved = max(0, raw_sum - emit_sum)
    pct = round((saved / raw_sum) * 100.0, 1) if raw_sum > 0 else 0.0
    print(
        f"TOKEN STATS [runs={runs} | raw={raw_sum} tok | emitted={emit_sum} tok | saved={saved} tok ({pct}%)]"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Skill Agent Zero-Token Engine")
    sub = p.add_subparsers(dest="subcmd", required=True)

    p_onb = sub.add_parser("onboard", aliases=["scan"], help="Auto-detect GREENFIELD vs BROWNFIELD project and build deep .ai-records/ memory")
    p_onb.add_argument("--cwd", default=".")
    p_onb.add_argument("--force", action="store_true", help="Force fresh deep rescan ignoring cached fingerprint")
    p_onb.set_defaults(func=cmd_onboard)

    p_init = sub.add_parser("init", help="Initialize .ai-records/ and sync global models + linked skills")
    p_init.add_argument("--cwd", default=".")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_models = sub.add_parser("save-models", help="Persist user model inventory from onboarding screenshot")
    p_models.add_argument("--cwd", default=".")
    p_models.add_argument("--host", default="Universal-Agent")
    p_models.add_argument("--light", required=True)
    p_models.add_argument("--light-thinking", default="Off / Low")
    p_models.add_argument("--balanced", required=True)
    p_models.add_argument("--balanced-thinking", default="Medium")
    p_models.add_argument("--heavy", required=True)
    p_models.add_argument("--heavy-thinking", default="High")
    p_models.add_argument("--specialist", default="")
    p_models.add_argument("--one-shot", default="")
    p_models.add_argument("--notes", default="")
    p_models.add_argument("--no-global-sync", action="store_true")
    p_models.set_defaults(func=cmd_save_models)

    p_par = sub.add_parser("run-parallel", help="Run multiple commands in parallel with RTK-style output compression")
    p_par.add_argument("--cwd", default=".")
    p_par.add_argument("--timeout", type=int, default=120)
    p_par.add_argument("commands", nargs="+")
    p_par.set_defaults(func=cmd_run_parallel)

    p_ver = sub.add_parser("verify", help="1-roundtrip parallel verification + optional hygiene, diff-budget, and auto-record")
    p_ver.add_argument("cwd", nargs="?", default=".")
    p_ver.add_argument("--tier", type=int, choices=[1, 2], default=1)
    p_ver.add_argument("--timeout", type=int, default=120)
    p_ver.add_argument("--hygiene", action="store_true", help="Also run secret/debug/TODO/empty-catch hygiene scan")
    p_ver.add_argument("--files", default="", help="Optional comma-separated file list for --hygiene")
    p_ver.add_argument("--diff-budget", action="store_true", help="Also enforce surgical diff-budget limit")
    p_ver.add_argument("--max-files", type=int, default=3)
    p_ver.add_argument("--max-lines", type=int, default=150)
    p_ver.add_argument("--track", action="store_true", help="Auto-record passing run into .ai-records/")
    p_ver.add_argument("--summary", default="")
    p_ver.add_argument("--before", default="")
    p_ver.add_argument("--after", default="")
    p_ver.add_argument("--limits", default="None outside workspace scope")
    p_ver.add_argument("--phase", default="BUILD")
    p_ver.add_argument("--mode", default="UNSET")
    p_ver.add_argument("--step", default="Ad-hoc")
    p_ver.add_argument("--check-step", default="")
    p_ver.add_argument("--next", default="Await next user prompt")
    p_ver.add_argument("--mistake", default="", help="Optional bug/wrongness description to log into MISTAKES_GUARD.md")
    p_ver.add_argument("--mistake-category", default="DEBUG")
    p_ver.set_defaults(func=cmd_verify)

    p_cls = sub.add_parser("classify-task", aliases=["route"], help="0-token task classifier & exact model recommender")
    p_cls.add_argument("--cwd", default=".")
    p_cls.add_argument("prompt")
    p_cls.set_defaults(func=cmd_classify_task)

    p_brf = sub.add_parser("brief", help="1-call ultra-compact <=18-line project context digest (saves tokens)")
    p_brf.add_argument("--cwd", default=".")
    p_brf.set_defaults(func=cmd_brief)

    p_lm = sub.add_parser("log-mistake", help="Atomically record a mistake/wrongness rule into MISTAKES_GUARD.md")
    p_lm.add_argument("--cwd", default=".")
    p_lm.add_argument("--category", default="DEBUG")
    p_lm.add_argument("--issue", required=True)
    p_lm.add_argument("--fix", required=True)
    p_lm.add_argument("--max-mistakes", type=int, default=30)
    p_lm.add_argument("--track", action="store_true", help="Also append entry to WORK_LOG.md")
    p_lm.set_defaults(func=cmd_log_mistake)

    p_aud = sub.add_parser("audit", help="0-token full truth & integrity audit (records, drift, hygiene, tests)")
    p_aud.add_argument("cwd", nargs="?", default=".")
    p_aud.add_argument("--tier", type=int, choices=[1, 2], default=1)
    p_aud.add_argument("--timeout", type=int, default=120)
    p_aud.add_argument("--skip-tests", action="store_true")
    p_aud.add_argument("--verbose", action="store_true")
    p_aud.set_defaults(func=cmd_audit)

    p_hyg = sub.add_parser("hygiene", help="Scan diff/files for leaked secrets, debug leftovers, TODOs, placeholders, and empty catches")
    p_hyg.add_argument("cwd", nargs="?", default=".")
    p_hyg.add_argument("--files", default="")
    p_hyg.set_defaults(func=cmd_hygiene)

    p_db = sub.add_parser("diff-budget", help="Check whether uncommitted changes fit SURGICAL limits")
    p_db.add_argument("cwd", nargs="?", default=".")
    p_db.add_argument("--max-files", type=int, default=3)
    p_db.add_argument("--max-lines", type=int, default=150)
    p_db.set_defaults(func=cmd_diff_budget)

    p_find = sub.add_parser("find", help="Fast token-frugal search across CODEBASE_MAP.md & PROJECT_MEMORY.md")
    p_find.add_argument("--cwd", default=".")
    p_find.add_argument("--limit", type=int, default=20)
    p_find.add_argument("query")
    p_find.set_defaults(func=cmd_find)

    p_fh = sub.add_parser("find-history", help="Fast search across WORK_LOG.md & MISTAKES_GUARD.md")
    p_fh.add_argument("--cwd", default=".")
    p_fh.add_argument("--limit", type=int, default=20)
    p_fh.add_argument("query")
    p_fh.set_defaults(func=cmd_find_history)

    p_pr = sub.add_parser("prune", help="Archive old MISTAKES_GUARD rules and keep ACTIVE_STATE <= 35 lines")
    p_pr.add_argument("--cwd", default=".")
    p_pr.add_argument("--max-mistakes", type=int, default=30)
    p_pr.set_defaults(func=cmd_prune)

    p_bg = sub.add_parser("run-bg", help="Run detached background process with zero polling token waste")
    p_bg.add_argument("--cwd", default=".")
    p_bg.add_argument("--name", required=True)
    p_bg.add_argument("cmd", nargs=argparse.REMAINDER)
    p_bg.set_defaults(func=cmd_run_bg)

    p_bgs = sub.add_parser("bg-status", help="Check detached background job status concisely")
    p_bgs.add_argument("--cwd", default=".")
    p_bgs.add_argument("--name", default="")
    p_bgs.set_defaults(func=cmd_bg_status)

    p_bgw = sub.add_parser("_bg-worker")
    p_bgw.add_argument("--cwd", required=True)
    p_bgw.add_argument("--name", required=True)
    p_bgw.add_argument("--status-file", required=True)
    p_bgw.add_argument("--log-file", required=True)
    p_bgw.add_argument("--command", required=True)
    p_bgw.set_defaults(func=cmd_bg_worker)

    p_rec = sub.add_parser("record", help="Atomically update WORK_LOG, ACTIVE_STATE, HANDOFF_CAPSULE, and BLUEPRINT")
    p_rec.add_argument("--cwd", default=".")
    p_rec.add_argument("--summary", required=True)
    p_rec.add_argument("--before", required=True)
    p_rec.add_argument("--after", required=True)
    p_rec.add_argument("--verified", default="Passed parallel check")
    p_rec.add_argument("--limits", default="None outside workspace scope")
    p_rec.add_argument("--phase", default="BUILD")
    p_rec.add_argument("--mode", default="UNSET")
    p_rec.add_argument("--step", default="Ad-hoc")
    p_rec.add_argument("--check-step", default="")
    p_rec.add_argument("--next", default="Await next user prompt")
    p_rec.add_argument("--files", default="", help="Optional comma-separated list of changed files")
    p_rec.add_argument("--mistake", default="", help="Optional mistake/wrongness description to log in MISTAKES_GUARD.md")
    p_rec.add_argument("--mistake-category", default="DEBUG")
    p_rec.set_defaults(func=cmd_record)

    p_sync = sub.add_parser("sync-skills", help="Discover & synchronize external skills across folders")
    p_sync.add_argument("--cwd", default=".")
    p_sync.add_argument("--extra-path", action="append", default=[])
    p_sync.set_defaults(func=cmd_sync_skills)

    p_link = sub.add_parser("link-skill", help="Link an external skill folder or rule file from anywhere on disk")
    p_link.add_argument("--cwd", default=".")
    p_link.add_argument("skill_path")
    p_link.set_defaults(func=cmd_link_skill)

    p_res = sub.add_parser("resolve-conflict", help="Persist a safe middle-ground conflict decision across all agents")
    p_res.add_argument("--cwd", default=".")
    p_res.add_argument("--skills", required=True, help="e.g. 'tdd-skill vs skill-agent'")
    p_res.add_argument("--decision", required=True, help="Agreed middle-ground rule")
    p_res.set_defaults(func=cmd_resolve_conflict)

    p_stats = sub.add_parser("stats", help="Show total tokens saved by compressed background execution")
    p_stats.add_argument("--cwd", default=".")
    p_stats.set_defaults(func=cmd_stats)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
