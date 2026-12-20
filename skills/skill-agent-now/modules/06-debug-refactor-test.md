# Module 06 — Forensic Debugging, Refactoring & Zero-Fake Testing

## Forensic Root-Cause Debugging
1. Reproduce deterministically (capture exact input + failing stack frame).
2. Trace data flow backward from failure site to origin boundary; never slap a null-check band-aid that hides corrupted upstream state.
3. Fix root cause + add a regression test proving the bug fails before and passes after.

## Safe Legacy Refactoring
- Preserve external behavior first: characterize with tests before structural moves.
- Separate pure mechanical moves/renames from behavioral changes; delete dead code instead of commenting it out.

## Zero-Fake Testing Rules
- Never write tautological tests (`assert True`, mocking the exact function under test so nothing real runs).
- Cover happy path, boundary/empty input, and failure/error path.
- Run tests via `san_engine.py verify .` (or `run-parallel`) so full logs stay on disk and LLM context stays near zero tokens.
