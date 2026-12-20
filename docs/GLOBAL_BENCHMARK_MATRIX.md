# Global Open-Source AI Agent Repository Benchmark & Synthesis Matrix

`SKILL-AGENT-NOW` was engineered by benchmarking, extracting, and unifying the highest-leverage patterns from leading open-source AI coding agent ecosystems worldwide, while resolving gaps none of them solved simultaneously.

---

## 1. Benchmark Comparison Matrix

| Open-Source Ecosystem / Standard | Best Pattern Extracted into `SKILL-AGENT-NOW` | Limitation in Original Ecosystem | How `SKILL-AGENT-NOW` Upgrades It |
| :--- | :--- | :--- | :--- |
| **`anthropics/skills` & `agentskills.io`** | Open `SKILL.md` YAML frontmatter + **Progressive Disclosure** (load lightweight index first, pull domain playbooks only on demand). | Leaves token compression, model tiering, and weak-model reasoning discipline up to each individual skill author. | Keeps root `SKILL.md` ultra-compact (`~1,250` tokens) while deferring 8 universal job domains (`modules/00..07`) to zero-startup-cost lazy loading. |
| **`AGENTS.md` Standard (`openai/codex`, `opencode`, `zed`, `cursor`)** | Single neutral root steering contract (`AGENTS.md`) recognized across CLI and IDE agents without vendor lock-in. | Static project rules only; lacks dynamic execution modes, persistent work logs, or cross-platform global installer. | Pairs `AGENTS.md` with non-destructive managed blocks (`<!-- BEGIN SKILL-AGENT-NOW -->`) + 18-platform `install_universal.py` + `PORTABLE_CAPSULE.md` for web/chat agents. |
| **`obra/superpowers`** | Mandatory **Spec-First / Brainstorming Gate** before code generation + strict verification discipline (preventing premature coding). | Heavy multi-turn workflow overhead on small surgical fixes and expensive frontier models. | Introduces **4-Level Context Boot (`L0..L3`)** so Q&A and surgical edits stay fast while greenfield projects get structured Stack Discovery + `BLUEPRINT.md`. |
| **`garrytan/gstack`** | **Blast-Radius Destructive Command Guard**, proactive product/feature ideation, and evidence-carrying verification. | Tightly coupled to opinionated startup slash-personas rather than universal multi-domain jobs. | Adds **Proactive AI Value-Add Ideas** (*Quick Wins* + *Phase 2*) directly into every `BLUEPRINT.md` while supporting all coding & non-coding domains. |
| **`rtk-ai/rtk` (Rust Token Killer)** | Deterministic CLI stdout/stderr filtering (stripping ANSI codes, progress bars, passing test noise, and duplicate stack frames). | Requires installing a separate platform binary + shell hooks; lacks detached background job JSON tracking. | Bundles a **zero-dependency Python 3 stdlib parallel & detached background engine (`san_engine.py`)** saving raw logs to disk (`0` LLM tokens) and returning `1` line on PASS. |
| **`Cline Memory Bank`** | Persistent multi-file markdown project memory surviving context resets and session clears. | Memory files grow unboundedly over long projects, consuming massive tokens on every session boot. | Caps `ACTIVE_STATE.md` (`<= 35` lines) and `HANDOFF_CAPSULE.md` (`~20` lines) while keeping full chronological audit history in append-only `WORK_LOG.md` (not loaded at boot). |
| **`vercel-labs/agent-skills`** | Standardized `skills/<name>/SKILL.md` repository packaging compatible with `npx skills` multi-client installs + anti-slop web quality rules. | Focused primarily on web/React cloud workflows. | Supports `skills/skill-agent-now/SKILL.md` packaging AND covers Backend, Mobile, Desktop, CLI/Systems, DevOps/Security, AI/Data, and Research/Docs. |
| **`steipete/agent-rules`** | Ultra-strict codebase hygiene, cross-agent skill syncing, and zero-leak secret/privacy guards. | Manual script setup tailored to specific developer environments. | Automates cross-folder multi-skill federation (`san_engine.py sync-skills` & `link-skill`) across Windows, macOS, and Linux. |

---

## 2. Core Innovations Unique to `SKILL-AGENT-NOW`

1. **Screenshot-Driven Persistent Model Inventory (`MODELS_REGISTRY.md`)**:
   Automatically onboards the user's exact available models + thinking levels from a single UI screenshot, classifies them into `LIGHT`, `BALANCED`, `HEAVY`, and `SPECIALIST`, and syncs them globally (`~/.skill-agent-now/MODELS_REGISTRY.md`) so every project inherits them automatically.
2. **Dual User-Controlled Execution Branches**:
   - `"gas jalankan step by step"`: Executes 1 verified blueprint step at a time and directs exact model + thinking switches at every boundary to maximize quota/token savings.
   - `"jalankan sekaligus tanpa membuat kesalahan"`: Recommends 1 champion model + thinking setting upfront, then executes steps `1..N` continuously with zero mid-run interruptions.
3. **`PREP-V` Weak-Model Cognitive Exoskeleton**:
   Upgrades average/budget/small models via Manifest/Path Anti-Hallucination Locks, 3-Point Pre-Mortem Risk Checks, Skeleton-Then-Fill micro-slices, Deterministic Proof, and a 2-Strike Hypothesis Circuit Breaker + `MISTAKES_GUARD.md` immunization.
4. **100% Prompt Compliance Ledger (`R1..Rn`) + Bad-Prompt Optimizer**:
   Decomposes every user prompt into numbered atomic constraints `R1..Rn` (zero silent drops) while rescuing minimal/vague prompts with an upgraded prompt formulation, best-practice technical direction, and a greenfield stack matrix.
5. **Mandatory 4-Block Transparent Micro-Report**:
   Guarantees concise, high-signal post-task explanations covering *(1) Concept & Files Changed*, *(2) Before -> After*, *(3) Completed Scope vs Agent Limitations*, and *(4) Next Step*.
