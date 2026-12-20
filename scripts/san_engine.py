#!/usr/bin/env python3
"""
SKILL-AGENT-NOW Engine (san_engine.py)
Zero-dependency Python 3 stdlib toolkit for:
  1. Near-zero-token parallel & detached background command execution (RTK-style compression)
  2. Persistent .ai-records/ initialization & atomic single-call logging
  3. Screenshot model inventory persistence (project + global sync)
  4. Cross-folder multi-skill discovery & federation indexing
  5. Token savings telemetry
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
    "venv",
    ".venv",
    "__pycache__",
    "target",
    "vendor",
    ".ai-records",
}


def now_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def today_str() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d")


def global_hub_dir() -> Path:
    env_override = os.environ.get("SAN_GLOBAL_HOME")
    if env_override:
        return Path(env_override).expanduser().resolve()
    return Path.home() / ".skill-agent-now"


def skill_root_dir() -> Path:
    return Path(__file__).resolve().parent.parent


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


def is_models_configured(text: str) -> bool:
    return bool(re.search(r"^status:\s*CONFIGURED\b", text, re.MULTILINE))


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
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        elapsed = round(time.perf_counter() - start, 2)
        combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        return {
            "cmd": cmd,
            "returncode": proc.returncode,
            "elapsed": elapsed,
            "output": combined,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        elapsed = round(time.perf_counter() - start, 2)
        out = ""
        if exc.stdout:
            out += exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else exc.stdout
        if exc.stderr:
            out += "\n" + (exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else exc.stderr)
        return {
            "cmd": cmd,
            "returncode": 124,
            "elapsed": elapsed,
            "output": out + f"\nTIMEOUT after {timeout}s",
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
    raw_sections: List[str] = [f"# SKILL-AGENT-NOW Parallel Run ({now_str()})\n"]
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
        except Exception:
            pass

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


def cmd_verify(args: argparse.Namespace) -> int:
    cwd = Path(args.cwd).resolve()
    cmds = detect_verify_commands(cwd, args.tier)
    return execute_parallel_commands(cwd, cmds, args.timeout)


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

    # 1. Append WORK_LOG.md
    work_log = rec / "WORK_LOG.md"
    if not work_log.exists():
        work_log.write_text("# WORK_LOG.md — Always-On Chronological Activity Record\n\n---\n", encoding="utf-8")

    entry = (
        f"\n### [{ts}] {args.summary}\n"
        f"- **Mode / Step**: `{args.mode}` | `{args.step}`\n"
        f"- **Before -> After**: {args.before} -> {args.after}\n"
        f"- **Verified**: {args.verified}\n"
        f"- **Limitations / Manual Scope**: {args.limits}\n"
    )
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
        f"- Before -> After: {args.before} -> {args.after}\n\n"
        f"## Pending Next Action\n"
        f"- {args.next}\n\n"
        f"## Known Agent Limitations / External Scope\n"
        f"- {args.limits}\n"
    )
    (rec / "ACTIVE_STATE.md").write_text(active_state, encoding="utf-8")

    # 3. Update HANDOFF_CAPSULE.md
    handoff = (
        f"# HANDOFF_CAPSULE.md — Instant Cross-Agent Continuity Capsule\n\n"
        f"- **Project**: {cwd.name}\n"
        f"- **Execution Mode**: {args.mode}\n"
        f"- **Current Blueprint Step**: {args.step}\n"
        f"- **Last Change**: {args.summary}\n"
        f"- **Before -> After**: {args.before} -> {args.after}\n"
        f"- **Verification Status**: {args.verified} ({ts})\n"
        f"- **Limitations**: {args.limits}\n"
        f"- **Next Exact Action**: {args.next}\n"
    )
    (rec / "HANDOFF_CAPSULE.md").write_text(handoff, encoding="utf-8")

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
            bp.write_text(new_bp, encoding="utf-8")
            checked_msg = f" | blueprint=Step {args.check_step}[x]"

    print(f"RECORDED OK [{ts} | mode={args.mode}{checked_msg}]")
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
    """Scan an external skill for common rule areas that might overlap with SKILL-AGENT-NOW or other skills."""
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
            if norm in {"skill-agent-now", "skill_agent_now"}:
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
        lines.append("- No hard rule collisions detected; apply orthogonal layering (Domain Skill = *WHAT*, SKILL-AGENT-NOW = *HOW*).")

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
    p = argparse.ArgumentParser(description="SKILL-AGENT-NOW Zero-Token Engine")
    sub = p.add_subparsers(dest="subcmd", required=True)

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

    p_ver = sub.add_parser("verify", help="Auto-detect stack and run parallel near-zero-token verification")
    p_ver.add_argument("cwd", nargs="?", default=".")
    p_ver.add_argument("--tier", type=int, choices=[1, 2], default=1)
    p_ver.add_argument("--timeout", type=int, default=120)
    p_ver.set_defaults(func=cmd_verify)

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
    p_res.add_argument("--skills", required=True, help="e.g. 'tdd-skill vs skill-agent-now'")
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
