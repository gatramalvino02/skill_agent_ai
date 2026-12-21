# MISTAKES_GUARD.md — Learned Anti-Regression Rules (Keep <= 35 Rules)

> Format: `- [Domain] Trigger/Symptom -> Root Cause -> Mandatory Prevention Rule`
> Read before editing code so weak and strong models alike never repeat a past mistake.

- `[General]` Blindly importing unverified packages or methods -> Hallucinated API -> Always verify manifest (`package.json`/`pyproject.toml`/etc.) and existing imports first.
- `[General]` Dumping raw test/build stdout into chat -> Massive token waste -> Run checks via `san_engine.py verify` / `run-parallel` so logs stay on disk and stdout stays compressed.
