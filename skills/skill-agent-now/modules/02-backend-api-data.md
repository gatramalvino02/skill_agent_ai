# Module 02 — Backend, APIs, Databases, Algorithms & Zero-Bloat Systems

Scoped to non-UI engineering (APIs, microservices, databases, queues, data pipelines, libraries, core algorithms).

## 1. Contract-First & Zero Code Bloat
- Lock `Input -> Output -> Error Cases` & preserve existing public signatures, exit codes, DB schemas, and payload contracts unless asked to break them.
- Match **exact installed major versions** from manifests (detected automatically by `san_engine.py onboard`).
- Rule of Three & YAGNI: zero pass-through wrappers, speculative factories, unused params, or comments paraphrasing syntax.

## 2. Algorithmic & Memory Efficiency
- Eliminate accidental `O(n²)` scans inside loops (`set`/`dict`/`Map` lookup instead).
- Stream large files/datasets with iterators/generators instead of unbounded RAM arrays.
- Hoist constant regexes/configs outside hot loops; batch DB/API calls (eliminate N+1 queries); short-circuit empty inputs early.

## 3. API, Database & Reliability Safety
- Validate all external inputs at trust boundaries (Zod, Pydantic, JSON Schema, struct tags); return deterministic HTTP/RPC codes without leaking raw stack traces or SQL errors.
- Make retryable mutations idempotent; paginate all list endpoints; wrap multi-step writes in atomic transactions; never write destructive migrations (`DROP TABLE/COLUMN`) without user approval + rollback plan.
- Enforce authorization (ownership/RBAC) on **every** protected resource, load secrets strictly from env, set explicit timeouts & bounded retries on all outbound I/O, release sockets/files/DB pools cleanly (`with`/`defer`/RAII), and write critical persistent state files atomically (`temp -> flush -> replace`).
