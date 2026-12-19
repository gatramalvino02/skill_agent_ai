#!/usr/bin/env python3
"""
Cross-OS verification, hygiene scan, and surgical diff-budget runner for Skill Agent.

Usage:
    python scripts/verify.py [target_dir] --tier 0|1|2 [--target <file_or_test>] [--timeout <sec>]
    python scripts/verify.py [target_dir] --hygiene [--files f1,f2]
    python scripts/verify.py [target_dir] --diff-budget [--max-files 3 --max-lines 150]
"""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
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
    ("Leftover debugger statement", re.compile(r"(?:^|;)\s*debugger\s*;?(?:\s*(?://|/\*).*)?$")),
    ("Leftover Python debugger", re.compile(r"\b(?:breakpoint\s*\(|pdb\.set_trace\s*\()")),
]

PLACEHOLDER_PATTERNS = [
    ("Unresolved TODO/FIXME", re.compile(r"\b(?:TODO|FIXME)\b(?:\s*[:(]|\s+[A-Za-z])")),
    ("Placeholder Copy", re.compile(r"\b(?:Lorem\s+ipsum|John\s+Doe|Acme\s+Corp)\b", re.IGNORECASE)),
    ("Empty Catch/Except", re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}|\bexcept(?:\s+[A-Za-z0-9_., ()]+)?:\s*pass\b")),
]


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text or "")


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
        try:
            proc.kill()
        except Exception:
            pass


