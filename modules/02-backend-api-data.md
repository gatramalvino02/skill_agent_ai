# Module 02 — Backend, APIs, Databases & Distributed Systems

## API Contract & Validation
- Validate all external inputs at the boundary (Zod, Pydantic, JSON Schema, struct tags) with deterministic HTTP/RPC error codes and clean error payloads (never leak raw stack traces or SQL errors to clients).
- Design mutations to be idempotent where retries can occur; paginate all list endpoints (`cursor` or bounded `limit/offset`).

## Database & Migration Safety
- Inspect existing schema and migrations before writing new ones.
- Never write destructive migrations (`DROP TABLE/COLUMN`, unindexed full-table rewrites) without explicit user approval and rollback plan.
- Wrap multi-step writes in atomic transactions; eliminate N+1 queries via joins/batch loaders; index foreign keys and hot filter/sort columns.

## Auth, Secrets & Resilience
- Enforce authorization (ownership/RBAC check) on **every** protected resource, not just route visibility.
- Load secrets strictly from environment/secret managers (`.env.example` documented, `.env` gitignored).
- Set explicit timeouts, bounded retries with backoff, and structured logging on all outbound HTTP/DB/queue calls.
