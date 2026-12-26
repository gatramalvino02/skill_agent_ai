# Context and token policy

## Context tiers
- T0 Kernel: always available, short.
- T1 Task brief: current request, requirements, constraints, acceptance criteria.
- T2 Project state: active state, codebase map, decisions, recent work log.
- T3 Skills: only the domain skills required for the task.
- T4 Deep evidence: source files, full logs, specifications, historical context.

Load tiers incrementally. Do not preload all skills, logs, or memory.

## Retrieval rules
1. Search before reading large collections.
2. Read the smallest relevant range.
3. Summarize stable findings into project state with source paths.
4. Keep raw logs on disk; bring back only failure signals and a bounded excerpt.
5. Re-read source before making claims that depend on exact implementation details.

## Budgeting
Use a planning budget, not a hard correctness limit. Reserve context for:
- user requirements and constraints;
- relevant source evidence;
- implementation;
- verification;
- final report.

When context is constrained, compress repetition first. Never compress away safety rules, acceptance criteria,
important caveats, or failing evidence.

## Memory hygiene
Store durable project decisions, interfaces, constraints, and recurring pitfalls. Do not store secrets,
credentials, transient noise, or unsupported assumptions. Mark uncertain facts as unverified.
