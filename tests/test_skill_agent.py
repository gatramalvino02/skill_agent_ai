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
            "onboard .",
            "@skill-agent",
            "/skill-agent",
            "Rule Receipt:",
            "NO RAW VERIFY BYPASS",
            "ALWAYS-ON",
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
            # Pre-populate global CLAUDE.md with user rule + old auto-on block to prove safe cleanup on default ON-DEMAND mode!
            (fake_home / ".claude").mkdir(parents=True)
            (fake_home / ".claude" / "CLAUDE.md").write_text(
                "# My Global Rule\n- Prefer Indonesian replies.\n\n"
                "<!-- BEGIN Skill Agent -->\nold auto block\n<!-- END Skill Agent -->\n",
                encoding="utf-8",
            )

            env = {"SAN_USER_HOME": str(fake_home), "SAN_GLOBAL_HOME": str(fake_home / ".skill-agent")}
            # Default --global is now ALWAYS-ON across all supported agents + Antigravity SessionStart hook!
            rg = run_py(INSTALLER, ["--global"], env=env)
            self.assertEqual(rg.returncode, 0, rg.stderr)
            self.assertIn("mode=ALWAYS-ON", rg.stdout)
            self.assertTrue((fake_home / ".agents" / "skills" / "skill-agent" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".claude" / "skills" / "skill-agent" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".codex" / "skills" / "skill-agent" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".config" / "opencode" / "skills" / "skill-agent" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".gemini" / "config" / "skills" / "skill-agent" / "SKILL.md").exists())
            self.assertTrue((fake_home / ".gemini" / "GEMINI.md").exists())
            self.assertTrue((fake_home / ".gemini" / "config" / "hooks.json").exists())
            self.assertTrue((fake_home / ".claude" / "settings.json").exists())
            self.assertTrue((fake_home / ".codex" / "hooks.json").exists())
            self.assertTrue((fake_home / ".cursor" / "hooks.json").exists())
            self.assertTrue((fake_home / ".codeium" / "windsurf" / "hooks.json").exists())
            self.assertTrue((fake_home / ".gemini" / "settings.json").exists())
            self.assertTrue((fake_home / ".copilot" / "hooks" / "skill-agent.json").exists())
            self.assertTrue((fake_home / ".codex" / "AGENTS.md").exists())
            self.assertTrue((fake_home / ".config" / "opencode" / "AGENTS.md").exists())
            self.assertTrue((fake_home / ".cursor" / "rules" / "skill-agent.mdc").exists())
            self.assertTrue((fake_home / ".codeium" / "windsurf" / "rules" / "skill-agent.md").exists())
            self.assertTrue((fake_home / ".copilot" / "copilot-instructions.md").exists())
            # Managed block update must preserve user's custom global rule!
            merged_global_claude = (fake_home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("Prefer Indonesian replies.", merged_global_claude)
            self.assertIn("Rule Receipt:", merged_global_claude)

            # Opt-out --on-demand removes ONLY our managed blocks & all 7 hooks, keeping user's custom global rule!
            rg_off = run_py(INSTALLER, ["--global", "--on-demand"], env=env)
            self.assertEqual(rg_off.returncode, 0, rg_off.stderr)
            self.assertIn("mode=ON-DEMAND", rg_off.stdout)
            cleaned_global_claude = (fake_home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("Prefer Indonesian replies.", cleaned_global_claude)
            self.assertNotIn("BEGIN Skill Agent", cleaned_global_claude)
            self.assertFalse((fake_home / ".gemini" / "GEMINI.md").exists())
            self.assertFalse((fake_home / ".gemini" / "config" / "hooks.json").exists())
            self.assertFalse((fake_home / ".claude" / "settings.json").exists())
            self.assertFalse((fake_home / ".codex" / "hooks.json").exists())
            self.assertFalse((fake_home / ".cursor" / "hooks.json").exists())
            self.assertFalse((fake_home / ".codeium" / "windsurf" / "hooks.json").exists())
            self.assertFalse((fake_home / ".gemini" / "settings.json").exists())
            self.assertFalse((fake_home / ".copilot" / "hooks" / "skill-agent.json").exists())

            # Re-enable default ALWAYS-ON cleanly
            rg_on = run_py(INSTALLER, ["--global", "--always-on"], env=env)
            self.assertEqual(rg_on.returncode, 0, rg_on.stderr)
            self.assertIn("mode=ALWAYS-ON", rg_on.stdout)
            self.assertTrue((fake_home / ".gemini" / "GEMINI.md").exists())

            rp = run_py(
                INSTALLER,
                ["--project", str(proj), "--adapters", "all", "--init-records"],
                env=env,
            )
            self.assertEqual(rp.returncode, 0, rp.stderr)
            claude_merged = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn(" keep Legacy API v1 intact." if False else "Keep Legacy API v1 intact.", claude_merged)
            self.assertIn("Skill Agent", claude_merged)
            self.assertTrue((proj / ".cursor" / "rules" / "skill-agent.mdc").exists())
            self.assertTrue((proj / ".windsurf" / "rules" / "skill-agent.md").exists())
            self.assertTrue((proj / ".clinerules" / "skill-agent.md").exists())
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
                    "strict-tdd-autocommit vs skill-agent",
                    "--decision",
                    "Run Red-Green TDD inside Blueprint steps via san_engine verify; require user confirmation before git push.",
                ],
            )
            self.assertEqual(r_res.returncode, 0, r_res.stderr)

            # Re-syncing skills must preserve saved conflict decisions!
            r_sync = run_py(ENGINE, ["sync-skills", "--cwd", str(proj)])
            self.assertEqual(r_sync.returncode, 0)
            re_linked = (proj / ".ai-records" / "LINKED_SKILLS.md").read_text(encoding="utf-8")
            self.assertIn("strict-tdd-autocommit vs skill-agent", re_linked)
            self.assertIn("require user confirmation before git push", re_linked)

    def test_10_onboard_greenfield_empty_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_proj = Path(tmp) / "new_empty_app"
            empty_proj.mkdir()
            env = {"SAN_GLOBAL_HOME": str(Path(tmp) / "ghub")}
            res = run_py(ENGINE, ["onboard", "--cwd", str(empty_proj)], env=env)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("ONBOARD [type=GREENFIELD | files=0", res.stdout)

    def test_11_onboard_brownfield_deep_scan_cache_and_secret_safety(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proj = tmp_path / "existing_saas"
            (proj / "src" / "app" / "api" / "orders").mkdir(parents=True)
            (proj / "prisma").mkdir()
            (proj / "backend").mkdir()
            (proj / "tests").mkdir()

            (proj / "README.md").write_text("# CafePOS Pro\nModern cafe ordering and inventory web platform.\n", encoding="utf-8")
            (proj / "package.json").write_text(
                '{"name": "cafepos-pro", "scripts": {"dev": "next dev", "test": "vitest"}, '
                '"dependencies": {"next": "15.0.0", "react": "19.0.0", "@prisma/client": "6.0.0"}}',
                encoding="utf-8",
            )
            (proj / "tsconfig.json").write_text("{}", encoding="utf-8")
            (proj / "src" / "app" / "api" / "orders" / "route.ts").write_text(
                "export async function GET() { return Response.json([]); }\n"
                "export async function POST() { return Response.json({ok: true}); }\n",
                encoding="utf-8",
            )
            (proj / "prisma" / "schema.prisma").write_text(
                "model Order {\n  id String @id\n}\nmodel MenuItem {\n  id String @id\n}\n",
                encoding="utf-8",
            )
            (proj / "backend" / "main.py").write_text(
                '"""Order worker service."""\nclass OrderProcessor:\n    pass\ndef sync_inventory():\n    # TODO: add retry backoff\n    return True\n@app.get("/health")\ndef health():\n    return {"ok": True}\n',
                encoding="utf-8",
            )
            (proj / "tests" / "test_worker.py").write_text("def test_ok():\n    assert 1 == 1\n", encoding="utf-8")
            (proj / ".env").write_text("STRIPE_SECRET_KEY=sk_live_SUPERSECRET_DO_NOT_LEAK\n", encoding="utf-8")
            (proj / ".env.example").write_text("DATABASE_URL=\nSTRIPE_SECRET_KEY=\n", encoding="utf-8")

            # Init git repo + commit for git forensics test
            subprocess.run(["git", "init", "-b", "main"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "add", "README.md", "package.json"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "commit", "-m", "feat: initial cafepos scaffold"], cwd=str(proj), capture_output=True)

            env = {"SAN_GLOBAL_HOME": str(tmp_path / "ghub")}
            r1 = run_py(ENGINE, ["onboard", "--cwd", str(proj)], env=env)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertIn("type=BROWNFIELD | cached=MISS", r1.stdout)
            self.assertIn("Next.js", r1.stdout)

            pm = (proj / ".ai-records" / "PROJECT_MEMORY.md").read_text(encoding="utf-8")
            cm = (proj / ".ai-records" / "CODEBASE_MAP.md").read_text(encoding="utf-8")
            bp = (proj / ".ai-records" / "BLUEPRINT.md").read_text(encoding="utf-8")
            active_lines = (proj / ".ai-records" / "ACTIVE_STATE.md").read_text(encoding="utf-8").splitlines()

            self.assertIn("cafepos-pro", pm)
            self.assertIn("API /api/orders", pm)
            self.assertIn("GET /health", pm)
            self.assertIn("Order", pm)
            self.assertIn("MenuItem", pm)
            self.assertIn("feat: initial cafepos scaffold", pm)
            self.assertIn("TODO: add retry backoff", pm)
            self.assertIn("DATABASE_URL", pm)
            self.assertNotIn("sk_live_SUPERSECRET_DO_NOT_LEAK", pm)
            self.assertNotIn("sk_live_SUPERSECRET_DO_NOT_LEAK", cm)
            self.assertIn("OrderProcessor", cm)
            self.assertIn("- [x]", bp)
            self.assertLessEqual(len(active_lines), 35)

            # Second run should hit fingerprint cache (0 rescan work!)
            r2 = run_py(ENGINE, ["onboard", "--cwd", str(proj)], env=env)
            self.assertEqual(r2.returncode, 0)
            self.assertIn("cached=HIT", r2.stdout)

            # Customized BLUEPRINT.md must NOT be overwritten on --force rescan!
            (proj / ".ai-records" / "BLUEPRINT.md").write_text("# Custom Blueprint\nstatus: ACTIVE\n- My custom plan\n", encoding="utf-8")
            r3 = run_py(ENGINE, ["scan", "--cwd", str(proj), "--force"], env=env)
            self.assertEqual(r3.returncode, 0)
            self.assertIn("cached=MISS", r3.stdout)
            self.assertIn("blueprint=KEPT_EXISTING", r3.stdout)
            self.assertIn("My custom plan", (proj / ".ai-records" / "BLUEPRINT.md").read_text(encoding="utf-8"))
            self.assertIn("Next.js 15", r3.stdout)

    def test_12_hygiene_secret_redaction_and_diff_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "hyg_app"
            proj.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "config", "user.name", "T"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "config", "user.email", "t@e.com"], cwd=str(proj), capture_output=True)
            (proj / "clean.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            subprocess.run(["git", "add", "clean.py"], cwd=str(proj), capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(proj), capture_output=True)

            # Clean repo passes both hygiene & diff-budget
            self.assertEqual(run_py(ENGINE, ["hygiene", str(proj)]).returncode, 0)
            self.assertEqual(run_py(ENGINE, ["diff-budget", str(proj), "--max-files", "2", "--max-lines", "20"]).returncode, 0)

            # Dirty file triggers secret redaction, debug, TODO, placeholder, empty except
            fake_secret = "sk-1234567890abcdefghijklmnop"
            (proj / "bad.py").write_text(
                f'KEY = "{fake_secret}"\n'
                "# TODO: fix later\n"
                "def oops():\n"
                "    try:\n"
                "        return 'Lorem ipsum'\n"
                "    except Exception:\n"
                "        pass\n",
                encoding="utf-8",
            )
            r_hyg = run_py(ENGINE, ["hygiene", str(proj)])
            self.assertNotEqual(r_hyg.returncode, 0)
            self.assertIn("***REDACTED***", r_hyg.stdout)
            self.assertNotIn(fake_secret, r_hyg.stdout)
            self.assertIn("TODO", r_hyg.stdout)
            self.assertIn("Placeholder Copy", r_hyg.stdout)
            self.assertIn("Empty Catch/Except", r_hyg.stdout)

            # Diff budget fails when exceeding limit
            for i in range(4):
                (proj / f"extra_{i}.py").write_text("x = 1\n", encoding="utf-8")
            r_db = run_py(ENGINE, ["diff-budget", str(proj), "--max-files", "3", "--max-lines", "150"])
            self.assertNotEqual(r_db.returncode, 0)
            self.assertIn("DIFF_BUDGET OVER", r_db.stdout)

    def test_13_find_find_history_and_prune(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "search_app"
            (proj / "api").mkdir(parents=True)
            (proj / "api" / "orders.py").write_text("def list_orders():\n    return []\n", encoding="utf-8")
            env = {"SAN_GLOBAL_HOME": str(Path(tmp) / "ghub")}
            run_py(ENGINE, ["onboard", "--cwd", str(proj)], env=env)

            r_find = run_py(ENGINE, ["find", "--cwd", str(proj), "list_orders"])
            self.assertEqual(r_find.returncode, 0)
            self.assertIn("orders.py", r_find.stdout)

            r_fh = run_py(ENGINE, ["find-history", "--cwd", str(proj), "onboarded"])
            self.assertEqual(r_fh.returncode, 0)
            self.assertIn("WORK_LOG.md", r_fh.stdout)

            # Populate 35 mistake rules and verify prune rotates oldest 5 into MISTAKES_ARCHIVE.md
            mg = proj / ".ai-records" / "MISTAKES_GUARD.md"
            rules = "\n".join(f"- [Rule {i}] Sample lesson {i}" for i in range(1, 36))
            mg.write_text(f"# MISTAKES_GUARD.md\n\n{rules}\n", encoding="utf-8")
            r_pr = run_py(ENGINE, ["prune", "--cwd", str(proj), "--max-mistakes", "30"])
            self.assertEqual(r_pr.returncode, 0)
            self.assertIn("archived_mistakes=5", r_pr.stdout)
            self.assertIn("Rule 1", (proj / ".ai-records" / "MISTAKES_ARCHIVE.md").read_text(encoding="utf-8"))
            self.assertIn("Rule 35", mg.read_text(encoding="utf-8"))
            self.assertNotIn("Rule 1]", mg.read_text(encoding="utf-8"))

    def test_14_one_roundtrip_verify_hygiene_track(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "one_trip"
            proj.mkdir()
            (proj / "app.py").write_text("def double(x):\n    return x * 2\n", encoding="utf-8")
            (proj / "test_app.py").write_text(
                "import unittest\nfrom app import double\nclass T(unittest.TestCase):\n    def test_d(self):\n        self.assertEqual(double(3), 6)\n",
                encoding="utf-8",
            )
            env = {"SAN_GLOBAL_HOME": str(Path(tmp) / "ghub")}
            res = run_py(
                ENGINE,
                [
                    "verify",
                    str(proj),
                    "--hygiene",
                    "--track",
                    "--summary",
                    "Added double helper",
                    "--before",
                    "Empty",
                    "--after",
                    "Tested double()",
                ],
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("PASS [", res.stdout)
            self.assertIn("HYGIENE PASS", res.stdout)
            self.assertIn("RECORDED OK", res.stdout)
            self.assertIn("Added double helper", (proj / ".ai-records" / "WORK_LOG.md").read_text(encoding="utf-8"))

    def test_15_hard_lifecycle_hooks_antigravity_and_claude(self) -> None:
        import json

        with tempfile.TemporaryDirectory() as tmp:
            fake_hub = Path(tmp) / "hub"
            fake_art = Path(tmp) / "art"
            fake_hub.mkdir()
            fake_art.mkdir()
            (fake_hub / "MODELS_REGISTRY.md").write_text(
                "status: CONFIGURED\n"
                "| **LIGHT** (Fast) | Gemini Hydrogen | Low | stubs |\n"
                "| **BALANCED** (Daily) | Gemini Helium | Medium | builds |\n"
                "| **HEAVY** (Arch) | Gemini Neon | High | arch |\n",
                encoding="utf-8",
            )
            hook_script = REPO_ROOT / "scripts" / "sa_hook.py"
            env = os.environ.copy()
            env["SAN_GLOBAL_HOME"] = str(fake_hub)

            def call_hook(payload: dict, extra_args: list[str] | None = None) -> subprocess.CompletedProcess:
                return subprocess.run(
                    [sys.executable, str(hook_script), *(extra_args or [])],
                    input=json.dumps(payload),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=env,
                )

            # 1. SessionStart injects kernel + exact models
            r_ss = call_hook({"cwd": "", "hookEventName": "SessionStart"})
            self.assertEqual(r_ss.returncode, 0, r_ss.stderr)
            msg = json.loads(r_ss.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("ALWAYS-ON", msg)
            self.assertIn("Gemini Neon", msg)
            self.assertIn("Rule Receipt:", msg)

            # 2. PreInvocation resets state, recommends exact model on non-trivial tasks, skips on invocationNum != 0 or pure Q&A
            r_pi0 = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PreInvocation",
                "invocationNum": 0,
                "lastUserInput": "Refactor the auth middleware and add tests",
            })
            pi0_msg = json.loads(r_pi0.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("Model:", pi0_msg)
            self.assertIn("Gemini Helium", pi0_msg)
            r_pi_debug = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PreInvocation",
                "invocationNum": 0,
                "lastUserInput": "Debug error pada login",
            })
            self.assertIn("DEBUG", json.loads(r_pi_debug.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"])
            r_pi_qa = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PreInvocation",
                "invocationNum": 0,
                "lastUserInput": "apa itu docker",
            })
            self.assertEqual(json.loads(r_pi_qa.stdout), {})
            r_pi1 = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PreInvocation",
                "invocationNum": 1,
                "lastUserInput": "Refactor the auth middleware and add tests",
            })
            self.assertEqual(json.loads(r_pi1.stdout), {})

            # 3. PreToolUse blocks raw pytest/unittest bypass, allows san_engine.py, asks on destructive git reset
            r_deny = call_hook({
                "hookEventName": "PreToolUse",
                "cwd": str(tmp),
                "toolCall": {"name": "run_command", "args": {"CommandLine": "pytest -q"}},
            })
            self.assertEqual(json.loads(r_deny.stdout)["decision"], "deny")
            r_allow = call_hook({
                "hookEventName": "PreToolUse",
                "cwd": str(tmp),
                "toolCall": {"name": "run_command", "args": {"CommandLine": 'python san_engine.py verify .'}},
            })
            self.assertEqual(json.loads(r_allow.stdout)["decision"], "allow")
            r_ask = call_hook({
                "hookEventName": "PreToolUse",
                "cwd": str(tmp),
                "toolCall": {"name": "run_command", "args": {"CommandLine": "git reset --hard HEAD~1"}},
            })
            self.assertEqual(json.loads(r_ask.stdout)["decision"], "ask")

            # 4. PostToolUse tracks code edit -> Stop forces continue!
            call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "edit_file", "args": {"Path": "/app/auth.py"}},
            })
            r_stop_block = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "continuationActive": False,
            })
            self.assertEqual(json.loads(r_stop_block.stdout)["decision"], "continue")

            # Anti-loop: continuationActive=True allows stop
            r_stop_loop = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "continuationActive": True,
            })
            self.assertEqual(json.loads(r_stop_loop.stdout)["decision"], "stop")

            # Running san_engine.py verify WITHOUT --track must STILL block Stop!
            call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": 'python san_engine.py verify . --hygiene'}},
            })
            r_stop_untracked = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "continuationActive": False,
            })
            self.assertEqual(json.loads(r_stop_untracked.stdout)["decision"], "continue")
            self.assertIn("--track", json.loads(r_stop_untracked.stdout)["reason"])

            # Running san_engine.py verify WITH --track clears Stop gate!
            call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "args": {"CommandLine": 'python san_engine.py verify . --hygiene --track --summary "Fixed auth"'}},
            })
            r_stop_ok = call_hook({
                "conversationId": "c1",
                "artifactDirectoryPath": str(fake_art),
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "continuationActive": False,
            })
            self.assertEqual(json.loads(r_stop_ok.stdout)["decision"], "stop")

            # 5. Exit-2 blocking adapters: Claude Code, Codex CLI, Windsurf
            r_claude_deny = call_hook(
                {"hook_event_name": "PreToolUse", "cwd": str(tmp), "tool_name": "Bash", "tool_input": {"command": "npm test"}},
                extra_args=["--agent", "claude"],
            )
            self.assertEqual(r_claude_deny.returncode, 2)
            self.assertIn("san_engine.py", r_claude_deny.stderr)

            r_codex_deny = call_hook(
                {"hook_event_name": "PreToolUse", "cwd": str(tmp), "tool_name": "Bash", "tool_input": {"command": "pytest -q"}},
                extra_args=["--agent", "codex"],
            )
            self.assertEqual(r_codex_deny.returncode, 2)

            r_ws_deny = call_hook(
                {"agent_action_name": "pre_run_command", "cwd": str(tmp), "tool_info": {"command_line": "cargo test"}},
                extra_args=["--agent", "windsurf"],
            )
            self.assertEqual(r_ws_deny.returncode, 2)

            # 6. JSON-blocking adapters: Cursor, Gemini CLI, GitHub Copilot
            r_cursor = call_hook({"command": "pytest -q", "cwd": str(tmp)}, extra_args=["--agent", "cursor"])
            self.assertEqual(json.loads(r_cursor.stdout)["permission"], "deny")

            r_gem = call_hook(
                {"tool_name": "run_shell_command", "tool_input": {"command": "go test ./..."}, "cwd": str(tmp)},
                extra_args=["--agent", "gemini"],
            )
            self.assertEqual(json.loads(r_gem.stdout)["decision"], "deny")

            r_cop = call_hook(
                {"toolName": "bash", "toolArgs": '{"command":"npm test"}', "cwd": str(tmp)},
                extra_args=["--agent", "copilot"],
            )
            self.assertEqual(json.loads(r_cop.stdout)["permissionDecision"], "deny")


    def test_16_classify_brief_log_mistake_and_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proj = tmp_path / "upgrade_proj"
            fake_hub = tmp_path / "hub"
            proj.mkdir()
            fake_hub.mkdir()
            env = {"SAN_GLOBAL_HOME": str(fake_hub)}

            (fake_hub / "MODELS_REGISTRY.md").write_text(
                "status: CONFIGURED\n"
                "| **LIGHT** (Fast) | Gemini Hydrogen | Low | stubs |\n"
                "| **BALANCED** (Daily) | Gemini Helium | Medium | builds |\n"
                "| **HEAVY** (Arch) | Gemini Neon | High | arch |\n",
                encoding="utf-8",
            )
            (proj / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (proj / "test_calc.py").write_text(
                "import unittest\nfrom calc import add\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(add(2, 3), 5)\n",
                encoding="utf-8",
            )

            # 1. onboard + brief (<=18 lines)
            self.assertEqual(run_py(ENGINE, ["onboard", "--cwd", str(proj)], env=env).returncode, 0)
            r_brief = run_py(ENGINE, ["brief", "--cwd", str(proj)], env=env)
            self.assertEqual(r_brief.returncode, 0, r_brief.stderr)
            self.assertLessEqual(len(r_brief.stdout.strip().splitlines()), 18)
            self.assertIn("Gemini Helium", r_brief.stdout)

            # 2. classify-task routes debug, audit, and Q&A accurately
            r_dbg = run_py(ENGINE, ["classify-task", "--cwd", str(proj), "tolong debug error ini"], env=env)
            self.assertIn("kind=DEBUG", r_dbg.stdout)
            self.assertIn("model=Gemini Helium", r_dbg.stdout)
            r_aud_cls = run_py(ENGINE, ["classify-task", "--cwd", str(proj), "periksa semua file dan cek kebenaran"], env=env)
            self.assertIn("kind=AUDIT", r_aud_cls.stdout)
            self.assertIn("model=Gemini Neon", r_aud_cls.stdout)
            r_qa = run_py(ENGINE, ["classify-task", "--cwd", str(proj), "apa itu API"], env=env)
            self.assertIn("notice=NO", r_qa.stdout)

            # 3. log-mistake appends & deduplicates
            r_m1 = run_py(
                ENGINE,
                ["log-mistake", "--cwd", str(proj), "--category", "DEBUG", "--issue", "Forgot --track on verify", "--fix", "Always pass --track", "--track"],
                env=env,
            )
            self.assertIn("MISTAKE LOGGED", r_m1.stdout)
            r_m2 = run_py(
                ENGINE,
                ["log-mistake", "--cwd", str(proj), "--category", "DEBUG", "--issue", "Forgot --track on verify", "--fix", "Always pass --track"],
                env=env,
            )
            self.assertIn("MISTAKE SKIP", r_m2.stdout)

            # 4. verify without --track emits UNTRACKED warning; with --track --mistake writes stamp & WORK_LOG
            r_ut = run_py(ENGINE, ["verify", str(proj), "--hygiene"], env=env)
            self.assertEqual(r_ut.returncode, 0, r_ut.stdout + r_ut.stderr)
            self.assertIn("WARN [UNTRACKED]", r_ut.stdout)
            self.assertTrue((proj / ".ai-records" / ".last_verified.json").exists())

            r_tr = run_py(
                ENGINE,
                ["verify", str(proj), "--hygiene", "--track", "--summary", "Verified calc", "--before", "init", "--after", "ok", "--mistake", "Edge case check"],
                env=env,
            )
            self.assertEqual(r_tr.returncode, 0, r_tr.stdout + r_tr.stderr)
            self.assertIn("mistake=LOGGED", r_tr.stdout)
            self.assertIn("Files Changed", (proj / ".ai-records" / "WORK_LOG.md").read_text(encoding="utf-8"))

            # 5. audit writes AUDIT_REPORT.md and passes on clean project
            r_aud = run_py(ENGINE, ["audit", str(proj)], env=env)
            self.assertEqual(r_aud.returncode, 0, r_aud.stdout + r_aud.stderr)
            self.assertIn("AUDIT [PASS", r_aud.stdout)
            self.assertTrue((proj / ".ai-records" / "AUDIT_REPORT.md").exists())


if __name__ == "__main__":
    unittest.main()
