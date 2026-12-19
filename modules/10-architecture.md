# Module 10: System Architecture & Decisions

Loaded for `/deep`, greenfield system design, DB/API schema planning, or refactors spanning `>3` core modules.

## 1. Architecture Blueprint Before Implementation

Produce a compact structural design in `.ai-memory/BLUEPRINT.md` before writing code:
1. **Component / Module Map**: Exact directories/files and single responsibility of each boundary.
2. **Data & Interface Contracts**: Key DB tables/schemas, API endpoints (method, payload, status codes), or core type interfaces.
3. **Failure & Rollback Boundaries**: Auth boundaries, idempotency keys, timeouts/rate limits, and backward-compatible migration/rollback path.
4. **Compact Trade-Off Table**: Max 2 real options when a genuine architectural branch exists (state winning choice + 1-line reason).

## 2. Record Permanent Decisions (`.ai-memory/DECISIONS.md`)

- Whenever locking a non-obvious stack, schema, auth, or boundary choice, append 1 line to `.ai-memory/DECISIONS.md`:
  `- [YYYY-MM-DD] **Decision**: Choice | Reason: ... | Alternatives Rejected: ...`
- Design for concrete current requirements (YAGNI) while keeping module interfaces clean enough to evolve later.