def run_cmd_with_timeout(cmd: list[str], cwd: Path, timeout_sec: int) -> tuple[int, str, float, bool]:
    """Run a command with CI=true, hard timeout, and cross-OS process-tree kill."""
    env = os.environ.copy()
    env["CI"] = "true"
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"

    exe = cmd[0]
    if IS_WINDOWS:
        resolved = shutil.which(exe)
        if resolved:
            cmd = [resolved] + cmd[1:]

    kwargs: dict = {
        "cwd": str(cwd),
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

    start = time.monotonic()
    try:
        proc = subprocess.Popen(cmd, **kwargs)
    except FileNotFoundError as exc:
        return 127, f"Command not found: {cmd[0]} ({exc})", 0.0, False

    try:
        out, _ = proc.communicate(timeout=timeout_sec)
        elapsed = time.monotonic() - start
        return proc.returncode or 0, strip_ansi(out), elapsed, False
    except subprocess.TimeoutExpired:
        kill_process_tree(proc)
        try:
            out, _ = proc.communicate(timeout=2)
        except Exception:
            out = ""
        elapsed = time.monotonic() - start
        return 124, strip_ansi(out), elapsed, True


def trim_failure_lines(output: str, max_lines: int = 15) -> list[str]:
    lines = [ln.rstrip() for ln in output.splitlines() if ln.strip()]
    if len(lines) <= max_lines:
        return lines
    priority = [
        ln for ln in lines
        if any(k in ln.lower() for k in ("error", "fail", "assert", "traceback", "exception", "expected", "received", "line "))
    ]
    if priority:
        return priority[-max_lines:] if len(priority) > max_lines else priority
    return lines[-max_lines:]


def load_tier_commands(repo_root: Path, tier: int, target: str) -> list[list[str]]:
    index_path = repo_root / ".ai-memory" / ".map_index.json"
    specs: list[list[str]] = []
    if index_path.exists():
        try:
            data = json.loads(index_path.read_text(encoding="utf-8", errors="ignore"))
            specs = data.get("command_specs", {}).get(f"tier{tier}", [])
        except Exception:
            specs = []

    if not specs:
        # Fallback import from sibling init_memory.py without requiring package install.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        try:
            import init_memory  # type: ignore

            files = init_memory.scan_repo(repo_root)
            _, _, _, command_specs = init_memory.detect_profile_and_commands(repo_root, files)
            specs = command_specs.get(f"tier{tier}", [])
        except Exception:
            specs = []

    resolved: list[list[str]] = []
    for argv in specs:
        out: list[str] = []
        skip_next = False
        for i, token in enumerate(argv):
            if skip_next:
                skip_next = False
                continue
            if token in ("<target>", "<file>", "<pkg>"):
                if target:
                    out.append(target)
                elif out and out[-1] in ("-k", "--findRelatedTests"):
                    out.pop()
                continue
            if "<pkg>" in token:
                out.append(token.replace("<pkg>", target or "..."))
                continue
            if token == "python":
                out.append(sys.executable)
                continue
            out.append(token)
        if out:
            resolved.append(out)
    return resolved


def run_tier(repo_root: Path, tier: int, target: str, custom_cmd: list[str] | None, timeout_sec: int | None) -> int:
    default_timeouts = {0: 15, 1: 15, 2: 60}
    limit = timeout_sec if timeout_sec is not None else default_timeouts.get(tier, 15)

    commands = [custom_cmd] if custom_cmd else load_tier_commands(repo_root, tier, target)
    if not commands:
        print(f"[SKIP] Tier {tier}: no verification command detected for this repo.")
        return 0

    total_elapsed = 0.0
    for cmd in commands:
        code, output, elapsed, timed_out = run_cmd_with_timeout(cmd, repo_root, limit)
        total_elapsed += elapsed
        if timed_out:
            print(f"[TIMEOUT] Tier {tier} exceeded {limit}s watchdog: {' '.join(cmd)}")
            for ln in trim_failure_lines(output, 10):
                print(f"  {ln}")
            return 124
        if code != 0:
            print(f"[FAIL] Tier {tier} ({elapsed:.2f}s, exit {code}): {' '.join(cmd)}")
            for ln in trim_failure_lines(output, 15):
                print(f"  {ln}")
            return code

    summary_cmd = " ; ".join(" ".join(c) for c in commands)
    print(f"[PASS] Tier {tier} ({total_elapsed:.2f}s) — {summary_cmd}")
    return 0


def _is_ignored_hygiene_path(rel_posix: str) -> bool:
    low = rel_posix.lower()
    name = Path(low).name
    if low.startswith(".ai-memory/") or low.startswith(".agents/"):
        return True
    if low.endswith(".md"):
        return True
    if name.startswith("test_") or ".test." in name or ".spec." in name or "/tests/" in f"/{low}":
        return True
    return False


def _git_added_lines(repo_root: Path) -> list[tuple[str, int, str]]:
    """Return (rel_path, line_no, text) for added lines in git diff + untracked files."""
    results: list[tuple[str, int, str]] = []
    has_head = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        cwd=str(repo_root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode == 0

    diff_cmd = ["git", "diff", "--unified=0"] + (["HEAD"] if has_head else [])
    diff_res = subprocess.run(
        diff_cmd,
        cwd=str(repo_root),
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
        if not rel_clean or _is_ignored_hygiene_path(rel_clean):
            continue
        full = repo_root / rel_clean
        if not full.is_file() or full.stat().st_size > 200_000:
            continue
        for lineno, text in enumerate(full.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            results.append((rel_clean, lineno, text))
    return results


def run_hygiene(repo_root: Path, explicit_files: list[str] | None) -> int:
    lines_to_scan: list[tuple[str, int, str]] = []
    if explicit_files:
        for f in explicit_files:
            p = (repo_root / f).resolve()
            if p.is_file():
                rel = p.relative_to(repo_root).as_posix()
                if _is_ignored_hygiene_path(rel):
                    continue
                for lineno, text in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                    lines_to_scan.append((rel, lineno, text))
    else:
        git_dir = repo_root / ".git"
        if git_dir.exists():
            lines_to_scan = _git_added_lines(repo_root)
        else:
            for p in repo_root.rglob("*"):
                if not p.is_file():
                    continue
                rel = p.relative_to(repo_root).as_posix()
                if _is_ignored_hygiene_path(rel) or any(seg in rel for seg in ("node_modules/", ".git/", "venv/", "__pycache__/")):
                    continue
                if p.stat().st_size > 200_000:
                    continue
                for lineno, text in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                    lines_to_scan.append((rel, lineno, text))

    findings: list[str] = []
    for rel, lineno, text in lines_to_scan:
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                findings.append(f"{rel}:L{lineno} | {label}: ***REDACTED***")
        for label, pat in DEBUG_PATTERNS + PLACEHOLDER_PATTERNS:
            if pat.search(text):
                snippet = text.strip()[:60]
                findings.append(f"{rel}:L{lineno} | {label}: `{snippet}`")

    if findings:
        print(f"[FAIL] Hygiene violations ({len(findings)}):")
        for item in findings[:20]:
            print(f"  - {item}")
        return 1

    print("[PASS] Hygiene clean (0 debug prints, placeholders, empty catches, or secrets)")
    return 0


def run_diff_budget(repo_root: Path, max_files: int, max_lines: int) -> int:
    has_head = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        cwd=str(repo_root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode == 0
    cmd = ["git", "diff", "--numstat"] + (["HEAD"] if has_head else [])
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
    touched_files = 0
    total_changed_lines = 0
    for ln in res.stdout.splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        rel = parts[2].strip()
        if rel.startswith(".ai-memory/") or rel.startswith(".agents/"):
            continue
        touched_files += 1
        adds = int(parts[0]) if parts[0].isdigit() else 0
        dels = int(parts[1]) if parts[1].isdigit() else 0
        total_changed_lines += adds + dels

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
        full = repo_root / rel_clean
        if full.is_file():
            touched_files += 1
            total_changed_lines += len(full.read_text(encoding="utf-8", errors="ignore").splitlines())

    if touched_files > max_files or total_changed_lines > max_lines:
        print(
            f"[OVER_BUDGET] Diff exceeds SURGICAL limit: {touched_files} files (max {max_files}), "
            f"{total_changed_lines} lines (max {max_lines}). Escalate to BUILD / BLUEPRINT.md."
        )
        return 1

    print(f"[PASS] Diff budget ok ({touched_files}/{max_files} files, {total_changed_lines}/{max_lines} lines)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Cross-OS verification, hygiene, and diff-budget runner.")
    parser.add_argument("target_dir", nargs="?", default=".", help="Target repository directory")
    parser.add_argument("--tier", type=int, choices=[0, 1, 2], help="Run verification tier 0, 1, or 2")
    parser.add_argument("--target", default="", help="Optional file, symbol, or test target for tier 0/1")
    parser.add_argument("--timeout", type=int, default=None, help="Override timeout seconds")
    parser.add_argument("--cmd", nargs=argparse.REMAINDER, help="Custom command override after --cmd")
    parser.add_argument("--hygiene", action="store_true", help="Scan diff/files for debug leftovers, placeholders, secrets")
    parser.add_argument("--files", default="", help="Comma-separated file list for --hygiene")
    parser.add_argument("--diff-budget", action="store_true", help="Check whether uncommitted changes fit SURGICAL limits")
    parser.add_argument("--max-files", type=int, default=3, help="Max files for --diff-budget")
    parser.add_argument("--max-lines", type=int, default=150, help="Max changed lines for --diff-budget")
    parser.add_argument("--track", action="store_true", help="Auto-record passing changes to .ai-memory/TRACK_RECORD.md via git diff")
    parser.add_argument("--change", default="", help="Concise change summary when --track is enabled")
    parser.add_argument("--reason", default="Verified edit", help="Change reason when --track is enabled")
    args = parser.parse_args()

    repo_root = Path(args.target_dir).resolve()
    ran_any = False

    if args.tier is not None:
        ran_any = True
        custom = args.cmd if args.cmd else None
        if custom and custom[0] == "--":
            custom = custom[1:]
        rc = run_tier(repo_root, args.tier, args.target.strip(), custom, args.timeout)
        if rc != 0:
            return rc

    if args.hygiene:
        ran_any = True
        explicit = [f.strip() for f in args.files.split(",") if f.strip()] if args.files else None
        rc = run_hygiene(repo_root, explicit)
        if rc != 0:
            return rc

    if args.diff_budget:
        ran_any = True
        rc = run_diff_budget(repo_root, args.max_files, args.max_lines)
        if rc != 0:
            return rc

    if args.track:
        if not ran_any:
            parser.error("--track must be combined with --tier, --hygiene, or --diff-budget")
        if not args.change.strip():
            parser.error("--track requires --change")
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import init_memory  # type: ignore

        mem_dir = repo_root / ".ai-memory"
        if not mem_dir.exists():
            init_memory.run_stage1_scan(repo_root, force=False, refresh_map=False, do_prune=False)
        files_spec = init_memory.collect_git_files_spec(repo_root)
        if files_spec:
            status = init_memory.append_track_record(
                mem_dir, files_spec, args.change.strip(), args.reason.strip(), "PASS", update_state=True
            )
            print(f"[skill-agent] Auto-Tracked ({files_spec}): {status}")
        else:
            print("[skill-agent] Auto-Track: no modified workspace files in git diff.")
        return 0

    if ran_any:
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
