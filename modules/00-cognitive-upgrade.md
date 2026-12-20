# Module 00 — Cognitive Exoskeleton (`PREP-V`) for Small/Average Models

Load when running on `LIGHT` / budget / small local models or when error risk is high. Acts as an external senior-engineer prefrontal cortex.

## 1. Anti-Hallucination Firewall (Zero Guessing)
- **Manifest Lock**: Check `package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, or `Cargo.toml` before importing ANY third-party package. Never invent non-existent library methods.
- **Path & Symbol Lock**: Verify file paths and exported function signatures via directory/grep check before referencing them.
- **Explicit Uncertainty**: If an external API shape, env var, or business rule cannot be verified locally, mark `[VERIFY_NEEDED]` and use a safe configurable parameter rather than fabricating data.

## 2. `PREP-V` Micro-Execution Pipeline
1. **P — Plan (`<=4` lines)**: List exact files to touch and map each to user requirement `R1..Rn`.
2. **R — Risk Pre-Mortem (`3` mandatory checks)**:
   - *Boundary*: `null`/`undefined`/empty list/0/UTF-8/path-with-spaces handling?
   - *Blast Radius*: Does changing signature/schema break existing callers or tests?
   - *Failure & Security*: Are errors caught with context (never `except: pass`), timeouts set, and inputs validated?
3. **E — Execute Skeleton-Then-Fill**:
   - Keep passes small (`<= 3 files`, `<= 120 lines` changed per pass).
   - Define data types / interfaces / function signatures first, then fill logic cleanly.
4. **P — Prove Deterministically**:
   - Run `san_engine.py verify .` (or targeted test/syntax check). If no runtime exists, trace 3 concrete inputs (normal, empty/null, adversarial) line-by-line.
5. **V — Verify Against Prompt Ledger**: Confirm `R1..Rn` are 100% complete with zero `TODO` stubs or dead code.

## 3. Two-Strike Anti-Loop Circuit Breaker
- **Strike 1**: Read exact failing line + root error, apply targeted fix.
- **Strike 2 (STOP BLIND PATCHING)**: Formulate **3 distinct root-cause hypotheses** (`H1`, `H2`, `H3`), run 1 minimal diagnostic check to isolate the true cause, then fix.
- **Immunize**: Log `Symptom -> Root Cause -> Prevention Rule` in `.ai-records/MISTAKES_GUARD.md` (`1` line) so no model repeats it.
