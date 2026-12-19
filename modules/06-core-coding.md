# Module 06: Backend, CLI & Systems Engineering

Loaded for all non-web engineering tasks — **Backend APIs, Microservices, CLI tools, Automation Scripts, Data/ML Pipelines, Trading/Quant Logic, Bots, Libraries, and Core Algorithms**.

**Strict Isolation**: Never apply Web UI rules (`modules/05-web-ui.md`) here. Prioritize runtime efficiency, correctness, and clean resource control.

## 1. Contract-First Engineering

For any non-trivial function or service (`contract_first: true`):
- Lock the **Input/Output Contract**, types/schemas, and explicit error cases before writing the body.
- Preserve existing public signatures, CLI flags, exit codes, DB schemas, and payload shapes unless explicitly instructed to break them.

## 2. Algorithmic & Memory Efficiency

- Eliminate accidental $O(n^2)$ scans inside loops (`set`/`dict`/`Map` indexing instead of nested searches).
- Stream large files/datasets via iterators/generators rather than loading unbounded arrays into RAM.
- Hoist constant regexes/configs outside hot loops; batch DB/API calls to avoid N+1 queries; short-circuit trivial/empty inputs early.
- Prefer standard library primitives over heavy wrappers; keep flow flat via guard clauses and early returns.
- Comment only non-obvious invariants or business constraints—never state what the syntax already says.
- Apply the Rule of Three before introducing factories, base classes, or plugin layers.

## 3. Defensive Reliability & Resource Safety

- Guard `None`/`null`/`undefined`, empty inputs, zero/negative numbers, malformed payloads, and timezone/UTF-8 boundaries.
- Catch specific error types only (never bare `except:` or empty `catch {}`); include operation, ID, or path context and preserve root cause.
- Always release files, sockets, DB pools, and subprocesses (`with`, `try/finally`, `defer`, RAII). Set explicit timeouts on all network/DB/subprocess I/O. Never run blocking I/O inside async event loops.
- Write persistent state files atomically (`write temp -> flush -> replace`) when corruption risk exists. Never hardcode secrets or absolute machine paths.

## 4. Domain Micro-Checklists

- **Backend APIs**: Schema-validate payloads at trust boundaries, return consistent HTTP status codes, enforce idempotency on mutations, batch queries, never leak stack traces.
- **CLI & Automation**: Clear `--help`, deterministic exit codes (`0` ok, non-zero fail), non-destructive defaults (`--dry-run` for batch mutations), clean stdout vs stderr separation.
- **Data / ML / Quant**: Validate schema/NaN/nulls early, vectorize or stream large tables, fix random seeds for reproducibility, prevent train/test data leakage.
- **Algorithms & Core Libraries**: Minimize hot-path allocations and keep pure core logic decoupled from I/O for fast unit testing.

## 5. Minimalism & Zero Code Bloat (`zero_code_bloat: true`)

- **Only Required Code**: Every new file, function, dependency, and line must directly serve the requested contract.
- **Ban Filler Abstractions**: Never add single-use pass-through wrappers, speculative interfaces/factories, unused config knobs, dead parameters, or comments that paraphrase syntax.
- **Minimal Output Footprint**: Favor direct standard-library primitives and concise, readable logic so both runtime complexity and output tokens stay minimal.
