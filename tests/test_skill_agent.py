#!/usr/bin/env python3
"""
Hermetic test suite for Skill Agent scripts, compiled artifacts, and repo hygiene.
Uses Python stdlib unittest + tempfile only (never modifies real $HOME).
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
COMPILE_PY = SCRIPTS_DIR / "compile_skill.py"
INIT_MEMORY_PY = SCRIPTS_DIR / "init_memory.py"
VERIFY_PY = SCRIPTS_DIR / "verify.py"
SETUP_SKILL_PY = SCRIPTS_DIR / "setup_skill.py"


def run_py(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(cwd or REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def run_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )


class TestSkillAgent(unittest.TestCase):
    def test_compile_and_budgets(self) -> None:
        res = run_py(COMPILE_PY, "--check")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        skill_bytes = (REPO_ROOT / "SKILL.md").stat().st_size
        skill_txt = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(skill_bytes, 4800)
        self.assertIn("Clarity Coach (`on`)", skill_txt)
        self.assertIn("Full-Sweep (`on`)", skill_txt)
        self.assertIn("Grounding (`3-Pass`", skill_txt)
        self.assertIn("Reply (`patch-only`)", skill_txt)
        self.assertIn("zero bloat (`on`)", skill_txt)

        universal_txt = (REPO_ROOT / "adapters" / "UNIVERSAL_PROMPT.md").read_text(encoding="utf-8")
        self.assertIn("Clarity Coach", universal_txt)
        self.assertIn("3-Pass Grounding", universal_txt)
        self.assertIn("Zero Code Bloat", universal_txt)

        for name in (
            "AGENTS.md",
            "CLAUDE.md",
            "GEMINI.md",
            "cursor-rule.mdc",
            "windsurfrules.md",
            "copilot-instructions.md",
        ):
            ad_bytes = (REPO_ROOT / "adapters" / name).stat().st_size
            self.assertLessEqual(ad_bytes, 550, f"{name} exceeded 550 bytes ({ad_bytes})")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "modules").mkdir(parents=True)
            cfg_txt = (REPO_ROOT / "config.yaml").read_text(encoding="utf-8")
            cfg_txt = cfg_txt.replace("custom_rules: false", "custom_rules: true")
            (tmp_root / "config.yaml").write_text(cfg_txt, encoding="utf-8")
            (tmp_root / "modules" / "99-custom-rules.md").write_text(
                "# Module 99\n\n1. Always return ISO timestamps.\n",
                encoding="utf-8",
            )
            c_res = run_py(
                COMPILE_PY,
                "--root",
                str(tmp_root),
                "--config",
                str(tmp_root / "config.yaml"),
            )
            self.assertEqual(c_res.returncode, 0, c_res.stdout + c_res.stderr)
            compiled = (tmp_root / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("Always return ISO timestamps.", compiled)

    def test_repo_zero_version_tags_and_banned_terms(self) -> None:
        ver_pat = re.compile(r"\b" + "v" + r"[0-9]+\b", re.IGNORECASE)
        banned_phrases = [
            "alche" + "mist",
            "zero-" + "yapping",
            "weird " + "ai",
            "living " + "memory",
            "forensic " + "debugger",
            "cognitive " + "boost",
            "agent " + "os",
            "next-" + "gen",
            "idea " + "elevation",
            "rapid " + "researcher",
            "human " + "copywriter",
            "security " + "hardener",
        ]
        ban_pat = re.compile("|".join(banned_phrases), re.IGNORECASE)

        hits: list[str] = []
        for p in REPO_ROOT.rglob("*"):
            if not p.is_file():
                continue
            if ".git" in p.parts or "__pycache__" in p.parts or ".pytest_cache" in p.parts:
                continue
            if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico"}:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
            rel = p.relative_to(REPO_ROOT).as_posix()
            if ver_pat.search(text):
                hits.append(f"{rel}: version tag {ver_pat.findall(text)}")
            if ban_pat.search(text):
                hits.append(f"{rel}: banned term {ban_pat.findall(text)}")

        self.assertEqual(hits, [], f"Found prohibited terms:\n" + "\n".join(hits))

    def test_large_repo_scan_and_find(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "big_repo"
            home = base / "home"
            repo.mkdir()
            home.mkdir()

            # Create 175 files across a_pkg .. z_pkg to verify no 140-file truncation.
            letters = "abcdefghijklmnopqrstuvwxyz"
            count = 0
            for idx in range(175):
                pkg = f"{letters[idx % len(letters)]}_pkg"
                d = repo / pkg
                d.mkdir(exist_ok=True)
                fpath = d / f"mod_{idx:03d}.py"
                fpath.write_text(
                    "\n".join([f"# line {n}" for n in range(1, 20)])
                    + f"\n\ndef handler_{idx:03d}():\n    return {idx}\n",
                    encoding="utf-8",
                )
                count += 1

            # Add decorated Python, TS arrow export, Go, Rust, C#, and MQL5 samples in z_pkg.
            z_dir = repo / "z_pkg"
            (z_dir / "decorated.py").write_text(
                "@route('/ping')\ndef ping_endpoint():\n    return 'ok'\n",
                encoding="utf-8",
            )
            (z_dir / "client.ts").write_text(
                "export const fetchOrders = async () => [];\nexport interface OrderItem { id: string; }\n",
                encoding="utf-8",
            )
            (z_dir / "worker.go").write_text("package worker\nfunc ProcessQueue() {}\n", encoding="utf-8")
            (z_dir / "lib.rs").write_text("pub fn compute_hash() -> u64 { 1 }\n", encoding="utf-8")
            (z_dir / "Program.cs").write_text("public class OrderRunner {}\n", encoding="utf-8")
            (z_dir / "Expert.mq5").write_text("void OnTick() {}\n", encoding="utf-8")

            res = run_py(INIT_MEMORY_PY, str(repo), "--scan", "--home", str(home))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            idx_data = json.loads((repo / ".ai-memory" / ".map_index.json").read_text(encoding="utf-8"))
            self.assertEqual(len(idx_data["files"]), 181)
            paths = {item["path"]: item for item in idx_data["files"]}
            self.assertIn("z_pkg/decorated.py", paths)
            self.assertIn("ping_endpoint", paths["z_pkg/decorated.py"]["symbols"])
            self.assertIn("fetchOrders", paths["z_pkg/client.ts"]["symbols"])
            self.assertIn("ProcessQueue", paths["z_pkg/worker.go"]["symbols"])
            self.assertIn("compute_hash", paths["z_pkg/lib.rs"]["symbols"])
            self.assertIn("OrderRunner", paths["z_pkg/Program.cs"]["symbols"])
            self.assertIn("OnTick", paths["z_pkg/Expert.mq5"]["symbols"])

            cmap = (repo / ".ai-memory" / "CODEBASE_MAP.md").read_text(encoding="utf-8")
            self.assertIn("Directory Overview (181 files total", cmap)
            self.assertIn("z_pkg/", cmap)

            find_res = run_py(INIT_MEMORY_PY, str(repo), "--find", "fetchOrders")
            self.assertEqual(find_res.returncode, 0, find_res.stdout + find_res.stderr)
            self.assertIn("z_pkg/client.ts", find_res.stdout)
            self.assertIn("(2L)", find_res.stdout)

    def test_git_diff_tracking_append_only(self) -> None:
        if shutil.which("git") is None:
            self.skipTest("git not available on PATH")

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "git_repo"
            home = base / "home"
            repo.mkdir()
            home.mkdir()

            run_git(repo, "init")
            run_git(repo, "config", "user.email", "test@example.com")
            run_git(repo, "config", "user.name", "Test User")

            app_py = repo / "app.py"
            old_py = repo / "old.py"
            app_py.write_text("def a():\n    return 1\n\ndef b():\n    return 2\n", encoding="utf-8")
            old_py.write_text("LEGACY = True\n", encoding="utf-8")
            run_git(repo, "add", ".")
            run_git(repo, "commit", "-m", "init")

            scan_res = run_py(INIT_MEMORY_PY, str(repo), "--scan", "--home", str(home))
            self.assertEqual(scan_res.returncode, 0, scan_res.stdout + scan_res.stderr)

            track_file = repo / ".ai-memory" / "TRACK_RECORD.md"
            initial_track = track_file.read_text(encoding="utf-8")

            # Modify line 5 in app.py, delete old.py, add new_mod.py
            app_py.write_text("def a():\n    return 1\n\ndef b():\n    return 42\n", encoding="utf-8")
            old_py.unlink()
            (repo / "new_mod.py").write_text("def created():\n    return True\n", encoding="utf-8")

            tr_res = run_py(
                INIT_MEMORY_PY,
                str(repo),
                "--from-git",
                "--change",
                "Update b and replace old",
                "--reason",
                "Refactor test",
                "--verify",
                "PASS",
            )
            self.assertEqual(tr_res.returncode, 0, tr_res.stdout + tr_res.stderr)

            updated_track = track_file.read_text(encoding="utf-8")
            self.assertTrue(updated_track.startswith(initial_track))
            appended = updated_track[len(initial_track) :]
            self.assertIn("app.py:L5", appended)
            self.assertIn("old.py:deleted", appended)
            self.assertIn("new_mod.py:new", appended)

            state = (repo / ".ai-memory" / "CURRENT_STATE.md").read_text(encoding="utf-8")
            self.assertIn("Update b and replace old", state)

    def test_prune_global_profile_archive_and_pack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            home = base / "home"
            proj1 = base / "proj1"
            proj2 = base / "proj2"
            home.mkdir()
            proj1.mkdir()
            proj2.mkdir()

            # Save global model profile via proj1, verify proj2 inherits automatically.
            sp = run_py(
                INIT_MEMORY_PY,
                str(proj1),
                "--save-profile",
                "--light",
                "Mini (Off)",
                "--balanced",
                "Mid (Low)",
                "--heavy",
                "ProModel (High)",
                "--all-models",
                "Mini, Mid, ProModel",
                "--home",
                str(home),
            )
            self.assertEqual(sp.returncode, 0, sp.stdout + sp.stderr)
            self.assertTrue((home / ".agents" / "skills" / "skill-agent" / "MODEL_PROFILES.md").exists())

            s2 = run_py(INIT_MEMORY_PY, str(proj2), "--scan", "--home", str(home))
            self.assertEqual(s2.returncode, 0, s2.stdout + s2.stderr)
            rules2 = (proj2 / ".ai-memory" / "RULES_LOCK.md").read_text(encoding="utf-8")
            self.assertIn("ProModel (High)", rules2)

            # Test --prune preserving Rejected / Failed Approaches + Next Logical Step and graduating >30 mistakes.
            mem = proj2 / ".ai-memory"
            bloated_state = [
                "# Current State",
                "",
                "## Active Task State",
                "- **Status**: `AUTONOMOUS_EXEC`",
                "- **Goal**: Build API",
                "- **Rejected / Failed Approaches**: Avoid polling loop",
                "",
                "## Recent Changes (Last 3 Only)",
            ] + [f"- Change {i}" for i in range(1, 35)] + [
                "",
                "## Next Logical Step",
                "- Run Tier 2 tests",
            ]
            (mem / "CURRENT_STATE.md").write_text("\n".join(bloated_state) + "\n", encoding="utf-8")

            mistakes_lines = ["# Mistakes & Learned Rules", ""]
            for i in range(1, 35):
                mistakes_lines.append(f"- Rule number {i}")
            mistakes_lines.append("- Rule number 5")  # duplicate
            (mem / "MISTAKES.md").write_text("\n".join(mistakes_lines) + "\n", encoding="utf-8")

            track_before = (mem / "TRACK_RECORD.md").read_text(encoding="utf-8")
            pr = run_py(INIT_MEMORY_PY, str(proj2), "--prune")
            self.assertEqual(pr.returncode, 0, pr.stdout + pr.stderr)

            compacted = (mem / "CURRENT_STATE.md").read_text(encoding="utf-8")
            self.assertLessEqual(len(compacted.splitlines()), 30)
            self.assertIn("Avoid polling loop", compacted)
            self.assertIn("Run Tier 2 tests", compacted)
            self.assertIn("- Change 34", compacted)
            self.assertNotIn("- Change 1\n", compacted)

            mistakes_after = (mem / "MISTAKES.md").read_text(encoding="utf-8")
            active_bullets = [ln for ln in mistakes_after.splitlines() if ln.startswith("- ")]
            self.assertEqual(len(active_bullets), 30)
            archive_text = (mem / "archive" / "MISTAKES_ARCHIVE.md").read_text(encoding="utf-8")
            self.assertIn("- Rule number 1", archive_text)
            self.assertEqual((mem / "TRACK_RECORD.md").read_text(encoding="utf-8"), track_before)

            # Test --archive-blueprint and --pack
            (mem / "BLUEPRINT.md").write_text("# Project Blueprint\n- [x] **Step 1**: Done\n", encoding="utf-8")
            ab = run_py(INIT_MEMORY_PY, str(proj2), "--archive-blueprint")
            self.assertEqual(ab.returncode, 0, ab.stdout + ab.stderr)
            archived_bps = list((mem / "archive").glob("BLUEPRINT_*.md"))
            self.assertEqual(len(archived_bps), 1)
            self.assertNotIn("Step 1**: Done", (mem / "BLUEPRINT.md").read_text(encoding="utf-8"))

            (proj2 / "sample.py").write_text("x = 1\n", encoding="utf-8")
            pk = run_py(INIT_MEMORY_PY, str(proj2), "--pack", "sample.py")
            self.assertEqual(pk.returncode, 0, pk.stdout + pk.stderr)
            self.assertIn("Skill Agent Context Packet", pk.stdout)
            self.assertIn("1: x = 1", pk.stdout)

    def test_verify_runner_timeout_hygiene_and_diff_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)

            # 1. Passing command confirms CI=true in child environment
            pass_res = run_py(
                VERIFY_PY,
                str(repo),
                "--tier",
                "0",
                "--cmd",
                sys.executable,
                "-c",
                "import os, sys; sys.exit(0 if os.environ.get('CI') == 'true' else 1)",
            )
            self.assertEqual(pass_res.returncode, 0, pass_res.stdout + pass_res.stderr)
            self.assertIn("[PASS] Tier 0", pass_res.stdout)

            # 2. Noisy failing command gets compressed to <= 18 lines
            fail_res = run_py(
                VERIFY_PY,
                str(repo),
                "--tier",
                "1",
                "--cmd",
                sys.executable,
                "-c",
                "import sys; print('\\n'.join(f'error line {i}' for i in range(50))); sys.exit(2)",
            )
            self.assertNotEqual(fail_res.returncode, 0)
            self.assertIn("[FAIL] Tier 1", fail_res.stdout)
            self.assertLessEqual(len(fail_res.stdout.splitlines()), 18)

            # 3. Hung command gets killed quickly by timeout watchdog
            t0 = time.monotonic()
            to_res = run_py(
                VERIFY_PY,
                str(repo),
                "--tier",
                "0",
                "--timeout",
                "1",
                "--cmd",
                sys.executable,
                "-c",
                "import time; time.sleep(20)",
            )
            elapsed = time.monotonic() - t0
            self.assertEqual(to_res.returncode, 124)
            self.assertIn("[TIMEOUT]", to_res.stdout)
            self.assertLess(elapsed, 6.0)

            # 4. --hygiene catches leftover debug, TODO, empty catch, and redacts secret
            bad_js = repo / "app.js"
            fake_secret = "sk-" + "abcdefghijklmnopqrstuvwxyz1234"
            bad_js.write_text(
                f"const k = '{fake_secret}';\n"
                "console.log('debug');\n"
                "// TODO: finish later\n"
                "try { work(); } catch (e) {}\n",
                encoding="utf-8",
            )
            hyg_fail = run_py(VERIFY_PY, str(repo), "--hygiene", "--files", "app.js")
            self.assertNotEqual(hyg_fail.returncode, 0)
            self.assertIn("***REDACTED***", hyg_fail.stdout)
            self.assertNotIn(fake_secret, hyg_fail.stdout)
            self.assertIn("Leftover console.log", hyg_fail.stdout)
            self.assertIn("Empty Catch/Except", hyg_fail.stdout)

            bad_js.write_text("export function work() { return 1; }\n", encoding="utf-8")
            hyg_pass = run_py(VERIFY_PY, str(repo), "--hygiene", "--files", "app.js")
            self.assertEqual(hyg_pass.returncode, 0, hyg_pass.stdout)
            self.assertIn("[PASS] Hygiene clean", hyg_pass.stdout)

            # 5. --diff-budget inside git repo
            if shutil.which("git") is not None:
                run_git(repo, "init")
                run_git(repo, "config", "user.email", "t@example.com")
                run_git(repo, "config", "user.name", "T")
                run_git(repo, "add", "app.js")
                run_git(repo, "commit", "-m", "init")

                ok_budget = run_py(VERIFY_PY, str(repo), "--diff-budget", "--max-files", "2", "--max-lines", "10")
                self.assertEqual(ok_budget.returncode, 0, ok_budget.stdout)

                (repo / "extra1.js").write_text("\n".join(f"const x{i} = {i};" for i in range(10)), encoding="utf-8")
                over_budget = run_py(VERIFY_PY, str(repo), "--diff-budget", "--max-files", "2", "--max-lines", "5")
                self.assertNotEqual(over_budget.returncode, 0)
                self.assertIn("[OVER_BUDGET]", over_budget.stdout)

    def test_setup_adapters_and_nondestructive_upgrade(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            proj = base / "my_app"
            home = base / "home"
            proj.mkdir()
            home.mkdir()
            if shutil.which("git") is not None:
                run_git(proj, "init")

            # Pre-existing user instructions in CLAUDE.md and AGENTS.md
            (proj / "CLAUDE.md").write_text("# My Repo Rules\nAlways use pnpm.\n", encoding="utf-8")
            (proj / "AGENTS.md").write_text("# Existing Agents\nKeep API backward-compatible.\n", encoding="utf-8")

            res = run_py(
                SETUP_SKILL_PY,
                str(proj),
                "--adapters",
                "all",
                "--no-global",
                "--home",
                str(home),
                "--install-git-hook",
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            expected_adapters = [
                proj / "AGENTS.md",
                proj / "CLAUDE.md",
                proj / "GEMINI.md",
                proj / ".cursor" / "rules" / "skill-agent.mdc",
                proj / ".windsurfrules",
                proj / ".github" / "copilot-instructions.md",
            ]
            for ad in expected_adapters:
                self.assertTrue(ad.exists(), f"Missing adapter: {ad}")

            claude_txt = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("<!-- skill-agent:start -->", claude_txt)
            self.assertIn("Always use pnpm.", claude_txt)
            self.assertIn("Keep API backward-compatible.", (proj / "AGENTS.md").read_text(encoding="utf-8"))

            if (proj / ".git").exists():
                hook_txt = (proj / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")
                self.assertIn("verify.py . --hygiene", hook_txt)

            # Customize 99-custom-rules.md and config.yaml, then re-run setup_skill.py as upgrade
            bundle = proj / ".agents" / "skills" / "skill-agent"
            (bundle / "modules" / "99-custom-rules.md").write_text(
                "# Module 99\n\n1. Use snake_case in SQL.\n",
                encoding="utf-8",
            )
            cfg_txt = (bundle / "config.yaml").read_text(encoding="utf-8")
            cfg_txt = cfg_txt.replace('gate_mode: "smart"', 'gate_mode: "strict"').replace(
                "custom_rules: false", "custom_rules: true"
            )
            (bundle / "config.yaml").write_text(cfg_txt, encoding="utf-8")

            up_res = run_py(
                SETUP_SKILL_PY,
                str(proj),
                "--adapters",
                "all",
                "--no-global",
                "--home",
                str(home),
            )
            self.assertEqual(up_res.returncode, 0, up_res.stdout + up_res.stderr)

            # Verify customizations survived and re-compiled into SKILL.md without duplicating fenced blocks
            self.assertIn("Use snake_case in SQL.", (bundle / "modules" / "99-custom-rules.md").read_text(encoding="utf-8"))
            self.assertIn('gate_mode: "strict"', (bundle / "config.yaml").read_text(encoding="utf-8"))
            compiled_proj_skill = (bundle / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("Use snake_case in SQL.", compiled_proj_skill)
            self.assertIn("Smart Gate (`strict`)", compiled_proj_skill)
            self.assertEqual((proj / "CLAUDE.md").read_text(encoding="utf-8").count("<!-- skill-agent:start -->"), 1)

    def test_combined_verify_track_and_find_history(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            proj.mkdir()
            (proj / "app.py").write_text("def greet(name: str) -> str:\n    return f'hi {name}'\n", encoding="utf-8")
            run_git(proj, "init")
            run_git(proj, "config", "user.email", "test@example.com")
            run_git(proj, "config", "user.name", "Test User")
            run_git(proj, "add", "app.py")
            run_git(proj, "commit", "-m", "init")

            (proj / "app.py").write_text("def greet(name: str) -> str:\n    return f'hello {name}'\n", encoding="utf-8")
            res = run_py(
                VERIFY_PY,
                str(proj),
                "--tier",
                "0",
                "--hygiene",
                "--track",
                "--change",
                "Update greeting copy",
                "--reason",
                "Friendlier output",
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("Auto-Tracked", res.stdout)

            hist = run_py(INIT_MEMORY_PY, str(proj), "--find-history", "greeting")
            self.assertEqual(hist.returncode, 0, hist.stdout + hist.stderr)
            self.assertIn("Update greeting copy", hist.stdout)


if __name__ == "__main__":
    unittest.main()
