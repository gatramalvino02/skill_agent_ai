# Compliance contract

## Requirement ledger
For non-trivial tasks, create a compact ledger:

| ID | Requirement | Acceptance evidence | Status |
|---|---|---|---|
| R1 | User requirement | Observable output/check | PASS/PARTIAL/BLOCKED/FAIL |

Every material user requirement must appear. Combine only requirements with identical acceptance evidence.

## Evidence rules
- `PASS`: the stated check/action actually ran and returned success; include evidence reference.
- `PARTIAL`: some relevant work/checks ran, but coverage is incomplete.
- `BLOCKED`: could not run because of missing access, dependency, environment, approval, or capability.
- `FAIL`: check ran and failed.
- `NOT_APPLICABLE`: explain why the requirement does not apply.

A model-generated statement is not independent evidence. Prefer exit codes, test output summaries, file existence,
diff inspection, tool confirmation, or reproducible commands.

## Rule receipt
A receipt may contain:
- requirements_total
- requirements_passed
- requirements_partial
- requirements_blocked
- verification_commands
- verification_status
- known_gaps

Do not use a global `PASS` if any mandatory requirement is unresolved. A receipt records checks performed;
it cannot prove that a model obeyed every internal instruction.

## Stop conditions
Stop and ask/mark BLOCKED when:
- an action requires approval that has not been given;
- a required credential or permission is unavailable;
- the task would exceed the agreed scope materially;
- a destructive action has no safe target or recovery path;
- evidence contradicts the planned implementation.
