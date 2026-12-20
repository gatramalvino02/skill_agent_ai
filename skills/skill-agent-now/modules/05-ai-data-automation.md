# Module 05 — AI/LLM Apps, Agents, Data Pipelines & Automation

## LLM, RAG & Agent Workflows
- Pin exact current SDK patterns and model IDs (verify docs/installed SDK version; never guess deprecated client methods).
- Use structured outputs (JSON Schema / Pydantic / Zod) for programmatic downstream parsing, plus token budgets, timeouts, and fallback handling for rate limits (`429`).
- Defend against prompt injection: isolate untrusted user/web/document text inside clear delimiters and validate all tool-call arguments against strict allowlists before execution.

## Data Analysis, Pipelines & Automation Bots
- Make pipelines deterministic and resumable (checkpoint intermediate stages, log row counts, null rates, and schema diffs).
- Separate pure transformation functions from network/disk side effects so logic can be unit-tested offline in milliseconds with zero API cost.
