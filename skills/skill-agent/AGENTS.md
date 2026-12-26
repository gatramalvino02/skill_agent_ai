# Agent instructions

This file is a short repository steering file. Canonical rules live in `CORE/`; do not duplicate them here.

1. Start with `SKILL.md` and `CORE/KERNEL.md`.
2. Inspect the existing code and tests before editing.
3. Keep changes scoped; preserve user changes and existing behavior unless asked otherwise.
4. Prefer targeted reads and bounded command output.
5. For non-trivial work, maintain requirements `R1..Rn` and verify each against evidence.
6. Do not claim tests passed unless they were executed and their exit status was checked.
7. Before destructive operations or external side effects, obtain explicit user approval.
8. Update relevant tests and documentation with behavior changes.
9. If a check cannot run, state why and mark it `BLOCKED` or `PARTIAL`.
