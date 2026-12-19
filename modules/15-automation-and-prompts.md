# Module 15: Workflow Automation, MCP & Prompt Design

Loaded when automating repetitive tasks, designing MCP/tool pipelines, or authoring prompts/skills for external models.

## 1. Workflow Automation

1. **Map the Flow (`<=5` lines)**: `Trigger -> Input -> Transform -> Output -> Failure Recovery`.
2. **Pick the Simplest Reliable Engine**:
   - Local file/data/batch jobs -> self-contained Python (`stdlib` first) or shell script.
   - Scheduled / API / webhook flows -> idempotent script, cron/Task Scheduler, GitHub Actions, or lightweight MCP server.
3. **Production Defaults**: Support `--dry-run` on batch mutations, deterministic exit codes, bounded retries with backoff, structured logs, and env-based secrets.

## 2. Concise Prompt & Skill Design

- Omit roleplay fluff; structure tightly: `Objective | Hard Constraints | Input Format | Output Schema | Quality Gate`.
- Include explicit edge-case guards and bans so lightweight models stay disciplined.
- Keep token footprint minimal for prompt-cache friendliness and cross-model portability.
