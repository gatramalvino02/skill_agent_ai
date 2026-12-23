#!/usr/bin/env python3
"""
Skill Agent Universal Hard Lifecycle Hook (sa_hook.py)
Zero-dependency, fail-open deterministic enforcement across 7 AI coding agents:
  - antigravity (`~/.gemini/config/hooks.json`: SessionStart, PreInvocation, PreToolUse, PostToolUse, Stop)
  - claude      (`~/.claude/settings.json`: PreToolUse, PostToolUse, Stop; exit 2 blocks)
  - codex       (`~/.codex/hooks.json`: PreToolUse, PostToolUse, Stop; exit 2 blocks)
  - cursor      (`~/.cursor/hooks.json`: beforeShellExecution; JSON permission allow/deny)
  - windsurf    (`~/.codeium/windsurf/hooks.json`: pre_run_command; exit 2 blocks)
  - gemini      (`~/.gemini/settings.json`: BeforeTool; JSON decision allow/deny)
  - copilot     (`~/.copilot/hooks/skill-agent.json`: preToolUse; JSON permissionDecision allow/deny)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

CODE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".swift", ".dart",
    ".c", ".cpp", ".h", ".cs", ".php", ".rb", ".sql",
    ".sh", ".ps1", ".css", ".html", ".vue", ".svelte",
    ".yaml", ".yml", ".toml",
}

EDIT_TOOLS = {
    "edit_file",
    "write_file",
    "replace_file_content",
    "write_to_file",
    "multi_replace_file_content",
    "Edit",
    "Write",
    "MultiEdit",
}

RAW_VERIFY_PATTERNS = (
    re.compile(r"^\s*pytest\b", re.IGNORECASE),
    re.compile(r"^\s*(?:python|python3|py)\s+-m\s+(?:pytest|unittest)\b", re.IGNORECASE),
    re.compile(r"^\s*(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?test\b", re.IGNORECASE),
    re.compile(r"^\s*(?:npx\s+)?tsc(?:\s+--noEmit)?\s*$", re.IGNORECASE),
    re.compile(r"^\s*cargo\s+test\b", re.IGNORECASE),
    re.compile(r"^\s*go\s+test\b", re.IGNORECASE),
)

DESTRUCTIVE_PATTERNS = (
    ("git reset --hard", re.compile(r"\bgit\s+reset\s+--hard\b", re.IGNORECASE)),
    ("force git push", re.compile(r"\bgit\s+push\b.*(?:\s--force\b|\s-f\b|\s--force-with-lease\b)", re.IGNORECASE)),
    ("recursive rm on root/home/cwd", re.compile(r"\brm\s+-[a-z]*r[a-z]*f[a-z]*\s+(?:/|~|\$HOME|\*|\.)(?:\s|$)", re.IGNORECASE)),
    ("destructive DROP SQL", re.compile(r"\bDROP\s+(?:DATABASE|TABLE)\b", re.IGNORECASE)),
)


def resolve_hub() -> Path:
    env_hub = os.environ.get("SAN_GLOBAL_HOME")
    if env_hub:
        return Path(env_hub).expanduser().resolve()
    env_user = os.environ.get("SAN_USER_HOME")
    if env_user:
        return Path(env_user).expanduser().resolve() / ".skill-agent"
    return Path.home() / ".skill-agent"


def load_models_map(hub: Path, cwd: str) -> Dict[str, Any]:
    candidates = []
    if cwd:
        candidates.append(Path(cwd) / ".ai-records" / "MODELS_REGISTRY.md")
    candidates.append(hub / "MODELS_REGISTRY.md")
    data: Dict[str, Any] = {
        "configured": False,
        "LIGHT": ("LIGHT model", "Low"),
        "BALANCED": ("BALANCED model", "Medium"),
        "HEAVY": ("HEAVY model", "High"),
    }
    for path in candidates:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"^status:\s*CONFIGURED\b", text, re.MULTILINE):
            data["configured"] = True
            for tier in ("LIGHT", "BALANCED", "HEAVY"):
                m = re.search(
                    rf"\|\s*\*\*{tier}\*\*[^|]*\|\s*([^|]+)\|\s*([^|]+)\|",
                    text,
                )
                if m:
                    data[tier] = (m.group(1).strip(), m.group(2).strip())
            return data
    return data


def read_models_summary(hub: Path, cwd: str) -> str:
    data = load_models_map(hub, cwd)
    if data["configured"]:
        tiers = [f"{t}={data[t][0]} ({data[t][1]})" for t in ("LIGHT", "BALANCED", "HEAVY")]
        return f"CONFIGURED [{', '.join(tiers)}]"
    return "UNCONFIGURED (ask user once for model list/screenshot)"


def classify_user_prompt(prompt: str) -> Tuple[str, str, str, bool]:
    """Return (kind, tier, module, needs_notice) with 0 LLM tokens."""
    low = prompt.strip().lower()
    if len(low) < 8:
        return "QA", "LIGHT", "NONE", False

    if any(k in low for k in (
        "jalankan sekaligus", "one-shot", "one shot", "arsitektur", "architecture",
        "security audit", "audit keamanan", "migrasi besar", "rewrite", "seluruh project",
        "semua file", "periksa semua", "cek kebenaran", "full audit", "deep debug",
        "upgrade skill", "redesign",
    )):
        is_audit = any(k in low for k in ("periksa semua", "semua file", "cek kebenaran", "audit"))
        return (
            "AUDIT" if is_audit else "HEAVY_BUILD",
            "HEAVY",
            "07-research-docs-product" if is_audit else "06-debug-refactor-test",
            True,
        )

    if any(k in low for k in (
        "debug", "bug", "error", "err", "crash", "fail", "gagal", "rusak", "benerin",
        "perbaiki", "fix", "traceback", "exception", "tidak jalan", "gak jalan", "nggak jalan",
        "wrong", "salah", "stuck", "hang", "timeout",
    )):
        is_complex = any(k in low for k in ("complex", "rumit", "parah", "berulang", "intermittent", "race", "deadlock", "memory leak", "multi"))
        return "DEBUG", "HEAVY" if is_complex else "BALANCED", "06-debug-refactor-test", True

    if any(k in low for k in ("onboard", "scan project", "telusuri project", "baca semua", "peta project")):
        return "ONBOARD", "LIGHT", "07-research-docs-product", True

    if any(k in low for k in (
        "buat ", "bikin ", "tambah ", "implement", "refactor", "build", "create ",
        "update ", "ubah ", "ganti ", "edit ", "pasang ", "install", "integrasi",
        "deploy", "api ", "endpoint", "database", "schema", "komponen", "halaman",
        "ui ", "frontend", "backend", "test ", "unit test",
    )):
        mod = (
            "02-backend-api-data" if any(k in low for k in ("api", "db", "database", "sql", "schema", "backend", "endpoint"))
            else "01-web-frontend-ui" if any(k in low for k in ("ui", "css", "html", "halaman", "komponen", "frontend", "react", "next", "tailwind"))
            else "04-devops-cloud-security" if any(k in low for k in ("docker", "ci", "deploy", "security", "auth", "env"))
            else "00-cognitive-upgrade"
        )
        return "BUILD", "BALANCED", mod, True

    return "QA", "LIGHT", "NONE", False


def load_verify_stamp(cwd: str) -> Dict[str, Any]:
    if not cwd:
        return {}
    sp = Path(cwd) / ".ai-records" / ".last_verified.json"
    if not sp.exists():
        return {}
    try:
        data = json.loads(sp.read_text(encoding="utf-8", errors="ignore"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def state_file_path(hub: Path, payload: Dict[str, Any]) -> Path:
    art_dir = str(payload.get("artifactDirectoryPath") or "").strip()
    if art_dir:
        return Path(art_dir) / "scratch" / ".sa_hook_state.json"
    return hub / "scratch" / ".sa_hook_state.json"


def load_state(path: Path, conv_id: str) -> Dict[str, Any]:
    default = {"editedCode": False, "verified": False, "tracked": False, "turnStart": 0.0}
    if not path.exists():
        return default
    try:
        all_state = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
        if isinstance(all_state, dict) and isinstance(all_state.get(conv_id), dict):
            merged = dict(default)
            merged.update(all_state[conv_id])
            return merged
    except (OSError, json.JSONDecodeError):
        return default
    return default


def save_state(path: Path, conv_id: str, entry: Dict[str, Any]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        all_state: Dict[str, Any] = {}
        if path.exists():
            try:
                loaded = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(loaded, dict):
                    all_state = loaded
            except (OSError, json.JSONDecodeError):
                all_state = {}
        if len(all_state) > 50 and conv_id not in all_state:
            oldest_key = next(iter(all_state))
            del all_state[oldest_key]
        all_state[conv_id] = entry
        path.write_text(json.dumps(all_state), encoding="utf-8")
    except OSError:
        return None


def is_code_path(raw_path: str) -> bool:
    if not raw_path:
        return False
    norm = raw_path.replace("\\", "/")
    if "/.ai-records/" in norm or "/scratch/" in norm:
        return False
    return Path(norm).suffix.lower() in CODE_EXTS


def check_command_policy(cmd: str, engine_path: str, cwd: str) -> Tuple[str, str]:
    """Returns (decision, reason): 'allow', 'ask', or 'deny'."""
    if not cmd.strip():
        return "allow", ""

    for label, pat in DESTRUCTIVE_PATTERNS:
        if pat.search(cmd):
            return "ask", f"[Skill Agent Safety Gate] Confirm destructive command ({label})."

    if "san_engine.py" in cmd or "install_universal.py" in cmd or "sa_hook.py" in cmd:
        return "allow", ""

    target = cwd or "."
    for pat in RAW_VERIFY_PATTERNS:
        if pat.search(cmd):
            return (
                "deny",
                (
                    "[Skill Agent Guard] Raw test/typecheck bypass blocked. "
                    f'Run instead: python "{engine_path}" verify "{target}" --hygiene --track '
                    '--summary "..." --before "..." --after "..." '
                    "(keeps raw logs at 0 LLM tokens and auto-updates .ai-records/)."
                ),
            )
    return "allow", ""


def extract_tool_info(payload: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        name = str(tool_call.get("name") or "")
        args = tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
        return name, args
    name = str(payload.get("tool_name") or payload.get("toolName") or "")
    raw_args = payload.get("tool_input") or payload.get("toolArgs") or payload.get("tool_info") or {}
    if isinstance(raw_args, str):
        try:
            raw_args = json.loads(raw_args)
        except json.JSONDecodeError:
            raw_args = {}
    args = raw_args if isinstance(raw_args, dict) else {}
    return name, args


def extract_shell_command(payload: Dict[str, Any]) -> str:
    """Extract shell command string across Cursor, Windsurf, Gemini CLI, Copilot, Claude, Codex."""
    if isinstance(payload.get("command"), str):
        return payload["command"]
    _name, args = extract_tool_info(payload)
    for key in ("CommandLine", "command_line", "command", "cmd"):
        val = args.get(key)
        if isinstance(val, str):
            return val
    return ""


def handle_antigravity(payload: Dict[str, Any], hub: Path) -> Dict[str, Any]:
    event = str(payload.get("hookEventName") or "")
    conv_id = str(payload.get("conversationId") or "default")
    cwd = str(payload.get("cwd") or "")
    skill_path = (hub / "SKILL.md").as_posix()
    engine_path = (hub / "scripts" / "san_engine.py").as_posix()
    sfile = state_file_path(hub, payload)

    if event == "SessionStart":
        models_status = read_models_summary(hub, cwd)
        msg = (
            f"[Skill Agent ALWAYS-ON] Kernel: `{skill_path}` | Models: {models_status}. "
            f"Save tokens: use `san_engine.py brief` instead of reading 5 record files. "
            f"After code edits: MUST run `san_engine.py verify . --hygiene --track --summary \"...\" --before \"...\" --after \"...\"` (raw test bypass blocked). "
            f"Close completed tasks with 4-Block Report + `Rule Receipt:`."
        )
        return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}

    if event == "PreInvocation":
        import time
        inv_num = int(payload.get("invocationNum") or 0)
        if inv_num != 0:
            return {}
        save_state(sfile, conv_id, {"editedCode": False, "verified": False, "tracked": False, "turnStart": time.time()})
        user_input = str(payload.get("lastUserInput") or "").strip()
        kind, tier, module, needs_notice = classify_user_prompt(user_input)
        if not needs_notice:
            return {}
        models = load_models_map(hub, cwd)
        rec_model, rec_think = models.get(tier, (f"{tier} model", "Auto"))
        if not models["configured"]:
            model_line = "Models=UNCONFIGURED -> ask user once for screenshot/list of models & save via `save-models`."
        else:
            model_line = f"MUST state 1-line recommendation BEFORE editing: `Model: {rec_model} | Thinking: {rec_think}` (tier={tier}, task={kind}). Warn if current model is under-tiered."
        extra = ""
        if kind == "AUDIT":
            extra = f" Run `python \"{engine_path}\" audit .` first (0 LLM tokens)."
        elif kind == "ONBOARD":
            extra = f" Run `python \"{engine_path}\" onboard .` first (0 LLM tokens)."
        elif module != "NONE":
            extra = f" Read `modules/{module}.md` before editing."
        msg = f"[Skill Agent Guard | {kind}] {model_line}{extra} Verify+log every change (small or big) via `san_engine.py verify . --hygiene --track`."
        return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}

    if event == "PreToolUse":
        tool_name, args = extract_tool_info(payload)
        if tool_name == "run_command":
            cmd = str(args.get("CommandLine") or "")
            decision, reason = check_command_policy(cmd, engine_path, cwd)
            if decision == "allow":
                return {"decision": "allow"}
            return {"decision": decision, "reason": reason}
        return {"decision": "allow"}

    if event == "PostToolUse":
        tool_name, args = extract_tool_info(payload)
        err = str(payload.get("error") or "").strip()
        st = load_state(sfile, conv_id)

        if tool_name in EDIT_TOOLS:
            target_path = str(args.get("Path") or args.get("TargetFile") or args.get("file_path") or "")
            if is_code_path(target_path) and not err:
                st["editedCode"] = True
                st["verified"] = False
                st["tracked"] = False
                save_state(sfile, conv_id, st)
        elif tool_name == "run_command":
            cmd = str(args.get("CommandLine") or "")
            if "san_engine.py" in cmd and "verify" in cmd:
                if not err:
                    st["verified"] = True
                    st["tracked"] = "--track" in cmd
                else:
                    st["verified"] = False
                save_state(sfile, conv_id, st)
            elif "san_engine.py" in cmd and "record" in cmd and not err:
                st["tracked"] = True
                save_state(sfile, conv_id, st)
        return {}

    if event == "Stop":
        term = str(payload.get("terminationReason") or "NO_TOOL_CALL")
        cont_active = bool(payload.get("continuationActive"))
        if cont_active or term != "NO_TOOL_CALL":
            return {"decision": "stop"}
        st = load_state(sfile, conv_id)
        if st.get("editedCode"):
            stamp = load_verify_stamp(cwd)
            turn_start = float(st.get("turnStart") or 0.0)
            stamp_ok = (
                bool(stamp.get("ok"))
                and bool(stamp.get("tracked"))
                and float(stamp.get("epoch") or 0.0) >= turn_start
                and turn_start > 0
            )
            verified = bool(st.get("verified")) or stamp_ok
            tracked = bool(st.get("tracked")) or stamp_ok
            if not verified or not tracked:
                target = cwd or "."
                missing_what = "verify + --track" if not verified else "--track (WORK_LOG.md / ACTIVE_STATE.md update)"
                return {
                    "decision": "continue",
                    "reason": (
                        f"[Skill Agent Stop Guard] Code was edited without completing `{missing_what}`. "
                        f'Run `python "{engine_path}" verify "{target}" --hygiene --track --summary "..." --before "..." --after "..."` now, '
                        "then finish with the 4-Block Report and `Rule Receipt:` line."
                    ),
                }
        save_state(sfile, conv_id, {"editedCode": False, "verified": False, "tracked": False, "turnStart": 0.0})
        return {"decision": "stop"}

    return {}


def handle_exit2_agent(payload: Dict[str, Any], hub: Path, default_conv: str) -> int:
    """Shared adapter for exit-2 blocking agents: Claude Code, Codex CLI, Windsurf."""
    event = str(payload.get("hook_event_name") or payload.get("hookEventName") or payload.get("agent_action_name") or "")
    conv_id = str(payload.get("session_id") or payload.get("trajectory_id") or payload.get("conversationId") or default_conv)
    cwd = str(payload.get("cwd") or "")
    engine_path = (hub / "scripts" / "san_engine.py").as_posix()
    sfile = state_file_path(hub, payload)

    if event in ("PreToolUse", "pre_run_command"):
        cmd = extract_shell_command(payload)
        if cmd:
            decision, reason = check_command_policy(cmd, engine_path, cwd)
            if decision in ("deny", "ask"):
                sys.stderr.write(reason + "\n")
                return 2
        return 0

    if event == "PostToolUse":
        tool_name, args = extract_tool_info(payload)
        if tool_name in EDIT_TOOLS:
            fp = str(args.get("file_path") or args.get("Path") or "")
            if is_code_path(fp):
                st = load_state(sfile, conv_id)
                st["editedCode"] = True
                st["verified"] = False
                st["tracked"] = False
                save_state(sfile, conv_id, st)
        elif tool_name in ("Bash", "shell"):
            cmd = extract_shell_command(payload)
            if "san_engine.py" in cmd and "verify" in cmd:
                st = load_state(sfile, conv_id)
                st["verified"] = True
                st["tracked"] = "--track" in cmd
                save_state(sfile, conv_id, st)
            elif "san_engine.py" in cmd and "record" in cmd:
                st = load_state(sfile, conv_id)
                st["tracked"] = True
                save_state(sfile, conv_id, st)
        return 0

    if event == "Stop":
        if payload.get("stop_hook_active"):
            return 0
        st = load_state(sfile, conv_id)
        if st.get("editedCode") and (not st.get("verified") or not st.get("tracked")):
            target = cwd or "."
            sys.stderr.write(
                f'[Skill Agent Guard] Code was edited without running `python "{engine_path}" verify "{target}" --hygiene --track`. '
                "Run it now and finish with the 4-Block Report + Rule Receipt.\n"
            )
            return 2
        save_state(sfile, conv_id, {"editedCode": False, "verified": False, "tracked": False, "turnStart": 0.0})
        return 0

    return 0


def handle_cursor(payload: Dict[str, Any], hub: Path) -> Dict[str, Any]:
    """Cursor ~/.cursor/hooks.json (beforeShellExecution)."""
    cmd = extract_shell_command(payload)
    cwd = str(payload.get("cwd") or "")
    engine_path = (hub / "scripts" / "san_engine.py").as_posix()
    decision, reason = check_command_policy(cmd, engine_path, cwd)
    if decision == "allow":
        return {"permission": "allow"}
    return {
        "permission": "deny" if decision == "deny" else "ask",
        "user_message": reason,
        "agent_message": reason,
    }


def handle_gemini_cli(payload: Dict[str, Any], hub: Path) -> Dict[str, Any]:
    """Gemini CLI ~/.gemini/settings.json (BeforeTool)."""
    cmd = extract_shell_command(payload)
    cwd = str(payload.get("cwd") or "")
    engine_path = (hub / "scripts" / "san_engine.py").as_posix()
    decision, reason = check_command_policy(cmd, engine_path, cwd)
    if decision == "allow":
        return {"decision": "allow"}
    return {
        "decision": "deny",
        "reason": reason,
        "systemMessage": reason,
    }


def handle_copilot(payload: Dict[str, Any], hub: Path) -> Dict[str, Any]:
    """GitHub Copilot ~/.copilot/hooks/skill-agent.json (preToolUse)."""
    cmd = extract_shell_command(payload)
    cwd = str(payload.get("cwd") or "")
    engine_path = (hub / "scripts" / "san_engine.py").as_posix()
    decision, reason = check_command_policy(cmd, engine_path, cwd)
    if decision == "allow":
        return {"permissionDecision": "allow"}
    return {
        "permissionDecision": "deny" if decision == "deny" else "ask",
        "permissionDecisionReason": reason,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Skill Agent Universal Lifecycle Hook")
    parser.add_argument(
        "--agent",
        default="antigravity",
        choices=("antigravity", "claude", "codex", "cursor", "windsurf", "gemini", "copilot"),
    )
    args = parser.parse_args()

    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
        if not isinstance(payload, dict):
            payload = {}
    except (OSError, json.JSONDecodeError):
        payload = {}

    hub = resolve_hub()

    if args.agent in ("claude", "codex", "windsurf"):
        return handle_exit2_agent(payload, hub, f"{args.agent}-default")
    if args.agent == "cursor":
        sys.stdout.write(json.dumps(handle_cursor(payload, hub), ensure_ascii=False))
        return 0
    if args.agent == "gemini":
        sys.stdout.write(json.dumps(handle_gemini_cli(payload, hub), ensure_ascii=False))
        return 0
    if args.agent == "copilot":
        sys.stdout.write(json.dumps(handle_copilot(payload, hub), ensure_ascii=False))
        return 0

    sys.stdout.write(json.dumps(handle_antigravity(payload, hub), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
