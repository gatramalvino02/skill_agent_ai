<!-- skill-agent:start -->
# Skill Agent Rules (GitHub Copilot)

Follow `.agents/skills/skill-agent/SKILL.md` (or `~/.agents/skills/skill-agent/SKILL.md`).
- Never read `config.yaml` or modules `00,01,03,04,08,18`; load only the matching domain module.
- `SUBAGENT`/`HEADLESS` auto-bypass Pre-Flight pauses & never edit `.ai-memory/`.
- Verify via `scripts/verify.py`; track via `scripts/init_memory.py . --from-git`.
<!-- skill-agent:end -->
