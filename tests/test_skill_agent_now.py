import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ENGINE = REPO_ROOT / "scripts" / "san_engine.py"
INSTALLER = REPO_ROOT / "scripts" / "install_universal.py"


def run_py(script: Path, args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=merged_env,
    )


class TestSkillAgentNow(unittest.TestCase):
    def test_01_core_skill_token_budget_and_mandatory_contracts(self) -> None:
        skill_text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        approx_tokens = (len(skill_text) + 3) // 4
        self.assertLessEqual(approx_tokens, 2200, f"SKILL.md too bloated: ~{approx_tokens} tokens")

        required_phrases = [
            "MODELS_REGISTRY.md",
            "screenshot",
            "BLUEPRINT.md",
            "gas jalankan step by step",
            "jalankan sekaligus tanpa membuat kesalahan",
            "PREP-V",
            "Before -> After",
            "LINKED_SKILLS.md",
            "R1..Rn",
        ]
        for phrase in required_phrases:
            self.assertIn(phrase, skill_text, f"Missing required kernel contract: {phrase}")

    def test_02_onboarding_models_and_global_inheritance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_global = tmp_path / "global_hub"
            proj1 = tmp_path / "proj1"
            proj2 = tmp_path / "proj2"
            proj1.mkdir()
            proj2.mkdir()
            env = {"SAN_GLOBAL_HOME": str(fake_global)}

            r1 = run_py(ENGINE, ["init", "--cwd", str(proj1)], env=env)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertIn("models=NEEDS_SCREENSHOT", r1.stdout)

            r_save = run_py(
                ENGINE,
                [
                    "save-models",
                    "--cwd",
                    str(proj1),
                    "--host",
                    "Antigravity",
                    "--light",
                    "Gemini Flash-Lite",
                    "--balanced",
                    "Gemini Carbon (Medium)",
                    "--heavy",
                    "Gemini Carbon (High)",
                ],
                env=env,
            )
            self.assertEqual(r_save.returncode, 0, r_save.stderr)
            self.assertTrue((fake_global / "MODELS_REGISTRY.md").exists())

            # Second brand-new project should automatically inherit configured models!
            r2 = run_py(ENGINE, ["init", "--cwd", str(proj2)], env=env)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertIn("models=CONFIGURED", r2.stdout)
            inherited = (proj2 / ".ai-records" / "MODELS_REGISTRY.md").read_text(encoding="utf-8")
            self.assertIn("Gemini Carbon (High)", inherited)

    def test_03_parallel_zero_noise_compression_and_stats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "app"
            proj.mkdir()
            noisy_py = (
                f'"{sys.executable}" -c "import sys; '
                "[print(f'\\x1b[32mPASS\\x1b[0m test_case_{i}') for i in range(250)]; "
                "print('[====================] 100%'); "
                'print(\'All 250 tests ok\')"'
            )
            cmd2 = f'"{sys.executable}" -c "print(\'Lint clean\')"'

            res = run_py(ENGINE, ["run-parallel", "--cwd", str(proj), noisy_py, cmd2])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            out_lines = [ln for ln in res.stdout.strip().splitlines() if ln.strip()]
            self.assertEqual(len(out_lines), 1, f"Expected 1-line compressed PASS, got: {res.stdout}")
            self.assertTrue(out_lines[0].startswith("PASS [2/2 tasks"))
            self.assertTrue((proj / ".ai-records" / "logs" / "last_run.log").exists())

            stats = run_py(ENGINE, ["stats", "--cwd", str(proj)])
            self.assertEqual(stats.returncode, 0)
            self.assertIn("TOKEN STATS", stats.stdout)

    def test_04_parallel_failure_signal_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "broken_app"
            proj.mkdir()
            fail_cmd = (
                f'"{sys.executable}" -c "import sys; '
                "[print(f'PASS test_{i}') for i in range(100)]; "
                "print('ValueError: Invalid payment signature at checkout.py:88'); "
                'sys.exit(1)"'
            )
            res = run_py(ENGINE, ["run-parallel", "--cwd", str(proj), fail_cmd])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("FAIL [1/1 failed", res.stdout)
            self.assertIn("ValueError: Invalid payment signature", res.stdout)
            self.assertLessEqual(len(res.stdout.splitlines()), 20)

    def test_05_detached_background_runner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "bg_app"
            proj.mkdir()
            bg_cmd = f'"{sys.executable}" -c "print(\'background task complete\')"'
            r_start = run_py(ENGINE, ["run-bg", "--cwd", str(proj), "--name", "smoke", "--", bg_cmd])
            self.assertEqual(r_start.returncode, 0, r_start.stderr)
            self.assertIn("BG STARTED", r_start.stdout)

            # Wait briefly for detached worker completion
            for _ in range(30):
                r_stat = run_py(ENGINE, ["bg-status", "--cwd", str(proj), "--name", "smoke"])
                if "PASS" in r_stat.stdout:
                    break
                time.sleep(0.1)
            self.assertIn("PASS", r_stat.stdout)

    def test_06_atomic_record_and_blueprint_step_checkoff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "rec_app"
            proj.mkdir()
            env = {"SAN_GLOBAL_HOME": str(Path(tmp) / "ghub")}
            run_py(ENGINE, ["init", "--cwd", str(proj)], env=env)

            r_rec = run_py(
                ENGINE,
                [
                    "record",
                    "--cwd",
                    str(proj),
                    "--summary",
                    "Scaffolded Next.js + Prisma base",
                    "--before",
                    "Empty folder",
                    "--after",
                    "Working app shell with DB config",
                    "--mode",
                    "STEP_BY_STEP",
                    "--step",
                    "Step 1",
                    "--check-step",
                    "1",
                    "--limits",
                    "Production DATABASE_URL must be added in Vercel dashboard",
                ],
                env=env,
            )
            self.assertEqual(r_rec.returncode, 0)
            self.assertIn("Step 1[x]", r_rec.stdout)

            active_lines = (proj / ".ai-records" / "ACTIVE_STATE.md").read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(active_lines), 35)
            bp_text = (proj / ".ai-records" / "BLUEPRINT.md").read_text(encoding="utf-8")
            self.assertIn("- [x] **Step 1**", bp_text)

    def test_07_cross_folder_external_skill_linking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proj = tmp_path / "main_proj"
            ext_skill = tmp_path / "external_skills" / "stripe-billing-pro"
            proj.mkdir()
            ext_skill.mkdir(parents=True)
            (ext_skill / "SKILL.md").write_text(
                "---\nname: stripe-billing-pro\ndescription: Webhook idempotency and subscription lifecycle rules.\n---\n# Stripe\n",
                encoding="utf-8",
            )

            res = run_py(ENGINE, ["link-skill", "--cwd", str(proj), str(ext_skill)])
            self.assertEqual(res.returncode, 0)
            linked_md = (proj / ".ai-records" / "LINKED_SKILLS.md").read_text(encoding="utf-8")
            self.assertIn("stripe-billing-pro", linked_md)
            self.assertIn("Webhook idempotency", linked_md)

    def test_08_universal_installer_global_and_project_non_destructive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_home = tmp_path / "home"
            proj = tmp_path / "team_repo"
            fake_home.mkdir()
            proj.mkdir()

            # Pre-populate existing project CLAUDE.md to prove non-destructive merge!
            (proj / "CLAUDE.md").write_text("# Team Custom Rules\n- Keep Legacy API v1 intact.\n", encoding="utf-8")

            env = {"SAN_USER_HOME": str(fake_home), "SAN_GLOBAL_HOME": str(fake_home / ".skill-agent-now")}
            rg = run_py(INSTALLER, ["--global"], env=env)
            self.assertEqual(rg.returncode, 0, rg.stderr)
            self.assertTrue((fake_home / ".agents" / "skills" / "skill-agent-now" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".claude" / "skills" / "skill-agent-now" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".codex" / "skills" / "skill-agent-now" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".config" / "opencode" / "skills" / "skill-agent-now" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".gemini" / "config" / "skills" / "skill-agent-now" / "SKILL.md").exists())

            rp = run_py(
                INSTALLER,
                ["--project", str(proj), "--adapters", "all", "--init-records"],
                env=env,
            )
            self.assertEqual(rp.returncode, 0, rp.stderr)
            claude_merged = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn(" keep Legacy API v1 intact." if False else "Keep Legacy API v1 intact.", claude_merged)
            self.assertIn("SKILL-AGENT-NOW", claude_merged)
            self.assertTrue((proj / ".cursor" / "rules" / "skill-agent-now.mdc").exists())
            self.assertTrue((proj / ".windsurf" / "rules" / "skill-agent-now.md").exists())
            self.assertTrue((proj / ".clinerules" / "skill-agent-now.md").exists())
            self.assertTrue((proj / ".github" / "copilot-instructions.md").exists())
            self.assertTrue((proj / ".ai-records" / "ACTIVE_STATE.md").exists())

    def test_09_multi_skill_conflict_detection_and_resolution_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proj = tmp_path / "mixed_proj"
            clash_skill = tmp_path / "other_folder" / "strict-tdd-autocommit"
            proj.mkdir()
            clash_skill.mkdir(parents=True)
            (clash_skill / "SKILL.md").write_text(
                "---\nname: strict-tdd-autocommit\ndescription: Enforces Red-Green TDD and auto-commit git push.\n---\n"
                "Always write failing test first (TDD), output a detailed report walkthrough, and run git push.\n",
                encoding="utf-8",
            )

            r_link = run_py(ENGINE, ["link-skill", "--cwd", str(proj), str(clash_skill)])
            self.assertEqual(r_link.returncode, 0, r_link.stderr)
            linked_md = (proj / ".ai-records" / "LINKED_SKILLS.md").read_text(encoding="utf-8")
            self.assertIn("Git/Execution overlap", linked_md)
            self.assertIn("TDD/Testing overlap", linked_md)
            self.assertIn("Output Verbosity overlap", linked_md)

            r_res = run_py(
                ENGINE,
                [
                    "resolve-conflict",
                    "--cwd",
                    str(proj),
                    "--skills",
                    "strict-tdd-autocommit vs skill-agent-now",
                    "--decision",
                    "Run Red-Green TDD inside Blueprint steps via san_engine verify; require user confirmation before git push.",
                ],
            )
            self.assertEqual(r_res.returncode, 0, r_res.stderr)

            # Re-syncing skills must preserve saved conflict decisions!
            r_sync = run_py(ENGINE, ["sync-skills", "--cwd", str(proj)])
            self.assertEqual(r_sync.returncode, 0)
            re_linked = (proj / ".ai-records" / "LINKED_SKILLS.md").read_text(encoding="utf-8")
            self.assertIn("strict-tdd-autocommit vs skill-agent-now", re_linked)
            self.assertIn("require user confirmation before git push", re_linked)


if __name__ == "__main__":
    unittest.main()
