#!/usr/bin/env python3
"""Local helper for Skill Agent: deterministic routing, context budgets, state, and evidence receipts."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BUDGET = 6000

def estimate_tokens(text: str) -> int:
    # Rough planning estimate only; model tokenizers differ.
    return max(1, (len(text) + 3) // 4) if text else 0

def classify(task: str) -> dict:
    s = task.lower()
    rules = [
        ("security", ["security", "auth", "credential", "secret", "vulnerability", "permission"]),
        ("debugging", ["debug", "bug", "error", "traceback", "exception", "fail", "crash", "test"]),
        ("backend", ["api", "backend", "database", "sql", "schema", "endpoint"]),
        ("frontend", ["frontend", "react", "css", "html", "ui", "ux", "component", "page"]),
        ("devops", ["docker", "deploy", "ci/cd", "pipeline", "server", "cloud"]),
        ("research", ["research", "audit", "compare", "evaluate", "architecture", "document"]),
        ("ai-engineering", ["llm", "agent", "model", "prompt", "embedding", "rag"]),
    ]
    matched = [name for name, terms in rules if any(t in s for t in terms)]
    complexity = "high" if any(x in s for x in ["full audit", "all files", "migration", "rewrite", "production", "security audit"]) else "medium" if len(s) > 180 or len(matched) > 1 else "low"
    return {"task_type": matched[0] if matched else "general", "additional_skills": matched[1:], "complexity": complexity,
            "suggested_mode": "step_by_step" if complexity == "high" else "one_shot_or_staged"}

def cmd_init(args):
    cwd = Path(args.cwd).resolve()
    records = cwd / ".ai-records"
    records.mkdir(parents=True, exist_ok=True)
    state = records / "UNIFIED_STATE.json"
    if not state.exists():
        state.write_text(json.dumps({"created_at": datetime.now(timezone.utc).isoformat(), "project": cwd.name,
                                     "active_task": None, "decisions": [], "known_gaps": []}, indent=2), encoding="utf-8")
    print(f"INIT PASS | state={state}")
    return 0

def cmd_route(args):
    result = classify(args.task)
    print(json.dumps(result, ensure_ascii=False))
    return 0

def cmd_budget(args):
    total = estimate_tokens(args.text)
    budget = args.budget
    print(json.dumps({"estimated_tokens": total, "budget": budget, "within_budget": total <= budget,
                      "note": "Approximation only; actual tokenization depends on model."}, ensure_ascii=False))
    return 0

def cmd_verify(args):
    cwd = Path(args.cwd).resolve()
    checks = []
    for rel in ["SKILL.md", "CORE/KERNEL.md", "CORE/POLICY.md", "CORE/COMPLIANCE.md"]:
        p = ROOT / rel
        checks.append({"name": f"required:{rel}", "status": "PASS" if p.is_file() else "FAIL"})
    # Check repository policy references and duplicate canonical files.
    if (ROOT / "skills" / "skill-agent" / "SKILL.md").exists():
        nested = (ROOT / "skills" / "skill-agent" / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        root_skill = (ROOT / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        checks.append({"name": "distribution_skill_sync", "status": "PASS" if nested == root_skill else "PARTIAL",
                       "detail": "Nested distribution copy matches root" if nested == root_skill else "Nested copy differs; sync before distribution"})
    failed = [x for x in checks if x["status"] == "FAIL"]
    partial = [x for x in checks if x["status"] == "PARTIAL"]
    status = "FAIL" if failed else "PARTIAL" if partial else "PASS"
    report = {"status": status, "checks": checks, "project": str(cwd),
              "timestamp": datetime.now(timezone.utc).isoformat(),
              "note": "This checks framework files only; it does not test the user's application."}
    out = cwd / ".ai-records" / "unified-verification.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 1 if status == "FAIL" else 0

def cmd_check_repo(args):
    errors = []
    required = ["SKILL.md","AGENTS.md","CORE/KERNEL.md","CORE/POLICY.md","CORE/COMPLIANCE.md","scripts/unified_engine.py"]
    for rel in required:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing {rel}")
    for p in (ROOT / "PLUGINS").glob("*.json"):
        try: json.loads(p.read_text(encoding="utf-8"))
        except Exception as e: errors.append(f"Invalid JSON {p}: {e}")
    print("PASS" if not errors else "FAIL")
    for e in errors: print(e)
    return 1 if errors else 0

def main():
    p = argparse.ArgumentParser(description="Skill Agent local operating helper")
    sub = p.add_subparsers(dest="command", required=True)
    x = sub.add_parser("init"); x.add_argument("--cwd", default="."); x.set_defaults(func=cmd_init)
    x = sub.add_parser("route"); x.add_argument("--task", required=True); x.set_defaults(func=cmd_route)
    x = sub.add_parser("budget"); x.add_argument("--text", required=True); x.add_argument("--budget", type=int, default=DEFAULT_BUDGET); x.set_defaults(func=cmd_budget)
    x = sub.add_parser("verify"); x.add_argument("--cwd", default="."); x.set_defaults(func=cmd_verify)
    x = sub.add_parser("check-repo"); x.add_argument("--cwd", default="."); x.set_defaults(func=cmd_check_repo)
    args = p.parse_args()
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
