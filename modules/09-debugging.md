# Module 09: Debugging & Root-Cause Analysis

Diagnose bugs systematically with reproduction tests and bisection rather than blind trial-and-error edits.

## 1. Reproduce First (TDD Bugfix Flow)

1. **Capture Exact Failure**: Read the exact error message, failing assertion, and first project-owned stack frame.
2. **Write a Failing Reproduction Test First** (whenever test tooling exists): Lock the exact failing input/condition into a targeted Tier 1 test and confirm it fails for the expected reason before changing production logic.
3. **Backward Trace & Bisect**: Trace corrupted values backward to their origin; use `git diff` or midpoint checks for regressions spanning multiple commits.

## 2. Three-Strike Root-Cause Circuit Breaker

If two consecutive fix attempts fail on the same error:
1. **STOP editing code.**
2. List **3 distinct root-cause hypotheses** (e.g., stale state/cache, major dependency mismatch, race condition, OS/path/env issue, wrong caller assumption).
3. Run **1 minimal diagnostic check** to confirm which hypothesis holds.
4. Apply the minimal verified fix, remove diagnostic prints, and run Tier 1 verification.
5. If attempt #3 still fails: record the failed approaches under `Rejected / Failed Approaches` in `.ai-memory/CURRENT_STATE.md`, offer clean rollback (`git checkout -- <files>`) if tree is broken, and escalate concisely.

## 3. Regression Lock

- Keep the reproduction test as a permanent regression test.
- Append 1 concise rule to `.ai-memory/MISTAKES.md` if the bug exposed a recurring codebase quirk.
