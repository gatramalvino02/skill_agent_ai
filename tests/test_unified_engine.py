import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "scripts" / "unified_engine.py"
INSTALLER = ROOT / "scripts" / "install_universal.py"

def run(*args):
    return subprocess.run([sys.executable, str(ENGINE), *args], cwd=ROOT, capture_output=True, text=True)

class UnifiedEngineTests(unittest.TestCase):
    def test_repo_integrity(self):
        r = run("check-repo")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_router_selects_debug_skill(self):
        r = run("route", "--task", "Debug this Python traceback and failing pytest")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["task_type"], "debugging")

    def test_router_detects_high_complexity(self):
        r = run("route", "--task", "Run a full security audit of all files")
        self.assertEqual(json.loads(r.stdout)["complexity"], "high")

    def test_budget_estimate(self):
        r = run("budget", "--text", "a" * 400, "--budget", "200")
        data = json.loads(r.stdout)
        self.assertEqual(data["estimated_tokens"], 100)
        self.assertTrue(data["within_budget"])

    def test_init_creates_state(self):
        with tempfile.TemporaryDirectory() as d:
            r = run("init", "--cwd", d)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertTrue((Path(d) / ".ai-records" / "UNIFIED_STATE.json").exists())

    def test_global_installer_copies_full_unified_bundle(self):
        with tempfile.TemporaryDirectory() as d:
            fake_home = Path(d) / "home"
            fake_home.mkdir()
            env = os.environ.copy()
            env["SAN_USER_HOME"] = str(fake_home)
            r = subprocess.run(
                [sys.executable, str(INSTALLER), "--global", "--doctor"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("Unified Bundle = COMPLETE", r.stdout)
            self.assertIn("Global MODELS_REGISTRY = CONFIGURED", r.stdout)
            hub = fake_home / ".skill-agent"
            for rel in [
                "SKILL.md",
                "MODELS_REGISTRY.md",
                "CORE/KERNEL.md",
                "CORE/POLICY.md",
                "CORE/COMPLIANCE.md",
                "ENGINE/ARCHITECTURE.md",
                "PLUGINS/README.md",
                "MEMORY/README.md",
                "ADAPTERS/README.md",
                "docs/OLD_VS_NEW_COMPARISON.md",
                "scripts/unified_engine.py",
                "scripts/san_engine.py",
                "modules/00-cognitive-upgrade.md",
            ]:
                self.assertTrue((hub / rel).is_file(), f"Missing in global hub: {rel}")

            check = subprocess.run(
                [sys.executable, str(hub / "scripts" / "unified_engine.py"), "check-repo", "--cwd", str(hub)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

if __name__ == "__main__":
    unittest.main()
