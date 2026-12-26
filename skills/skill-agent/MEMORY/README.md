# Memory policy

Keep memory small, durable, and attributable. Project memory is not a substitute for source code or current
documentation. Revalidate facts before relying on details that may have changed.

Recommended files:
- `PROJECT_MEMORY.md`: stable architecture, decisions, constraints.
- `ACTIVE_STATE.md`: current task, next step, blockers.
- `MISTAKES.md`: confirmed failure patterns and prevention.
- `WORK_LOG.md`: dated, concise change history.

Do not store secrets, credentials, or speculative claims. Prefer the existing `.ai-records/` templates where
they already fit; avoid maintaining duplicate competing memory stores.
