# Module 08: Model Adaptation & Sub-Agent Coordination

Keep small/low-thinking models accurate with lightweight structure, keep strong models fast without essay bloat, and coordinate parallel sub-agents safely without file collisions.

## 1. Adaptive Reasoning Profiles (`profile: "auto"`) & 3-Pass Grounding Loop

When `multi_pass_grounding: true`, small/balanced models run a tight **3-Pass Grounding Loop** before/during edits to extract exact patterns without hallucinating or drifting from the prompt:
1. **Pass 1 — Pattern & Anchor Lock**: Grep/read 1 existing sibling file to extract the repo's exact pattern, and copy exact symbol names, imports, and types from `CODEBASE_MAP.md` or read slices—never guess from memory.
2. **Pass 2 — Scope & Anti-Hallucination Audit**: Re-check the planned diff against the user's exact prompt; verify every API, flag, and package exists in manifests/slices (if unsure, read/search first).
3. **Pass 3 — Edge-Case & Proof Lock**: Cover null/empty, invalid boundary, and I/O failure on pass 1, then run `verify.py` (`--tier 0|1|2` + `--hygiene`).

### `light-boost` (Small / Fast / Local Models OR Thinking = `Off` / `Low`)
1. **Atomic Micro-Steps**: Complete and verify one function/file unit at a time before moving to the next.
2. **3-Line Contract**: Lock `Inputs -> Core Logic -> Output & Error Cases` (`<=25` words) before coding.
3. **Mandatory 3-Pass Grounding**: Never skip Pass 1–3 above; if an edit touches unfamiliar symbols, search/read slice before writing code.

### `balanced-sharp` (Mid-Tier Models OR Thinking = `Medium`)
1. **1-Hop Caller/Callee Trace**: Check callers and side effects before editing shared interfaces.
2. **Failure-Mode First**: Guard top 2 realistic runtime failures (`null`, timeout, race, schema drift, mobile overflow) on pass 1.
3. **Concise Idiomatic Code**: Avoid pass-through wrappers, dead code, and over-abstraction.

### `heavy-precision` (Heavy Models + Thinking = `Medium` / `High`)
1. **Zero Overthinking**: Never spend reasoning tokens re-analyzing SOP rules; go straight to batched reads, minimal edits, and 1 combined `verify.py --track` call.
2. **Maximum Token Discipline**: Skip essays, skip reprinting unchanged code, and emit minimal verified diffs immediately.
3. **1-Line Devil's Advocate**: On `BUILD`/`ARCHITECT`, identify the single highest-probability production failure or hidden coupling and fix it immediately.

## 2. Mental Dry-Run (10 Words Before Every Edit)

```text
Dry-Run: [null/empty?] [exact symbols/versions?] [breaks caller?] [edge case?] [scope clean?]
```

## 3. Parallel Sub-Agent Protocol & Write-Ownership Lock

When `HAS_SUBAGENTS=true` and work splits cleanly across independent modules or exploration targets:
1. **Lock Shared Interfaces First**: Parent finalizes shared types/contracts before spawning parallel builders.
2. **Send `<=150`-Token Handoff Packets With Exclusive Write Lock**:
   ```text
   Surface: SUBAGENT
   Objective: <single clear outcome>
   Owned Files (exclusive write): <exact path/glob list>
   Read-Only Context: <relevant files/contracts; never edit .ai-memory/>
   Done Criteria: <exact check or return format>
   ```
3. **Sub-Agent Rules**:
   - Sub-agents run in `SUBAGENT` mode: **bypass** Pre-Flight pauses and model onboarding automatically.
   - Sub-agents **NEVER** modify files outside `Owned Files` and **NEVER** edit `.ai-memory/*`.
   - Sub-agents return `<=10` lines containing exact findings, changed `file:Lstart-Lend`, and verification output.
4. **Parent Consolidation**: Parent integrates results, runs Tier 1/2 `verify.py`, and executes `init_memory.py . --from-git` once.
